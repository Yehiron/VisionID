"""Base: organizaciones, identidad, permisos, auditoría y outbox.

Revision ID: 0001
Revises:
Create Date: 2026-11-12
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Copia literal del catálogo de sara.shared.authz.catalog en el momento de esta
# migración (las migraciones no importan código de la aplicación).
ROLES = {
    "aprendiz": "Aprendiz",
    "instructor": "Instructor",
    "coordinacion": "Bienestar / Coordinación",
    "vigilancia": "Vigilancia / Portería",
    "superadmin": "Superadministrador",
}
PERMISSIONS = [
    "identity.self.read",
    "identity.users.read",
    "identity.roles.manage",
    "platform.audit.read",
]
ROLE_PERMISSIONS = {
    "aprendiz": ["identity.self.read"],
    "instructor": ["identity.self.read"],
    "coordinacion": ["identity.self.read", "identity.users.read"],
    "vigilancia": ["identity.self.read"],
    "superadmin": PERMISSIONS,
}


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS platform")
    op.execute("CREATE SCHEMA IF NOT EXISTS identity")

    op.create_table(
        "organizations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("slug", sa.String(64), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_organizations"),
        sa.UniqueConstraint("slug", name="uq_organizations_slug"),
        schema="platform",
    )

    op.create_table(
        "audit_events",
        sa.Column("seq", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=True),
        sa.Column("actor_type", sa.String(16), nullable=False),
        sa.Column("actor_id", sa.Uuid(), nullable=True),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("object_type", sa.String(60), nullable=True),
        sa.Column("object_id", sa.String(100), nullable=True),
        sa.Column("outcome", sa.String(16), nullable=False),
        sa.Column("context", postgresql.JSONB(), nullable=False),
        sa.Column("prev_hash", sa.String(64), nullable=False),
        sa.Column("hash", sa.String(64), nullable=False),
        sa.CheckConstraint(
            "actor_type IN ('user', 'anonymous', 'system')", name="ck_audit_events_actor_type"
        ),
        sa.CheckConstraint(
            "outcome IN ('success', 'failure', 'denied')", name="ck_audit_events_outcome"
        ),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["platform.organizations.id"],
            name="fk_audit_events_organization_id_organizations",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("seq", name="pk_audit_events"),
        sa.UniqueConstraint("id", name="uq_audit_events_id"),
        schema="platform",
    )
    op.create_index(
        "ix_audit_events_organization_id_seq",
        "audit_events",
        ["organization_id", "seq"],
        schema="platform",
    )
    # Append-only: ningún UPDATE, DELETE ni TRUNCATE sobre la auditoría.
    op.execute(
        """
        CREATE FUNCTION platform.forbid_audit_mutation() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION 'platform.audit_events es append-only (% no permitido)', TG_OP
                USING ERRCODE = 'insufficient_privilege';
        END;
        $$
        """
    )
    op.execute(
        """
        CREATE TRIGGER audit_events_no_update_delete
        BEFORE UPDATE OR DELETE ON platform.audit_events
        FOR EACH ROW EXECUTE FUNCTION platform.forbid_audit_mutation()
        """
    )
    op.execute(
        """
        CREATE TRIGGER audit_events_no_truncate
        BEFORE TRUNCATE ON platform.audit_events
        FOR EACH STATEMENT EXECUTE FUNCTION platform.forbid_audit_mutation()
        """
    )

    op.create_table(
        "outbox",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("event_type", sa.String(100), nullable=False),
        sa.Column("aggregate_type", sa.String(60), nullable=False),
        sa.Column("aggregate_id", sa.String(100), nullable=False),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("available_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(16), server_default="pending", nullable=False),
        sa.Column("attempts", sa.Integer(), server_default="0", nullable=False),
        sa.Column("dispatched_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.CheckConstraint("status IN ('pending', 'dispatched', 'dead')", name="ck_outbox_status"),
        sa.PrimaryKeyConstraint("id", name="pk_outbox"),
        schema="platform",
    )
    op.create_index(
        "ix_outbox_status_available_at", "outbox", ["status", "available_at"], schema="platform"
    )

    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("display_name", sa.String(200), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "status IN ('pending_verification', 'active', 'disabled')", name="ck_users_status"
        ),
        sa.CheckConstraint("email = lower(email)", name="ck_users_email_lowercase"),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["platform.organizations.id"],
            name="fk_users_organization_id_organizations",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_users"),
        sa.UniqueConstraint("email", name="uq_users_email"),
        schema="identity",
    )

    op.create_table(
        "local_credentials",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("password_changed_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["identity.users.id"],
            name="fk_local_credentials_user_id_users",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", name="pk_local_credentials"),
        schema="identity",
    )

    op.create_table(
        "auth_sessions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["identity.users.id"],
            name="fk_auth_sessions_user_id_users",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_auth_sessions"),
        sa.UniqueConstraint("token_hash", name="uq_auth_sessions_token_hash"),
        schema="identity",
    )
    op.create_index("ix_auth_sessions_user_id", "auth_sessions", ["user_id"], schema="identity")

    op.create_table(
        "roles",
        sa.Column("key", sa.String(40), nullable=False),
        sa.Column("description", sa.String(200), nullable=False),
        sa.PrimaryKeyConstraint("key", name="pk_roles"),
        schema="identity",
    )
    op.create_table(
        "permissions",
        sa.Column("key", sa.String(80), nullable=False),
        sa.PrimaryKeyConstraint("key", name="pk_permissions"),
        schema="identity",
    )
    op.create_table(
        "role_permissions",
        sa.Column("role_key", sa.String(40), nullable=False),
        sa.Column("permission_key", sa.String(80), nullable=False),
        sa.ForeignKeyConstraint(
            ["role_key"],
            ["identity.roles.key"],
            name="fk_role_permissions_role_key_roles",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["permission_key"],
            ["identity.permissions.key"],
            name="fk_role_permissions_permission_key_permissions",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("role_key", "permission_key", name="pk_role_permissions"),
        schema="identity",
    )
    op.create_table(
        "role_grants",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("role_key", sa.String(40), nullable=False),
        sa.Column("scope_type", sa.String(16), nullable=False),
        sa.Column("scope_id", sa.Uuid(), nullable=True),
        sa.Column("organization_id", sa.Uuid(), nullable=True),
        sa.Column("granted_by", sa.Uuid(), nullable=True),
        sa.Column("granted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "scope_type IN ('platform', 'organization', 'site', 'cohort')",
            name="ck_role_grants_scope_type",
        ),
        sa.CheckConstraint(
            "(scope_type = 'platform' AND scope_id IS NULL AND organization_id IS NULL)"
            " OR (scope_type <> 'platform' AND scope_id IS NOT NULL AND organization_id IS NOT NULL)",
            name="ck_role_grants_scope_consistency",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["identity.users.id"],
            name="fk_role_grants_user_id_users",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["role_key"], ["identity.roles.key"], name="fk_role_grants_role_key_roles"
        ),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["platform.organizations.id"],
            name="fk_role_grants_organization_id_organizations",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["granted_by"], ["identity.users.id"], name="fk_role_grants_granted_by_users"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_role_grants"),
        sa.UniqueConstraint(
            "user_id",
            "role_key",
            "scope_type",
            "scope_id",
            name="uq_role_grants_user_id_role_key_scope_type_scope_id",
        ),
        schema="identity",
    )

    roles_t = sa.table("roles", sa.column("key"), sa.column("description"), schema="identity")
    perms_t = sa.table("permissions", sa.column("key"), schema="identity")
    rp_t = sa.table(
        "role_permissions", sa.column("role_key"), sa.column("permission_key"), schema="identity"
    )
    op.bulk_insert(roles_t, [{"key": k, "description": d} for k, d in ROLES.items()])
    op.bulk_insert(perms_t, [{"key": p} for p in PERMISSIONS])
    op.bulk_insert(
        rp_t,
        [
            {"role_key": role, "permission_key": perm}
            for role, perms in ROLE_PERMISSIONS.items()
            for perm in perms
        ],
    )


def downgrade() -> None:
    op.drop_table("role_grants", schema="identity")
    op.drop_table("role_permissions", schema="identity")
    op.drop_table("permissions", schema="identity")
    op.drop_table("roles", schema="identity")
    op.drop_index("ix_auth_sessions_user_id", table_name="auth_sessions", schema="identity")
    op.drop_table("auth_sessions", schema="identity")
    op.drop_table("local_credentials", schema="identity")
    op.drop_table("users", schema="identity")
    op.drop_index("ix_outbox_status_available_at", table_name="outbox", schema="platform")
    op.drop_table("outbox", schema="platform")
    op.execute("DROP TRIGGER audit_events_no_truncate ON platform.audit_events")
    op.execute("DROP TRIGGER audit_events_no_update_delete ON platform.audit_events")
    op.execute("DROP FUNCTION platform.forbid_audit_mutation()")
    op.drop_index(
        "ix_audit_events_organization_id_seq", table_name="audit_events", schema="platform"
    )
    op.drop_table("audit_events", schema="platform")
    op.drop_table("organizations", schema="platform")
    op.execute("DROP SCHEMA identity")
    op.execute("DROP SCHEMA platform")
