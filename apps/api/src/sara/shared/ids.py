"""Identificadores UUID v7 (RFC 9562): ordenables por tiempo, sin exponer secuencias."""

import secrets
import time
from uuid import UUID

_RAND_A_BITS = 12
_RAND_B_BITS = 62


def uuid7(unix_ms: int | None = None) -> UUID:
    ms = unix_ms if unix_ms is not None else time.time_ns() // 1_000_000
    rand_a = secrets.randbits(_RAND_A_BITS)
    rand_b = secrets.randbits(_RAND_B_BITS)
    value = (ms & ((1 << 48) - 1)) << 80
    value |= 0x7 << 76
    value |= rand_a << 64
    value |= 0b10 << 62
    value |= rand_b
    return UUID(int=value)
