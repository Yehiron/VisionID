# Asistencia Inteligente — paquete para Claude Code

Documentación de arranque (sin código de aplicación), basada en el levantamiento de requisitos. El reconocimiento facial **es requisito obligatorio del producto**, sujeto a validación jurídica, consentimiento/base habilitante, minimización y alternativa cuando no pueda utilizarse legalmente o falle.

## Uso
1. Descomprime este ZIP en la raíz del repositorio.
2. Abre Claude Code en esa carpeta.
3. Pide: `Lee CLAUDE.md y plan.md; revisa specs/. Presenta el plan para el primer sprint y desarrolla solo la primera tarea del MVP con pruebas.`
4. Las skills viven en `.claude/skills/<nombre>/SKILL.md`. Claude puede cargarlas por contexto o invocarlas con `/arquitectura`, `/backend`, `/frontend`, `/reconocimiento-facial`, `/seguridad-privacidad`, `/testing-qa`, `/product-owner`.
5. No se presupone acceso a cámaras reales, datos biométricos reales, credenciales institucionales ni aprobación del SENA.

## Archivos principales
- `plan.md`: estrategia, fases, arquitectura, dependencias y criterios de salida.
- `specs/01-producto-y-alcance.md`: requisitos y decisiones.
- `specs/02-historias-usuario.md`: backlog y criterios de aceptación.
- `specs/03-flujos-y-estados.md`: procesos y máquinas de estados.
- `specs/04-arquitectura.md`: servicios y despliegue.
- `specs/05-datos-y-api.md`: esquema lógico y endpoints propuestos.
- `specs/06-biometria.md`: verificación facial, consentimiento, riesgos y fallbacks.
- `specs/07-seguridad-permisos.md`: autorización, auditoría y privacidad.
- `specs/08-pruebas-y-done.md`: matriz de pruebas, calidad y entregas.
- `specs/09-decisiones-abiertas.md`: ADR y dudas por validar.

## Actualización v2.0
Incluye plan por hitos H0–H7, centro de mando con dos cámaras piloto, zonas restringidas mediante detección de persona + verificación de autorización, SARA, PWA y alertas; seguridad OIDC, ciclo de vida, 3 nuevas specs y 5 nuevas skills. El reconocimiento facial es requisito obligatorio del MVP.

**Identidad aprobada:** SARA. Consultar `specs/13-patrones-y-condiciones.md` para patrones y condiciones del sistema.

## Actualización 2.2 — Cámara 360°
**v2.3:** check-in pasivo por cámaras de aula (el aprendiz solo entra), con identificación de conjunto cerrado por ficha y modos SOMBRA → ASISTIDO → AUTOMÁTICO. Base jurídica aprobada. SARA para todos los roles. CI en GitHub Actions. Lee `specs/14-checkin-camara-360.md`. No debe confundirse con reconocimiento continuo en zonas de vigilancia.

## Desarrollo (código de SARA)

Monorepo: `apps/api` (FastAPI, Python 3.12, uv), `apps/web` (React 19 + Vite), `infra/compose` (Docker Compose). Decisiones en `docs/adr/`; modelo de amenazas en `docs/threat-model/`.

**Requisitos:** Docker, [uv](https://docs.astral.sh/uv/), Node 22, `make`.

### Primer arranque
1. `cp .env.example .env` y completa los valores: `SARA_SECRET_KEY` de 32+ caracteres y las contraseñas de PostgreSQL/MinIO. Puedes generarlos con `openssl rand -base64 48`. `.env` nunca se versiona.
2. `make up` levanta PostgreSQL, Redis, MinIO, Mailpit, aplica las migraciones y arranca la API, el worker Celery y la web.
3. `make seed` crea organizaciones y usuarios **ficticios** (`superadmin@`, `coordinacion@`, `instructor@`, `aprendiz@demo.test`). La contraseña sale de `SARA_SEED_PASSWORD`; si está vacía, se genera y se imprime una sola vez.
4. Abre http://localhost:5173.

### Puertos por defecto (configurables en `.env`)
| Servicio | Puerto |
|---|---|
| Web (Vite) | 5173 |
| API | `SARA_API_PORT` = 8001 |
| PostgreSQL | `SARA_PG_PORT` = 5433 |
| Redis | `SARA_REDIS_PORT` = 6380 |
| Mailpit (correo de prueba) | 8025 |

### Comandos
| Comando | Qué hace |
|---|---|
| `make up` / `make down` | Levanta / detiene todo el entorno |
| `make infra` | Solo PostgreSQL y Redis, más la BD `sara_test` |
| `make test` | Pruebas de API (unitarias e integración contra PG/Redis reales) y de web |
| `make check` | ruff, mypy estricto, import-linter, eslint y tipos de TypeScript (lo mismo que CI) |
| `make logs` | Logs de la API y el worker |

### Reglas que el CI hace cumplir
- Toda ruta declara su política (`public()` o `require(permiso)`), y toda ruta POST/PUT/PATCH/DELETE exige CSRF.
- El dominio no importa FastAPI, SQLAlchemy, Redis ni Celery (import-linter).
- Cobertura ≥ 85 % en `shared/authz` e `identity/domain`; ≥ 80 % en total.
- Sin secretos (gitleaks), sin vulnerabilidades altas en dependencias (`pip-audit`, `npm audit`), Semgrep.
- Nunca registrar contraseñas, tokens, fotos ni embeddings en logs: hay una prueba que lo verifica.
