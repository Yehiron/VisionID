"""Entidades y políticas del contexto de identidad (dominio puro)."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID


class UserStatus(StrEnum):
    PENDING_VERIFICATION = "pending_verification"
    ACTIVE = "active"
    DISABLED = "disabled"


@dataclass(frozen=True)
class User:
    id: UUID
    organization_id: UUID
    email: str
    display_name: str
    status: UserStatus

    @property
    def can_login(self) -> bool:
        return self.status is UserStatus.ACTIVE


def normalize_email(email: str) -> str:
    return email.strip().lower()


@dataclass(frozen=True)
class AuthSession:
    id: UUID
    user_id: UUID
    created_at: datetime
    last_seen_at: datetime
    expires_at: datetime
    revoked_at: datetime | None = None

    def is_active(self, now: datetime, idle_timeout: timedelta) -> bool:
        if self.revoked_at is not None:
            return False
        if now >= self.expires_at:
            return False
        return now - self.last_seen_at < idle_timeout


@dataclass(frozen=True)
class ThrottlePolicy:
    """Política configurable de intentos fallidos (spec 12, spec 13 condición 2).

    - Por debajo de ``cooldown_threshold`` fallos: sin espera.
    - Desde ``cooldown_threshold``: espera fija de ``cooldown_seconds``.
    - Desde ``escalation_threshold``: espera creciente (x2 por fallo), con tope en
      ``max_cooldown_seconds``.

    Nunca hay bloqueo permanente: el contador expira con la ventana y la recuperación
    de contraseña sigue disponible.
    """

    cooldown_threshold: int
    cooldown_seconds: int
    escalation_threshold: int
    max_cooldown_seconds: int

    def __post_init__(self) -> None:
        if self.cooldown_threshold < 1 or self.cooldown_seconds < 1:
            raise ValueError("Umbral y espera deben ser positivos")
        if self.escalation_threshold < self.cooldown_threshold:
            raise ValueError("El umbral de escalamiento no puede ser menor que el de espera")
        if self.max_cooldown_seconds < self.cooldown_seconds:
            raise ValueError("La espera máxima no puede ser menor que la espera base")

    def cooldown_for(self, failures: int) -> int:
        if failures < self.cooldown_threshold:
            return 0
        if failures < self.escalation_threshold:
            return self.cooldown_seconds
        steps = failures - self.escalation_threshold + 1
        return min(self.cooldown_seconds * (1 << steps), self.max_cooldown_seconds)
