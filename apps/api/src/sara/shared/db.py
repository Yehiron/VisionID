"""Acceso a PostgreSQL con SQLAlchemy Core y Unidad de Trabajo.

Se usa Core (no ORM) para mantener el dominio desacoplado: los repositorios
traducen filas a objetos de dominio de forma explícita.
"""

from types import TracebackType
from typing import Self

from sqlalchemy import Connection, Engine, MetaData, create_engine

NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

metadata = MetaData(naming_convention=NAMING_CONVENTION)


def create_db_engine(url: str) -> Engine:
    return create_engine(url, pool_pre_ping=True, pool_size=5, max_overflow=10)


class UnitOfWork:
    """Una transacción por caso de uso. Si no se llama a ``commit`` se revierte."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine
        self._conn: Connection | None = None
        self._committed = False

    @property
    def conn(self) -> Connection:
        if self._conn is None:
            raise RuntimeError("UnitOfWork usada fuera de su bloque 'with'")
        return self._conn

    def __enter__(self) -> Self:
        self._conn = self._engine.connect()
        self._conn.begin()
        self._committed = False
        return self

    def commit(self) -> None:
        self.conn.commit()
        self._committed = True

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        conn = self.conn
        try:
            if not self._committed:
                conn.rollback()
        finally:
            conn.close()
            self._conn = None
