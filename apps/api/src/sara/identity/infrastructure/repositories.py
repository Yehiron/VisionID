"""Adaptadores SQLAlchemy Core para los puertos del contexto de identidad."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import Connection, RowMapping, and_, func, or_, select

from sara.identity.domain.model import AuthSession, PasswordResetToken, User, UserStatus
from sara.identity.infrastructure.tables import (
    auth_sessions,
    local_credentials,
    password_reset_tokens,
    role_grants,
    role_permissions,
    users,
)
from sara.shared.authz.domain import Grant, ScopeType


def _user(row: RowMapping) -> User:
    return User(
        id=row["id"],
        organization_id=row["organization_id"],
        email=row["email"],
        display_name=row["display_name"],
        status=UserStatus(row["status"]),
    )


class SqlUserRepository:
    def get_by_email(self, conn: Connection, email: str) -> User | None:
        row = conn.execute(select(users).where(users.c.email == email)).mappings().first()
        return _user(row) if row else None

    def get(self, conn: Connection, user_id: UUID) -> User | None:
        row = conn.execute(select(users).where(users.c.id == user_id)).mappings().first()
        return _user(row) if row else None


class SqlCredentialRepository:
    def get_password_hash(self, conn: Connection, user_id: UUID) -> str | None:
        value: str | None = conn.execute(
            select(local_credentials.c.password_hash).where(local_credentials.c.user_id == user_id)
        ).scalar_one_or_none()
        return value

    def set_password_hash(
        self, conn: Connection, user_id: UUID, password_hash: str, changed_at: datetime
    ) -> None:
        conn.execute(
            local_credentials.update()
            .where(local_credentials.c.user_id == user_id)
            .values(password_hash=password_hash, password_changed_at=changed_at)
        )


class SqlSessionRepository:
    def add(self, conn: Connection, session: AuthSession, token_hash: str) -> None:
        conn.execute(
            auth_sessions.insert().values(
                id=session.id,
                user_id=session.user_id,
                token_hash=token_hash,
                created_at=session.created_at,
                last_seen_at=session.last_seen_at,
                expires_at=session.expires_at,
                revoked_at=session.revoked_at,
            )
        )

    def get_by_token_hash(self, conn: Connection, token_hash: str) -> AuthSession | None:
        row = (
            conn.execute(select(auth_sessions).where(auth_sessions.c.token_hash == token_hash))
            .mappings()
            .first()
        )
        if row is None:
            return None
        return AuthSession(
            id=row["id"],
            user_id=row["user_id"],
            created_at=row["created_at"],
            last_seen_at=row["last_seen_at"],
            expires_at=row["expires_at"],
            revoked_at=row["revoked_at"],
        )

    def touch(self, conn: Connection, session_id: UUID, seen_at: datetime) -> None:
        conn.execute(
            auth_sessions.update()
            .where(auth_sessions.c.id == session_id)
            .values(last_seen_at=seen_at)
        )

    def revoke(self, conn: Connection, session_id: UUID, revoked_at: datetime) -> None:
        conn.execute(
            auth_sessions.update()
            .where(auth_sessions.c.id == session_id, auth_sessions.c.revoked_at.is_(None))
            .values(revoked_at=revoked_at)
        )

    def revoke_all_for_user(self, conn: Connection, user_id: UUID, revoked_at: datetime) -> int:
        result = conn.execute(
            auth_sessions.update()
            .where(auth_sessions.c.user_id == user_id, auth_sessions.c.revoked_at.is_(None))
            .values(revoked_at=revoked_at)
        )
        return result.rowcount


class SqlResetTokenRepository:
    def add(self, conn: Connection, token: PasswordResetToken, token_hash: str) -> None:
        conn.execute(
            password_reset_tokens.insert().values(
                id=token.id,
                user_id=token.user_id,
                token_hash=token_hash,
                created_at=token.created_at,
                expires_at=token.expires_at,
                used_at=token.used_at,
            )
        )

    def get_for_update(self, conn: Connection, token_hash: str) -> PasswordResetToken | None:
        row = (
            conn.execute(
                select(password_reset_tokens)
                .where(password_reset_tokens.c.token_hash == token_hash)
                .with_for_update()
            )
            .mappings()
            .first()
        )
        if row is None:
            return None
        return PasswordResetToken(
            id=row["id"],
            user_id=row["user_id"],
            created_at=row["created_at"],
            expires_at=row["expires_at"],
            used_at=row["used_at"],
        )

    def mark_used(self, conn: Connection, token_id: UUID, used_at: datetime) -> None:
        conn.execute(
            password_reset_tokens.update()
            .where(password_reset_tokens.c.id == token_id)
            .values(used_at=used_at)
        )

    def invalidate_pending(self, conn: Connection, user_id: UUID, at: datetime) -> None:
        conn.execute(
            password_reset_tokens.update()
            .where(
                password_reset_tokens.c.user_id == user_id,
                password_reset_tokens.c.used_at.is_(None),
            )
            .values(used_at=at)
        )


class SqlGrantRepository:
    def grants_for(self, conn: Connection, user_id: UUID) -> tuple[Grant, ...]:
        rows = conn.execute(
            select(
                role_grants.c.role_key,
                role_grants.c.scope_type,
                role_grants.c.scope_id,
                role_grants.c.organization_id,
                func.array_remove(func.array_agg(role_permissions.c.permission_key), None).label(
                    "permissions"
                ),
            )
            .select_from(
                role_grants.outerjoin(
                    role_permissions, role_permissions.c.role_key == role_grants.c.role_key
                )
            )
            .where(
                and_(
                    role_grants.c.user_id == user_id,
                    or_(role_grants.c.expires_at.is_(None), role_grants.c.expires_at > func.now()),
                )
            )
            .group_by(
                role_grants.c.id,
                role_grants.c.role_key,
                role_grants.c.scope_type,
                role_grants.c.scope_id,
                role_grants.c.organization_id,
            )
        ).mappings()
        return tuple(
            Grant(
                role=row["role_key"],
                permissions=frozenset(row["permissions"] or ()),
                scope_type=ScopeType(row["scope_type"]),
                scope_id=row["scope_id"],
                organization_id=row["organization_id"],
            )
            for row in rows
        )
