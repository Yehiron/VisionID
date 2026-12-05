from datetime import timedelta
from uuid import uuid4

import pytest

from sara.identity.domain.model import (
    AuthSession,
    ThrottlePolicy,
    User,
    UserStatus,
    normalize_email,
)
from sara.shared.clock import FrozenClock

POLICY = ThrottlePolicy(
    cooldown_threshold=3, cooldown_seconds=60, escalation_threshold=6, max_cooldown_seconds=900
)


@pytest.mark.parametrize(
    ("failures", "expected"),
    [
        (0, 0),
        (1, 0),
        (2, 0),
        (3, 60),
        (4, 60),
        (5, 60),
        (6, 120),
        (7, 240),
        (8, 480),
        (9, 900),
        (50, 900),
    ],
)
def test_politica_de_intentos(failures: int, expected: int) -> None:
    assert POLICY.cooldown_for(failures) == expected


@pytest.mark.parametrize(
    "kwargs",
    [
        {
            "cooldown_threshold": 0,
            "cooldown_seconds": 60,
            "escalation_threshold": 6,
            "max_cooldown_seconds": 900,
        },
        {
            "cooldown_threshold": 3,
            "cooldown_seconds": 60,
            "escalation_threshold": 2,
            "max_cooldown_seconds": 900,
        },
        {
            "cooldown_threshold": 3,
            "cooldown_seconds": 60,
            "escalation_threshold": 6,
            "max_cooldown_seconds": 30,
        },
    ],
)
def test_politica_invalida(kwargs: dict[str, int]) -> None:
    with pytest.raises(ValueError, match=r"(umbral|espera|Umbral)"):
        ThrottlePolicy(**kwargs)


def test_sesion_activa_inactiva_expirada_revocada() -> None:
    clock = FrozenClock()
    now = clock.now()
    session = AuthSession(uuid4(), uuid4(), now, now, now + timedelta(hours=12))
    idle = timedelta(minutes=30)
    assert session.is_active(now + timedelta(minutes=29), idle)
    assert not session.is_active(now + timedelta(minutes=30), idle)
    assert not session.is_active(now + timedelta(hours=12), timedelta(days=1))
    revoked = AuthSession(uuid4(), uuid4(), now, now, now + timedelta(hours=1), revoked_at=now)
    assert not revoked.is_active(now, idle)


def test_solo_usuarios_activos_pueden_iniciar_sesion() -> None:
    def user(status: UserStatus) -> User:
        return User(uuid4(), uuid4(), "a@b.co", "A", status)

    assert user(UserStatus.ACTIVE).can_login
    assert not user(UserStatus.DISABLED).can_login
    assert not user(UserStatus.PENDING_VERIFICATION).can_login


def test_normalizar_correo() -> None:
    assert normalize_email("  Ana.Perez@Demo.TEST ") == "ana.perez@demo.test"
