"""Fixtures compartidas.

Las pruebas de integración usan PostgreSQL y Redis reales, indicados por
``SARA_TEST_DATABASE_URL`` y ``SARA_TEST_REDIS_URL``. Si faltan, se omiten
localmente; en CI se define ``SARA_REQUIRE_INTEGRATION=1`` y entonces fallan.
"""

import os
import secrets
from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine, create_engine, text

from sara.shared.config import Settings

API_ROOT = Path(__file__).resolve().parents[1]
# Clave efímera generada en cada ejecución: nunca hay un secreto fijo en el repositorio.
TEST_SECRET = secrets.token_urlsafe(48)


def make_settings(**overrides: object) -> Settings:
    values: dict[str, object] = {
        "env": "test",
        "database_url": os.environ.get(
            "SARA_TEST_DATABASE_URL", "postgresql+psycopg://sara:x@localhost:1/sara"
        ),
        "redis_url": os.environ.get("SARA_TEST_REDIS_URL", "redis://localhost:1/15"),
        "secret_key": TEST_SECRET,
        "cookie_secure": True,
        "allowed_origins": ["https://testserver"],
        # Argon2 liviano para pruebas rápidas (producción usa los valores por defecto).
        "argon2_time_cost": 1,
        "argon2_memory_cost_kib": 1024,
        "argon2_parallelism": 1,
    }
    values.update(overrides)
    return Settings(**values)  # type: ignore[arg-type]


def _integration_urls() -> tuple[str, str] | None:
    db = os.environ.get("SARA_TEST_DATABASE_URL")
    rd = os.environ.get("SARA_TEST_REDIS_URL")
    return (db, rd) if db and rd else None


@pytest.fixture(scope="session")
def integration_urls() -> tuple[str, str]:
    urls = _integration_urls()
    if urls is None:
        if os.environ.get("SARA_REQUIRE_INTEGRATION") == "1":
            pytest.fail("Faltan SARA_TEST_DATABASE_URL / SARA_TEST_REDIS_URL")
        pytest.skip("Pruebas de integración sin PostgreSQL/Redis configurados")
    return urls


def run_alembic(url: str, *args: str) -> None:
    from alembic import command
    from alembic.config import Config

    cfg = Config(str(API_ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(API_ROOT / "migrations"))
    cfg.set_main_option("sqlalchemy.url", url)
    getattr(command, args[0])(cfg, *args[1:])


@pytest.fixture(scope="session")
def migrated_engine(integration_urls: tuple[str, str]) -> Iterator[Engine]:
    url = integration_urls[0]
    run_alembic(url, "downgrade", "base")
    run_alembic(url, "upgrade", "head")
    engine = create_engine(url)
    yield engine
    engine.dispose()


TRUNCATE_TABLES = (
    "identity.role_grants",
    "identity.password_reset_tokens",
    "identity.auth_sessions",
    "identity.local_credentials",
    "identity.users",
    "platform.outbox",
    "platform.audit_events",
    "platform.organizations",
)


@pytest.fixture
def engine(migrated_engine: Engine) -> Iterator[Engine]:
    yield migrated_engine
    with migrated_engine.begin() as conn:
        # replica desactiva los triggers append-only solo para limpiar entre pruebas.
        conn.execute(text("SET LOCAL session_replication_role = replica"))
        conn.execute(text(f"TRUNCATE {', '.join(TRUNCATE_TABLES)} RESTART IDENTITY CASCADE"))
