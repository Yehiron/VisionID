# Trazabilidad Jira ↔ specs ↔ roadmap

**Fecha:** 2026-12-05 · **Tablero:** VID board (proyecto VID) · **Autoridad:** si hay conflicto, prevalecen `CLAUDE.md` (contratos innegociables) y la spec 14 en todo lo de check-in.

## 1. Regla de identificadores
Hay **dos catálogos de historias con los mismos códigos y distinto significado**: el de Jira (normalización de requisitos: HU-02 a HU-25) y el de `specs/02-historias-usuario.md` (HU-01 a HU-29). Ejemplo: en Jira, HU-03 es "Cerrar sesión"; en la spec 02, HU-03 es "Enrolar mi rostro".

**Decisión propuesta:** la **clave de Jira (`VID-n`) es el identificador único**. En commits, PR y documentos se cita `VID-n`; la spec 02 se cita como `spec02/HU-xx`. Los códigos HU de Jira quedan como referencia a los documentos académicos (RF/CU).

**Títulos (2026-12-05):** todos los issues usan el formato `CÓDIGO · Verbo + objeto` (detalle en `JIRA_VISIONID_REPORT.md` §19). El catálogo HU de Jira se amplió de forma correlativa: HU-01..HU-25 conservan su significado académico y las historias nuevas son HU-26..HU-42. Prefijos de los demás tipos: `SUB`, `TEC`, `QA`, `SEG`, `SPIKE` (con su ADR), `BUG`, `DOC`, `SCRUM`.

| Código Jira nuevo | Clave | Equivalente spec 02 |
|---|---|---|
| HU-26 Recuperar contraseña | VID-56 | — |
| HU-27 Ver y cerrar mis sesiones | VID-57 | — |
| HU-28 Autorregistro con ficha válida | VID-65 | spec02/HU-01 |
| HU-29 Completar perfil por etapas | VID-66 | spec02/HU-02 |
| HU-30 Validar aprendices de mis fichas | VID-67 | spec02/HU-04, HU-05 |
| HU-31 Iniciar y cerrar la sesión de formación | VID-69 | spec02/HU-08 |
| HU-32 Calcular el estado de asistencia | VID-70 | spec02/HU-11, HU-13 |
| HU-33 Registrar incidencias de horario | VID-71 | spec02/HU-21 |
| HU-34 Apelar una ausencia o justificación | VID-72 | spec02/HU-17 |
| HU-35 Avisar sesión no iniciada | VID-74 | spec02/HU-12 |
| HU-36 Bandeja de notificaciones | VID-75 | — (plan.md §3.9) |
| HU-37 Mensajes a fichas autorizadas | VID-76 | spec02/HU-19 |
| HU-38 Resolver pendientes (panel instructor) | VID-82 | spec02/HU-10, HU-27, HU-29 |
| HU-39 Avisos push con acuse | VID-93 | — (spec 11) |
| HU-40 Consultar a SARA | VID-94 | spec02/HU-23 |
| HU-41 Streaming autorizado de cámaras | VID-95 | spec02/HU-25 |
| HU-42 Alertas en zona restringida | VID-96 | spec02/HU-26 |

## 2. Épicas de Jira frente al roadmap
| Épica Jira | Roadmap (doc 00) | Specs | Estado |
|---|---|---|---|
| VID-1 M1 · Autenticación y acceso | M0 + M1 | 07, 12, 13 | En curso (Sprint 2) |
| VID-9 M2 · Usuarios y fichas | M2 + M3 | 05, 07 | Backlog |
| VID-10 M3 · Reconocimiento facial | M5 (servicio biométrico) | 06, **14** | Backlog · **requiere alineación** |
| VID-11 M4 · Asistencia y excusas | M4 + M6 | 03, **14** | Backlog · **requiere alineación** |
| VID-12 M5 · Reportes y notificaciones | M6 | 03, 08 | Backlog |
| **VID-59** M6 · Cámaras de aula y check-in pasivo | M8 + M9 | **14**, research 01 | Creada 2026-12-05 |
| **VID-60** M7 · PWA y alertas móviles | M7 | 11 | Creada 2026-12-05 |
| **VID-61** M8 · SARA, asistente multi-rol | M11 | 11, ADR-0017 | Creada 2026-12-05 |
| **VID-62** M9 · Centro de mando y zonas restringidas | M10 | 10 | Creada 2026-12-05 |
| VID-13 Documentación · VID-50 Ceremonias · VID-51 Calidad | transversal | 08 | — |

`CLAUDE.md` (v2.0) exige que SARA, PWA y alertas, el centro de mando y las cámaras **no sean opcionales**; el tablero no los tenía; desde el 2026-12-05 están como épicas VID-59 a VID-62 (etiqueta `alcance-v2`).

## 3. Historias de Jira que contradecían contratos aprobados
**Resuelto el 2026-12-05:** el responsable del proyecto aprobó las correcciones. Las descripciones de VID-23 a VID-29 se reescribieron conservando su trazabilidad (RF/CU/RN), llevan la etiqueta `alineada-spec-14` y cuelgan de su épica destino: VID-23, VID-24 y VID-26 en VID-10 (M3); VID-25, VID-27, VID-28 y VID-29 en VID-59 (M6). Títulos renombrados: VID-23 "Enrolar mi rostro con captura guiada", VID-24 "Invitación masiva a enrolarse", VID-25 "Identificar aprendices al entrar al aula (conjunto cerrado)", VID-26 "Prueba de vida en enrolamiento y verificación de contingencia", VID-27 "Configurar umbral y modo de reconocimiento por ambiente". La tabla conserva el texto original como registro.

| Historia | Texto original | Contrato que incumple | Corrección propuesta |
|---|---|---|---|
| **VID-28** HU-15 Sesión con asistencia automática | "Al cierre, los no registrados quedan **Ausente**" | CLAUDE.md: la pérdida visual nunca genera ausencia · spec 14 §flujo 7 | Al cierre quedan `AUSENCIA_PROVISIONAL`; el instructor revisa y confirma. La confirmación automática de presencia solo existe en modo AUTOMÁTICO. |
| **VID-25** HU-12 Identificar rostro en tiempo real | Aprendices "**frente a la cámara**"; rostro no registrado → "**desconocido**" | Check-in pasivo (nadie se acerca a una cámara) · spec 14: desconocidos no se identifican ni se almacenan; galería = solo la ficha de la sesión | Identificación 1:N de conjunto cerrado con las cámaras del aula mientras los aprendices entran; los de fuera de la ficha cuentan solo como "persona no identificada". |
| **VID-26** HU-13 Prueba de vida | PAD sobre las cámaras del aula durante la clase | spec 14 / spec 06: PAD aplica en el **enrolamiento** y en el 1:1 de contingencia | Mover el PAD al enrolamiento y al 1:1 de contingencia; en el aula, controles por geometría de cámara y revisión humana. |
| **VID-27** HU-14 Configurar umbral | Lo ajusta un administrador y aplica "desde la siguiente sesión" | spec 14: los cambios de umbral y modo son privilegiados, con MFA, auditoría e informe de métricas (ADR-0014) | El cambio exige MFA, un informe de métricas SOMBRA adjunto y queda auditado; se gestiona por ambiente junto al modo. |
| **VID-24** HU-11 Registro masivo de rostros | Un administrador carga fotos de una ficha en lote | spec 06 / spec02 HU-03: enrolamiento guiado por el propio aprendiz con PAD; minimización | Descartar o redefinir como "invitación masiva a enrolarse": el administrador no maneja fotos. |
| **VID-23** HU-10 Registrar rostro | "Carga una imagen válida" | spec02 HU-03: captura guiada con varias vistas y PAD; **no bloquea la activación de la cuenta** | Captura guiada desde el teléfono, varias vistas, calidad + PAD; el fallo es recuperable y no bloquea la cuenta. |
| VID-29 HU-16 Operar sin conexión | El marcaje se guarda localmente | Compatible: el edge acumula observaciones con `idempotency_key` | Solo precisar que el almacenamiento local es el gateway edge (sin imágenes) y que la sincronización es idempotente. |

## 3b. Segunda alineación (aprobada el 2026-12-05)
| Historia | Texto original | Contrato | Corrección aplicada |
|---|---|---|---|
| VID-14 HU-02 | "Como administrador… OTP" | `plan.md`: MFA obligatorio para superadmin, coordinación y vigilancia | TOTP para roles privilegiados con códigos de recuperación; instructores según C11 |
| VID-16 HU-04 | Rol visible "en su siguiente ingreso" | Permisos recargados en cada petición | Efecto inmediato, auditado; último superadmin protegido |
| VID-18 HU-05 | Administrador registra aprendices, instructores y coordinadores | CLAUDE.md: Bienestar/Coordinación gestiona altas institucionales; aprendices se autorregistran | Solo altas institucionales; aprendices por VID-65/VID-67 |
| VID-31 HU-18 | Excusa aprobada → "Excusado" y no suma falla | Las justificaciones no borran ausencias | Se conserva la ausencia como `AUSENCIA_JUSTIFICADA`, auditada y apelable |
| VID-35 HU-22 | Correo al cerrar sesión a quien quedó "Ausente" | La pérdida visual nunca genera ausencia (spec 14) | Aviso solo cuando el instructor confirma la ausencia; idempotente |

Etiqueta en Jira: `alineada-contratos`.

## 4. Decisiones pendientes que afectan al backlog
| Decisión | Afecta | Estado |
|---|---|---|
| C11: ¿MFA obligatorio también para instructores? | VID-14 | Pendiente. `plan.md` ya lo hace obligatorio para superadmin, coordinación y vigilancia. |
| Regla de inasistencias del Reglamento del Aprendiz (RN-11) | VID-33, VID-34 | Pendiente (coordinación académica). |
| Referencia del documento jurídico para ADR-0003 | VID-22 y toda la biometría | Pendiente. |
| Proveedor SMTP de producción (SPF/DKIM) | VID-56 en producción | Pendiente (infraestructura). |
