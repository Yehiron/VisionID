import json
import logging

import pytest

from sara.shared.logging import REDACTED, JsonFormatter, redact, redact_text


@pytest.mark.parametrize(
    "key",
    [
        "password",
        "new_password",
        "session_token",
        "Authorization",
        "cookie",
        "face_image",
        "embedding",
        "template_ref",
        "documento",
        "csrf_token",
        "photo_b64",
    ],
)
def test_claves_sensibles_se_redactan(key: str) -> None:
    assert redact({key: "valor-secreto"}) == {key: REDACTED}


def test_redaccion_recursiva_y_bytes() -> None:
    data = {
        "user": {"email": "a@b.co", "password": "x"},
        "raw": b"\x89PNG",
        "items": [{"token": "t"}],
    }
    assert redact(data) == {
        "user": {"email": "a@b.co", "password": REDACTED},
        "raw": REDACTED,
        "items": [{"token": REDACTED}],
    }


@pytest.mark.parametrize(
    ("text", "leak"),
    [
        ("Authorization: Bearer abc.def.ghi", "abc.def.ghi"),
        ("login password=hunter2 ok", "hunter2"),
        ('{"token": "zzz999"}', "zzz999"),
        ("img data:image/png;base64,iVBORw0KGgoAAA==", "iVBORw0KGgo"),
        ("Cookie: __Host-sara_session=SECRETO123; path=/", "SECRETO123"),
    ],
)
def test_patrones_en_texto_libre(text: str, leak: str) -> None:
    assert leak not in redact_text(text)


def test_formatter_redacta_mensaje_extra_y_excepcion() -> None:
    record = logging.LogRecord("t", logging.ERROR, __file__, 1, "password=abc123", (), None)
    record.session_token = "tok-xyz"
    try:
        raise ValueError("token=filtrado-en-excepcion")
    except ValueError:
        import sys

        record.exc_info = sys.exc_info()
    line = JsonFormatter().format(record)
    payload = json.loads(line)
    assert "abc123" not in line
    assert "tok-xyz" not in line
    assert "filtrado-en-excepcion" not in line
    assert payload["extra"]["session_token"] == REDACTED
