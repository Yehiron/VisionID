"""Pruebas de arquitectura sobre las rutas HTTP (no requieren base de datos)."""

from collections.abc import Callable, Iterator
from typing import Any

import pytest
from fastapi.dependencies.models import Dependant
from fastapi.routing import APIRoute

from sara.container import build_container
from sara.identity.infrastructure.security import InMemoryAttemptStore
from sara.identity.presentation.deps import CSRF_ATTR, POLICY_ATTR, UNSAFE_METHODS
from sara.main import create_app
from sara.shared.clock import FrozenClock
from tests.conftest import make_settings


def _walk(routes: list[Any]) -> Iterator[APIRoute]:
    """Recorre las rutas, incluidas las de routers montados con include_router."""
    for route in routes:
        if isinstance(route, APIRoute):
            yield route
        elif hasattr(route, "original_router"):  # FastAPI ≥ 0.16x envuelve los routers incluidos
            yield from _walk(route.original_router.routes)
        elif hasattr(route, "routes"):
            yield from _walk(route.routes)


def _calls(dep: Dependant) -> Iterator[Callable[..., Any]]:
    if dep.call is not None:
        yield dep.call
    for sub in dep.dependencies:
        yield from _calls(sub)


@pytest.fixture(scope="module")
def routes() -> list[APIRoute]:
    settings = make_settings()
    clock = FrozenClock()
    container = build_container(
        settings, clock=clock, attempt_store=InMemoryAttemptStore(clock, 900)
    )
    app = create_app(container)
    return list(_walk(app.routes))


def test_hay_rutas(routes: list[APIRoute]) -> None:
    assert len(routes) >= 5


def test_toda_ruta_declara_politica_de_acceso(routes: list[APIRoute]) -> None:
    missing = []
    for route in routes:
        policies = [
            getattr(c, POLICY_ATTR) for c in _calls(route.dependant) if hasattr(c, POLICY_ATTR)
        ]
        if len(policies) != 1:
            missing.append(f"{sorted(route.methods)} {route.path}: {policies}")
    assert not missing, "Rutas sin exactamente una política (public/require):\n" + "\n".join(
        missing
    )


def test_toda_ruta_que_modifica_tiene_csrf(routes: list[APIRoute]) -> None:
    missing = [
        f"{sorted(r.methods)} {r.path}"
        for r in routes
        if r.methods & UNSAFE_METHODS
        and not any(hasattr(c, CSRF_ATTR) for c in _calls(r.dependant))
    ]
    assert not missing, "Rutas sin protección CSRF:\n" + "\n".join(missing)
