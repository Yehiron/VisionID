"""Entorno de Alembic. La URL sale de SARA_DATABASE_URL o de ``-x url=...``."""

import os

from alembic import context
from sqlalchemy import create_engine

import sara.identity.infrastructure.tables
import sara.shared.tables  # noqa: F401
from sara.shared.db import metadata

config = context.config
target_metadata = metadata


def _url() -> str:
    url = context.get_x_argument(as_dictionary=True).get("url") or config.get_main_option(
        "sqlalchemy.url"
    )
    url = url or os.environ.get("SARA_DATABASE_URL")
    if not url:
        raise RuntimeError("Define SARA_DATABASE_URL para ejecutar migraciones")
    return url


def run_migrations_offline() -> None:
    context.configure(url=_url(), target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = create_engine(_url())
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_schemas=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
