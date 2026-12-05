from datetime import UTC, datetime

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import DBAPIError

from sara.shared.audit import ActorType, AuditEvent, AuditLog, Outcome
from sara.shared.logging import REDACTED

pytestmark = pytest.mark.integration


def _append(engine: Engine, n: int = 3) -> None:
    log = AuditLog()
    with engine.begin() as conn:
        for i in range(n):
            log.append(
                conn,
                AuditEvent(
                    action=f"test.{i}",
                    outcome=Outcome.SUCCESS,
                    occurred_at=datetime.now(UTC),
                    actor_type=ActorType.SYSTEM,
                    context={"i": i, "password": "nunca"},
                ),
            )


def test_cadena_integra(engine: Engine) -> None:
    _append(engine)
    with engine.connect() as conn:
        assert AuditLog().verify_chain(conn) is None
        ctx = conn.execute(text("SELECT context FROM platform.audit_events LIMIT 1")).scalar_one()
    assert ctx["password"] == REDACTED


@pytest.mark.parametrize(
    "sql",
    [
        "UPDATE platform.audit_events SET action = 'x'",
        "DELETE FROM platform.audit_events",
        "TRUNCATE platform.audit_events",
    ],
)
def test_auditoria_es_append_only(engine: Engine, sql: str) -> None:
    _append(engine, 1)
    with pytest.raises(DBAPIError, match="append-only"), engine.begin() as conn:
        conn.execute(text(sql))


def test_manipulacion_detectada(engine: Engine) -> None:
    _append(engine, 3)
    with engine.begin() as conn:
        conn.execute(text("SET LOCAL session_replication_role = replica"))
        conn.execute(text("UPDATE platform.audit_events SET action = 'alterado' WHERE seq = 2"))
    with engine.connect() as conn:
        assert AuditLog().verify_chain(conn) == 2


def test_eliminar_evento_rompe_la_cadena(engine: Engine) -> None:
    _append(engine, 3)
    with engine.begin() as conn:
        conn.execute(text("SET LOCAL session_replication_role = replica"))
        conn.execute(text("DELETE FROM platform.audit_events WHERE seq = 2"))
    with engine.connect() as conn:
        assert AuditLog().verify_chain(conn) == 3
