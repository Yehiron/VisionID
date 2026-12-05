from sara.identity.infrastructure.security import InMemoryAttemptStore
from sara.shared.clock import FrozenClock


def test_contador_y_ventana() -> None:
    clock = FrozenClock()
    store = InMemoryAttemptStore(clock, window_seconds=900)
    assert store.register_failure("k") == 1
    assert store.register_failure("k") == 2
    clock.advance(seconds=901)
    assert store.register_failure("k") == 1


def test_bloqueo_temporal_expira() -> None:
    clock = FrozenClock()
    store = InMemoryAttemptStore(clock, window_seconds=900)
    store.lock("k", 60)
    assert store.locked_for("k") == 60
    clock.advance(seconds=59.5)
    assert store.locked_for("k") == 1
    clock.advance(seconds=1)
    assert store.locked_for("k") == 0


def test_reset() -> None:
    store = InMemoryAttemptStore(FrozenClock(), window_seconds=900)
    store.register_failure("k")
    store.lock("k", 60)
    store.reset("k")
    assert store.locked_for("k") == 0
    assert store.register_failure("k") == 1
