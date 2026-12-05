"""Worker Celery (ADR-0018).

Arranque:
    celery -A sara.worker worker --loglevel=INFO
    celery -A sara.worker beat --loglevel=INFO
"""

import os
from functools import cache

from celery import Celery

from sara.shared.clock import SystemClock
from sara.shared.config import Settings
from sara.shared.db import create_db_engine
from sara.shared.logging import configure_logging
from sara.shared.outbox import HandlerRegistry, OutboxRelay

RELAY_INTERVAL_SECONDS = 5.0


@cache
def _settings() -> Settings:
    return Settings()


def _make_celery() -> Celery:
    # El broker se lee directamente del entorno para no exigir toda la configuración al importar.
    app = Celery("sara", broker=os.environ.get("SARA_REDIS_URL", "redis://localhost:6379/0"))
    app.conf.update(
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",
        task_acks_late=True,
        task_reject_on_worker_lost=True,
        worker_prefetch_multiplier=1,
        task_ignore_result=True,
        timezone="UTC",
        broker_connection_retry_on_startup=True,
        beat_schedule={
            "outbox-relay": {"task": "sara.outbox.relay", "schedule": RELAY_INTERVAL_SECONDS},
        },
    )
    return app


app = _make_celery()


@app.on_after_configure.connect
def _configure(sender: Celery, **_: object) -> None:
    configure_logging(os.environ.get("SARA_LOG_LEVEL", "INFO"))


# Los manejadores de eventos de dominio se registrarán aquí en sprints siguientes.
registry = HandlerRegistry()


@cache
def _relay() -> OutboxRelay:
    engine = create_db_engine(_settings().database_url.get_secret_value())
    return OutboxRelay(engine, registry, SystemClock())


@app.task(name="sara.outbox.relay")
def relay_outbox() -> dict[str, int]:
    stats = _relay().run_once()
    return {"dispatched": stats.dispatched, "retried": stats.retried, "dead": stats.dead}
