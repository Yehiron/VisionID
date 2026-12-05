"""Composition root: construye y conecta todas las dependencias.

Es el único lugar que conoce las implementaciones concretas; el resto del código
recibe puertos ya construidos.
"""

from dataclasses import dataclass
from datetime import timedelta

import redis
from sqlalchemy import Engine

from sara.identity.application.ports import AttemptStore, PasswordHasher
from sara.identity.application.services import AuthService, Pseudonymizer, SessionConfig
from sara.identity.domain.model import ThrottlePolicy
from sara.identity.infrastructure.repositories import (
    SqlCredentialRepository,
    SqlGrantRepository,
    SqlSessionRepository,
    SqlUserRepository,
)
from sara.identity.infrastructure.security import Argon2PasswordHasher, RedisAttemptStore
from sara.shared.audit import AuditLog
from sara.shared.clock import Clock, SystemClock
from sara.shared.config import Settings
from sara.shared.db import create_db_engine


@dataclass
class Container:
    settings: Settings
    engine: Engine
    redis: "redis.Redis"
    clock: Clock
    hasher: PasswordHasher
    audit: AuditLog
    auth: AuthService


def build_container(
    settings: Settings,
    *,
    clock: Clock | None = None,
    attempt_store: AttemptStore | None = None,
    engine: Engine | None = None,
) -> Container:
    clock = clock or SystemClock()
    engine = engine or create_db_engine(settings.database_url.get_secret_value())
    redis_client: redis.Redis = redis.Redis.from_url(
        settings.redis_url.get_secret_value(), socket_timeout=2
    )
    hasher = Argon2PasswordHasher(
        time_cost=settings.argon2_time_cost,
        memory_cost_kib=settings.argon2_memory_cost_kib,
        parallelism=settings.argon2_parallelism,
    )
    attempts = attempt_store or RedisAttemptStore(
        redis_client, settings.login_failure_window_seconds
    )
    audit = AuditLog()
    auth = AuthService(
        engine=engine,
        clock=clock,
        users=SqlUserRepository(),
        credentials=SqlCredentialRepository(),
        sessions=SqlSessionRepository(),
        grants=SqlGrantRepository(),
        hasher=hasher,
        attempts=attempts,
        account_policy=ThrottlePolicy(
            cooldown_threshold=settings.login_cooldown_threshold,
            cooldown_seconds=settings.login_cooldown_seconds,
            escalation_threshold=settings.login_escalation_threshold,
            max_cooldown_seconds=settings.login_max_cooldown_seconds,
        ),
        ip_policy=ThrottlePolicy(
            cooldown_threshold=settings.login_ip_cooldown_threshold,
            cooldown_seconds=settings.login_cooldown_seconds,
            escalation_threshold=settings.login_ip_cooldown_threshold * 2,
            max_cooldown_seconds=settings.login_max_cooldown_seconds,
        ),
        session_config=SessionConfig(
            idle_timeout=timedelta(minutes=settings.session_idle_minutes),
            absolute_timeout=timedelta(hours=settings.session_absolute_hours),
        ),
        pseudonymize=Pseudonymizer(settings.secret_key.get_secret_value().encode()),
        audit=audit,
    )
    return Container(
        settings=settings,
        engine=engine,
        redis=redis_client,
        clock=clock,
        hasher=hasher,
        audit=audit,
        auth=auth,
    )
