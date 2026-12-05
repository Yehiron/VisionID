"""Configuración de la aplicación, leída de variables de entorno con prefijo ``SARA_``.

Los valores sensibles (URL de base de datos, clave secreta) no tienen valor por
defecto: si faltan, el arranque falla de forma explícita.
"""

from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SARA_", extra="ignore")

    env: Literal["dev", "test", "staging", "prod"] = "dev"
    database_url: SecretStr
    redis_url: SecretStr
    secret_key: SecretStr = Field(
        description="Clave para HMAC de identificadores (≥ 32 caracteres)"
    )

    allowed_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])
    cookie_secure: bool = True

    session_idle_minutes: int = Field(default=30, ge=5)
    session_absolute_hours: int = Field(default=12, ge=1)

    # Política de intentos fallidos por cuenta (spec 12 / 13 condición 2).
    login_cooldown_threshold: int = Field(default=3, ge=1)
    login_cooldown_seconds: int = Field(default=60, ge=1)
    login_escalation_threshold: int = Field(default=6, ge=1)
    login_max_cooldown_seconds: int = Field(default=900, ge=1)
    login_failure_window_seconds: int = Field(default=900, ge=60)
    # Por IP el umbral es mucho más alto: un aula entera comparte la misma IP pública.
    login_ip_cooldown_threshold: int = Field(default=30, ge=1)

    # Parámetros Argon2id (por defecto, RFC 9106 perfil de baja memoria).
    argon2_time_cost: int = Field(default=3, ge=1)
    argon2_memory_cost_kib: int = Field(default=65536, ge=8)
    argon2_parallelism: int = Field(default=4, ge=1)

    # Recuperación de contraseña (VID-56).
    password_reset_ttl_minutes: int = Field(default=30, ge=5, le=120)
    public_web_url: str = "http://localhost:5173"

    # Correo saliente. En desarrollo apunta a Mailpit.
    smtp_host: str = "localhost"
    smtp_port: int = Field(default=1025, ge=1, le=65535)
    smtp_from: str = "SARA <no-responder@sara.local>"
    smtp_starttls: bool = False
    smtp_username: str | None = None
    smtp_password: SecretStr | None = None

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    @model_validator(mode="after")
    def _validate(self) -> "Settings":
        if len(self.secret_key.get_secret_value()) < 32:
            raise ValueError("SARA_SECRET_KEY debe tener al menos 32 caracteres")
        if self.login_escalation_threshold < self.login_cooldown_threshold:
            raise ValueError("login_escalation_threshold debe ser ≥ login_cooldown_threshold")
        if self.env in ("staging", "prod") and not self.cookie_secure:
            raise ValueError("cookie_secure es obligatorio en staging y producción")
        if self.env in ("staging", "prod") and not self.public_web_url.startswith("https://"):
            raise ValueError("public_web_url debe usar https en staging y producción")
        return self

    @property
    def session_cookie_name(self) -> str:
        return "__Host-sara_session" if self.cookie_secure else "sara_session"

    @property
    def csrf_cookie_name(self) -> str:
        return "__Host-sara_csrf" if self.cookie_secure else "sara_csrf"
