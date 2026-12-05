"""Errores de aplicación con su representación RFC 9457 (Problem Details).

Los mensajes son deliberadamente genéricos: nunca revelan si una cuenta existe
ni detalles internos.
"""

from typing import Any, ClassVar


class AppError(Exception):
    status: ClassVar[int] = 400
    slug: ClassVar[str] = "bad-request"
    title: ClassVar[str] = "Solicitud inválida"

    def __init__(self, detail: str | None = None) -> None:
        super().__init__(detail or self.title)
        self.detail = detail

    def headers(self) -> dict[str, str]:
        return {}

    def to_problem(self, instance: str | None = None) -> dict[str, Any]:
        problem: dict[str, Any] = {
            "type": f"https://sara.example/problems/{self.slug}",
            "title": self.title,
            "status": self.status,
        }
        if self.detail:
            problem["detail"] = self.detail
        if instance:
            problem["instance"] = instance
        return problem


class NotAuthenticatedError(AppError):
    status = 401
    slug = "not-authenticated"
    title = "Se requiere iniciar sesión"


class InvalidCredentialsError(AppError):
    status = 401
    slug = "invalid-credentials"
    title = "Correo o contraseña incorrectos"


class PermissionDeniedError(AppError):
    status = 403
    slug = "forbidden"
    title = "No tienes permiso para realizar esta acción"


class CsrfError(AppError):
    status = 403
    slug = "csrf"
    title = "Solicitud rechazada por protección CSRF"


class NotFoundError(AppError):
    status = 404
    slug = "not-found"
    title = "Recurso no encontrado"


class TooManyAttemptsError(AppError):
    status = 429
    slug = "too-many-attempts"
    title = "Demasiados intentos. Espera antes de volver a intentarlo"

    def __init__(self, retry_after_seconds: int) -> None:
        super().__init__()
        self.retry_after_seconds = max(1, retry_after_seconds)

    def headers(self) -> dict[str, str]:
        return {"Retry-After": str(self.retry_after_seconds)}


class InvalidResetTokenError(AppError):
    status = 400
    slug = "invalid-reset-token"
    title = "El enlace de recuperación no es válido o ya venció. Solicita uno nuevo"


class WeakPasswordError(AppError):
    status = 422
    slug = "weak-password"
    title = "La contraseña no cumple la política"

    def __init__(self, violations: tuple[str, ...]) -> None:
        super().__init__()
        self.violations = violations

    def to_problem(self, instance: str | None = None) -> dict[str, Any]:
        problem = super().to_problem(instance)
        problem["violations"] = list(self.violations)  # códigos de regla, nunca la contraseña
        return problem
