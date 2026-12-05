import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import Engine, select

import sara.identity.infrastructure.tables  # noqa: F401
from sara.identity.infrastructure.tables import permissions, role_permissions, roles
from sara.shared.authz.catalog import ROLE_PERMISSIONS, Permission, Role
from sara.shared.db import metadata
from tests.conftest import run_alembic

pytestmark = pytest.mark.integration


def test_migraciones_reversibles(
    integration_urls: tuple[str, str], migrated_engine: Engine
) -> None:
    url = integration_urls[0]
    run_alembic(url, "downgrade", "base")
    run_alembic(url, "upgrade", "head")
    run_alembic(url, "downgrade", "-1")
    run_alembic(url, "upgrade", "head")


def test_migracion_coincide_con_el_modelo(migrated_engine: Engine) -> None:
    with migrated_engine.connect() as conn:
        ctx = MigrationContext.configure(conn, opts={"include_schemas": True})
        diff = [
            d
            for d in compare_metadata(ctx, metadata)
            if not (
                isinstance(d, tuple) and d[0] == "remove_table" and d[1].name == "alembic_version"
            )
        ]
    assert diff == [], f"El modelo y la migración difieren: {diff}"


def test_catalogo_de_permisos_sembrado(migrated_engine: Engine) -> None:
    with migrated_engine.connect() as conn:
        db_roles = set(conn.execute(select(roles.c.key)).scalars())
        db_perms = set(conn.execute(select(permissions.c.key)).scalars())
        db_rp = {
            (row.role_key, row.permission_key)
            for row in conn.execute(
                select(role_permissions.c.role_key, role_permissions.c.permission_key)
            )
        }
    assert db_roles == {r.value for r in Role}
    assert db_perms == {p.value for p in Permission}
    assert db_rp == {(r.value, p.value) for r, ps in ROLE_PERMISSIONS.items() for p in ps}
