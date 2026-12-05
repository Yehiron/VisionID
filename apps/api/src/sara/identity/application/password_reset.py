"""Recuperación de contraseña (VID-56).

Flujo en dos fases para que el token nunca se guarde en claro, ni siquiera en el outbox:

1. ``request_reset`` (petición HTTP): si la cuenta existe y está activa, registra el
   evento ``identity.password_reset_requested`` en el outbox. Responde igual exista o
   no la cuenta.
2. ``send_reset_email`` (worker, al procesar el evento): genera el token, guarda solo su
   hash, invalida los anteriores y envía el correo. Si el envío falla, el relay reintenta
   y el reintento emite un token nuevo que invalida el previo.
"""

import secrets
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, NoReturn
from uuid import UUID

from sqlalchemy import Engine

from sara.identity.application.ports import (
    AttemptStore,
    CredentialRepository,
    PasswordHasher,
    ResetTokenRepository,
    SessionRepository,
    UserRepository,
)
from sara.identity.application.services import Pseudonymizer, hash_token
from sara.identity.domain.model import (
    PasswordResetToken,
    ThrottlePolicy,
    normalize_email,
    password_violations,
)
from sara.shared.audit import ActorType, AuditEvent, AuditLog, Outcome
from sara.shared.clock import Clock
from sara.shared.db import UnitOfWork
from sara.shared.email import EmailMessage, EmailSender
from sara.shared.errors import InvalidResetTokenError, TooManyAttemptsError, WeakPasswordError
from sara.shared.ids import uuid7
from sara.shared.outbox import DomainEvent, append_event

RESET_REQUESTED = "identity.password_reset_requested"
MAX_TOKEN_LENGTH = 128


@dataclass(frozen=True)
class PasswordResetConfig:
    token_ttl: timedelta
    public_web_url: str


class PasswordResetService:
    def __init__(
        self,
        *,
        engine: Engine,
        clock: Clock,
        users: UserRepository,
        credentials: CredentialRepository,
        sessions: SessionRepository,
        tokens: ResetTokenRepository,
        hasher: PasswordHasher,
        attempts: AttemptStore,
        request_policy: ThrottlePolicy,
        confirm_policy: ThrottlePolicy,
        pseudonymize: Pseudonymizer,
        audit: AuditLog,
        email: EmailSender,
        config: PasswordResetConfig,
    ) -> None:
        self._engine = engine
        self._clock = clock
        self._users = users
        self._credentials = credentials
        self._sessions = sessions
        self._tokens = tokens
        self._hasher = hasher
        self._attempts = attempts
        self._request_policy = request_policy
        self._confirm_policy = confirm_policy
        self._pseudonymize = pseudonymize
        self._audit = audit
        self._email = email
        self._config = config

    # ------------------------------------------------------- fase 1: solicitud
    def request_reset(self, email: str, client_ip: str) -> None:
        email = normalize_email(email)
        ip_ref = self._pseudonymize("ip", client_ip)
        keys = (
            ("reset:acct:" + self._pseudonymize("email", email), self._request_policy),
            ("reset:ip:" + ip_ref, self._request_policy),
        )
        # El límite se aplica por correo pseudonimizado, exista o no la cuenta:
        # bloquear un correo inexistente no revela nada.
        self._enforce(keys)
        self._count(keys)

        now = self._clock.now()
        with UnitOfWork(self._engine) as uow:
            user = self._users.get_by_email(uow.conn, email)
            if user is not None and user.can_login:
                append_event(
                    uow.conn,
                    DomainEvent(
                        event_type=RESET_REQUESTED,
                        aggregate_type="user",
                        aggregate_id=str(user.id),
                        occurred_at=now,
                        payload={"user_id": str(user.id)},
                    ),
                )
                self._audit.append(
                    uow.conn,
                    AuditEvent(
                        action="auth.password_reset.request",
                        outcome=Outcome.SUCCESS,
                        occurred_at=now,
                        actor_type=ActorType.USER,
                        actor_id=user.id,
                        organization_id=user.organization_id,
                        context={"ip_ref": ip_ref},
                    ),
                )
            else:
                self._audit.append(
                    uow.conn,
                    AuditEvent(
                        action="auth.password_reset.request",
                        outcome=Outcome.FAILURE,
                        occurred_at=now,
                        actor_type=ActorType.ANONYMOUS,
                        context={"reason": "unknown_or_inactive", "ip_ref": ip_ref},
                    ),
                )
            uow.commit()

    # ------------------------------------------- fase 2: emitir token y correo
    def send_reset_email(self, message: Mapping[str, Any]) -> None:
        """Manejador idempotente del evento ``identity.password_reset_requested``."""
        now = self._clock.now()
        requested_at = datetime.fromisoformat(message["occurred_at"])
        if now - requested_at > self._config.token_ttl:
            return  # solicitud vieja (p. ej., worker detenido mucho tiempo): no enviar
        user_id = UUID(message["payload"]["user_id"])

        token = secrets.token_urlsafe(32)
        with UnitOfWork(self._engine) as uow:
            user = self._users.get(uow.conn, user_id)
            if user is None or not user.can_login:
                return
            self._tokens.invalidate_pending(uow.conn, user.id, now)
            self._tokens.add(
                uow.conn,
                PasswordResetToken(
                    id=uuid7(),
                    user_id=user.id,
                    created_at=now,
                    expires_at=now + self._config.token_ttl,
                ),
                hash_token(token),
            )
            uow.commit()

        minutes = int(self._config.token_ttl.total_seconds() // 60)
        link = f"{self._config.public_web_url.rstrip('/')}/restablecer#token={token}"
        self._email.send(
            EmailMessage(
                to=user.email,
                subject="SARA: restablece tu contraseña",
                text=(
                    f"Hola, {user.display_name}.\n\n"
                    "Recibimos una solicitud para restablecer tu contraseña de SARA.\n"
                    f"Abre este enlace en los próximos {minutes} minutos:\n\n{link}\n\n"
                    "El enlace sirve una sola vez. Si no fuiste tú, ignora este correo: "
                    "tu contraseña actual sigue funcionando.\n"
                ),
            )
        )

    # ---------------------------------------------------- fase 3: confirmación
    def confirm_reset(self, token: str, new_password: str, client_ip: str) -> None:
        ip_ref = self._pseudonymize("ip", client_ip)
        keys = (("reset-confirm:ip:" + ip_ref, self._confirm_policy),)
        self._enforce(keys)

        if not token or len(token) > MAX_TOKEN_LENGTH:
            self._reject(keys, ip_ref, "malformed")
        now = self._clock.now()
        with UnitOfWork(self._engine) as uow:
            record = self._tokens.get_for_update(uow.conn, hash_token(token))
            user = self._users.get(uow.conn, record.user_id) if record else None
            if record is None or user is None:
                rejection = "unknown"
            elif not record.is_usable(now):
                rejection = "expired_or_used"
            elif not user.can_login:
                rejection = "inactive"
            else:
                violations = password_violations(new_password, user.email)
                if violations:
                    # No se consume el token: la persona puede corregir y reintentar.
                    raise WeakPasswordError(tuple(v.value for v in violations))
                self._credentials.set_password_hash(
                    uow.conn, user.id, self._hasher.hash(new_password), now
                )
                self._tokens.mark_used(uow.conn, record.id, now)
                self._tokens.invalidate_pending(uow.conn, user.id, now)
                revoked = self._sessions.revoke_all_for_user(uow.conn, user.id, now)
                self._audit.append(
                    uow.conn,
                    AuditEvent(
                        action="auth.password_reset.confirm",
                        outcome=Outcome.SUCCESS,
                        occurred_at=now,
                        actor_type=ActorType.USER,
                        actor_id=user.id,
                        organization_id=user.organization_id,
                        context={"sessions_revoked": revoked, "ip_ref": ip_ref},
                    ),
                )
                uow.commit()
                rejection = ""
        # Fuera de la transacción: si no hubo commit, ya se revirtió al salir del bloque.
        if rejection or user is None:
            self._reject(keys, ip_ref, rejection or "unknown")

        # La cuenta recupera el acceso de inmediato aunque estuviera en enfriamiento.
        self._attempts.reset("acct:" + self._pseudonymize("email", user.email))

    # --------------------------------------------------------------- utilidades
    def _enforce(self, keys: tuple[tuple[str, ThrottlePolicy], ...]) -> None:
        locked = max(self._attempts.locked_for(key) for key, _ in keys)
        if locked > 0:
            raise TooManyAttemptsError(locked)

    def _count(self, keys: tuple[tuple[str, ThrottlePolicy], ...]) -> None:
        for key, policy in keys:
            cooldown = policy.cooldown_for(self._attempts.register_failure(key))
            if cooldown > 0:
                self._attempts.lock(key, cooldown)

    def _reject(
        self, keys: tuple[tuple[str, ThrottlePolicy], ...], ip_ref: str, reason: str
    ) -> NoReturn:
        self._count(keys)
        with UnitOfWork(self._engine) as uow:
            self._audit.append(
                uow.conn,
                AuditEvent(
                    action="auth.password_reset.confirm",
                    outcome=Outcome.FAILURE,
                    occurred_at=self._clock.now(),
                    actor_type=ActorType.ANONYMOUS,
                    context={"reason": reason, "ip_ref": ip_ref},
                ),
            )
            uow.commit()
        raise InvalidResetTokenError()
