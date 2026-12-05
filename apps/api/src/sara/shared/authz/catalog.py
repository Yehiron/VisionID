"""Catálogo de permisos y roles base.

Es la fuente de verdad del código; la migración 0001 lo siembra en la base de
datos y una prueba verifica que ambos coinciden.
"""

from enum import StrEnum


class Permission(StrEnum):
    SELF_READ = "identity.self.read"
    USERS_READ = "identity.users.read"
    ROLES_MANAGE = "identity.roles.manage"
    AUDIT_READ = "platform.audit.read"


class Role(StrEnum):
    APRENDIZ = "aprendiz"
    INSTRUCTOR = "instructor"
    COORDINACION = "coordinacion"
    VIGILANCIA = "vigilancia"
    SUPERADMIN = "superadmin"


ROLE_DESCRIPTIONS: dict[Role, str] = {
    Role.APRENDIZ: "Aprendiz",
    Role.INSTRUCTOR: "Instructor",
    Role.COORDINACION: "Bienestar / Coordinación",
    Role.VIGILANCIA: "Vigilancia / Portería",
    Role.SUPERADMIN: "Superadministrador",
}

ROLE_PERMISSIONS: dict[Role, frozenset[Permission]] = {
    Role.APRENDIZ: frozenset({Permission.SELF_READ}),
    Role.INSTRUCTOR: frozenset({Permission.SELF_READ}),
    Role.COORDINACION: frozenset({Permission.SELF_READ, Permission.USERS_READ}),
    Role.VIGILANCIA: frozenset({Permission.SELF_READ}),
    Role.SUPERADMIN: frozenset(Permission),
}

# Roles que exigirán MFA (se aplicará en el Sprint 2).
PRIVILEGED_ROLES: frozenset[Role] = frozenset({Role.SUPERADMIN, Role.COORDINACION, Role.VIGILANCIA})
