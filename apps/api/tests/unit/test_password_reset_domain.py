"""Política de contraseña y token de recuperación (dominio puro)."""

from datetime import UTC, datetime, timedelta

import pytest

from sara.identity.domain.model import (
    MAX_PASSWORD_LENGTH,
    PasswordResetToken,
    PasswordRule,
    password_violations,
)
from sara.shared.ids import uuid7

NOW = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)


def test_contrasena_larga_y_distinta_al_correo_es_valida() -> None:
    assert password_violations("caballo correcto batería grapa", "ana@demo.test") == ()


@pytest.mark.parametrize(
    ("password", "rule"),
    [
        ("corta-1!", PasswordRule.TOO_SHORT),
        ("x" * (MAX_PASSWORD_LENGTH + 1) + "y", PasswordRule.TOO_LONG),
        ("mi-clave-anamaria-2026", PasswordRule.CONTAINS_EMAIL),
        ("aaaaaaaaaaaaaaaa", PasswordRule.REPEATED_CHARACTER),
    ],
)
def test_reglas_incumplidas(password: str, rule: PasswordRule) -> None:
    assert rule in password_violations(password, "AnaMaria@demo.test")


def test_parte_local_corta_no_se_considera() -> None:
    assert PasswordRule.CONTAINS_EMAIL not in password_violations(
        "una frase larga con ana", "ana@x.co"
    )


def _token(**kw: object) -> PasswordResetToken:
    values: dict[str, object] = {
        "id": uuid7(),
        "user_id": uuid7(),
        "created_at": NOW,
        "expires_at": NOW + timedelta(minutes=30),
    }
    values.update(kw)
    return PasswordResetToken(**values)  # type: ignore[arg-type]


def test_token_vigente_es_usable() -> None:
    assert _token().is_usable(NOW + timedelta(minutes=29))


def test_token_vencido_no_es_usable() -> None:
    assert not _token().is_usable(NOW + timedelta(minutes=30))


def test_token_usado_no_es_usable() -> None:
    assert not _token(used_at=NOW).is_usable(NOW)
