from collections.abc import Mapping
from typing import Any

import pytest
from sqlalchemy import Engine, select

from sara.shared.clock import FrozenClock
from sara.shared.outbox import DomainEvent, HandlerRegistry, OutboxRelay, append_event
from sara.shared.tables import outbox

pytestmark = pytest.mark.integration


def _event(clock: FrozenClock) -> DomainEvent:
    return DomainEvent("Test.Happened", "test", "1", clock.now(), {"k": "v"})


def test_relay_entrega_y_marca_despachado(engine: Engine) -> None:
    clock = FrozenClock()
    received: list[Mapping[str, Any]] = []
    registry = HandlerRegistry()
    registry.register("Test.Happened", received.append)
    with engine.begin() as conn:
        append_event(conn, _event(clock))
    stats = OutboxRelay(engine, registry, clock).run_once()
    assert stats.dispatched == 1
    assert received[0]["payload"] == {"k": "v"}
    # Una segunda pasada no vuelve a entregar.
    assert OutboxRelay(engine, registry, clock).run_once().dispatched == 0
    with engine.connect() as conn:
        assert conn.execute(select(outbox.c.status)).scalar_one() == "dispatched"


def test_evento_en_transaccion_revertida_no_existe(engine: Engine) -> None:
    clock = FrozenClock()
    with engine.connect() as conn:
        conn.begin()
        append_event(conn, _event(clock))
        conn.rollback()
    assert OutboxRelay(engine, HandlerRegistry(), clock).run_once().dispatched == 0


def test_reintento_con_backoff_y_dead_letter(engine: Engine) -> None:
    clock = FrozenClock()

    def failing(_: Mapping[str, Any]) -> None:
        raise RuntimeError("detalle interno que no debe guardarse")

    registry = HandlerRegistry()
    registry.register("Test.Happened", failing)
    with engine.begin() as conn:
        append_event(conn, _event(clock))
    relay = OutboxRelay(engine, registry, clock, max_attempts=3, base_backoff_seconds=10)

    assert relay.run_once().retried == 1
    assert relay.run_once().retried == 0  # aún en backoff
    clock.advance(seconds=10)
    assert relay.run_once().retried == 1
    clock.advance(seconds=20)
    assert relay.run_once().dead == 1
    with engine.connect() as conn:
        row = conn.execute(select(outbox.c.status, outbox.c.attempts, outbox.c.last_error)).one()
    assert row == ("dead", 3, "RuntimeError")
