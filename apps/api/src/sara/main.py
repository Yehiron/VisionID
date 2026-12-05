"""Punto de entrada HTTP de SARA."""

import logging
import uuid
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from sara.container import Container, build_container
from sara.identity.presentation.router import router as identity_router
from sara.platform.presentation.router import health_router
from sara.platform.presentation.router import router as platform_router
from sara.shared.config import Settings
from sara.shared.errors import AppError
from sara.shared.logging import configure_logging, request_id_var

logger = logging.getLogger("sara.http")

PROBLEM_JSON = "application/problem+json"

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "X-Frame-Options": "DENY",
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cache-Control": "no-store",
}


def _problem(
    status: int, body: dict[str, object], headers: dict[str, str] | None = None
) -> JSONResponse:
    return JSONResponse(body, status_code=status, media_type=PROBLEM_JSON, headers=headers)


def create_app(container: Container | None = None) -> FastAPI:
    if container is None:
        settings = Settings()  # se completa desde el entorno
        configure_logging(settings.log_level)
        container = build_container(settings)

    is_prod_like = container.settings.env in ("staging", "prod")
    app = FastAPI(
        title="SARA API",
        version="0.1.0",
        docs_url=None if is_prod_like else "/docs",
        redoc_url=None,
        openapi_url=None if is_prod_like else "/openapi.json",
    )
    app.state.container = container

    @app.middleware("http")
    async def request_context(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        incoming = request.headers.get("x-request-id", "")
        request_id = (
            incoming if 0 < len(incoming) <= 64 and incoming.isprintable() else uuid.uuid4().hex
        )
        token = request_id_var.set(request_id)
        try:
            response = await call_next(request)
        finally:
            request_id_var.reset(token)
        response.headers["X-Request-ID"] = request_id
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        if container.settings.cookie_secure:
            response.headers.setdefault(
                "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
            )
        return response

    @app.exception_handler(AppError)
    async def app_error(request: Request, exc: AppError) -> JSONResponse:
        return _problem(exc.status, exc.to_problem(request.url.path), exc.headers())

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = [
            {"loc": list(e.get("loc", ())), "msg": e.get("msg", ""), "type": e.get("type", "")}
            for e in exc.errors()
        ]  # sin "input": nunca devolver ni registrar lo que envió el cliente
        return _problem(
            422,
            {
                "type": "https://sara.example/problems/validation",
                "title": "Datos inválidos",
                "status": 422,
                "errors": errors,
            },
        )

    @app.exception_handler(Exception)
    async def unexpected(request: Request, exc: Exception) -> JSONResponse:
        logger.error("Error no controlado", exc_info=exc, extra={"path": request.url.path})
        return _problem(
            500,
            {
                "type": "https://sara.example/problems/internal",
                "title": "Error interno",
                "status": 500,
            },
        )

    app.include_router(health_router)
    app.include_router(identity_router)
    app.include_router(platform_router)
    return app
