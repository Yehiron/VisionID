"""Autorización RBAC + ABAC, deny-by-default.

Un *grant* asigna un rol a un usuario dentro de un alcance (plataforma,
organización, sede o ficha). Un permiso se concede solo si algún grant contiene
ese permiso **y** su alcance cubre el recurso. Este módulo es dominio puro: no
conoce HTTP ni base de datos.
"""

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID


class ScopeType(StrEnum):
    PLATFORM = "platform"
    ORGANIZATION = "organization"
    SITE = "site"
    COHORT = "cohort"


@dataclass(frozen=True)
class ResourceScope:
    """Alcance del recurso al que se quiere acceder."""

    organization_id: UUID
    site_id: UUID | None = None
    cohort_id: UUID | None = None


@dataclass(frozen=True)
class Grant:
    role: str
    permissions: frozenset[str]
    scope_type: ScopeType
    scope_id: UUID | None
    organization_id: UUID | None

    def __post_init__(self) -> None:
        if self.scope_type is ScopeType.PLATFORM:
            if self.scope_id is not None or self.organization_id is not None:
                raise ValueError("Un grant de plataforma no lleva scope_id ni organización")
        elif self.organization_id is None or self.scope_id is None:
            raise ValueError("Un grant no global requiere organización y scope_id")
        elif self.scope_type is ScopeType.ORGANIZATION and self.scope_id != self.organization_id:
            raise ValueError("En un grant de organización, scope_id debe ser la organización")

    def covers(self, resource: ResourceScope) -> bool:
        if self.scope_type is ScopeType.PLATFORM:
            return True
        if resource.organization_id != self.organization_id:
            return False
        match self.scope_type:
            case ScopeType.ORGANIZATION:
                return True
            case ScopeType.SITE:
                return resource.site_id == self.scope_id
            case ScopeType.COHORT:
                return resource.cohort_id == self.scope_id
        return False  # pragma: no cover — exhaustivo


@dataclass(frozen=True)
class Principal:
    user_id: UUID
    organization_id: UUID
    grants: tuple[Grant, ...]

    def can(self, permission: str, resource: ResourceScope) -> bool:
        return any(permission in g.permissions and g.covers(resource) for g in self.grants)

    @property
    def own_scope(self) -> ResourceScope:
        return ResourceScope(organization_id=self.organization_id)

    @property
    def roles(self) -> frozenset[str]:
        return frozenset(g.role for g in self.grants)


class AuthorizationDenied(Exception):  # noqa: N818 — nombre de dominio
    def __init__(self, permission: str) -> None:
        super().__init__(permission)
        self.permission = permission


def authorize(principal: Principal, permission: str, resource: ResourceScope) -> None:
    if not principal.can(permission, resource):
        raise AuthorizationDenied(permission)
