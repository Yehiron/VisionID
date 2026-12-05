"""Pruebas de extremo a extremo de la API: login, sesión, CSRF, permisos y auditoría."""

import logging

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, delete, select

from sara.container import Container
from sara.identity.infrastructure.tables import auth_sessions, role_grants
from sara.shared.audit import AuditLog
from sara.shared.tables import audit_events
from tests.integration.conftest import ORIGIN, PASSWORD, Seed, csrf, login, unsafe_headers

pytestmark = pytest.mark.integration


def _actions(engine: Engine) -> list[tuple[str, str]]:
    with engine.connect() as conn:
        return [
            (r.action, r.outcome)
            for r in conn.execute(
                select(audit_events.c.action, audit_events.c.outcome).order_by(audit_events.c.seq)
            )
        ]


# ---------------------------------------------------------------- salud
def test_health_live_y_ready(client: TestClient) -> None:
    assert client.get("/health/live").json() == {"status": "ok"}
    assert client.get("/health/ready").json() == {"database": "ok", "redis": "ok"}


def test_cabeceras_de_seguridad(client: TestClient) -> None:
    headers = client.get("/health/live").headers
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["x-frame-options"] == "DENY"
    assert "default-src 'none'" in headers["content-security-policy"]
    assert headers["strict-transport-security"].startswith("max-age=")
    assert headers["x-request-id"]


# ---------------------------------------------------------------- login
def test_login_exitoso_cookie_segura_y_me(client: TestClient, seed: Seed, engine: Engine) -> None:
    response = login(client, "  SUPER@a.test ")
    assert response.status_code == 200, response.text  # type: ignore[attr-defined]
    body = response.json()  # type: ignore[attr-defined]
    assert body["email"] == "super@a.test"
    assert body["roles"] == ["superadmin"]

    set_cookie = ";".join(response.headers.get_list("set-cookie")).lower()  # type: ignore[attr-defined]
    assert "__host-sara_session=" in set_cookie
    assert "httponly" in set_cookie
    assert "secure" in set_cookie
    assert "samesite=lax" in set_cookie

    me = client.get("/api/v1/me")
    assert me.status_code == 200
    assert me.json()["id"] == str(seed.users["superadmin"])
    assert ("auth.login", "success") in _actions(engine)


def test_login_rota_el_token_csrf(client: TestClient, seed: Seed) -> None:
    before = csrf(client)
    login(client, "super@a.test")
    assert client.cookies.get("__Host-sara_csrf") not in (None, before)


def test_respuesta_neutral_usuario_inexistente_vs_clave_incorrecta(
    client: TestClient, seed: Seed
) -> None:
    wrong = login(client, "super@a.test", "incorrecta")
    unknown = login(client, "noexiste@a.test", "incorrecta")
    assert wrong.status_code == unknown.status_code == 401  # type: ignore[attr-defined]
    assert wrong.json() == unknown.json()  # type: ignore[attr-defined]
    assert wrong.headers["content-type"] == "application/problem+json"  # type: ignore[attr-defined]


def test_usuario_inactivo_no_inicia_sesion(client: TestClient, seed: Seed) -> None:
    response = login(client, "inactivo@a.test")
    assert response.status_code == 401  # type: ignore[attr-defined]


@pytest.mark.parametrize("email", ["super@a.test", "noexiste@a.test"])
def test_enfriamiento_tras_tres_fallos_sin_revelar_existencia(
    client: TestClient, seed: Seed, email: str
) -> None:
    for _ in range(3):
        assert login(client, email, "mala").status_code == 401  # type: ignore[attr-defined]
    blocked = login(client, email, PASSWORD)
    assert blocked.status_code == 429  # type: ignore[attr-defined]
    assert 55 <= int(blocked.headers["retry-after"]) <= 60  # type: ignore[attr-defined]


def test_el_bloqueo_de_una_cuenta_no_afecta_a_otra(client: TestClient, seed: Seed) -> None:
    for _ in range(3):
        login(client, "super@a.test", "mala")
    assert login(client, "instructor@a.test").status_code == 200  # type: ignore[attr-defined]


def test_login_exitoso_reinicia_el_contador(client: TestClient, seed: Seed) -> None:
    for _ in range(2):
        login(client, "super@a.test", "mala")
    assert login(client, "super@a.test").status_code == 200  # type: ignore[attr-defined]
    for _ in range(2):
        assert login(client, "super@a.test", "mala").status_code == 401  # type: ignore[attr-defined]


def test_validacion_no_devuelve_lo_enviado(client: TestClient, seed: Seed) -> None:
    token = csrf(client)
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "no-es-correo", "password": "SecretoMuyVisible", "extra": 1, "otp": []},
        headers={"X-CSRF-Token": token, "Origin": ORIGIN},
    )
    assert response.status_code == 401  # mismo trato que credenciales erróneas
    assert "SecretoMuyVisible" not in response.text
    bad = client.post(
        "/api/v1/auth/login",
        json={"email": "", "password": "SecretoMuyVisible"},
        headers={"X-CSRF-Token": token, "Origin": ORIGIN},
    )
    assert bad.status_code == 422
    assert "SecretoMuyVisible" not in bad.text


# ---------------------------------------------------------------- CSRF
def test_login_sin_token_csrf_rechazado(client: TestClient, seed: Seed) -> None:
    csrf(client)
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "super@a.test", "password": PASSWORD},
        headers={"Origin": ORIGIN},
    )
    assert response.status_code == 403
    assert response.json()["type"].endswith("/csrf")


def test_token_csrf_que_no_coincide_rechazado(client: TestClient, seed: Seed) -> None:
    csrf(client)
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "super@a.test", "password": PASSWORD},
        headers={"X-CSRF-Token": "otro-valor", "Origin": ORIGIN},
    )
    assert response.status_code == 403


def test_origen_ajeno_rechazado(client: TestClient, seed: Seed) -> None:
    token = csrf(client)
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "super@a.test", "password": PASSWORD},
        headers={"X-CSRF-Token": token, "Origin": "https://atacante.example"},
    )
    assert response.status_code == 403


# ---------------------------------------------------------------- sesión
def test_me_sin_sesion_401(client: TestClient) -> None:
    assert client.get("/api/v1/me").status_code == 401


def test_cookie_de_sesion_inventada_401(client: TestClient, seed: Seed) -> None:
    client.cookies.set("__Host-sara_session", "inventada")
    assert client.get("/api/v1/me").status_code == 401


def test_logout_revoca_la_sesion(client: TestClient, seed: Seed, engine: Engine) -> None:
    login(client, "super@a.test")
    token = client.cookies.get("__Host-sara_session")
    assert client.post("/api/v1/auth/logout", headers=unsafe_headers(client)).status_code == 204
    # Aunque alguien conserve la cookie, la sesión ya no sirve.
    client.cookies.set("__Host-sara_session", token or "")
    assert client.get("/api/v1/me").status_code == 401
    with engine.connect() as conn:
        assert conn.execute(select(auth_sessions.c.revoked_at)).scalar_one() is not None
    assert ("auth.logout", "success") in _actions(engine)


def test_token_de_sesion_no_se_guarda_en_claro(
    client: TestClient, seed: Seed, engine: Engine
) -> None:
    login(client, "super@a.test")
    token = client.cookies.get("__Host-sara_session")
    with engine.connect() as conn:
        stored = conn.execute(select(auth_sessions.c.token_hash)).scalar_one()
    assert token
    assert stored != token
    assert len(stored) == 64


# ---------------------------------------------------------------- autorización
def test_superadmin_lee_auditoria_de_su_organizacion(client: TestClient, seed: Seed) -> None:
    login(client, "super@a.test")
    response = client.get(f"/api/v1/organizations/{seed.org_a}/audit-events")
    assert response.status_code == 200
    assert any(item["action"] == "auth.login" for item in response.json()["items"])


def test_superadmin_no_lee_auditoria_de_otra_organizacion(
    client: TestClient, seed: Seed, engine: Engine
) -> None:
    login(client, "super@a.test")
    response = client.get(f"/api/v1/organizations/{seed.org_b}/audit-events")
    assert response.status_code == 403
    assert ("authz.check", "denied") in _actions(engine)


@pytest.mark.parametrize("email", ["instructor@a.test", "aprendiz@a.test"])
def test_roles_sin_permiso_reciben_403(client: TestClient, seed: Seed, email: str) -> None:
    login(client, email)
    assert client.get(f"/api/v1/organizations/{seed.org_a}/audit-events").status_code == 403


def test_usuario_sin_roles_no_accede_a_nada(client: TestClient, seed: Seed) -> None:
    assert login(client, "sinrol@a.test").status_code == 200  # type: ignore[attr-defined]
    assert client.get("/api/v1/me").status_code == 403


def test_revocar_permiso_tiene_efecto_inmediato(
    client: TestClient, seed: Seed, engine: Engine
) -> None:
    login(client, "super@a.test")
    url = f"/api/v1/organizations/{seed.org_a}/audit-events"
    assert client.get(url).status_code == 200
    with engine.begin() as conn:
        conn.execute(delete(role_grants).where(role_grants.c.user_id == seed.users["superadmin"]))
    assert client.get(url).status_code == 403


def test_paginacion_de_auditoria(client: TestClient, seed: Seed) -> None:
    for _ in range(3):
        login(client, "super@a.test")
    first = client.get(f"/api/v1/organizations/{seed.org_a}/audit-events?limit=2").json()
    assert len(first["items"]) == 2
    assert first["next_before"]
    second = client.get(
        f"/api/v1/organizations/{seed.org_a}/audit-events?limit=2&before={first['next_before']}"
    ).json()
    assert all(i["seq"] < first["next_before"] for i in second["items"])


# ---------------------------------------------------------------- auditoría y logs
def test_cadena_de_auditoria_integra_tras_el_flujo(
    client: TestClient, seed: Seed, container: Container, engine: Engine
) -> None:
    login(client, "super@a.test", "mala")
    login(client, "super@a.test")
    client.get(f"/api/v1/organizations/{seed.org_b}/audit-events")
    client.post("/api/v1/auth/logout", headers=unsafe_headers(client))
    with engine.connect() as conn:
        assert AuditLog().verify_chain(conn) is None
        contexts = [str(c) for c in conn.execute(select(audit_events.c.context)).scalars()]
    assert all("super@a.test" not in c for c in contexts)  # sin correos en claro


def test_logs_no_contienen_secretos(
    client: TestClient, seed: Seed, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    login(client, "super@a.test", "ClaveIncorrecta-XYZ")
    login(client, "super@a.test")
    token = client.cookies.get("__Host-sara_session") or ""
    text = caplog.text
    assert "ClaveIncorrecta-XYZ" not in text
    assert PASSWORD not in text
    assert token not in text
