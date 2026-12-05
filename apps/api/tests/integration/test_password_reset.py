"""VID-56: recuperación de contraseña de extremo a extremo (API + outbox + worker)."""

import logging
import re

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, select

from sara.container import Container
from sara.identity.application.password_reset import RESET_REQUESTED
from sara.identity.infrastructure.tables import auth_sessions, password_reset_tokens
from sara.shared.audit import AuditLog
from sara.shared.clock import FrozenClock
from sara.shared.email import InMemoryEmailSender
from sara.shared.outbox import HandlerRegistry, OutboxRelay
from sara.shared.tables import outbox
from tests.integration.conftest import PASSWORD, Seed, login, unsafe_headers

pytestmark = pytest.mark.integration

NEW_PASSWORD = "una frase nueva bastante larga 2026"
RESET = "/api/v1/auth/password-reset"
CONFIRM = "/api/v1/auth/password-reset/confirm"


def _request(client: TestClient, email: str) -> "object":
    return client.post(RESET, json={"email": email}, headers=unsafe_headers(client))


def _confirm(client: TestClient, token: str, password: str = NEW_PASSWORD) -> "object":
    return client.post(
        CONFIRM,
        json={"token": token, "new_password": password},
        headers=unsafe_headers(client),
    )


def _deliver(container: Container) -> None:
    registry = HandlerRegistry()
    registry.register(RESET_REQUESTED, container.password_reset.send_reset_email)
    OutboxRelay(container.engine, registry, container.clock).run_once()


def _token_from(mailbox: InMemoryEmailSender) -> str:
    match = re.search(r"/restablecer#token=([A-Za-z0-9_-]+)", mailbox.outbox[-1].text)
    assert match
    return match.group(1)


def _reset_events(engine: Engine) -> int:
    with engine.connect() as conn:
        return len(conn.execute(select(outbox.c.id)).all())


# ------------------------------------------------------------ anti-enumeración
def test_misma_respuesta_exista_o_no_la_cuenta(
    client: TestClient, seed: Seed, engine: Engine
) -> None:
    existing = _request(client, "super@a.test")
    unknown = _request(client, "nadie@a.test")
    inactive = _request(client, "inactivo@a.test")
    assert existing.status_code == unknown.status_code == inactive.status_code == 202  # type: ignore[attr-defined]
    assert existing.json() == unknown.json() == inactive.json()  # type: ignore[attr-defined]
    # Solo la cuenta activa genera un evento para el worker.
    assert _reset_events(engine) == 1


def test_la_peticion_http_no_guarda_ningun_token(
    client: TestClient, seed: Seed, engine: Engine
) -> None:
    _request(client, "super@a.test")
    with engine.connect() as conn:
        payload = conn.execute(select(outbox.c.payload)).scalar_one()
        tokens = conn.execute(select(password_reset_tokens.c.id)).all()
    assert set(payload) == {"user_id"}
    assert tokens == []


# --------------------------------------------------------------- flujo feliz
def test_flujo_completo_revoca_sesiones_y_cambia_la_clave(
    client: TestClient,
    seed: Seed,
    container: Container,
    mailbox: InMemoryEmailSender,
    engine: Engine,
) -> None:
    assert login(client, "super@a.test").status_code == 200  # type: ignore[attr-defined]
    _request(client, "super@a.test")
    _deliver(container)
    assert mailbox.outbox[-1].to == "super@a.test"
    token = _token_from(mailbox)

    assert _confirm(client, token).status_code == 204  # type: ignore[attr-defined]
    with engine.connect() as conn:
        assert conn.execute(select(auth_sessions.c.revoked_at)).scalar_one() is not None
        stored = conn.execute(select(password_reset_tokens.c.token_hash)).scalar_one()
    assert stored != token
    assert len(stored) == 64
    assert client.get("/api/v1/me").status_code == 401
    assert login(client, "super@a.test").status_code == 401  # type: ignore[attr-defined]
    assert login(client, "super@a.test", NEW_PASSWORD).status_code == 200  # type: ignore[attr-defined]


def test_el_token_sirve_una_sola_vez(
    client: TestClient, seed: Seed, container: Container, mailbox: InMemoryEmailSender
) -> None:
    _request(client, "super@a.test")
    _deliver(container)
    token = _token_from(mailbox)
    assert _confirm(client, token).status_code == 204  # type: ignore[attr-defined]
    again = _confirm(client, token, "otra frase distinta y larga 99")
    assert again.status_code == 400  # type: ignore[attr-defined]
    assert again.json()["type"].endswith("/invalid-reset-token")  # type: ignore[attr-defined]


def test_un_token_nuevo_invalida_el_anterior(
    client: TestClient, seed: Seed, container: Container, mailbox: InMemoryEmailSender
) -> None:
    _request(client, "super@a.test")
    _deliver(container)
    first = _token_from(mailbox)
    _request(client, "super@a.test")
    _deliver(container)
    second = _token_from(mailbox)
    assert _confirm(client, first).status_code == 400  # type: ignore[attr-defined]
    assert _confirm(client, second).status_code == 204  # type: ignore[attr-defined]


def test_token_vencido_se_rechaza(
    engine: Engine,
    integration_urls: tuple[str, str],
    seed: Seed,
    mailbox: InMemoryEmailSender,
) -> None:
    from sara.container import build_container
    from sara.main import create_app
    from tests.conftest import make_settings

    clock = FrozenClock()
    settings = make_settings(database_url=integration_urls[0], redis_url=integration_urls[1])
    c = build_container(settings, engine=engine, clock=clock, email_sender=mailbox)
    c.redis.flushdb()
    with TestClient(create_app(c), base_url="https://testserver") as client:
        _request(client, "super@a.test")
        _deliver(c)
        token = _token_from(mailbox)
        clock.advance(minutes=settings.password_reset_ttl_minutes)
        assert _confirm(client, token).status_code == 400  # type: ignore[attr-defined]
    c.redis.flushdb()


def test_solicitud_vieja_no_envia_correo(
    engine: Engine,
    integration_urls: tuple[str, str],
    seed: Seed,
    mailbox: InMemoryEmailSender,
) -> None:
    from sara.container import build_container
    from sara.main import create_app
    from tests.conftest import make_settings

    clock = FrozenClock()
    settings = make_settings(database_url=integration_urls[0], redis_url=integration_urls[1])
    c = build_container(settings, engine=engine, clock=clock, email_sender=mailbox)
    c.redis.flushdb()
    with TestClient(create_app(c), base_url="https://testserver") as client:
        _request(client, "super@a.test")
    clock.advance(minutes=settings.password_reset_ttl_minutes + 1)
    _deliver(c)  # el worker estuvo caído más que la vigencia del enlace
    assert mailbox.outbox == []
    c.redis.flushdb()


# ------------------------------------------------------- validaciones y abuso
def test_contrasena_debil_no_consume_el_token_ni_se_devuelve(
    client: TestClient, seed: Seed, container: Container, mailbox: InMemoryEmailSender
) -> None:
    _request(client, "super@a.test")
    _deliver(container)
    token = _token_from(mailbox)
    weak = _confirm(client, token, "corta")
    assert weak.status_code == 422  # type: ignore[attr-defined]
    assert weak.json()["violations"] == ["too_short"]  # type: ignore[attr-defined]
    assert "corta" not in weak.text  # type: ignore[attr-defined]
    assert _confirm(client, token).status_code == 204  # type: ignore[attr-defined]


def test_limite_de_solicitudes_por_correo(client: TestClient, seed: Seed) -> None:
    for _ in range(3):
        assert _request(client, "nadie@a.test").status_code == 202  # type: ignore[attr-defined]
    blocked = _request(client, "nadie@a.test")
    assert blocked.status_code == 429  # type: ignore[attr-defined]
    assert int(blocked.headers["retry-after"]) > 0  # type: ignore[attr-defined]


def test_tokens_inventados_se_limitan(client: TestClient, seed: Seed) -> None:
    statuses = [_confirm(client, f"inventado-{i}").status_code for i in range(31)]  # type: ignore[attr-defined]
    assert set(statuses[:30]) == {400}
    assert statuses[30] == 429


def test_confirmacion_exige_csrf(client: TestClient, seed: Seed) -> None:
    response = client.post(CONFIRM, json={"token": "x", "new_password": NEW_PASSWORD})
    assert response.status_code == 403


def test_reset_desbloquea_la_cuenta_en_enfriamiento(
    client: TestClient, seed: Seed, container: Container, mailbox: InMemoryEmailSender
) -> None:
    for _ in range(3):
        login(client, "super@a.test", "mala")
    assert login(client, "super@a.test", PASSWORD).status_code == 429  # type: ignore[attr-defined]
    _request(client, "super@a.test")
    _deliver(container)
    assert _confirm(client, _token_from(mailbox)).status_code == 204  # type: ignore[attr-defined]
    assert login(client, "super@a.test", NEW_PASSWORD).status_code == 200  # type: ignore[attr-defined]


# ---------------------------------------------------- auditoría y privacidad
def test_auditoria_integra_y_logs_sin_token(
    client: TestClient,
    seed: Seed,
    container: Container,
    mailbox: InMemoryEmailSender,
    engine: Engine,
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.DEBUG)
    _request(client, "super@a.test")
    _request(client, "nadie@a.test")
    _deliver(container)
    token = _token_from(mailbox)
    _confirm(client, token)
    with engine.connect() as conn:
        assert AuditLog().verify_chain(conn) is None
    assert token not in caplog.text
    assert NEW_PASSWORD not in caplog.text
    assert "nadie@a.test" not in caplog.text


def test_correo_indica_vigencia_y_enlace_con_fragmento(
    client: TestClient, seed: Seed, container: Container, mailbox: InMemoryEmailSender
) -> None:
    _request(client, "super@a.test")
    _deliver(container)
    text = mailbox.outbox[-1].text
    assert "30 minutos" in text
    # El token va en el fragmento (#): el navegador no lo envía al servidor ni en el Referer.
    assert "/restablecer#token=" in text
    assert "?token=" not in text
