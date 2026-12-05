"""Adaptadores de seguridad: hash de contraseñas (Argon2id) y contador de intentos."""

import threading
from datetime import datetime, timedelta

import redis
from argon2 import PasswordHasher as _Argon2
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

from sara.shared.clock import Clock


class Argon2PasswordHasher:
    def __init__(self, *, time_cost: int, memory_cost_kib: int, parallelism: int) -> None:
        self._ph = _Argon2(
            time_cost=time_cost, memory_cost=memory_cost_kib, parallelism=parallelism
        )
        # Hash de referencia para igualar tiempos cuando la cuenta no existe.
        self._dummy_hash = self._ph.hash("sara-dummy-password-for-timing")

    def hash(self, password: str) -> str:
        return self._ph.hash(password)

    def verify(self, password_hash: str, password: str) -> bool:
        try:
            return self._ph.verify(password_hash, password)
        except (VerifyMismatchError, VerificationError, InvalidHashError):
            return False

    def needs_rehash(self, password_hash: str) -> bool:
        return self._ph.check_needs_rehash(password_hash)

    def dummy_verify(self, password: str) -> None:
        self.verify(self._dummy_hash, password)


class RedisAttemptStore:
    _PREFIX = "sara:login"

    def __init__(self, client: "redis.Redis", window_seconds: int) -> None:
        self._redis = client
        self._window = window_seconds

    def locked_for(self, key: str) -> int:
        ttl = int(self._redis.ttl(f"{self._PREFIX}:lock:{key}"))
        return max(ttl, 0)

    def register_failure(self, key: str) -> int:
        counter = f"{self._PREFIX}:fail:{key}"
        pipe = self._redis.pipeline()
        pipe.incr(counter)
        pipe.expire(counter, self._window)
        failures, _ = pipe.execute()
        return int(failures)

    def lock(self, key: str, seconds: int) -> None:
        self._redis.set(f"{self._PREFIX}:lock:{key}", b"1", ex=seconds)

    def reset(self, key: str) -> None:
        self._redis.delete(f"{self._PREFIX}:fail:{key}", f"{self._PREFIX}:lock:{key}")


class InMemoryAttemptStore:
    """Implementación en memoria para pruebas unitarias y desarrollo sin Redis."""

    def __init__(self, clock: Clock, window_seconds: int) -> None:
        self._clock = clock
        self._window = timedelta(seconds=window_seconds)
        self._failures: dict[str, tuple[int, datetime]] = {}
        self._locks: dict[str, datetime] = {}
        self._mutex = threading.Lock()

    def locked_for(self, key: str) -> int:
        until = self._locks.get(key)
        if until is None:
            return 0
        remaining = (until - self._clock.now()).total_seconds()
        return max(int(remaining + 0.999), 0)

    def register_failure(self, key: str) -> int:
        now = self._clock.now()
        with self._mutex:
            count, expires = self._failures.get(key, (0, now))
            if expires <= now:
                count = 0
            count += 1
            self._failures[key] = (count, now + self._window)
            return count

    def lock(self, key: str, seconds: int) -> None:
        self._locks[key] = self._clock.now() + timedelta(seconds=seconds)

    def reset(self, key: str) -> None:
        self._failures.pop(key, None)
        self._locks.pop(key, None)
