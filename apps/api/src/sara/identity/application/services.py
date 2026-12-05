"""Casos de uso de autenticación: iniciar sesión, cerrar sesión y autenticar peticiones."""

import hashlib
import hmac
import secrets
from dataclasses import dataclass
from datetime import timedelta
from uuid import UUID

from sqlalchemy import Engine

from sara.identity.application.ports import (
    AttemptStore,
    CredentialRepository,
    GrantRepository,
    PasswordHasher,
    SessionRepository,
    UserRepository,
)
from sara.identity.domain.model import AuthSession, ThrottlePolicy, User, normalize_email
from sara.shared.audit import ActorType, AuditEvent, AuditLog, Outcome
from sara.shared.authz.domain import Principal
from sara.shared.clock import Clock
from sara.shared.db import UnitOfWork
from sara.shared.errors import InvalidCredentialsError, TooManyAttemptsError
from sara.shared.ids import uuid7

# Un toque de "última actividad" por minuto basta y evita escribir en cada petición.
_TOUCH_INTERVAL = timedelta(seconds=60)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


class Pseudonymizer:
    """HMAC con la clave del servidor para claves de rate limit y contexto de auditoría.

    Permite correlacionar intentos sin guardar correos ni IPs en claro.
    """

    def __init__(self, secret: bytes) -> None:
        self._secret = secret

    def __call__(self, kind: str, value: str) -> str:
        digest = hmac.new(self._secret, f"{kind}:{value}".encode(), hashlib.sha256)
        return digest.hexdigest()[:32]


@dataclass(frozen=True)
class LoginResult:
    user: User
    session_token: str


@dataclass(frozen=True)
class SessionConfig:
    idle_timeout: timedelta
    absolute_timeout: timedelta


@dataclass(frozen=True)
class AuthenticatedRequest:
    user: User
    principal: Principal
    session_id: UUID


class AuthService:
    def __init__(
        self,
        *,
        engine: Engine,
        clock: Clock,
        users: UserRepository,
        credentials: CredentialRepository,
        sessions: SessionRepository,
        grants: GrantRepository,
        hasher: PasswordHasher,
        attempts: AttemptStore,
        account_policy: ThrottlePolicy,
        ip_policy: ThrottlePolicy,
        session_config: SessionConfig,
        pseudonymize: Pseudonymizer,
        audit: AuditLog,
    ) -> None:
        self._engine = engine
        self._clock = clock
        self._users = users
        self._credentials = credentials
        self._sessions = sessions
        self._grants = grants
        self._hasher = hasher
        self._attempts = attempts
        self._account_policy = account_policy
        self._ip_policy = ip_policy
        self._session_config = session_config
        self._pseudonymize = pseudonymize
        self._audit = audit

    # ------------------------------------------------------------------ login
    def login(self, email: str, password: str, client_ip: str) -> LoginResult:
        email = normalize_email(email)
        account_key = "acct:" + self._pseudonymize("email", email)
        ip_key = "ip:" + self._pseudonymize("ip", client_ip)
        ip_ref = self._pseudonymize("ip", client_ip)

        locked = max(self._attempts.locked_for(account_key), self._attempts.locked_for(ip_key))
        if locked > 0:
            self._record_failure_audit(None, None, "throttled", ip_ref)
            raise TooManyAttemptsError(locked)

        with UnitOfWork(self._engine) as uow:
            user = self._users.get_by_email(uow.conn, email)
            stored_hash = self._credentials.get_password_hash(uow.conn, user.id) if user else None
            if stored_hash is None:
                self._hasher.dummy_verify(password)
                valid = False
            else:
                valid = self._hasher.verify(stored_hash, password)

            if not valid or user is None or not user.can_login:
                reason = "bad_credentials" if not valid or user is None else "inactive"
                self._register_failure(account_key, ip_key)
                self._audit.append(
                    uow.conn,
                    AuditEvent(
                        action="auth.login",
                        outcome=Outcome.FAILURE,
                        occurred_at=self._clock.now(),
                        actor_type=ActorType.USER if user else ActorType.ANONYMOUS,
                        actor_id=user.id if user else None,
                        organization_id=user.organization_id if user else None,
                        context={"reason": reason, "ip_ref": ip_ref},
                    ),
                )
                uow.commit()
                raise InvalidCredentialsError()

            now = self._clock.now()
            if stored_hash is not None and self._hasher.needs_rehash(stored_hash):
                self._credentials.set_password_hash(
                    uow.conn, user.id, self._hasher.hash(password), now
                )
            token = secrets.token_urlsafe(32)
            session = AuthSession(
                id=uuid7(),
                user_id=user.id,
                created_at=now,
                last_seen_at=now,
                expires_at=now + self._session_config.absolute_timeout,
            )
            self._sessions.add(uow.conn, session, hash_token(token))
            self._audit.append(
                uow.conn,
                AuditEvent(
                    action="auth.login",
                    outcome=Outcome.SUCCESS,
                    occurred_at=now,
                    actor_type=ActorType.USER,
                    actor_id=user.id,
                    organization_id=user.organization_id,
                    object_type="session",
                    object_id=str(session.id),
                    context={"ip_ref": ip_ref},
                ),
            )
            uow.commit()

        self._attempts.reset(account_key)
        return LoginResult(user=user, session_token=token)

    def _register_failure(self, account_key: str, ip_key: str) -> None:
        for key, policy in ((account_key, self._account_policy), (ip_key, self._ip_policy)):
            failures = self._attempts.register_failure(key)
            cooldown = policy.cooldown_for(failures)
            if cooldown > 0:
                self._attempts.lock(key, cooldown)

    def _record_failure_audit(
        self, user_id: UUID | None, organization_id: UUID | None, reason: str, ip_ref: str
    ) -> None:
        with UnitOfWork(self._engine) as uow:
            self._audit.append(
                uow.conn,
                AuditEvent(
                    action="auth.login",
                    outcome=Outcome.DENIED,
                    occurred_at=self._clock.now(),
                    actor_type=ActorType.USER if user_id else ActorType.ANONYMOUS,
                    actor_id=user_id,
                    organization_id=organization_id,
                    context={"reason": reason, "ip_ref": ip_ref},
                ),
            )
            uow.commit()

    # ----------------------------------------------------------------- logout
    def logout(self, session_token: str) -> None:
        with UnitOfWork(self._engine) as uow:
            session = self._sessions.get_by_token_hash(uow.conn, hash_token(session_token))
            if session is None or session.revoked_at is not None:
                return
            now = self._clock.now()
            self._sessions.revoke(uow.conn, session.id, now)
            user = self._users.get(uow.conn, session.user_id)
            self._audit.append(
                uow.conn,
                AuditEvent(
                    action="auth.logout",
                    outcome=Outcome.SUCCESS,
                    occurred_at=now,
                    actor_type=ActorType.USER,
                    actor_id=session.user_id,
                    organization_id=user.organization_id if user else None,
                    object_type="session",
                    object_id=str(session.id),
                ),
            )
            uow.commit()

    # ----------------------------------------------------------- authenticate
    def authenticate(self, session_token: str) -> AuthenticatedRequest | None:
        """Resuelve la sesión y carga los grants vigentes en cada petición.

        Cargar los grants por petición hace que revocar un permiso tenga efecto
        inmediato (HU-07, spec 08 escenario 7).
        """
        now = self._clock.now()
        with UnitOfWork(self._engine) as uow:
            session = self._sessions.get_by_token_hash(uow.conn, hash_token(session_token))
            if session is None or not session.is_active(now, self._session_config.idle_timeout):
                return None
            user = self._users.get(uow.conn, session.user_id)
            if user is None or not user.can_login:
                return None
            grants = self._grants.grants_for(uow.conn, user.id)
            if now - session.last_seen_at >= _TOUCH_INTERVAL:
                self._sessions.touch(uow.conn, session.id, now)
            uow.commit()
        principal = Principal(user_id=user.id, organization_id=user.organization_id, grants=grants)
        return AuthenticatedRequest(user=user, principal=principal, session_id=session.id)

    def record_denial(self, principal: Principal, permission: str, path: str) -> None:
        with UnitOfWork(self._engine) as uow:
            self._audit.append(
                uow.conn,
                AuditEvent(
                    action="authz.check",
                    outcome=Outcome.DENIED,
                    occurred_at=self._clock.now(),
                    actor_type=ActorType.USER,
                    actor_id=principal.user_id,
                    organization_id=principal.organization_id,
                    context={"permission": permission, "path": path[:200]},
                ),
            )
            uow.commit()
