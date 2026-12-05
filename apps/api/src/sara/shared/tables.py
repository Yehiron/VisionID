"""Tablas del kernel compartido (esquema ``platform``)."""

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    String,
    Table,
    Text,
    Uuid,
)
from sqlalchemy.dialects.postgresql import JSONB

from sara.shared.db import metadata

organizations = Table(
    "organizations",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("slug", String(64), nullable=False, unique=True),
    Column("name", String(200), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    schema="platform",
)

audit_events = Table(
    "audit_events",
    metadata,
    Column("seq", BigInteger, Identity(always=True), primary_key=True),
    Column("id", Uuid, nullable=False, unique=True),
    Column("occurred_at", DateTime(timezone=True), nullable=False),
    Column(
        "organization_id",
        Uuid,
        ForeignKey("platform.organizations.id", ondelete="RESTRICT"),
        nullable=True,
    ),
    Column("actor_type", String(16), nullable=False),
    Column("actor_id", Uuid, nullable=True),
    Column("action", String(100), nullable=False),
    Column("object_type", String(60), nullable=True),
    Column("object_id", String(100), nullable=True),
    Column("outcome", String(16), nullable=False),
    Column("context", JSONB, nullable=False),
    Column("prev_hash", String(64), nullable=False),
    Column("hash", String(64), nullable=False),
    CheckConstraint("actor_type IN ('user', 'anonymous', 'system')", name="actor_type"),
    CheckConstraint("outcome IN ('success', 'failure', 'denied')", name="outcome"),
    Index(None, "organization_id", "seq"),
    schema="platform",
)

outbox = Table(
    "outbox",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("event_type", String(100), nullable=False),
    Column("aggregate_type", String(60), nullable=False),
    Column("aggregate_id", String(100), nullable=False),
    Column("payload", JSONB, nullable=False),
    Column("occurred_at", DateTime(timezone=True), nullable=False),
    Column("available_at", DateTime(timezone=True), nullable=False),
    Column("status", String(16), nullable=False, server_default="pending"),
    Column("attempts", Integer, nullable=False, server_default="0"),
    Column("dispatched_at", DateTime(timezone=True), nullable=True),
    Column("last_error", Text, nullable=True),
    CheckConstraint("status IN ('pending', 'dispatched', 'dead')", name="status"),
    Index(None, "status", "available_at"),
    schema="platform",
)
