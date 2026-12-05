# Cierre técnico de autenticación (VID-55) — 2026-12-05

## Entregado en `sprint-1/fundaciones`
- Login local (Argon2id), sesión en servidor con cookie `__Host-` HttpOnly, CSRF double-submit + Origin, logout con revocación inmediata.
- Política de intentos: 3 fallos → 60 s, escalamiento hasta 900 s, por cuenta e IP, sin bloqueo permanente ni enumeración.
- Autorización RBAC+ABAC deny-by-default, permisos recargados en cada petición.
- Auditoría append-only con cadena de hash; outbox con relay Celery; logging JSON con redacción.
- Web React: login, inicio por rol, logout; accesible (axe).
- Docker Compose, Makefile, CI de GitHub Actions, ADR-0001..0019, modelo de amenazas STRIDE v0.

## Verificación local (no es CI)
| Comprobación | Resultado |
|---|---|
| Pruebas API (unitarias + integración con PostgreSQL 16 y Redis 7 reales) | 117 pasan |
| Cobertura total / `shared/authz` + `identity/domain` | 90 % / 100 % |
| Pruebas web (Vitest + axe) | 13 pasan |
| ruff, mypy estricto, import-linter (3 contratos), eslint, tsc | sin errores |
| Migración 0001 upgrade → downgrade → upgrade | correcta |

El CI de GitHub Actions todavía **no se ha ejecutado**: corre al abrir el PR.

## Correspondencia con Jira
VID-2, VID-3, VID-4, VID-5, VID-6, VID-8 y VID-15 pasan a Done cuando se fusione el PR con CI en verde. VID-7 cerrado por los ADR-0001/0002.

## Notas
- Los criterios originales de VID-2/3/4/8 pedían JWT y MySQL; se implementó lo aprobado en la arquitectura (sesión en servidor, PostgreSQL). Explicado en comentarios de Jira.
- La carpeta del proyecto está en `Documents`, sincronizada con iCloud: macOS marca como ocultos los `.pth` del `.venv` y Python deja de encontrar el paquete. Se agregó `pythonpath = ["src"]` a pytest; se recomienda mover el repositorio fuera de iCloud.
- Dependencias: el primer CI detectó `cross-spawn` (crítico, solo desarrollo); se corrigió con `npm audit fix` junto con los avisos moderados de `minimatch`. `npm audit` queda en 0.
