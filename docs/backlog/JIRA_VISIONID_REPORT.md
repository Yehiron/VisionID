# Informe de organización de Jira — Proyecto VisionID (SARA)

**Fecha:** 2026-12-05 · **Proyecto Jira:** VisionID (clave `VID`, tablero *VID board*, id 2) · **Repositorio:** `Yehiron/VisionID`
**Alcance de este trabajo:** organización del backlog en Jira y documentación. **No se modificó código fuente.**
**Autoridad:** si algo de este informe contradice `CLAUDE.md` o `specs/14-checkin-camara-360.md`, prevalecen ellos.

> Todos los datos de este informe se obtuvieron consultando Jira y el repositorio el 2026-12-05. No se inventaron fechas, velocidades, porcentajes de avance ni responsables. Las estimaciones son **preliminares**: el equipo no tiene velocidad medida (el Sprint 1 cerró sin story points).

---

## 1. Diagnóstico inicial

| Hallazgo | Impacto | Acción tomada |
|---|---|---|
| 62 issues, 9 épicas; 4 épicas de alcance v2.0 (VID-59..62) sin historias | El roadmap obligatorio (SARA, PWA, cámaras, centro de mando) no tenía backlog | Se crearon historias/spikes bajo cada épica |
| Historias VID-23..29 contradecían la spec 14 (PAD en aula, "Ausente" al cierre, admin con fotos) | Riesgo de implementar algo prohibido por los contratos | Corregidas con aprobación del responsable (etiqueta `alineada-spec-14`) |
| VID-14, 16, 18, 31, 35 con criterios que chocan con contratos | Mismo riesgo | Corregidas el 2026-12-05 tras aprobación del responsable (etiqueta `alineada-contratos`) |
| Sin componentes, versiones, filtros guardados ni dashboard | No hay forma de ver releases ni salud del proyecto | Versiones simuladas con etiquetas `release-x.y`; resto documentado como acción de administrador (§15) |
| Sin story points en ninguna historia | Imposible planificar por capacidad | Story points preliminares en las historias planificadas |
| Sin dependencias entre issues | Ruta crítica invisible | 43 enlaces *Blocks* |
| Etiquetas heredadas inconsistentes (`Requiere-Revisión-Arquitectura`, `Riesgo-Alto`, `Dependencia-BD`, `seguridad`, `documentacion`, `datos-personales`, `visionid-normalizacion`) | Ruido en filtros | Conservadas (no se borra información); propuesta de limpieza en §16 |
| VID-52..54 (ceremonias del Sprint 1) en "Tareas por hacer" dentro del Sprint 2 | Distorsiona el burndown | No se tocaron (no hay evidencia de su realización); ver §16 |
| Criterios originales de VID-2/3/4/8 pedían JWT y MySQL | Divergencia documentada con la arquitectura aprobada (sesión en servidor, PostgreSQL) | Ya explicado en comentarios previos; se mantiene |
| Bug real conocido sin issue (login 500 sin Redis) | Deuda no visible | Creado VID-84 |

## 2. Estructura final

**Totales tras la organización (verificado por JQL):** 108 issues — 13 épicas, 42 historias, 39 tareas (12 de ellas ceremonias VID-97..108), 9 spikes, 4 subtareas, 1 error.
**Por estado:** 87 *Tareas por hacer* · 5 *En curso* · 8 *QA/Testing* · 8 *Finalizada*.
**Etiqueta `mvp`:** 49 issues · **Sin responsable (no épicas, no terminados):** 35 (no se inventaron responsables).

Jerarquía: **Épica → Historia/Tarea/Spike/Error → Subtarea**. Cada issue nuevo trae: formato *Como/Quiero/Para*, rol, valor, MoSCoW, prioridad, release, escenarios Gherkin (éxito, alternativo y error), dependencias, seguridad, casos excepcionales, DoD y trazabilidad (`spec02/HU-xx`, `plan.md`).

## 3. Épicas

| Épica | Equivale a (propuesta EP) | Release principal | Estado |
|---|---|---|---|
| VID-1 M1 · Autenticación y acceso | EP04 Identidad y acceso | v0.1–v0.2 | En curso (Sprint 2) |
| VID-9 M2 · Usuarios y fichas | EP05 Gestión académica | v0.3 | Backlog |
| VID-10 M3 · Reconocimiento facial | EP06 Biometría / enrolamiento | v0.4 | Backlog |
| VID-11 M4 · Asistencia y excusas | EP07/EP08 Asistencia | v0.4–v0.5 | Backlog |
| VID-12 M5 · Reportes y notificaciones | EP09/EP10 | v0.5 | Backlog |
| VID-13 Documentación y análisis | EP01 + EP15 | transversal | En curso |
| VID-50 Ceremonias Scrum | — (se recomienda no usar épica para ceremonias) | — | Revisar |
| VID-51 Calidad, CI/CD y despliegue | EP13 + EP14 | v0.9 | Backlog |
| VID-59 M6 · Cámaras de aula y check-in pasivo | EP07 (check-in) | v0.4 | Backlog |
| VID-60 M7 · PWA y alertas móviles | — | v1.1 | Backlog |
| VID-61 M8 · SARA por voz y texto | — | v1.1 | Backlog |
| VID-62 M9 · Centro de mando y zonas restringidas | — | v1.2 | Backlog |
| **VID-63** Seguridad, privacidad y protección de datos (nueva) | EP12 | v0.4 | Backlog |

**Decisión de consolidación:** no se crearon épicas separadas para UX (EP03), administración (EP11) ni deuda técnica (EP16) para evitar duplicados; se gestionan con etiquetas (`accessibility`, `technical-debt`) dentro de las épicas funcionales.

## 4. Historias (nuevas y ajustadas)

| Clave | Historia | Épica | SP prelim. | MoSCoW | Release |
|---|---|---|---|---|---|
| VID-65 | Autorregistro del aprendiz con ficha válida y correo verificado | VID-9 | 8 | Must | v0.3 |
| VID-66 | Completar mi perfil por etapas con barra de progreso | VID-9 | 5 | Must | v0.3 |
| VID-67 | Validar pertenencia y perfil de los aprendices de mis fichas | VID-9 | 5 | Must | v0.3 |
| VID-69 | Iniciar y cerrar la sesión de formación según el horario | VID-11 | 8 | Must | v0.4 |
| VID-70 | Calcular estado: presente, tarde, pendiente, ausencia provisional | VID-11 | 8 | Must | v0.4 |
| VID-71 | Incidencias de horario: suspensión, reprogramación, suplencia | VID-11 | 5* | Must | v0.5 |
| VID-72 | Apelar una ausencia o decisión sobre mi justificación | VID-11 | 5* | Must | v0.5 |
| VID-74 | Avisar cuando una sesión no se inicia a tiempo | VID-12 | 5* | Should | v0.5 |
| VID-75 | Bandeja de notificaciones en la aplicación | VID-12 | 5* | Must | v0.5 |
| VID-76 | Mensajes dirigidos a fichas autorizadas | VID-12 | 5* | Should | v0.5 |
| VID-82 | Resolver pendientes y no concluyentes desde el panel del instructor | VID-59 | 8 | Must | v0.4 |
| VID-93 | Avisos push con acuse y escalamiento | VID-60 | 8* | Must (v2.0) | v1.1 |
| VID-94 | Consultar a SARA por texto o voz dentro de mi alcance | VID-61 | 13+* | Must (v2.0) | v1.1 |
| VID-95 | Streaming autorizado de cámaras institucionales | VID-62 | — | Must (v2.0) | v1.2 |
| VID-96 | Alertas revisables de persona en zona restringida | VID-62 | — | Must (v2.0) | v1.2 |

\* Estimación escrita en la descripción; el campo *Story Points* se cargará al planificar su sprint.
Historias existentes con SP cargado: VID-14 (5), VID-16 (5), VID-18 (5), VID-19 (3), VID-21 (5), VID-22 (5), VID-56 (5), VID-57 (3).

**Historias existentes corregidas (aprobadas):** VID-23..29 (ver `docs/backlog/trazabilidad-jira-specs.md` §3).
**Historias alineadas con los contratos (aprobadas 2026-12-05, etiqueta `alineada-contratos`):** VID-14 (MFA TOTP para superadmin, coordinación y vigilancia; instructores según C11), VID-16 (efecto inmediato al asignar o retirar roles), VID-18 (solo altas institucionales; los aprendices se autorregistran), VID-31 (la justificación conserva la ausencia como `AUSENCIA_JUSTIFICADA`), VID-35 (aviso al confirmar la ausencia, nunca por `AUSENCIA_PROVISIONAL`).

## 5. Tareas, spikes y errores

| Clave | Tipo | Resumen | Épica | Release |
|---|---|---|---|---|
| VID-64 | Spike | ADR-0004 fuente de verdad de la matrícula | VID-9 | v0.3 |
| VID-68 | Spike | ADR-0007 tardanza, descansos y salidas | VID-11 | v0.4 |
| VID-73 | Spike | ADR-0009 umbrales de alertas de inasistencia (RN-11) | VID-12 | v0.5 |
| VID-77 | Spike | ADR-0012 proveedor de modelo facial y PAD | VID-10 | v0.4 |
| VID-78 | Spike | ADR-0013 hardware de cámaras y nodo edge | VID-59 | v0.4 |
| VID-79 | Spike | ADR-0014 objetivos de precisión SOMBRA→ASISTIDO→AUTOMÁTICO | VID-59 | v0.4 |
| VID-83 | Spike | ADR-0015 Google OIDC institucional | VID-1 | v0.2 |
| VID-87 | Spike | ADR-0010 retención y eliminación biométrica, ubicación de infraestructura | VID-63 | v0.4 |
| VID-80 | Tarea | Servicio biométrico aislado (plantillas cifradas, galería temporal) — 13, dividir | VID-10 | v0.4 |
| VID-81 | Tarea | Gateway edge: RTSP/ONVIF + identificación de conjunto cerrado — 13+, dividir | VID-59 | v0.4 |
| VID-85 | Tarea | Archivar la referencia de la base jurídica (ADR-0003) | VID-63 | v0.4 |
| VID-86 | Tarea | DPIA del check-in biométrico | VID-63 | v0.4 |
| VID-88 | Tarea | Modelo de amenazas v1: biometría, edge y cámaras | VID-63 | v0.4 |
| VID-89 | Tarea | Staging con despliegue desde CI | VID-51 | v0.9 |
| VID-90 | Tarea | Rate limit global en el proxy de borde | VID-51 | v0.9 |
| VID-91 | Tarea | Integrar GitHub con Jira (requiere admin) | VID-51 | — |
| VID-92 | Tarea | Pruebas end-to-end del flujo crítico en CI | VID-51 | v0.9 |
| **VID-84** | **Error** | Login responde 500 en vez de 503 + `Retry-After` cuando Redis no está disponible | VID-1 | v0.2 |

VID-84 se reproduce con `docker compose stop redis` y un intento de login; está documentado como riesgo 🟡 en `docs/threat-model/v0-identidad-y-plataforma.md`.

## 6. Estado real con evidencia

| Issue | Estado Jira | Evidencia | Qué falta para Done |
|---|---|---|---|
| VID-2..6, 8, 15 (US-101) | QA/Testing | Rama `sprint-1/fundaciones`, [PR #1](https://github.com/Yehiron/VisionID/pull/1); verificación local en `docs/reportes/2026-12-05-cierre-tecnico-autenticacion.md` | Fusionar PR #1 con CI verde |
| VID-7 Spike seguridad | Finalizada | ADR-0001, ADR-0002 | — |
| VID-55 Cierre técnico | En curso | Modelo de amenazas v0, README, PR #1 | Fusión del PR #1 |
| VID-56 Recuperar contraseña | QA/Testing | Rama `feature/VID-56-recuperar-contrasena`, [PR #2](https://github.com/Yehiron/VisionID/pull/2), prueba E2E local con Mailpit | Fusionar PR #2 con CI verde |
| VID-16 Roles y permisos | Tareas por hacer | Tablas RBAC, catálogo, recarga por petición (parcial) | API/UI de asignación, último superadmin, auditoría |
| VID-17 Auditoría de marcajes | Tareas por hacer | `GET /organizations/{id}/audit-events` (base) | Marcajes de asistencia (no existen aún) |
| Biometría, cámaras, asistencia, SARA, PWA, centro de mando | Tareas por hacer | Solo specs y ADR | Todo |

**Ningún issue se movió a *Finalizada* en esta organización.** Los PR **no** se fusionaron (requiere revisión humana).

## 7. Backlog priorizado (MoSCoW + prioridad Jira)

1. **Must / Highest:** cerrar M1 (fusión PR #1/#2), VID-84, spikes habilitantes VID-64, 68, 77, 78, 85, 86, 87; VID-69, 70, 82 (núcleo de asistencia y contingencia del instructor).
2. **Must / High:** VID-65, 67, 21, 18, 19, 22, 23, 25, 28, 30, 31, 32, 33, 72, 75, 80, 81, 88.
3. **Should / Medium:** VID-14 (según C11), 57, 58, 26, 27, 66, 74, 76, 83, 90, 92.
4. **Could / Low:** VID-24, 29, 37.
5. **Must del alcance v2.0 (después del MVP):** VID-93, 94, 95, 96 (CLAUDE.md los declara obligatorios, por hitos H5–H7).

### Ruta crítica
`VID-85 (base jurídica) → VID-22 (consentimiento) → VID-23 (enrolamiento) → VID-25 (identificación en aula) → VID-28 (sesión con asistencia) → VID-82 (panel del instructor)`
en paralelo con `VID-64 (matrícula) → VID-21 (fichas) → VID-28` y `VID-77 (proveedor facial) + VID-87 (retención) + VID-88 (amenazas) → VID-80 (servicio biométrico) → VID-81 (gateway edge)`, y `VID-78 (hardware) → VID-81`.
Bloqueos externos: decisión C11, referencia jurídica (ADR-0003), regla RN-11, proveedor SMTP, compra de cámaras.

## 8. Plan de sprints (dos semanas)

| Sprint | Id | Fechas | Objetivo | Issues |
|---|---|---|---|---|
| VID Sprint 1 | 3 | cerrado | US-101 autenticación | (histórico, sin modificar) |
| **VID Sprint 2** (activo) | 36 | 2026-12-05 → 2026-12-19 (sin cambios) | Cerrar identidad base: fusionar PR #1/#2, avanzar VID-57, 58 y VID-84, terminar DOC-03/04/05/07/09 | VID-2..8, 14→movida a S3, 15, 40, 41, 42, 44, 46, 52, 53, 54, 55, 56, 57, 58, **84** |
| VID Sprint 3 – Identidad completa y decisiones habilitantes | 37 | sin fechas | MFA (si C11) + spikes/ADR habilitantes | VID-14, 64, 68, 77, 78, 83, 85, 87 + ceremonias 100–102 |
| VID Sprint 4 – Core académico | 38 | sin fechas | Autorregistro, fichas, altas, perfil, amenazas v1, DPIA | VID-18, 21, 65, 66, 86, 88 + ceremonias 103–105 |
| VID Sprint 5 – Validación, permisos y consentimiento | 39 | sin fechas | Validación instructor, roles, consentimiento, sesiones de formación, objetivos de precisión | VID-16, 19, 22, 67, 69, 79 + ceremonias 106–108 |

El Sprint 2 incluye además sus ceremonias VID-97..99. Las ceremonias se crearon sin responsable ni fechas y en *Tareas por hacer*: el equipo asigna Scrum Master y registra el acta antes de cerrarlas.

Las fechas de los Sprints 3–5 se dejaron vacías a propósito: no hay velocidad medida. **Capacidad preliminar:** ~20–25 SP por sprint para un equipo de 4 personas a tiempo parcial; se recalibra con la velocidad real del Sprint 2.
Siguientes sprints sugeridos (aún no creados): **S6** VID-23, 26, 30, 70, 80 · **S7** VID-25, 28, 81, 82 (piloto en SOMBRA) · **S8** VID-31, 32, 33, 72, 73, 75 · **S9** VID-34, 35, 36, 71, 74, 76, 89, 92.

## 9. Roadmap de releases

| Release (etiqueta) | Versión propuesta | Contenido | Hito plan.md |
|---|---|---|---|
| `release-0.1` | v0.1.0 | Login, sesión, logout, RBAC base, auditoría, CI | H0–H1 |
| `release-0.2` | v0.2.0 | Recuperación de contraseña, sesiones, MFA, pruebas de seguridad, OIDC (spike), VID-84 | H1 |
| `release-0.3` | v0.3.0 | Autorregistro, perfil, fichas, altas, validación | H2 |
| `release-0.4` | v0.4.0 | Consentimiento, enrolamiento, servicio biométrico, edge, sesiones y estados, panel instructor (modo SOMBRA) | H3–H4 |
| `release-0.5` | v0.5.0 | Justificaciones, apelaciones, reportes, alertas, bandeja | H4 |
| `release-0.9` | v0.9.0 | Staging, e2e, rate limit, endurecimiento | pre-MVP |
| (v1.0.0) | v1.0.0 | MVP en producción con métricas medidas en aula | Entrega A |
| `release-1.1` | v1.1.0 | PWA, push, SARA | H5–H6 |
| `release-1.2` | v1.2.0 | Centro de mando y zonas restringidas | H7 |

No se pudieron crear *Versions* en Jira (ver §15); las etiquetas permiten migrarlas en un solo paso cuando un administrador las cree.

## 10. Matriz de trazabilidad

| Requisito | Épica | Historia | Código | Prueba | Evidencia | Release |
|---|---|---|---|---|---|---|
| RF-01 login | VID-1 | VID-2 | `apps/api/src/sara/identity` | integración login/throttle/enumeración | PR #1 | 0.1 |
| RF-03 logout | VID-1 | VID-15 | `identity` (revocación de sesión) | prueba de cookie conservada → 401 | PR #1 | 0.1 |
| Recuperación | VID-1 | VID-56 | `identity/application/password_reset.py` | integración + E2E local Mailpit | PR #2 | 0.2 |
| RF-02/06 roles | VID-1 | VID-16 | `shared/authz` (parcial) | revocación inmediata | PR #1 | 0.2 |
| RF-07 MFA | VID-1 | VID-14 | — | — | — | 0.2 |
| RF-04 altas / autorregistro | VID-9 | VID-18, VID-65 | — | — | — | 0.3 |
| RF-24 fichas | VID-9 | VID-21 | — | — | — | 0.3 |
| RF-25 consentimiento | VID-9 | VID-22 | — | — | — | 0.4 |
| RF-09 enrolamiento | VID-10 | VID-23 | — | — | — | 0.4 |
| RF-10 identificación aula | VID-59 | VID-25 | — | — | — | 0.4 |
| RF-21 sesión con asistencia | VID-59 | VID-28, VID-69, VID-70 | — | — | — | 0.4 |
| RF-15 manual / excusas | VID-11 | VID-30, VID-31, VID-82 | — | — | — | 0.4–0.5 |
| RF-16/17 inasistencia y alertas | VID-12 | VID-33, VID-34 | — | — | — | 0.5 |
| RF-20 auditoría | VID-1 | VID-17 | `shared/audit` (base) | cadena de hash | PR #1 | 0.5 |

Las columnas vacías indican que no existe implementación todavía; no se completaron con supuestos.

## 11. Riesgos

| Riesgo | Prob. | Impacto | Mitigación | Issue |
|---|---|---|---|---|
| Falta referencia documental de la base jurídica | Media | Alto (bloquea biometría) | Archivar documento | VID-85 |
| Precisión del reconocimiento en aula desconocida | Alta | Alto | Operar en SOMBRA y medir FAR/FRR/FTA antes de subir de modo | VID-79, VID-27 |
| Hardware de cámaras no decidido | Media | Alto | Spike con prueba en aula | VID-78 |
| Fuente de matrícula no definida | Media | Alto | Spike ADR-0004 | VID-64 |
| Regla de inasistencias (RN-11) sin validar | Media | Medio | Parámetro configurable + spike | VID-73 |
| Velocidad del equipo desconocida | Alta | Medio | Recalibrar al cerrar Sprint 2 | — |
| Repositorio en carpeta sincronizada con iCloud | Media | Medio (rompe `.venv`) | Mover fuera de iCloud | — |
| Sin integración GitHub–Jira | Alta | Bajo | Instalar app (admin) | VID-91 |

## 12. Deuda técnica

| Deuda | Issue |
|---|---|
| Login 500 sin Redis (debe ser 503 + Retry-After) | VID-84 |
| Sin rate limit global en el borde | VID-90 |
| Sin Row-Level Security en PostgreSQL (segunda barrera multi-organización) | proponer issue en M2 |
| Criterios heredados de JWT/MySQL en VID-2..8 | documentado; no requiere código |
| Etiquetas heredadas inconsistentes | §16 |

## 13. Automatizaciones propuestas (no ejecutadas)

Requieren *Automation for Jira* configurada por un administrador. Ninguna cierra issues por sí sola.

1. **PR abierto → Code Review:** cuando un PR que menciona `VID-n` se abre, mover a *Code Review* (requiere el estado nuevo, §14).
2. **PR fusionado → Ready for QA** (no a Done): el paso a Done lo hace una persona tras verificar la DoD.
3. **Error creado con etiqueta `security` o `biometric-data` → prioridad Highest** y comentario recordando la revisión de seguridad.
4. **Issue en *En curso* sin actualizar 7 días → comentario recordatorio** al responsable.
5. **Subtareas terminadas → comentario en la historia padre** (sin transición automática).
6. **Issue con `requiere-alineacion-spec` → bloquear paso a *Ready for Development*** (condición de transición).

## 14. Flujo de trabajo propuesto (requiere administrador)

`Backlog → Ready for Development → In Progress → Code Review → Ready for QA → In Testing → Ready for Release → Done`

| Transición | Condición |
|---|---|
| → Ready for Development | Cumple DoR (§17); sin `requiere-alineacion-spec` |
| → Code Review | Rama `feature/VID-n-…` y PR abierto |
| → Ready for QA | PR aprobado y CI verde |
| → Ready for Release | Pruebas de aceptación superadas; revisión de seguridad si aplica |
| → Done | Fusionado en `main`; DoD completa; evidencia enlazada |

Mapeo con el flujo actual: *Tareas por hacer* = Backlog/Ready, *En curso* = In Progress/Code Review, *QA/Testing* = Ready for QA/In Testing, *Finalizada* = Done.

## 15. Cambios no ejecutables con los permisos actuales

| Cambio | Motivo | Quién |
|---|---|---|
| Crear *Versions* v0.1.0…v1.2.0 | `manageJiraProjectVersion` responde 404 por falta de permiso de administración del proyecto | Admin del proyecto; luego asignar `fixVersions` por etiqueta `release-x.y` |
| Crear componentes (Frontend, Backend, Database, AI, Facial Recognition, Authentication, Attendance, Security, UX/UI, QA, DevOps, Documentation) | Requiere admin del proyecto | Admin |
| Nuevos estados de flujo (§14) | Requiere admin del esquema de flujo | Admin |
| Filtros guardados y dashboard | La integración disponible no permite crear filtros ni dashboards | Cualquier usuario desde la UI, con las JQL de §18 |
| Automatizaciones (§13) | Requiere Automation for Jira | Admin |
| Instalar *GitHub for Jira* | Requiere admin de Jira y de GitHub | Admin (VID-91) |
| Story Points en Tareas, Spikes y Errores | El campo solo está en la pantalla de *Historia* | Admin: añadir el campo a esas pantallas |
| Fechas de los Sprints 3–5 | No se inventan fechas | Scrum Master en la planning |

## 16. Recomendaciones

1. Fusionar PR #1 y #2 tras revisión humana y CI verde; luego pasar VID-2..8, 15, 55 y 56 a *Finalizada*.
2. Responder las decisiones pendientes: **C11** (MFA para instructores), **referencia de ADR-0003**, **RN-11**, **SMTP de producción**.
3. ~~Aprobar las cinco alineaciones pendientes~~ — aprobadas y aplicadas el 2026-12-05 (VID-14, 16, 18, 31, 35).
4. Registrar las ceremonias del Sprint 1 (VID-52..54) con su evidencia real o cerrarlas como "No realizado"; para próximos sprints usar actas en Confluence/`docs/` en lugar de tareas.
5. Unificar etiquetas: `seguridad`→`security`, `documentacion`→`documentation`, `datos-personales`→`biometric-data`/`privacy`, `Riesgo-Alto`→`critical`. Hacerlo de forma masiva solo con aprobación.
6. Asignar responsables a los 35 issues sin asignar durante la planning del Sprint 3 (no se asignaron para no inventar responsables).
7. Mover el repositorio fuera de iCloud.

## 17. Definition of Ready y Definition of Done

**DoR:** historia con *Como/Quiero/Para*; escenarios Gherkin de éxito, alternativo y error; dependencias resueltas o planificadas; spec relevante identificada; impacto de seguridad/privacidad evaluado; estimada; sin `requiere-alineacion-spec`; cabe en un sprint.

**DoD (spec 08 + proyecto):** criterios de aceptación cubiertos; pruebas automatizadas verificables en CI; logs sin PII, tokens ni biometría; métricas; migraciones reversibles; riesgos tratados; revisión de privacidad y seguridad; documentación y modelo de amenazas actualizados; sin datos reales en fixtures; PR revisado y fusionado; evidencia enlazada en Jira.

## 18. Filtros JQL recomendados y dashboard

| Filtro | JQL |
|---|---|
| MVP pendiente | `project = VID AND labels = mvp AND statusCategory != Done ORDER BY priority DESC` |
| Errores abiertos | `project = VID AND issuetype = Error AND statusCategory != Done` |
| Deuda técnica | `project = VID AND labels = technical-debt AND statusCategory != Done` |
| Seguridad y biometría | `project = VID AND labels in (security, biometric-data) AND statusCategory != Done` |
| En QA | `project = VID AND status = "QA/Testing"` |
| Sin responsable | `project = VID AND assignee is EMPTY AND issuetype != Epic AND statusCategory != Done` |
| Bloqueados | `project = VID AND issueLinkType = "is blocked by" AND statusCategory != Done` |
| Release 0.4 | `project = VID AND labels = release-0.4 ORDER BY priority DESC` |
| Sprint activo | `project = VID AND sprint in openSprints()` |
| Requiere alineación | `project = VID AND labels = requiere-alineacion-spec` |
| Estancados | `project = VID AND status = "En curso" AND updated <= -7d` |
| Spikes abiertos | `project = VID AND issuetype = Spike AND statusCategory != Done` |

**Dashboard sugerido "VisionID — Salud del proyecto":** Sprint burndown (tablero 2) · Gráfico circular por estado (filtro *MVP pendiente*) · Lista *Bloqueados* · Lista *Seguridad y biometría* · Lista *Requiere alineación* · Created vs Resolved (30 días) · Carga por responsable.

## 19. Convención de nombres de los issues (aplicada el 2026-12-05)

Todos los títulos siguen el formato **`CÓDIGO · Verbo en infinitivo + objeto`**, para que el tablero se lea como una lista ordenada y cada issue se identifique por su tipo de un vistazo.

| Prefijo | Tipo de issue | Ejemplo |
|---|---|---|
| `HU-nn` | Historia de usuario | `HU-05 · Registrar altas institucionales` |
| `SUB-nn` | Subtarea de una historia | `SUB-01 · Implementar el controlador de autenticación (backend)` |
| `TEC-nn` | Tarea técnica / infraestructura | `TEC-05 · Configurar staging con despliegue desde CI` |
| `QA-nn` | Tarea de pruebas | `QA-01 · Ejecutar pruebas de seguridad de identidad` |
| `SEG-nn` | Tarea de seguridad y privacidad | `SEG-02 · Elaborar la evaluación de impacto (DPIA) biométrica` |
| `SPIKE` | Investigación acotada (con su ADR) | `SPIKE · ADR-0004 Definir la fuente de verdad de la matrícula` |
| `BUG-nn` | Error | `BUG-01 · Login responde 500 cuando Redis no está disponible` |
| `DOC-nn` | Tarea documental (épica VID-13) | `DOC-03 · Elaborar anexos de técnicas e instrumentos de investigación` |
| `SCRUM` | Ceremonia (épica VID-50) | `SCRUM · Sprint Planning – Sprint 3` |
| `Mn` / `DOC` / `QA` / `SEG` / `SCRUM` | Épicas | `M6 · Cámaras de aula y check-in pasivo` |

**Reglas:**
- `HU-01..HU-25` conservan la numeración del catálogo académico de Jira (RF/CU). Las historias nuevas continúan la serie: `HU-26..HU-42` (VID-56, 57, 65..76, 82, 93..96). La clave `VID-n` sigue siendo el identificador único (§1 de `trazabilidad-jira-specs.md`).
- Cada sprint tiene tres ceremonias (`Sprint Planning`, `Dailies`, `Sprint Review y Retrospectiva`) y sus historias se relacionan con sus tareas mediante enlaces *Relates* (dependencias de orden: *Blocks*).
- Renombrar no cambia la clave, el historial ni los enlaces.

## 20. Convenciones GitHub ↔ Jira

- Ramas: `feature/VID-n-descripcion-corta`, `fix/VID-n-…`, `docs/VID-n-…`.
- Commits: `tipo(scope): descripción (VID-n)` (convención ya usada en el repo).
- PR: título con `VID-n`; descripción con criterios cubiertos y evidencia de pruebas.
- Cada PR se enlaza en el issue (hecho para VID-55 → PR #1 y VID-56 → PR #2).

## 21. Enlaces

- Tablero: https://douglasriosvalencia.atlassian.net/jira/software/c/projects/VID/boards/2
- PR #1: https://github.com/Yehiron/VisionID/pull/1 · PR #2: https://github.com/Yehiron/VisionID/pull/2
- Trazabilidad Jira ↔ specs: `docs/backlog/trazabilidad-jira-specs.md`
- Modelo de amenazas: `docs/threat-model/v0-identidad-y-plataforma.md`
- Cierre técnico de autenticación: `docs/reportes/2026-12-05-cierre-tecnico-autenticacion.md`

## Anexo — Registro de cambios ejecutados en Jira (2026-12-05)

- **Creados:** VID-63 (épica) y VID-64..96 (33 issues).
- **Editados:** VID-51 (renombrada y descrita); etiquetas `mvp`/`release-x.y`/temáticas en VID-2..8, 14..37, 55..58 (conservando las existentes); story points en 14 historias.
- **Comentarios:** alineación en VID-14, 16, 18, 31, 35; evidencia parcial en VID-16 y VID-17.
- **Alineaciones aprobadas:** descripciones de VID-14, 16, 18, 31 y 35 reescritas conservando la trazabilidad RF/CU/RN; títulos renombrados en VID-14, 18 y 31; etiqueta `requiere-alineacion-spec` sustituida por `alineada-contratos`.
- **Enlaces:** 43 dependencias *Blocks*; 2 enlaces web a PR.
- **Sprints:** objetivo del Sprint 2 actualizado (nombre y fechas intactos); VID-84 añadido; Sprints 3, 4 y 5 creados sin fechas; VID-14 pasó del backlog del Sprint 2 al Sprint 3.
- **Organización por sprint (segunda pasada):** todos los issues renombrados al formato `CÓDIGO · Verbo` (§19); épicas transversales renombradas (`DOC`, `SCRUM`, `QA`, `SEG`; VID-61 acortada); 12 ceremonias creadas (VID-97..108) en los Sprints 2–5; 21 enlaces *Relates* entre historias y sus tareas, spikes y pruebas (p. ej. VID-2 ↔ 7, 8, 55, 58, 84; VID-56/57 ↔ 58; VID-65 ↔ 18, 66, 67).
- **No se borró** ningún issue, comentario ni historial, ni se movió ningún issue a *Finalizada*.
