import pytest
from pydantic import ValidationError

from sara.shared.config import Settings
from tests.conftest import make_settings


def test_falla_sin_secretos_obligatorios(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in ("SARA_DATABASE_URL", "SARA_REDIS_URL", "SARA_SECRET_KEY"):
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(ValidationError) as exc:
        Settings()  # type: ignore[call-arg]
    missing = {e["loc"][0] for e in exc.value.errors()}
    assert {"database_url", "redis_url", "secret_key"} <= missing


def test_rechaza_clave_secreta_corta() -> None:
    with pytest.raises(ValidationError, match="32 caracteres"):
        make_settings(secret_key="corta")


def test_produccion_exige_cookie_segura() -> None:
    with pytest.raises(ValidationError, match="cookie_secure"):
        make_settings(env="prod", cookie_secure=False)


def test_nombres_de_cookie_con_prefijo_host_solo_si_es_segura() -> None:
    assert make_settings().session_cookie_name == "__Host-sara_session"
    assert make_settings(cookie_secure=False).session_cookie_name == "sara_session"


def test_secretos_no_aparecen_en_repr() -> None:
    settings = make_settings()
    assert "clave-de-pruebas" not in repr(settings)
