"""Datos ficticios de desarrollo. NUNCA usar datos reales.

Uso:  python -m sara.seeds
La contraseña de todos los usuarios de prueba se toma de SARA_SEED_PASSWORD; si no
existe, se genera una aleatoria y se muestra una sola vez en la terminal.
"""

import os
import secrets
import sys
from datetime import UTC, datetime

from sqlalchemy import Connection, select

from sara.identity.infrastructure.security import Argon2PasswordHasher
from sara.identity.infrastructure.tables import local_credentials, role_grants, users
from sara.shared.authz.catalog import Role
from sara.shared.config import Settings
from sara.shared.db import create_db_engine
from sara.shared.ids import uuid7
from sara.shared.tables import organizations

DEMO_ORGS = {"demo-sena": "Centro de Formación Demo", "otra-sede": "Organización Demo B"}

DEMO_USERS = [
    ("demo-sena", "superadmin@demo.test", "Superadmin Demo", Role.SUPERADMIN),
    ("demo-sena", "coordinacion@demo.test", "Coordinación Demo", Role.COORDINACION),
    ("demo-sena", "instructor@demo.test", "Instructora Demo", Role.INSTRUCTOR),
    ("demo-sena", "aprendiz@demo.test", "Aprendiz Demo", Role.APRENDIZ),
    ("otra-sede", "superadmin-b@demo.test", "Superadmin Org B", Role.SUPERADMIN),
]


def seed(conn: Connection, hasher: Argon2PasswordHasher, password: str) -> int:
    now = datetime.now(UTC)
    org_ids = {}
    for slug, name in DEMO_ORGS.items():
        existing = conn.execute(
            select(organizations.c.id).where(organizations.c.slug == slug)
        ).scalar_one_or_none()
        if existing is None:
            existing = uuid7()
            conn.execute(
                organizations.insert().values(id=existing, slug=slug, name=name, created_at=now)
            )
        org_ids[slug] = existing

    created = 0
    for slug, email, name, role in DEMO_USERS:
        if conn.execute(select(users.c.id).where(users.c.email == email)).first():
            continue
        user_id = uuid7()
        org_id = org_ids[slug]
        conn.execute(
            users.insert().values(
                id=user_id,
                organization_id=org_id,
                email=email,
                display_name=name,
                status="active",
                created_at=now,
            )
        )
        conn.execute(
            local_credentials.insert().values(
                user_id=user_id, password_hash=hasher.hash(password), password_changed_at=now
            )
        )
        conn.execute(
            role_grants.insert().values(
                id=uuid7(),
                user_id=user_id,
                role_key=role.value,
                scope_type="organization",
                scope_id=org_id,
                organization_id=org_id,
                granted_at=now,
            )
        )
        created += 1
    return created


def main() -> None:
    settings = Settings()
    if settings.env in ("staging", "prod"):
        sys.exit("Los datos de demostración no se cargan en staging ni producción.")
    password = os.environ.get("SARA_SEED_PASSWORD")
    generated = password is None
    password = password or secrets.token_urlsafe(12)
    hasher = Argon2PasswordHasher(
        time_cost=settings.argon2_time_cost,
        memory_cost_kib=settings.argon2_memory_cost_kib,
        parallelism=settings.argon2_parallelism,
    )
    engine = create_db_engine(settings.database_url.get_secret_value())
    with engine.begin() as conn:
        created = seed(conn, hasher, password)
    print(f"Usuarios de prueba creados: {created}")
    if created and generated:
        print("Contraseña generada para los usuarios de prueba (se muestra una sola vez):")
        print(f"  {password}")


if __name__ == "__main__":
    main()
