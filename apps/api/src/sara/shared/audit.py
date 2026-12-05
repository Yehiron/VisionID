"""Auditoría append-only con hash encadenado.

- Cada evento guarda el hash del anterior; alterar o borrar un evento rompe la cadena.
- La base de datos además impide UPDATE/DELETE/TRUNCATE con un trigger (migración 0001).
- El contexto solo admite valores escalares y nunca debe contener datos biométricos,
  contraseñas ni tokens: se aplica la redacción del logging como segunda barrera.
"""

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any
from uuid import UUID

from sqlalchemy import Connection, func, select

from sara.shared.ids import uuid7
from sara.shared.logging import redact
from sara.shared.tables import audit_events

GENESIS_HASH = "0" * 64
# Clave fija del advisory lock que serializa las inserciones de la cadena.
_AUDIT_LOCK_KEY = 0x5A_4A_A0_D1

Scalar = str | int | bool | None


class ActorType(StrEnum):
    USER = "user"
    ANONYMOUS = "anonymous"
    SYSTEM = "system"


class Outcome(StrEnum):
    SUCCESS = "success"
    FAILURE = "failure"
    DENIED = "denied"


@dataclass(frozen=True)
class AuditEvent:
    action: str
    outcome: Outcome
    occurred_at: datetime
    actor_type: ActorType = ActorType.ANONYMOUS
    actor_id: UUID | None = None
    organization_id: UUID | None = None
    object_type: str | None = None
    object_id: str | None = None
    context: Mapping[str, Scalar] = field(default_factory=dict)


def _canonical(record: Mapping[str, Any]) -> bytes:
    return json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def compute_hash(prev_hash: str, record: Mapping[str, Any]) -> str:
    return hashlib.sha256(prev_hash.encode() + _canonical(record)).hexdigest()


def _hashable(
    event_id: UUID,
    occurred_at: datetime,
    organization_id: UUID | None,
    actor_type: str,
    actor_id: UUID | None,
    action: str,
    object_type: str | None,
    object_id: str | None,
    outcome: str,
    context: Mapping[str, Any],
) -> dict[str, Any]:
    return {
        "id": str(event_id),
        "occurred_at": occurred_at.astimezone(UTC).isoformat(timespec="microseconds"),
        "organization_id": str(organization_id) if organization_id else None,
        "actor_type": actor_type,
        "actor_id": str(actor_id) if actor_id else None,
        "action": action,
        "object_type": object_type,
        "object_id": object_id,
        "outcome": outcome,
        "context": dict(context),
    }


def _sanitize_context(context: Mapping[str, Scalar]) -> dict[str, Scalar]:
    clean: dict[str, Scalar] = {}
    for key, value in context.items():
        if not isinstance(value, (str, int, bool)) and value is not None:
            raise TypeError(f"El contexto de auditoría solo admite escalares ({key})")
        clean[key] = value
    redacted: dict[str, Scalar] = redact(clean)
    return redacted


class AuditLog:
    def append(self, conn: Connection, event: AuditEvent) -> UUID:
        """Inserta el evento en la transacción de ``conn`` (no hace commit)."""
        if event.occurred_at.tzinfo is None:
            raise ValueError("occurred_at debe incluir zona horaria")
        context = _sanitize_context(event.context)
        occurred_at = event.occurred_at
        conn.execute(select(func.pg_advisory_xact_lock(_AUDIT_LOCK_KEY)))
        prev = conn.execute(
            select(audit_events.c.hash).order_by(audit_events.c.seq.desc()).limit(1)
        ).scalar_one_or_none()
        prev_hash = prev or GENESIS_HASH
        event_id = uuid7()
        record = _hashable(
            event_id,
            occurred_at,
            event.organization_id,
            event.actor_type.value,
            event.actor_id,
            event.action,
            event.object_type,
            event.object_id,
            event.outcome.value,
            context,
        )
        conn.execute(
            audit_events.insert().values(
                id=event_id,
                occurred_at=occurred_at,
                organization_id=event.organization_id,
                actor_type=event.actor_type.value,
                actor_id=event.actor_id,
                action=event.action,
                object_type=event.object_type,
                object_id=event.object_id,
                outcome=event.outcome.value,
                context=context,
                prev_hash=prev_hash,
                hash=compute_hash(prev_hash, record),
            )
        )
        return event_id

    def verify_chain(self, conn: Connection) -> int | None:
        """Devuelve el ``seq`` del primer evento manipulado, o ``None`` si la cadena es íntegra."""
        expected_prev = GENESIS_HASH
        rows = conn.execute(select(audit_events).order_by(audit_events.c.seq))
        for row in rows.mappings():
            record = _hashable(
                row["id"],
                row["occurred_at"],
                row["organization_id"],
                row["actor_type"],
                row["actor_id"],
                row["action"],
                row["object_type"],
                row["object_id"],
                row["outcome"],
                row["context"],
            )
            if row["prev_hash"] != expected_prev or row["hash"] != compute_hash(
                expected_prev, record
            ):
                seq: int = row["seq"]
                return seq
            expected_prev = row["hash"]
        return None
