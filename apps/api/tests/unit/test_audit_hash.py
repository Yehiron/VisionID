from datetime import UTC, datetime, timedelta, timezone

import pytest

from sara.shared.audit import GENESIS_HASH, _hashable, _sanitize_context, compute_hash
from sara.shared.ids import uuid7
from sara.shared.logging import REDACTED

EVENT_ID = uuid7(0)


def _record(at: datetime) -> dict[str, object]:
    eid = EVENT_ID
    return _hashable(eid, at, None, "user", None, "auth.login", None, None, "success", {"a": 1})


def test_hash_determinista_e_independiente_de_la_zona_horaria() -> None:
    utc = datetime(2026, 1, 1, 12, tzinfo=UTC)
    bogota = utc.astimezone(timezone(timedelta(hours=-5)))
    assert _record(utc) == _record(bogota)
    assert compute_hash(GENESIS_HASH, _record(utc)) == compute_hash(GENESIS_HASH, _record(bogota))


def test_el_hash_depende_del_anterior() -> None:
    rec = _record(datetime(2026, 1, 1, tzinfo=UTC))
    assert compute_hash(GENESIS_HASH, rec) != compute_hash("f" * 64, rec)


def test_contexto_solo_escalares_y_redactado() -> None:
    assert _sanitize_context({"reason": "x", "password": "p"}) == {
        "reason": "x",
        "password": REDACTED,
    }
    with pytest.raises(TypeError):
        _sanitize_context({"obj": {"anidado": 1}})  # type: ignore[dict-item]
