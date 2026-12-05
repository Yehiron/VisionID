from collections.abc import Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

import pytest
import redis
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from sara.container import Container, build_container
from sara.identity.infrastructure.security import Argon2PasswordHasher
from sara.identity.infrastructure.tables import local_credentials, role_grants, users
from sara.main import create_app
from sara.shared.email import InMemoryEmailSender
from sara.shared.ids import uuid7
from sara.shared.tables import organizations
from tests.conftest import make_settings

pytestmark = pytest.mark.integration

PASSWORD = "Contraseña-de-prueba-1!"
ORIGIN = "https://testserver"


@dataclass
class Seed:
    org_a: UUID
    org_b: UUID
    users: dict[str, UUID]


def create_org(engine: Engine, slug: str) -> UUID:
    org_id = uuid7()
    with engine.begin() as conn:
        conn.execute(
            organizations.insert().values(
                id=org_id, slug=slug, name=slug, created_at=datetime.now(UTC)
            )
        )
    return org_id


def create_user(
    engine: Engine,
    hasher: Argon2PasswordHasher,
    org_id: UUID,
    email: str,
    role: str | None,
    status: str = "active",
) -> UUID:
    user_id = uuid7()
    now = datetime.now(UTC)
    with engine.begin() as conn:
        conn.execute(
            users.insert().values(
                id=user_id,
                organization_id=org_id,
                email=email,
                display_name=email.split("@")[0],
                status=status,
                created_at=now,
            )
        )
        conn.execute(
            local_credentials.insert().values(
                user_id=user_id, password_hash=hasher.hash(PASSWORD), password_changed_at=now
            )
        )
        if role:
            conn.execute(
                role_grants.insert().values(
                    id=uuid7(),
                    user_id=user_id,
                    role_key=role,
                    scope_type="organization",
                    scope_id=org_id,
                    organization_id=org_id,
                    granted_at=now,
                )
            )
    return user_id


@pytest.fixture
def mailbox() -> InMemoryEmailSender:
    return InMemoryEmailSender()


@pytest.fixture
def container(
    engine: Engine, integration_urls: tuple[str, str], mailbox: InMemoryEmailSender
) -> Iterator[Container]:
    settings = make_settings(database_url=integration_urls[0], redis_url=integration_urls[1])
    c = build_container(settings, engine=engine, email_sender=mailbox)
    c.redis.flushdb()
    yield c
    c.redis.flushdb()


@pytest.fixture
def redis_client(container: Container) -> "redis.Redis":
    return container.redis


@pytest.fixture
def seed(engine: Engine, container: Container) -> Seed:
    hasher = container.hasher
    assert isinstance(hasher, Argon2PasswordHasher)
    org_a = create_org(engine, "org-a")
    org_b = create_org(engine, "org-b")
    ids = {
        "superadmin": create_user(engine, hasher, org_a, "super@a.test", "superadmin"),
        "instructor": create_user(engine, hasher, org_a, "instructor@a.test", "instructor"),
        "aprendiz": create_user(engine, hasher, org_a, "aprendiz@a.test", "aprendiz"),
        "sin_rol": create_user(engine, hasher, org_a, "sinrol@a.test", None),
        "inactivo": create_user(engine, hasher, org_a, "inactivo@a.test", "aprendiz", "disabled"),
        "superadmin_b": create_user(engine, hasher, org_b, "super@b.test", "superadmin"),
    }
    return Seed(org_a=org_a, org_b=org_b, users=ids)


@pytest.fixture
def client(container: Container) -> Iterator[TestClient]:
    with TestClient(create_app(container), base_url=ORIGIN) as c:
        yield c


def csrf(client: TestClient) -> str:
    token: str = client.get("/api/v1/auth/csrf").json()["csrf_token"]
    return token


def login(client: TestClient, email: str, password: str = PASSWORD) -> "object":
    token = csrf(client)
    return client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
        headers={"X-CSRF-Token": token, "Origin": ORIGIN},
    )


def unsafe_headers(client: TestClient) -> dict[str, str]:
    token = client.cookies.get("__Host-sara_csrf") or csrf(client)
    return {"X-CSRF-Token": token, "Origin": ORIGIN}
