"""El worker debe poder importarse y conectar su transporte (detecta dependencias faltantes)."""

import importlib


def test_worker_registra_el_relay_del_outbox() -> None:
    worker = importlib.import_module("sara.worker")
    assert "sara.outbox.relay" in worker.app.tasks
    assert "outbox-relay" in worker.app.conf.beat_schedule


def test_transporte_redis_de_kombu_disponible() -> None:
    importlib.import_module("kombu.transport.redis")
