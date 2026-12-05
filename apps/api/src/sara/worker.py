"""Worker Celery (ADR-0018).

Arranque:
    celery -A sara.worker worker --loglevel=INFO
    celery -A sara.worker beat --loglevel=INFO
"""

import os
from collections.abc import Mapping
from functools import cache
from typing import TYPE_CHECKING, Any

from celery import Celery

from sara.identity.application.password_reset import RESET_REQUESTED
from sara.shared.clock import SystemClock
from sara.shared.config import Settings
from sara.shared.logging import configure_logging
from sara.shared.outbox import HandlerRegistry, OutboxRelay

if TYPE_CHECKING:
    from sara.container import Container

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


@cache
def _container() -> "Container":
    from sara.container import build_container

    return build_container(_settings())


def _send_password_reset(message: Mapping[str, Any]) -> None:
    _container().password_reset.send_reset_email(message)


registry = HandlerRegistry()
registry.register(RESET_REQUESTED, _send_password_reset)


@cache
def _relay() -> OutboxRelay:
    return OutboxRelay(_container().engine, registry, SystemClock())


@app.task(name="sara.outbox.relay")
def relay_outbox() -> dict[str, int]:
    stats = _relay().run_once()
    return {"dispatched": stats.dispatched, "retried": stats.retried, "dead": stats.dead}
