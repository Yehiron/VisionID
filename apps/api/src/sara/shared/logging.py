"""Logging estructurado en JSON con redacción obligatoria de datos sensibles.

Regla del proyecto (CLAUDE.md): nunca registrar contraseñas, tokens, cookies,
imágenes, plantillas/embeddings faciales ni documentos de identidad. El filtro se
instala en el handler raíz, así que aplica a todos los loggers.
"""

import json
import logging
import re
from collections.abc import Mapping
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Any

REDACTED = "[REDACTADO]"

SENSITIVE_KEY_PARTS = (
    "password",
    "passwd",
    "contrasena",
    "secret",
    "token",
    "authorization",
    "cookie",
    "csrf",
    "session",
    "image",
    "photo",
    "foto",
    "face",
    "embedding",
    "template",
    "plantilla",
    "document",
    "documento",
    "api_key",
    "apikey",
)

_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]+"), f"Bearer {REDACTED}"),
    (re.compile(r"data:image/[a-z+]+;base64,[A-Za-z0-9+/=]+"), REDACTED),
    (
        re.compile(
            r"(?i)\b(password|passwd|token|secret|api_key|csrf)\b([\"']?\s*[=:]\s*)(\"[^\"]*\"|'[^']*'|[^\s,;}]+)"
        ),
        rf"\1\2{REDACTED}",
    ),
    (re.compile(r"(?i)(__Host-)?sara_(session|csrf)=[^;\s]+"), rf"\1sara_\2={REDACTED}"),
)

request_id_var: ContextVar[str | None] = ContextVar("request_id", default=None)

_STD_ATTRS = frozenset(
    vars(logging.LogRecord("", 0, "", 0, "", (), None)).keys() | {"message", "asctime"}
)


def is_sensitive_key(key: str) -> bool:
    lowered = key.lower()
    return any(part in lowered for part in SENSITIVE_KEY_PARTS)


def redact_text(text: str) -> str:
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return text


def redact(value: Any, depth: int = 0) -> Any:
    if depth > 6:
        return REDACTED
    if isinstance(value, Mapping):
        return {
            str(k): (REDACTED if is_sensitive_key(str(k)) else redact(v, depth + 1))
            for k, v in value.items()
        }
    if isinstance(value, (list, tuple, set)):
        return [redact(v, depth + 1) for v in value]
    if isinstance(value, (bytes, bytearray, memoryview)):
        return REDACTED
    if isinstance(value, str):
        return redact_text(value)
    return value


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "msg": redact_text(record.getMessage()),
        }
        request_id = request_id_var.get()
        if request_id:
            payload["request_id"] = request_id
        extras = {k: v for k, v in vars(record).items() if k not in _STD_ATTRS}
        if extras:
            payload["extra"] = redact(extras)
        if record.exc_info and record.exc_info[0] is not None:
            # Solo el tipo de excepción y su traza sin valores locales.
            payload["exc_type"] = record.exc_info[0].__name__
            payload["exc"] = redact_text(self.formatException(record.exc_info))
        return json.dumps(payload, ensure_ascii=False, default=str)


def configure_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level)
    for noisy in ("uvicorn.access",):
        logging.getLogger(noisy).setLevel(logging.WARNING)
