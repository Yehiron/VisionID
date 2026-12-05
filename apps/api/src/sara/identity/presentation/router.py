"""Rutas de autenticación y perfil propio."""

import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from pydantic import BaseModel, Field

from sara.identity.application.services import AuthenticatedRequest
from sara.identity.presentation.deps import (
    AppContext,
    ContainerDep,
    csrf_protect,
    get_authenticated,
    public,
    require,
)
from sara.shared.authz.catalog import Permission

router = APIRouter(prefix="/api/v1", tags=["identidad"])


class LoginIn(BaseModel):
    # En el login no se valida el formato del correo: cualquier valor incorrecto
    # debe recibir la misma respuesta neutral que unas credenciales erróneas.
    email: str = Field(min_length=1, max_length=254)
    password: str = Field(min_length=1, max_length=256)


class CsrfOut(BaseModel):
    csrf_token: str


class MeOut(BaseModel):
    id: str
    email: str
    display_name: str
    organization_id: str
    roles: list[str]


def _client_ip(request: Request) -> str:
    # Detrás del proxy, uvicorn --proxy-headers ya resuelve la IP real en request.client.
    return request.client.host if request.client else "unknown"


def _set_csrf_cookie(response: Response, container: AppContext) -> str:
    token = secrets.token_urlsafe(32)
    response.set_cookie(
        container.settings.csrf_cookie_name,
        token,
        secure=container.settings.cookie_secure,
        httponly=False,  # la web debe leerlo para enviarlo en la cabecera
        samesite="strict",
        path="/",
    )
    return token


def _me(auth: AuthenticatedRequest) -> MeOut:
    return MeOut(
        id=str(auth.user.id),
        email=auth.user.email,
        display_name=auth.user.display_name,
        organization_id=str(auth.user.organization_id),
        roles=sorted(auth.principal.roles),
    )


@router.get("/auth/csrf", dependencies=[Depends(public())])
def issue_csrf(response: Response, container: ContainerDep) -> CsrfOut:
    return CsrfOut(csrf_token=_set_csrf_cookie(response, container))


@router.post(
    "/auth/login",
    dependencies=[Depends(public()), Depends(csrf_protect())],
    responses={401: {}, 429: {}},
)
def login(body: LoginIn, request: Request, response: Response, container: ContainerDep) -> MeOut:
    result = container.auth.login(str(body.email), body.password, _client_ip(request))
    settings = container.settings
    response.set_cookie(
        settings.session_cookie_name,
        result.session_token,
        max_age=settings.session_absolute_hours * 3600,
        secure=settings.cookie_secure,
        httponly=True,
        samesite="lax",
        path="/",
    )
    _set_csrf_cookie(response, container)  # rotación del token CSRF al autenticarse
    auth = container.auth.authenticate(result.session_token)
    assert auth is not None
    return _me(auth)


@router.post(
    "/auth/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(public()), Depends(csrf_protect())],
)
def logout(request: Request, container: ContainerDep) -> Response:
    settings = container.settings
    token = request.cookies.get(settings.session_cookie_name)
    if token:
        container.auth.logout(token)
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    response.delete_cookie(
        settings.session_cookie_name, path="/", secure=settings.cookie_secure, httponly=True
    )
    return response


@router.get("/me")
def me(
    auth: Annotated[AuthenticatedRequest, Depends(require(Permission.SELF_READ))],
) -> MeOut:
    return _me(auth)


__all__ = ["get_authenticated", "router"]
