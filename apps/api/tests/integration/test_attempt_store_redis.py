import pytest
import redis

from sara.identity.infrastructure.security import RedisAttemptStore

pytestmark = pytest.mark.integration


def test_contador_bloqueo_y_reset(redis_client: "redis.Redis") -> None:
    store = RedisAttemptStore(redis_client, window_seconds=900)
    assert store.register_failure("k") == 1
    assert store.register_failure("k") == 2
    assert redis_client.ttl("sara:login:fail:k") > 0
    assert store.locked_for("k") == 0
    store.lock("k", 60)
    assert 58 <= store.locked_for("k") <= 60
    store.reset("k")
    assert store.locked_for("k") == 0
    assert store.register_failure("k") == 1
