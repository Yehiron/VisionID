"""Dependencias HTTP de autenticación, autorización y CSRF.

Toda ruta debe declarar su política con exactamente una de estas dependencias:
``public()`` o ``require(permiso, alcance)``. Una prueba de arquitectura recorre
las rutas y falla si alguna no la declara.
"""

import hmac
from collections.abc import Callable
from typing import Annotated, Any, Protocol
from urllib.parse import urlsplit

from fastapi import Depends, Request

from sara.identity.application.password_reset import PasswordResetService
from sara.identity.application.services import AuthenticatedRequest, AuthService
from sara.shared.authz.domain import AuthorizationDenied, ResourceScope, authorize
from sara.shared.config import Settings
from sara.shared.errors import CsrfError, NotAuthenticatedError, PermissionDeniedError

POLICY_ATTR = "__sara_policy__"
CSRF_ATTR = "__sara_csrf__"
CSRF_HEADER = "X-CSRF-Token"
UNSAFE_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


class AppContext(Protocol):
    """Lo que la capa HTTP necesita del composition root (``sara.container.Container``)."""

    settings: Settings
    auth: AuthService
    password_reset: PasswordResetService


ScopeResolver = Callable[[Request, AuthenticatedRequest], ResourceScope]


def get_container(request: Request) -> AppContext:
    container: AppContext = request.app.state.container
    return container


ContainerDep = Annotated[AppContext, Depends(get_container)]


def _mark(fn: Callable[..., Any], attr: str, value: Any) -> Callable[..., Any]:
    setattr(fn, attr, value)
    return fn


def get_authenticated(request: Request, container: ContainerDep) -> AuthenticatedRequest:
    cached: AuthenticatedRequest | None = getattr(request.state, "auth", None)
    if cached is not None:
        return cached
    token = request.cookies.get(container.settings.session_cookie_name)
    if not token:
        raise NotAuthenticatedError()
    auth = container.auth.authenticate(token)
    if auth is None:
        raise NotAuthenticatedError()
    request.state.auth = auth
    return auth


def public() -> Callable[[], None]:
    def _public() -> None:
        return None

    return _mark(_public, POLICY_ATTR, "public")


def own_organization(_: Request, auth: AuthenticatedRequest) -> ResourceScope:
    return auth.principal.own_scope


def require(
    permission: str, scope: ScopeResolver = own_organization
) -> Callable[..., AuthenticatedRequest]:
    def _require(
        request: Request,
        container: ContainerDep,
        auth: Annotated[AuthenticatedRequest, Depends(get_authenticated)],
    ) -> AuthenticatedRequest:
        try:
            authorize(auth.principal, permission, scope(request, auth))
        except AuthorizationDenied:
            container.auth.record_denial(auth.principal, permission, request.url.path)
            raise PermissionDeniedError() from None
        return auth

    return _mark(_require, POLICY_ATTR, permission)


def _same_origin(request: Request, allowed: list[str]) -> bool:
    origin = request.headers.get("origin")
    if origin is None:
        referer = request.headers.get("referer")
        if referer is None:
            # Sin Origin ni Referer solo llegan clientes no navegador;
            # el token CSRF sigue siendo obligatorio.
            return True
        parts = urlsplit(referer)
        origin = f"{parts.scheme}://{parts.netloc}"
    own = f"{request.url.scheme}://{request.url.netloc}"
    return origin == own or origin in allowed


def csrf_protect() -> Callable[..., None]:
    """Double-submit cookie + verificación de Origin (ADR-0002)."""

    def _csrf(request: Request, container: ContainerDep) -> None:
        if request.method not in UNSAFE_METHODS:
            return
        settings = container.settings
        if not _same_origin(request, settings.allowed_origins):
            raise CsrfError()
        cookie = request.cookies.get(settings.csrf_cookie_name)
        header = request.headers.get(CSRF_HEADER)
        if not cookie or not header or not hmac.compare_digest(cookie, header):
            raise CsrfError()

    return _mark(_csrf, CSRF_ATTR, True)
