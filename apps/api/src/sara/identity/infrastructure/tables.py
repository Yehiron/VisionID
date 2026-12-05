"""Tablas del contexto de identidad (esquema ``identity``)."""

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    String,
    Table,
    Text,
    UniqueConstraint,
    Uuid,
)

from sara.shared.db import metadata

users = Table(
    "users",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column(
        "organization_id",
        Uuid,
        ForeignKey("platform.organizations.id", ondelete="RESTRICT"),
        nullable=False,
    ),
    Column("email", String(254), nullable=False, unique=True),
    Column("display_name", String(200), nullable=False),
    Column("status", String(32), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    CheckConstraint("status IN ('pending_verification', 'active', 'disabled')", name="status"),
    CheckConstraint("email = lower(email)", name="email_lowercase"),
    schema="identity",
)

local_credentials = Table(
    "local_credentials",
    metadata,
    Column(
        "user_id",
        Uuid,
        ForeignKey("identity.users.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column("password_hash", Text, nullable=False),
    Column("password_changed_at", DateTime(timezone=True), nullable=False),
    schema="identity",
)

auth_sessions = Table(
    "auth_sessions",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("user_id", Uuid, ForeignKey("identity.users.id", ondelete="CASCADE"), nullable=False),
    Column("token_hash", String(64), nullable=False, unique=True),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("last_seen_at", DateTime(timezone=True), nullable=False),
    Column("expires_at", DateTime(timezone=True), nullable=False),
    Column("revoked_at", DateTime(timezone=True), nullable=True),
    Index(None, "user_id"),
    schema="identity",
)

roles = Table(
    "roles",
    metadata,
    Column("key", String(40), primary_key=True),
    Column("description", String(200), nullable=False),
    schema="identity",
)

permissions = Table(
    "permissions",
    metadata,
    Column("key", String(80), primary_key=True),
    schema="identity",
)

role_permissions = Table(
    "role_permissions",
    metadata,
    Column(
        "role_key",
        String(40),
        ForeignKey("identity.roles.key", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "permission_key",
        String(80),
        ForeignKey("identity.permissions.key", ondelete="CASCADE"),
        primary_key=True,
    ),
    schema="identity",
)

role_grants = Table(
    "role_grants",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("user_id", Uuid, ForeignKey("identity.users.id", ondelete="CASCADE"), nullable=False),
    Column("role_key", String(40), ForeignKey("identity.roles.key"), nullable=False),
    Column("scope_type", String(16), nullable=False),
    Column("scope_id", Uuid, nullable=True),
    Column(
        "organization_id",
        Uuid,
        ForeignKey("platform.organizations.id", ondelete="RESTRICT"),
        nullable=True,
    ),
    Column("granted_by", Uuid, ForeignKey("identity.users.id"), nullable=True),
    Column("granted_at", DateTime(timezone=True), nullable=False),
    Column("expires_at", DateTime(timezone=True), nullable=True),
    CheckConstraint(
        "scope_type IN ('platform', 'organization', 'site', 'cohort')", name="scope_type"
    ),
    CheckConstraint(
        "(scope_type = 'platform' AND scope_id IS NULL AND organization_id IS NULL)"
        " OR (scope_type <> 'platform' AND scope_id IS NOT NULL AND organization_id IS NOT NULL)",
        name="scope_consistency",
    ),
    UniqueConstraint("user_id", "role_key", "scope_type", "scope_id"),
    schema="identity",
)

password_reset_tokens = Table(
    "password_reset_tokens",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("user_id", Uuid, ForeignKey("identity.users.id", ondelete="CASCADE"), nullable=False),
    # Solo el SHA-256 del token; el valor en claro existe únicamente en el correo enviado.
    Column("token_hash", String(64), nullable=False, unique=True),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("expires_at", DateTime(timezone=True), nullable=False),
    Column("used_at", DateTime(timezone=True), nullable=True),
    Index(None, "user_id"),
    schema="identity",
)
