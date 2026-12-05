"""Rutas de plataforma: salud del servicio y consulta de auditoría."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Response, status
from pydantic import BaseModel
from sqlalchemy import Engine, select, text

from sara.identity.application.services import AuthenticatedRequest
from sara.identity.presentation.deps import public, require
from sara.shared.authz.catalog import Permission
from sara.shared.authz.domain import ResourceScope
from sara.shared.tables import audit_events

health_router = APIRouter(tags=["salud"])
router = APIRouter(prefix="/api/v1", tags=["plataforma"])


@health_router.get("/health/live", dependencies=[Depends(public())])
def live() -> dict[str, str]:
    return {"status": "ok"}


@health_router.get("/health/ready", dependencies=[Depends(public())])
def ready(request: Request, response: Response) -> dict[str, str]:
    container = request.app.state.container
    checks = {"database": "ok", "redis": "ok"}
    engine: Engine = container.engine
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:  # noqa: BLE001 — se informa el estado, no el detalle
        checks["database"] = "error"
    try:
        container.redis.ping()
    except Exception:  # noqa: BLE001
        checks["redis"] = "error"
    if any(v != "ok" for v in checks.values()):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return checks


def _org_from_path(request: Request, _: AuthenticatedRequest) -> ResourceScope:
    return ResourceScope(organization_id=UUID(request.path_params["organization_id"]))


class AuditEventOut(BaseModel):
    seq: int
    occurred_at: datetime
    actor_type: str
    actor_id: UUID | None
    action: str
    object_type: str | None
    object_id: str | None
    outcome: str


class AuditPage(BaseModel):
    items: list[AuditEventOut]
    next_before: int | None


@router.get("/organizations/{organization_id}/audit-events")
def list_audit_events(
    organization_id: UUID,
    request: Request,
    _auth: Annotated[AuthenticatedRequest, Depends(require(Permission.AUDIT_READ, _org_from_path))],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    before: Annotated[int | None, Query(ge=1)] = None,
) -> AuditPage:
    engine: Engine = request.app.state.container.engine
    query = (
        select(audit_events)
        .where(audit_events.c.organization_id == organization_id)
        .order_by(audit_events.c.seq.desc())
        .limit(limit)
    )
    if before is not None:
        query = query.where(audit_events.c.seq < before)
    with engine.connect() as conn:
        rows = conn.execute(query).mappings().all()
    items = [AuditEventOut.model_validate(dict(r)) for r in rows]
    next_before = items[-1].seq if len(items) == limit else None
    return AuditPage(items=items, next_before=next_before)
