"""Transactional Outbox.

Los casos de uso registran eventos de dominio en ``platform.outbox`` dentro de la
misma transacción que sus cambios. El relay (tarea Celery periódica) los toma con
``FOR UPDATE SKIP LOCKED`` y los entrega a manejadores idempotentes. Entrega
*al menos una vez*: nunca se promete exactly-once.
"""

import logging
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import Connection, Engine, select

from sara.shared.clock import Clock
from sara.shared.ids import uuid7
from sara.shared.tables import outbox

logger = logging.getLogger(__name__)

Handler = Callable[[Mapping[str, Any]], None]


@dataclass(frozen=True)
class DomainEvent:
    event_type: str
    aggregate_type: str
    aggregate_id: str
    occurred_at: datetime
    payload: Mapping[str, Any] = field(default_factory=dict)


def append_event(conn: Connection, event: DomainEvent) -> UUID:
    event_id = uuid7()
    conn.execute(
        outbox.insert().values(
            id=event_id,
            event_type=event.event_type,
            aggregate_type=event.aggregate_type,
            aggregate_id=event.aggregate_id,
            payload=dict(event.payload),
            occurred_at=event.occurred_at,
            available_at=event.occurred_at,
        )
    )
    return event_id


@dataclass(frozen=True)
class RelayStats:
    dispatched: int = 0
    retried: int = 0
    dead: int = 0


class HandlerRegistry:
    def __init__(self) -> None:
        self._handlers: dict[str, list[Handler]] = {}

    def register(self, event_type: str, handler: Handler) -> None:
        self._handlers.setdefault(event_type, []).append(handler)

    def handlers_for(self, event_type: str) -> list[Handler]:
        return list(self._handlers.get(event_type, []))


class OutboxRelay:
    def __init__(
        self,
        engine: Engine,
        registry: HandlerRegistry,
        clock: Clock,
        *,
        batch_size: int = 50,
        max_attempts: int = 8,
        base_backoff_seconds: int = 5,
    ) -> None:
        self._engine = engine
        self._registry = registry
        self._clock = clock
        self._batch_size = batch_size
        self._max_attempts = max_attempts
        self._base_backoff = base_backoff_seconds

    def run_once(self) -> RelayStats:
        dispatched = retried = dead = 0
        now = self._clock.now()
        with self._engine.begin() as conn:
            rows = (
                conn.execute(
                    select(outbox)
                    .where(outbox.c.status == "pending", outbox.c.available_at <= now)
                    .order_by(outbox.c.available_at)
                    .limit(self._batch_size)
                    .with_for_update(skip_locked=True)
                )
                .mappings()
                .all()
            )
            for row in rows:
                message = {
                    "id": str(row["id"]),
                    "event_type": row["event_type"],
                    "aggregate_type": row["aggregate_type"],
                    "aggregate_id": row["aggregate_id"],
                    "occurred_at": row["occurred_at"].isoformat(),
                    "payload": row["payload"],
                }
                try:
                    for handler in self._registry.handlers_for(row["event_type"]):
                        handler(message)
                except Exception as exc:  # noqa: BLE001 — se registra y se reintenta
                    attempts = row["attempts"] + 1
                    is_dead = attempts >= self._max_attempts
                    conn.execute(
                        outbox.update()
                        .where(outbox.c.id == row["id"])
                        .values(
                            attempts=attempts,
                            status="dead" if is_dead else "pending",
                            available_at=now
                            + timedelta(seconds=self._base_backoff * (1 << (attempts - 1))),
                            last_error=type(exc).__name__,
                        )
                    )
                    logger.warning(
                        "Fallo al entregar evento del outbox",
                        extra={"event_type": row["event_type"], "attempts": attempts},
                    )
                    if is_dead:
                        dead += 1
                    else:
                        retried += 1
                    continue
                conn.execute(
                    outbox.update()
                    .where(outbox.c.id == row["id"])
                    .values(status="dispatched", dispatched_at=now, attempts=row["attempts"] + 1)
                )
                dispatched += 1
        return RelayStats(dispatched=dispatched, retried=retried, dead=dead)
