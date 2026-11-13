# SARA — Diagnóstico inicial, arquitectura propuesta y Sprint 1

**Versión:** 0.2 · **Fecha:** 2026-10-09 · **Base documental:** paquete v2.3 (CLAUDE.md, plan.md, specs 01–14, 12 skills)

## Registro de decisiones del 2026-10-09
| Tema | Decisión |
|---|---|
| Arquitectura (§3) | **Aprobada** |
| C1 — 1:N en aula | **Aprobado**: conjunto cerrado por ficha durante la sesión. Specs 01, 06 y 14 actualizadas |
| C6 / Puerta 0 | Base jurídica para mayores y menores **aprobada** por el responsable del proyecto; la biometría nunca bloquea. Falta archivar la referencia documental |
| Check-in | **Pasivo**: el aprendiz no se acerca a ninguna cámara. Modos SOMBRA → ASISTIDO → AUTOMÁTICO. Contingencia: el instructor; 1:1 opcional. Revisado en todos los documentos |
| C12 — SARA | Disponible para **todos los roles** con su alcance (spec 11) |
| CI | **GitHub Actions** |
| Cámaras | Recomendación en `docs/research/01-camaras-aula.md` |
| Sprint 1 (§7) | **Aprobado** 2026-11-12 |
| C2 — ADR | **Aplicada** 2026-11-12: registro único en `docs/adr/README.md` |
| Workers | **Celery** (ADR-0018) |
| Pendientes | C3–C5, C7–C11 |

> **Convención de este documento**
> - **[APROBADO]** — requisito o decisión que ya consta en la documentación del paquete (plan.md / specs / CLAUDE.md).
> - **[PROPUESTA]** — decisión técnica que propongo; requiere tu aprobación.
> - **[PENDIENTE]** — decisión que no me corresponde tomar (institucional, jurídica, de hardware o de negocio).
>
> **Lo que NO se ha hecho:** no se ha escrito código, no se ha ejecutado ninguna prueba, no se ha probado ningún hardware ni cámara, no se ha validado ninguna condición institucional ni jurídica. Las cifras de resolución facial de la sección 8 son **estimaciones teóricas** que deben medirse en campo.

---

## 1. Diagnóstico del repositorio

### 1.1 Qué existe
| Elemento | Estado | Reutilizable |
|---|---|---|
| `CLAUDE.md` | Contratos innegociables y forma de trabajo. | Sí, como regla del equipo. Requiere ajustes menores (ver §2). |
| `plan.md` v2.2 | Plan estratégico, alcance A–E, hitos H0–H7, sprints 0–6, riesgos. | Sí. Tres esquemas de planificación superpuestos que conviene unificar (§2.2). |
| `specs/01–14` | Producto, HU, estados, arquitectura, datos/API, biometría, seguridad, pruebas, ADR, cámaras, PWA/SARA, ciclo de vida, patrones, cámara 360°. | Sí. Son la fuente de requisitos. Hay contradicciones (§2.1). |
| `.claude/skills/*` (12) | arquitectura, backend, frontend, identidad-sso, product-owner, pwa-comunicaciones, reconocimiento-facial, sara-voz, seguridad-privacidad, testing-qa, zonas-alertas, camaras-edge. | Sí. Cinco de ellas (identidad-sso, pwa, sara-voz, zonas, cámaras) comparten un texto genérico y apuntan a specs 10–12 aunque no siempre sean las pertinentes (p. ej. identidad-sso debería leer 07 y 12, no 10). |
| `README.md` | Instrucciones de uso del paquete. | Parcial. |

### 1.2 Qué falta
- **Código:** no existe ninguna línea de código de aplicación, infraestructura, CI ni pruebas.
- **Control de versiones:** la carpeta no es un repositorio git.
- **ADRs formales:** sólo hay una lista de decisiones pendientes; no hay plantilla ni registros.
- **Threat model**, contrato OpenAPI, diccionario de datos, catálogo de permisos, política de retención y matriz de trazabilidad HU → prueba.
- **Inventario de hardware** (cámaras, red, edge) y levantamiento de aulas.
- **Fuente oficial de matrícula** y su formato (ADR-002/015).

### 1.3 Nota operativa
El ZIP se descomprimió en `/Users/juan/Documents/VisionID` (estaba vacío). Este documento se añadió en `docs/`.

---

## 2. Revisión de requisitos

### 2.1 Contradicciones detectadas

| # | Contradicción | Dónde | Propuesta de resolución |
|---|---|---|---|
| C1 | **1:N en aula.** Spec 01 excluye "identificación 1:N" y "vigilancia facial pasiva"; spec 06 dice explícitamente "**No** 1:N de salón". Spec 14, plan §17 y CLAUDE.md v2.2 establecen la cámara 360° de aula como modalidad objetivo con un piloto 1:N. | 01, 06 vs 14, plan §17 | **[PROPUESTA]** Spec 14 prevalece para el aula (es posterior). Actualizar 01 y 06: "1:N excluido en CCTV y vigilancia; en aula sólo como piloto de investigación de **conjunto cerrado acotado a la ficha de la sesión**, desactivado por defecto". Registrarlo como ADR. |
| C2 | **Numeración de ADR duplicada.** Spec 09 define ADR-011 = cámara 360° y ADR-012 = viabilidad 1:N; spec 13 define ADR-011 = proveedor/liveness, ADR-012 = retención biométrica, ADR-013…017. | 09 vs 13 | **[PROPUESTA]** Un único registro `docs/adr/` con numeración secuencial; tabla de equivalencias en §2.4. |
| C3 | **Modalidad de check-in.** HU-09 (P0) y spec 06 describen el check-in por selfie 1:1 como el flujo; CLAUDE.md prohíbe sustituir la 360° por selfie como modalidad final. ADR-004 aún plantea "móvil vs quiosco". | 02, 06, 09 vs CLAUDE.md, 14 | **[PROPUESTA]** 1:1+PAD = **contingencia y línea base verificable**; 360° = objetivo. Cerrar ADR-004 en ese sentido y reescribir HU-09 como contingencia. |
| C4 | **Orden de dependencias.** Sprint 3 (biometría y check-in) va antes de Sprint 4 (sesiones). Un check-in necesita una sesión activa. | plan §7 | **[PROPUESTA]** Sesiones y asistencia manual antes que biometría (§6). |
| C5 | **Tres esquemas de planificación** (Sprints 0–6, Hitos H0–H7, Entregas A–E) sin mapeo. La cámara de aula aparece en Sprint 3 (MVP) y también en H6 ("sólo visualización"). | plan §4, §7, §13 | **[PROPUESTA]** Un solo roadmap de hitos M0–M12 con equivalencias (§6). |
| C6 | **Registro bloqueado por biometría.** El flujo de registro (spec 03-A) exige `ENROLAMIENTO_PENDIENTE` antes de `ACTIVO`, pero se exige "alternativa no biométrica" (CLAUDE.md, 06). Además, en Colombia no puede condicionarse una actividad a que el titular entregue datos sensibles (Decreto 1377/2013, art. 6 — **a confirmar por jurídica**). | 03 vs CLAUDE.md, 06 | **[PROPUESTA]** El enrolamiento biométrico es un estado **paralelo** (`biometric_status`), no un paso obligatorio para `ACTIVO`. Aclarar el lenguaje: "el reconocimiento facial es una capacidad obligatoria **del producto**; su uso es voluntario para el titular". |
| C7 | **Estados de matrícula.** Spec 12 incluye `EN_SEGUIMIENTO` como estado. Seguimiento es una condición ortogonal (alguien puede estar ACTIVO y en seguimiento). La "suspensión" se menciona pero no es estado. | 12, 13 | **[PROPUESTA]** Máquina de matrícula: `ACTIVO, APLAZADO, RETIRADO, FINALIZADO, ARCHIVADO` (+`SUSPENDIDO` si la institución lo confirma). "Seguimiento" pasa a ser un **caso** del contexto `Cases`. |
| C8 | **Roles incompletos.** La matriz de permisos (07) sólo tiene 4 roles; plan y spec 10 añaden **Vigilancia**, **Portería** y **Director de grupo**. | 07 vs 10, 12, plan §11 | **[PROPUESTA]** Ampliar la matriz y modelar "director de grupo" como **alcance** sobre fichas, no como rol global. |
| C9 | **Multi-organización.** Spec 12 exige ABAC por `organization_id` y `site_id`; spec 05 no tiene estas columnas. El objetivo comercial requiere multi-tenancy. | 05 vs 12 | **[PROPUESTA]** `organization_id` en todas las tablas de negocio desde la primera migración. |
| C10 | **`face_checkin_attempts.user_id`** supone identidad declarada (1:1). En 1:N la identidad es el *resultado*, no la entrada. | 05 vs 14 | **[PROPUESTA]** Tablas separadas: `checkin_attempts` (1:1) y `session_observations` / `identification_candidates` (piloto 360°), en el esquema aislado. |
| C11 | **MFA.** El usuario pide "MFA para privilegiados"; plan §11 lo exige a superadmin, coordinación y vigilancia; no se menciona a instructores, que ven datos de aprendices (posiblemente menores). | plan §11, 07 | **[PENDIENTE]** ¿MFA obligatorio u opcional para instructores? Recomiendo obligatorio cuando se habiliten exportaciones. |
| C12 | **SARA.** La solicitud habla de "SARA asistente con voz"; spec 11 lo limita al superadmin. | 11 vs solicitud | **[PENDIENTE]** ¿Otros roles? Recomiendo: superadmin en fase C; otros roles sólo texto y sólo lectura, más adelante. |

### 2.2 Vacíos (requisitos incompletos)
1. **Fuente y formato de matrícula** (CSV de SOFIA Plus, API, carga manual). Sin esto el autorregistro "validado contra matrícula" no puede implementarse de forma real; se construirá con un puerto `EnrollmentRosterSource` y un adaptador de importación CSV.
2. **"Prueba adicional de titularidad"** (spec 12): no se define (¿OTP a correo institucional? ¿código entregado por el instructor? ¿validación presencial?).
3. **Dominio de Google:** ¿los aprendices tienen cuenta Google institucional? Si no, OIDC sólo sirve para personal o para cuentas personales vinculadas. Afecta al claim `hd`.
4. **Reglas de tardanza, descansos y salidas:** umbrales, tolerancias, "horas computables", qué cuenta como ausencia parcial.
5. **Umbral de inasistencias** (sesiones, horas o porcentaje; por trimestre o por competencia).
6. **Menores de edad:** existencia, proporción, y procedimiento de autorización del representante.
7. **Política de retención** concreta por tipo de dato (fotos de enrolamiento, plantillas, adjuntos, vídeo, auditoría).
8. **RTO/RPO y disponibilidad** objetivo; dónde se aloja (nube, servidores SENA, VPS).
9. **Ubicación del procesamiento biométrico** (en el edge del aula vs. servidor central). Determina la topología del piloto 360°.
10. **Proveedor de PAD/liveness**, **modelo facial** y su licencia comercial.
11. **Proveedor LLM y STT** para SARA, y residencia de datos.
12. **Contrato SMS/llamada** para escalamiento.
13. **Criterios cuantitativos de aceptación** del piloto 360° (FAR, FRR, FTA, latencia, cobertura por sector).
14. **Evaluaciones trimestrales de instructores** (HU-24): quién ve resultados, anonimato.

### 2.3 Decisiones pendientes que bloquean hitos concretos
| Decisión | Bloquea | Quién decide |
|---|---|---|
| Responsable del tratamiento, base jurídica, DPIA, menores (Puerta 0) | Uso de **rostros reales** (M5 con datos reales, M8–M9) | SENA / jurídica |
| Fuente de matrícula | M3 con datos reales | Coordinación / TI SENA |
| Infraestructura de despliegue | Staging/producción (no el desarrollo) | Tú / TI |
| Hardware 360° y edge | M8 | Tú / TI + levantamiento de aula |
| Proveedor PAD/modelo | M5 en producción (no el diseño ni el mock) | Equipo técnico + jurídica |
| Autorización específica 1:N en aula | M9 | SENA / jurídica |

Ninguna bloquea el **Sprint 1**.

### 2.4 Coherencia transversal (verificación solicitada)
- **Arquitectura ↔ biometría:** coherente en aislar el servicio biométrico; falta definir dónde corre el 1:N del piloto (sólo puede correr donde están las plantillas → dentro del servicio biométrico, en módulo aislado).
- **Seguridad ↔ funcionalidades:** coherente en deny-by-default; faltan roles (C8) y multi-tenant (C9).
- **Biometría ↔ criterios de aceptación:** HU-09 contradice spec 14 (C3); spec 08 ya incluye las pruebas 360°.
- **Equivalencia de ADR propuesta:**

| Nuevo | Tema | Origen |
|---|---|---|
| ADR-0001 | Monolito modular + hexagonal + servicios segregados (biometría, edge) | 04, 13 |
| ADR-0002 | Sesión por cookie (BFF) vs. JWT en navegador | nuevo |
| ADR-0003 | Responsable del tratamiento, base jurídica, DPIA, menores | 09/ADR-001 |
| ADR-0004 | Fuente de verdad de matrícula | 09/ADR-002, 13/ADR-015 |
| ADR-0005 | Prueba de identidad para el enrolamiento | 09/ADR-003 |
| ADR-0006 | Modalidad de captura: 360° objetivo, 1:1 contingencia | 09/ADR-004, 14 |
| ADR-0007 | Reglas de tardanza/descansos/salidas (Strategy) | 09/ADR-005 |
| ADR-0008 | Justificaciones y apelaciones | 09/ADR-006 |
| ADR-0009 | Umbrales de alertas | 09/ADR-007 |
| ADR-0010 | Retención biométrica y ubicación de infraestructura | 09/ADR-008, 13/ADR-012 |
| ADR-0011 | Disponibilidad, RTO/RPO, offline | 09/ADR-009, 13/ADR-014 |
| ADR-0012 | Proveedor facial y PAD | 13/ADR-011 |
| ADR-0013 | Hardware 360° y edge | 09/ADR-011, 13/ADR-013 |
| ADR-0014 | Piloto 1:N en aula | 09/ADR-012 |
| ADR-0015 | Google OIDC institucional | 13/ADR-016 |
| ADR-0016 | Escalamiento SMS/llamada | 13/ADR-017 |
| ADR-0017 | Alcance SARA (voz/LLM) y cámaras en panel | 09/ADR-010 |

---

## 3. Arquitectura propuesta

### 3.1 Vista de componentes **[PROPUESTA sobre stack APROBADO]**

```mermaid
flowchart LR
  subgraph Cliente
    W[apps/web<br/>React+TS+Vite PWA]
  end
  subgraph DMZ
    RP[Reverse proxy TLS<br/>Caddy/Traefik]
  end
  subgraph Núcleo["Red de aplicación"]
    API[apps/api<br/>FastAPI monolito modular]
    WK[worker + scheduler<br/>mismo código, otro entrypoint]
    OR[outbox relay]
    PG[(PostgreSQL 16<br/>esquemas por contexto)]
    RD[(Redis<br/>broker · rate limit · locks)]
    OB[(Objetos S3 privado<br/>MinIO en dev)]
    AV[Antivirus ClamAV]
  end
  subgraph Biometría["Zona biométrica (red aislada)"]
    BIO[services/biometric<br/>enrol · PAD · 1:1 · revocación]
    PIL[módulo piloto 1:N<br/>feature flag OFF]
    BDB[(DB biométrica<br/>plantillas cifradas)]
    KMS[[KMS / secret manager]]
  end
  subgraph Edge["Sede / aula (LAN segmentada)"]
    CAM[Cámara 360° IP<br/>RTSP/ONVIF]
    CAM2[Cámara zona]
    VE[services/video-edge<br/>ingesta · salud · dewarp · detección persona · calidad facial]
    MTX[proxy de vídeo<br/>WebRTC/HLS con token]
  end
  W -->|HTTPS cookie+CSRF| RP --> API
  API --> PG & RD & OB
  OB --> AV
  API -->|mTLS, API interna| BIO
  BIO --> BDB
  BIO --> KMS
  PIL -.-> BDB
  API --> OR --> RD --> WK
  WK -->|SSE · Web Push| W
  CAM & CAM2 -->|RTSP sólo LAN| VE
  VE -->|eventos salientes mTLS<br/>sin vídeo| API
  VE -.->|sólo piloto autorizado| PIL
  MTX -->|stream con token corto| RP
```

### 3.2 Decisiones clave
| Tema | Decisión | Estado |
|---|---|---|
| Estilo | Monolito modular en `apps/api`, bounded contexts de spec 13 como paquetes; hexagonal **dentro** de cada contexto crítico (Identity, Attendance, Biometrics gateway, Cameras). Contextos simples (Communications) con capas ligeras. | APROBADO (estilo) / PROPUESTA (alcance) |
| Servicios separados | Sólo **dos**: `services/biometric` (aislamiento de dato sensible) y `services/video-edge` (corre físicamente en la sede). Workers = mismo código que la API. | PROPUESTA |
| Autenticación en navegador | **BFF con sesión en servidor** (cookie `__Host-` HttpOnly, Secure, SameSite=Lax) + token CSRF + verificación de `Origin`. Nada de JWT/refresh tokens en `localStorage`. OIDC Authorization Code + PKCE resuelto en el backend. | PROPUESTA (ADR-0002) |
| Autorización | Motor de políticas propio en `shared/authz`: RBAC (rol → permisos) + ABAC (alcance: organización, sede, ficha, sesión, finalidad). Toda consulta de repositorio recibe un `Scope`; deny-by-default. Defensa en profundidad: **Row-Level Security de PostgreSQL por `organization_id`** desde M2. | PROPUESTA |
| Persistencia | SQLAlchemy 2 (mapeo imperativo o modelos separados de entidades de dominio), Alembic, Unit of Work por caso de uso, un esquema PostgreSQL por contexto (`identity`, `academic`, `attendance`…). | APROBADO + PROPUESTA |
| Eventos | Domain events → tabla `outbox` en la misma transacción → relay (`SELECT … FOR UPDATE SKIP LOCKED`) → cola → consumidores idempotentes (tabla `processed_events`). Reintento con backoff y DLQ. Sin promesa de exactly-once. | APROBADO |
| Workers | **Celery + Redis** con beat para tareas programadas (sesión no iniciada T+15/T+25, cierres, retención). Alternativa más ligera: Dramatiq + APScheduler. | PROPUESTA |
| Tiempo real | **SSE** para bandeja en vivo (unidireccional, más simple tras proxies) + **Web Push VAPID**. WebSocket sólo si SARA lo necesita. | PROPUESTA |
| Asistencia | Event log `attendance_events` (append-only, `idempotency_key` único) + proyección `attendance_current` reconstruible (CQRS ligero). Reglas por **Strategy** (`LatenessPolicy`, `BreakPolicy`, `ComputableTimePolicy`). | APROBADO |
| Estados | Máquinas de estado explícitas, tabladas (transición → permiso requerido → evento emitido), probadas exhaustivamente. | APROBADO |
| Archivos | Subida a zona de cuarentena → antivirus → objeto definitivo; descarga sólo por URL prefirmada de corta vida tras autorizar. | APROBADO |
| Auditoría | Tabla append-only con hash encadenado; rol de BD sin `UPDATE/DELETE`; sin PII sensible ni biometría. | APROBADO + PROPUESTA (hash) |
| Logs | Logging estructurado con **filtro de redacción** obligatorio (tokens, contraseñas, imágenes, embeddings, documentos) y prueba automática que lo verifica. | APROBADO |

### 3.3 Límites de seguridad (trust boundaries)
1. **Internet → proxy:** TLS, cabeceras de seguridad (CSP estricta, HSTS, `frame-ancestors 'none'`), rate limit global.
2. **Proxy → API:** la API sólo escucha en la red interna.
3. **API → biometría:** red aislada, mTLS + token de servicio, la API **nunca** recibe plantillas ni embeddings; recibe `verified | rejected | inconclusive` + código.
4. **Edge → núcleo:** conexión **saliente** desde la sede (no se abren puertos entrantes), mTLS, sólo metadatos/eventos. RTSP nunca sale de la LAN.
5. **Centro de mando ↔ biometría:** **sin conexión**. El contexto `SecurityOperations` no tiene credenciales para el servicio biométrico (aplicado por red y por credenciales, y verificado por prueba de arquitectura).
6. **SARA → datos:** sólo invoca casos de uso de lectura de la API con el `Scope` del usuario; no recibe datos biométricos; no SQL libre.

### 3.4 Biometría y cámara 360° — diseño separado por finalidad
| Capacidad | Tipo | Estado | Efecto en asistencia |
|---|---|---|---|
| Enrolamiento guiado + PAD | Captura activa, consentida | MVP (M5) | Ninguno |
| Check-in 1:1 + PAD (teléfono del aprendiz) | **Verificación** (¿eres quien dices?) | Contingencia opcional, desactivada por defecto (M5) | Registro oficial si `verified` |
| Salud y calidad de vídeo 360° | Sin identidad | M8 | Ninguno; sólo métricas y "sin datos" |
| Detección de personas/conteo en aula | Sin identidad | M8 | Ninguno (sólo indicador) |
| **Check-in pasivo** — identificación 1:N de conjunto cerrado (ficha de la sesión) | **Identificación** | **Modalidad principal** (M8–M9) | Según el modo del ambiente: SOMBRA (ninguno) → ASISTIDO (sugerencia que confirma el instructor) → AUTOMÁTICO (sobre el umbral alto) |
| Identificación 1:N entre cámaras / CCTV | — | **Fuera de alcance** sin autorización y diseño específicos | — |

Pipeline 360° (spec 14): `CameraSourceAdapter → VideoGateway → DewarpingAdapter → DetectionQualityService → SessionObservationEvent → ReviewQueue → AttendanceDecisionService`. El vídeo sólo se procesa mientras la sesión está `INICIADA`; política de no retención por defecto. Una cámara caída o un rostro no visible produce `SIN_DATOS`/revisión, nunca ausencia.

---

## 4. Estructura de carpetas recomendada **[PROPUESTA]**

```text
VisionID/
├── apps/
│   ├── api/
│   │   ├── src/sara/
│   │   │   ├── shared/            # kernel: authz, audit, outbox, uow, clock, ids, errors (RFC 7807), logging+redacción
│   │   │   ├── identity/          # usuarios, credenciales, OIDC, MFA, sesiones, intentos, invitaciones
│   │   │   │   ├── domain/        # entidades, value objects, máquinas de estado, eventos, puertos
│   │   │   │   ├── application/   # casos de uso (commands/queries)
│   │   │   │   ├── infrastructure/# repositorios SQLAlchemy, adaptadores (Google, correo)
│   │   │   │   └── presentation/  # routers FastAPI, schemas Pydantic
│   │   │   ├── academic/          # organización, sedes, programas, fichas, matrícula, asignaciones, ambientes
│   │   │   ├── sessions/          # horarios, sesiones, descansos, salidas
│   │   │   ├── attendance/        # eventos, proyección, políticas (Strategy)
│   │   │   ├── biometrics_gateway/# puerto hacia services/biometric, consentimientos, intentos
│   │   │   ├── cameras/           # registro de cámaras, salud, observaciones de sesión, ReviewQueue
│   │   │   ├── cases/             # justificaciones, apelaciones, seguimiento, correcciones
│   │   │   ├── communications/    # notificaciones, mensajes, push, SSE
│   │   │   ├── alerts/            # reglas, hits, escalamiento
│   │   │   ├── security_ops/      # zonas, incidentes, visitantes (sin acceso a biometría)
│   │   │   ├── reporting/         # consultas agregadas, PDF/CSV
│   │   │   ├── assistant/         # SARA: tools de lectura
│   │   │   ├── main.py            # composition root (DI)
│   │   │   └── worker.py          # entrypoint workers/relay
│   │   ├── migrations/            # Alembic
│   │   └── tests/{unit,integration,contract,security,architecture}
│   └── web/
│       └── src/{app,features/<contexto>,shared/{ui,api,auth,i18n}}
├── services/
│   ├── biometric/                 # servicio aislado (FastAPI interno)
│   └── video-edge/                # gateway de sede
├── packages/contracts/            # OpenAPI generado + cliente TS generado
├── infra/{docker,compose,observability,deploy,ci}
├── docs/{adr,threat-model,runbooks}
├── e2e/                           # Playwright
├── specs/  ·  .claude/skills/  ·  CLAUDE.md  ·  plan.md
```
Reglas verificables (con `import-linter` en CI): `domain` no importa `infrastructure`/`fastapi`/`sqlalchemy`; los contextos sólo se comunican por su `application` público o por eventos; `security_ops` no puede importar `biometrics_gateway`.

---

## 5. Modelo de datos preliminar **[PROPUESTA]**

Convenciones: UUID v7, `organization_id` en toda tabla de negocio, `created_at/updated_at` UTC, `version` para concurrencia optimista, borrado lógico sólo donde la retención lo permita.

```mermaid
erDiagram
  ORGANIZATION ||--o{ SITE : tiene
  ORGANIZATION ||--o{ PROGRAM : ofrece
  SITE ||--o{ ROOM : contiene
  PROGRAM ||--o{ COHORT : "ficha"
  COHORT ||--o{ COHORT_MEMBERSHIP : matricula
  USER ||--o{ COHORT_MEMBERSHIP : "es aprendiz"
  ROSTER_ENTRY }o--|| COHORT : "matrícula oficial importada"
  USER ||--o{ INSTRUCTOR_ASSIGNMENT : "imparte"
  COHORT ||--o{ INSTRUCTOR_ASSIGNMENT : ""
  USER ||--o{ ROLE_GRANT : ""
  ROLE ||--o{ ROLE_GRANT : ""
  ROLE ||--o{ ROLE_PERMISSION : ""
  ROLE_GRANT }o--o| SCOPE : "alcance ABAC"
  COHORT ||--o{ SCHEDULE : ""
  SCHEDULE ||--o{ CLASS_SESSION : genera
  ROOM ||--o{ CLASS_SESSION : ""
  CLASS_SESSION ||--o{ SESSION_BREAK : ""
  CLASS_SESSION ||--o{ EXIT_PERMISSION : ""
  CLASS_SESSION ||--o{ ATTENDANCE_EVENT : ""
  ATTENDANCE_EVENT }o--|| ATTENDANCE_CURRENT : proyecta
  ATTENDANCE_CURRENT ||--o{ EXCUSE : ""
  EXCUSE ||--o{ APPEAL : ""
  EXCUSE ||--o{ EVIDENCE_FILE : ""
  ROOM ||--o{ CAMERA : ""
  CAMERA ||--o{ CAMERA_HEALTH_EVENT : ""
  CLASS_SESSION ||--o{ SESSION_OBSERVATION : ""
  SESSION_OBSERVATION ||--o{ REVIEW_ITEM : ""
```

| Contexto | Tablas |
|---|---|
| **identity** | `users(id, org_id, email, email_verified_at, status, locale)`, `local_credentials(user_id, argon2_hash, password_changed_at)`, `external_identities(user_id, provider, issuer, subject)`, `mfa_factors(user_id, type, secret_enc, confirmed_at)`, `recovery_codes`, `auth_sessions(id_hash, user_id, mfa_level, ip_hash, ua, expires_at, revoked_at)`, `login_attempts(key_hash, kind, count, cooldown_until)`, `password_reset_tokens(token_hash, user_id, expires_at, used_at)`, `invitations(token_hash, role, scope, expires_at, invited_by)` |
| **authz** | `roles`, `permissions`, `role_permissions`, `role_grants(user_id, role_id, scope_type, scope_id, granted_by, expires_at)` — "director de grupo" = grant con scope `cohort` |
| **academic** | `organizations`, `sites`, `programs`, `cohorts(code, program_id, site_id, term, status)`, `roster_entries(cohort_id, document_type, document_hash, document_last4, full_name, source, imported_at)`, `cohort_memberships(user_id, cohort_id, enrollment_state, state_changed_at)`, `enrollment_state_history`, `instructor_assignments(user_id, cohort_id, module, valid_from, valid_to)`, `rooms`, `profiles(user_id, …, completeness_pct, validation_status, validated_by)` |
| **sessions** | `schedules`, `class_sessions(scheduled_start/end, actual_start/end, state, room_id, instructor_id, substitute_id)`, `session_breaks(kind, start, end, scope: group/individual)`, `exit_permissions(learner_id, effective_at, reason, approved_by)` |
| **attendance** | `attendance_events(session_id, learner_id, type, source: manual/1:1/review/correction, actor_id, reason, occurred_at, idempotency_key UNIQUE)`, `attendance_current(session_id, learner_id PK, state, computable_minutes)`, `checkin_attempts(session_id, user_id, outcome, reason_code)` |
| **biometrics_gateway** (núcleo) | `biometric_consents(user_id, version, legal_basis, purpose, captured_at, revoked_at, guardian_ref)`, `biometric_status(user_id, status, enrolled_at, expires_at)` — **sin plantillas** |
| **services/biometric** (BD aparte) | `templates(subject_ref, ciphertext, dek_wrapped, model_version, created_at, expires_at)`, `enrollment_sessions`, `verification_nonces`, `pilot_galleries(session_id, subject_refs, expires_at)` |
| **cameras** | `cameras(room_id, kind, onvif_profile, edge_node_id, status)`, `edge_nodes`, `camera_health_events`, `session_observations(session_id, sector, person_count, face_quality_stats)`, `review_items(session_id, learner_id?, kind, status, non_binding)` |
| **cases** | `excuses`, `evidence_files(object_key, mime, sha256, scan_status, retention_until)`, `appeals`, `corrections`, `follow_up_cases` |
| **alerts / communications** | `alert_rules`, `alert_hits(rule_id, subject, period, UNIQUE)`, `alerts(state, severity, ack_by)`, `notifications`, `push_subscriptions`, `messages`, `message_recipients` |
| **security_ops** | `zones(camera_id, polygon, schedule)`, `zone_incidents`, `visitors`, `access_credentials` |
| **shared** | `audit_events(actor, action, object_type, object_id, scope, at, prev_hash, hash)`, `outbox`, `processed_events`, `idempotency_records` |

Documentos de identidad: hash con pepper (HMAC) para búsqueda + últimos 4 dígitos para UI; el número completo, si se requiere, cifrado a nivel de columna.

---

## 6. Roadmap de implementación **[PROPUESTA]**

Un solo esquema de hitos. Pistas paralelas: **Pista I (institucional)** y **Pista H (hardware)** avanzan sin código.

| Hito | Contenido | Depende de | Equivale a | Puerta |
|---|---|---|---|---|
| **M0** Fundaciones | git, monorepo, Docker Compose, CI, calidad, ADR, threat model v0, logging con redacción, OpenAPI, pruebas de arquitectura | — | Sprint 0 | CI verde |
| **M1** Identidad y acceso | login local Argon2id, sesiones, CSRF, política de intentos, recuperación, MFA TOTP, RBAC+ABAC, auditoría, invitaciones, Google OIDC | M0 | H1, Sprint 1 | Pruebas IDOR, enumeración, fuerza bruta |
| **M2** Directorio académico | organizaciones, sedes, programas, fichas, importación de matrícula (CSV), asignaciones, estados de matrícula, ambientes, RLS | M1 | H2 | Acceso horizontal negativo |
| **M3** Autorregistro y perfil | registro contra matrícula, verificación de correo, titularidad, barra de progreso, validación por instructor | M2 | Sprint 2 | Anti-enumeración, no escalada de rol |
| **M4** Sesiones y asistencia base | horarios, máquina de sesión, inicio/cierre, **llamado de lista manual** (línea base no biométrica), tardanzas (Strategy), descansos, salidas, sesión no iniciada T+15/T+25, outbox | M2 | H2, Sprint 4 | Idempotencia, concurrencia, sin falsas faltas |
| **M5** Servicio biométrico | servicio biométrico, consentimiento, enrolamiento no bloqueante con PAD (adaptador + mock), galerías por sesión, 1:1 de contingencia, ReviewQueue | M3, M4 (Puerta 0 aprobada) | H3, Sprint 3 | Anti-spoof en enrolamiento, sin plantillas expuestas |
| **M6** Seguimiento | justificaciones, adjuntos con antivirus, apelaciones, conteo de inasistencias, alertas, bandeja + SSE, mensajería, reportes PDF/CSV | M4 | H4, Sprints 5–6 | Ausencia original intacta |
| **M7** PWA y push | manifest, service worker, VAPID, ack, escalamiento | M6 | H5 | Payload sin datos privados |
| **M8** Cámaras de aula — base técnica | compra e instalación (entrada + panorámica frontal), ingesta RTSP/ONVIF, salud, benchmark del edge, calidad facial por sector, panel del instructor "sin datos/pendiente" | M4 + hardware (Pista H) | Sprint 3 (parte), H6 | Mediciones documentadas |
| **M9** Check-in pasivo en producción | galería por sesión en el edge, observaciones → lista prellenada, modos SOMBRA → ASISTIDO → AUTOMÁTICO, FAR/FRR/FTA por sector, sesgo | M5, M8 | H3/H6 | Métricas que cumplan ADR-0014 para cada cambio de modo |
| **M10** Centro de mando y zonas | streams con token, zonas, detector de persona, incidentes revisables, visitantes, vigilancia | M7, M8 | H6, Entrega D | "Verificar autorización", nunca "intruso" |
| **M11** SARA (todos los roles) | texto → voz push-to-talk, herramientas por rol con el alcance del usuario, confirmación + MFA en acciones sensibles | M6 | H5, Entrega C | Prompt injection no salta RBAC/ABAC |
| **M12** Robustez y expansión | carga, caídas, multi-sede, multi-organización comercial, DR | todos | H7, Entrega E | RTO/RPO probados |

Paralelismo posible: M4 ∥ M3; M6 ∥ M5; M8 comienza con el levantamiento de aula (Pista H) desde ya.

---

## 7. Sprint 1 detallado (2 semanas) — "Fundaciones + esqueleto seguro"

**Objetivo:** un repositorio reproducible donde un usuario sembrado inicia sesión localmente, consulta `/me`, recibe 403 fuera de su alcance, y toda acción queda auditada sin filtrar secretos; CI verde.
**HU relacionadas:** HU-07 (parcial), HU-22 (parcial), base para HU-01/04. Escenarios spec 08: #2, #7 (parcial).

| # | Tarea | Archivos/módulos | Pruebas | Criterio de aceptación |
|---|---|---|---|---|
| T1 | `git init`, `.gitignore`, `.editorconfig`, pre-commit (ruff, mypy, eslint, prettier, gitleaks) | raíz | gitleaks en CI con secreto de prueba que debe fallar | Ningún secreto en el repo |
| T2 | Esqueleto `apps/api` (uv, Python 3.12, FastAPI, settings Pydantic, composition root) | `apps/api/src/sara/{main,shared}` | unit: carga de settings falla sin secretos obligatorios | `GET /health/live` y `/health/ready` |
| T3 | Esqueleto `apps/web` (Vite, React, TS strict, Router, TanStack Query, Vitest, ESLint) | `apps/web` | Vitest smoke, axe en página de login | Build sin errores de tipos |
| T4 | Docker Compose dev: api, web, postgres 16, redis, minio, mailpit | `infra/compose` | integración: `ready` comprueba DB y Redis | `docker compose up` levanta todo |
| T5 | Kernel compartido: errores RFC 7807, IDs UUIDv7, `Clock` inyectable, Unit of Work, **logging estructurado con redacción** | `shared/` | unit: el filtro elimina `password`, `token`, `authorization`, `image`, `embedding`, `document` | Prueba de redacción obligatoria en CI |
| T6 | Alembic + migración 0001: `organizations`, `users`, `local_credentials`, `roles`, `permissions`, `role_permissions`, `role_grants`, `auth_sessions`, `login_attempts`, `audit_events`, `outbox` | `migrations/` | integración: upgrade → downgrade → upgrade en CI | Migración reversible |
| T7 | Auditoría append-only con hash encadenado; rol de BD sin UPDATE/DELETE | `shared/audit` | integración: UPDATE/DELETE fallan; verificación de cadena detecta manipulación | Evento por login, logout, denegación |
| T8 | Motor de autorización RBAC+ABAC (`Permission`, `Scope`, `Policy`, deny-by-default) + dependencia FastAPI | `shared/authz` | unit: matriz rol×permiso×scope; test que todo endpoint declara permiso (introspección de rutas) | Endpoint sin política → falla CI |
| T9 | Login local: Argon2id, sesión en servidor, cookie `__Host-`, CSRF, logout, rotación de sesión, respuesta neutral | `identity/` | integración + seguridad: credenciales inválidas/usuario inexistente → misma respuesta y tiempo similar; CSRF ausente → 403; cookie con flags correctos | Login/logout/`/me` funcionan |
| T10 | Política de intentos configurable (3 → 60 s; 6 → restricción progresiva), por cuenta+IP, sin bloqueo permanente | `identity/` + Redis | unit con reloj falso; integración de cooldown | Valores leídos de configuración |
| T11 | Seed de datos **ficticios** (org demo, 4 roles, usuarios de prueba) | `apps/api/seeds` | — | Sin datos reales |
| T12 | CI **GitHub Actions** (aprobado): lint, tipos, tests, cobertura, migraciones, `pip-audit`/`npm audit`, Semgrep, gitleaks, `import-linter` | `infra/ci` | el pipeline mismo | PR bloqueado si algo falla |
| T13 | Docs: plantilla ADR + ADR-0001, ADR-0002; threat model STRIDE v0; actualizar specs según contradicciones aceptadas | `docs/` | revisión | Aprobado por ti |

**Riesgos del sprint:** sobre-ingeniería del kernel (mitigación: sólo lo que usan T7–T10); ABAC sin datos académicos aún (mitigación: scope `organization` ahora, `cohort` en M2 con la misma interfaz).

**Definition of Done (Sprint 1):** CI verde; migraciones reversibles; cobertura ≥ 85 % en `shared/authz` e `identity/domain`; pruebas negativas de autorización y CSRF; prueba de redacción de logs; sin secretos ni datos reales; ADRs y threat model en `docs/`; demo grabable de login → `/me` → 403 → auditoría.

**Fuera del Sprint 1 (a propósito):** Google OIDC, MFA, recuperación de contraseña (Sprint 2, M1 completo).

---

## 8. Evaluación de riesgos

### 8.1 Reconocimiento facial y cámara 360°
| Riesgo | Sev. | Detalle | Mitigación |
|---|---|---|---|
| **Píxeles faciales insuficientes** | Alta | Estimación teórica (no medida): una fisheye de ~12 MP con círculo de ~3000 px sobre 180° da ~16–17 px/grado en el centro óptico. Un rostro de 16 cm a 5 m ocupa ~1,8° → **~30 px de ancho**; a 3 m, ~50 px. Muchos modelos de reconocimiento trabajan sobre recortes alineados de ~112 px y degradan con resoluciones bajas. Además, la proyección fisheye comprime los bordes. **El dewarping no añade información.** | Medir por asiento en M8 antes de elegir hardware; considerar montaje en pared frente a los aprendices, varias cámaras o cámaras convencionales de alta resolución; aceptar que la 360° puede servir para conteo y no para identidad. |
| **Ángulo cenital** | Alta | Una 360° en techo ve coronillas y rostros muy inclinados cerca del centro. | Levantamiento de aula; prueba de pose; ubicación alternativa. |
| Iluminación, contraluz, oclusiones (pantallas, gorras, tapabocas, compañeros) | Alta | Variabilidad diaria. | Métricas FTA por franja horaria; resultado "inconcluso" → revisión. |
| Falsos positivos 1:N | Alta | En 1:N el error crece con N; un falso positivo marca presente a alguien ausente. | Galería cerrada por ficha (N ≈ 30); umbral conservador; candidatos no vinculantes; confirmación humana. |
| Sesgo demográfico | Alta | Tasas de error distintas por grupo. | Evaluación por grupos en piloto consentido; registro en informe. |
| Suplantación en 1:1 | Alta | Foto, pantalla, máscara, inyección de vídeo virtual. | PAD evaluado (preferible con certificación ISO/IEC 30107-3), nonce/challenge, límite de reintentos, revisión. No afirmar "antisuplantación garantizada". |
| Presencia ≠ permanencia | Media | Un rostro una vez no prueba permanencia. | Registro de salidas y descansos por acción humana, nunca por pérdida visual. |
| Capacidad edge sin medir | Media | GPU/CPU, FPS, H.265. | Benchmark con 2 streams reales antes de comprar. |

### 8.2 Datos biométricos y privacidad (a validar por jurídica)
| Riesgo | Sev. | Mitigación |
|---|---|---|
| Biometría = dato sensible (Ley 1581/2012, art. 5) | Media (base jurídica aprobada 2026-10-09) | Archivar el soporte documental; flujo manual del instructor siempre disponible; revocación operativa. |
| Menores de edad | Media (autorización aprobada) | Verificar que cada menor tiene registrada la autorización de su representante antes de incluirlo en la galería. |
| Robo de plantillas | Alta | BD separada, cifrado de sobre con KMS, red aislada, sin exportación, rotación de claves, auditoría de acceso. |
| Retención excesiva de imágenes | Alta | Imágenes efímeras por defecto; trabajo programado de retención con prueba. |
| *Function creep* hacia vigilancia | Alta | Separación por red/credenciales entre `security_ops` y biometría; prueba de arquitectura; ADR firmada. |
| Datos sensibles hacia el LLM de SARA | Alta | Tools que devuelven agregados; enmascaramiento; sin biometría; registro de consultas. |

### 8.3 Autorización institucional y operación
| Riesgo | Sev. | Mitigación |
|---|---|---|
| Puerta 0 no se completa a tiempo | Alta | Desarrollo con mocks y datos sintéticos; producto útil sin biometría (asistencia manual + 1:1 cuando se apruebe). |
| Sin fuente de matrícula fiable | Alta | Importación CSV con validación y conciliación; puerto intercambiable. |
| Decisiones disciplinarias derivadas del sistema | Alta | Ningún flujo automatiza comité ni sanción; textos de UI revisados. |
| IDOR / acceso entre fichas | Alta | Scope obligatorio en repositorios, RLS, pruebas negativas por endpoint. |
| Bloqueo de cuentas provocado por terceros | Media | Cooldown temporal por cuenta+IP, nunca bloqueo permanente; recuperación siempre disponible. |
| Web Push poco fiable (iOS, modo silencio) | Media | Bandeja persistente como fuente de verdad; escalamiento. |

---

## 9. Lo que necesito de ti para empezar
1. Aprobación (o cambios) de la **arquitectura** (§3) y del **Sprint 1** (§7).
2. Confirmar las propuestas de resolución C1–C10 para actualizar las specs.
3. Decidir C11 (MFA para instructores) y C12 (alcance de SARA).
4. Preferencias: Celery vs. Dramatiq; GitHub Actions como CI; nombre del paquete Python (`sara`).
5. Iniciar, en paralelo y fuera del código, la **Pista I** (contacto jurídico/institucional SENA) y la **Pista H** (inventario de cámaras y levantamiento del aula piloto).
