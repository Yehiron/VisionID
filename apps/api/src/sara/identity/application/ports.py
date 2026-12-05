"""Puertos (interfaces) que la capa de aplicación necesita del exterior."""

from datetime import datetime
from typing import Protocol
from uuid import UUID

from sqlalchemy import Connection

from sara.identity.domain.model import AuthSession, User
from sara.shared.authz.domain import Grant


class UserRepository(Protocol):
    def get_by_email(self, conn: Connection, email: str) -> User | None: ...
    def get(self, conn: Connection, user_id: UUID) -> User | None: ...


class CredentialRepository(Protocol):
    def get_password_hash(self, conn: Connection, user_id: UUID) -> str | None: ...
    def set_password_hash(
        self, conn: Connection, user_id: UUID, password_hash: str, changed_at: datetime
    ) -> None: ...


class SessionRepository(Protocol):
    def add(self, conn: Connection, session: AuthSession, token_hash: str) -> None: ...
    def get_by_token_hash(self, conn: Connection, token_hash: str) -> AuthSession | None: ...
    def touch(self, conn: Connection, session_id: UUID, seen_at: datetime) -> None: ...
    def revoke(self, conn: Connection, session_id: UUID, revoked_at: datetime) -> None: ...


class GrantRepository(Protocol):
    def grants_for(self, conn: Connection, user_id: UUID) -> tuple[Grant, ...]: ...


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...
    def verify(self, password_hash: str, password: str) -> bool: ...
    def needs_rehash(self, password_hash: str) -> bool: ...
    def dummy_verify(self, password: str) -> None:
        """Gasta el mismo tiempo que una verificación real (anti-enumeración)."""
        ...


class AttemptStore(Protocol):
    """Contador de fallos con bloqueo temporal; las claves ya vienen anonimizadas."""

    def locked_for(self, key: str) -> int:
        """Segundos restantes de bloqueo (0 si no está bloqueado)."""
        ...

    def register_failure(self, key: str) -> int:
        """Incrementa el contador y devuelve el total de fallos en la ventana."""
        ...

    def lock(self, key: str, seconds: int) -> None: ...
    def reset(self, key: str) -> None: ...
