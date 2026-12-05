from uuid import uuid4

import pytest

from sara.shared.authz.catalog import ROLE_PERMISSIONS, Permission, Role
from sara.shared.authz.domain import (
    AuthorizationDenied,
    Grant,
    Principal,
    ResourceScope,
    ScopeType,
    authorize,
)

ORG_A, ORG_B = uuid4(), uuid4()
SITE_1, SITE_2 = uuid4(), uuid4()
COHORT_1, COHORT_2 = uuid4(), uuid4()
PERMS = frozenset({"x.read"})


def grant(scope_type: ScopeType, scope_id=None, org=ORG_A, perms=PERMS) -> Grant:  # type: ignore[no-untyped-def]
    return Grant("r", perms, scope_type, scope_id, org)


def principal(*grants: Grant) -> Principal:
    return Principal(user_id=uuid4(), organization_id=ORG_A, grants=grants)


def test_sin_grants_todo_denegado() -> None:
    assert not principal().can("x.read", ResourceScope(ORG_A))


def test_permiso_ausente_en_el_rol_se_deniega() -> None:
    p = principal(grant(ScopeType.ORGANIZATION, ORG_A))
    assert not p.can("x.write", ResourceScope(ORG_A))


@pytest.mark.parametrize(
    ("g", "resource", "expected"),
    [
        (grant(ScopeType.ORGANIZATION, ORG_A), ResourceScope(ORG_A), True),
        (grant(ScopeType.ORGANIZATION, ORG_A), ResourceScope(ORG_A, SITE_1, COHORT_1), True),
        (grant(ScopeType.ORGANIZATION, ORG_A), ResourceScope(ORG_B), False),
        (grant(ScopeType.SITE, SITE_1), ResourceScope(ORG_A, SITE_1), True),
        (grant(ScopeType.SITE, SITE_1), ResourceScope(ORG_A, SITE_2), False),
        (grant(ScopeType.SITE, SITE_1), ResourceScope(ORG_A), False),
        (grant(ScopeType.SITE, SITE_1), ResourceScope(ORG_B, SITE_1), False),
        (grant(ScopeType.COHORT, COHORT_1), ResourceScope(ORG_A, SITE_1, COHORT_1), True),
        (grant(ScopeType.COHORT, COHORT_1), ResourceScope(ORG_A, SITE_1, COHORT_2), False),
        (grant(ScopeType.COHORT, COHORT_1), ResourceScope(ORG_B, None, COHORT_1), False),
        (Grant("r", PERMS, ScopeType.PLATFORM, None, None), ResourceScope(ORG_B), True),
    ],
)
def test_cobertura_de_alcance(g: Grant, resource: ResourceScope, expected: bool) -> None:
    assert principal(g).can("x.read", resource) is expected


def test_basta_un_grant_que_cubra() -> None:
    p = principal(grant(ScopeType.COHORT, COHORT_2), grant(ScopeType.COHORT, COHORT_1))
    assert p.can("x.read", ResourceScope(ORG_A, None, COHORT_1))


def test_authorize_lanza_excepcion() -> None:
    with pytest.raises(AuthorizationDenied) as exc:
        authorize(principal(), "x.read", ResourceScope(ORG_A))
    assert exc.value.permission == "x.read"
    authorize(principal(grant(ScopeType.ORGANIZATION, ORG_A)), "x.read", ResourceScope(ORG_A))


@pytest.mark.parametrize(
    ("scope_type", "scope_id", "org"),
    [
        (ScopeType.PLATFORM, uuid4(), None),
        (ScopeType.PLATFORM, None, ORG_A),
        (ScopeType.ORGANIZATION, None, ORG_A),
        (ScopeType.ORGANIZATION, ORG_B, ORG_A),
        (ScopeType.COHORT, COHORT_1, None),
        (ScopeType.SITE, None, ORG_A),
    ],
)
def test_grants_invalidos_se_rechazan(scope_type: ScopeType, scope_id, org) -> None:  # type: ignore[no-untyped-def]
    with pytest.raises(ValueError, match="grant"):
        Grant("r", PERMS, scope_type, scope_id, org)


def test_roles_expuestos() -> None:
    p = principal(
        grant(ScopeType.ORGANIZATION, ORG_A), Grant("otro", PERMS, ScopeType.SITE, SITE_1, ORG_A)
    )
    assert p.roles == {"r", "otro"}


def test_matriz_de_roles_base() -> None:
    assert ROLE_PERMISSIONS[Role.SUPERADMIN] == frozenset(Permission)
    assert Permission.AUDIT_READ not in ROLE_PERMISSIONS[Role.INSTRUCTOR]
    assert Permission.ROLES_MANAGE not in ROLE_PERMISSIONS[Role.COORDINACION]
    for role in Role:
        assert Permission.SELF_READ in ROLE_PERMISSIONS[role]
