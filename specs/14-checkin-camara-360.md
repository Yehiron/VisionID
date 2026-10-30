# Spec 14 — Check-in pasivo por cámaras de aula (v2.3)

> **Documento rector del check-in.** Prevalece sobre las specs 01, 03, 06 y 13 en todo lo referente a la modalidad de check-in.

## Objetivo y estado
- **Objetivo de producto (aprobado):** los aprendices **no se acercan a ninguna cámara, quiosco ni teléfono** para registrar su asistencia. Las cámaras instaladas en el aula los identifican mientras entran y permanecen en clase.
- **Base jurídica (aprobada, 2026-10-09):** el responsable del proyecto declara que cuenta con la autorización para el tratamiento biométrico de mayores y de menores de edad (vía su representante). La referencia documental se archiva en el ADR de base jurídica. Se mantienen la transparencia, el aviso en el aula, los derechos del titular y la revocación.
- **Tipo de reconocimiento:** identificación **1:N de conjunto cerrado**. La galería contiene **únicamente** a los aprendices de la ficha asignada a la sesión activa (N ≈ 20–40). Nunca se busca contra toda la base, ni fuera del aula y del horario de la sesión.
- **Puerta técnica (vigente):** la autorización legal no garantiza la precisión. El paso a confirmación automática depende de métricas medidas en el aula real (ver "Modos de operación").

## Hardware y ubicación
Ver `docs/research/01-camaras-aula.md`. Resumen:
- **Cámara A — entrada:** domo 4K varifocal frente a la puerta. Es el punto principal de identificación y registra la hora de llegada.
- **Cámara B — panorámica frontal 180°:** en la pared del tablero, mirando a los aprendices. Reconfirma la presencia al inicio y tras los descansos.
- **Cámara C — fisheye 360° de techo (opcional):** conteo y ocupación; no se usa como única fuente de identidad.
- Objetivo de diseño: **≥ 500 px/m** en la zona de identificación; mínimo de 250 px/m para la revisión humana.
- RTSP/ONVIF, PoE, VLAN aislada, credenciales únicas, firmware actualizado, sin audio.

## Flujo operativo
1. Sesión `PROGRAMADA` con ficha y ambiente → el instructor la inicia (o se inicia automáticamente si la configuración de reglas de sesión lo permite).
2. El edge carga la **galería temporal** de la ficha (plantillas cifradas, solo en memoria, vigentes durante la sesión).
3. **Ventana de llegada** (p. ej. desde T−15 hasta el cierre): la cámara A identifica a quien entra → `SessionObservation(learner, camera, t, score, quality)`.
4. **Barridos de la cámara B** al inicio, tras cada descanso y en momentos configurables: confirma a quienes A no capturó.
5. La **deduplicación** por `session_id + learner_id` hace que la primera observación válida sea la llegada; las siguientes solo actualizan "visto por última vez".
6. `AttendanceDecisionService` aplica el **modo de operación** de la sala (ver abajo) y genera eventos `PRESENTE` / `TARDE` / `PENDIENTE_REVISION`.
7. Al cerrar la sesión: quien no fue observado ni confirmado queda como `AUSENCIA_PROVISIONAL` → el instructor revisa la lista antes de confirmar. **Nunca** se confirma una ausencia solo porque la cámara no vio a la persona.
8. Al cerrar la sesión, la galería se descarta del edge.

## Modos de operación (por ambiente, configurable y auditado)
| Modo | Qué hace el sistema | Requisito para activarlo |
|---|---|---|
| `SOMBRA` | Identifica y registra métricas; **no** afecta la asistencia. El instructor llama lista como siempre. | Cámaras instaladas y calibradas |
| `ASISTIDO` | Prellena la lista: "identificados" y "pendientes". El instructor confirma con un toque. | Informe de SOMBRA con FAR/FRR/FTA por sector |
| `AUTOMÁTICO` | Por encima del umbral alto, confirma la presencia automáticamente. Por debajo, la deja pendiente de revisión. El instructor sigue pudiendo corregir. | Métricas que cumplan los objetivos del ADR de precisión del check-in pasivo + aprobación registrada |

El cambio de modo es una acción privilegiada (MFA y auditoría) y guarda el informe de métricas que lo respalda.

## Reglas
- **Tardanza:** la hora de la cámara A es la llegada. Si la primera observación proviene solo de la cámara B, la tardanza queda **provisional** y la confirma el instructor (la persona pudo estar ocluida).
- **Permanencia:** una observación no prueba la permanencia. Las salidas anticipadas y los permisos se registran por acción humana (instructor o aprendiz con aprobación). La pérdida visual **nunca** genera salida ni ausencia.
- **Cámara caída / sin datos:** la sesión muestra "sin datos de cámara" y pasa al flujo manual del instructor; nunca "ausente".
- **Aprendiz sin enrolamiento** (no completó la captura o revocó su consentimiento): entra al flujo manual del instructor. Nunca queda bloqueado.
- **Desconocidos** (personas fuera de la galería): no se identifican ni se almacenan; solo cuentan como "persona no identificada" para el conteo.

## Contingencias (sin acercarse a una cámara)
1. **Confirmación del instructor** desde su panel (lista de la ficha con los estados). Es la contingencia principal.
2. **Check-in 1:1 + PAD desde el teléfono del propio aprendiz:** deshabilitado por defecto. El instructor o coordinación pueden activarlo para una sesión concreta (por ejemplo, cámara averiada y clase grande). No es la modalidad del producto.

## Separación de componentes
`CameraSourceAdapter` → `VideoGateway` → `DewarpingAdapter` (solo para fisheye/panorámica) → `FaceDetectionQuality` → `ClosedSetIdentifier` (edge, galería por sesión) → `SessionObservationEvent` → `AttendanceDecisionService` (modo de operación) → `ReviewQueue`.
- Las plantillas viven en `services/biometric`. El edge recibe una galería temporal cifrada por sesión, nunca la base completa.
- El módulo de identificación **no** es accesible desde `security_ops` / centro de mando, ni para buscar personas en otras cámaras.

## Seguridad y privacidad
- Vídeo procesado en el edge; **no se graba por defecto**; no sale vídeo de la LAN; solo salen eventos.
- Recortes faciales: no se almacenan. Excepción: muestras de calibración en modo SOMBRA, con consentimiento específico, cifradas y con retención corta (ADR de retención).
- Aviso visible en el aula; el aprendiz puede consultar sus observaciones en "Mi asistencia".
- Auditoría de cambios de modo, umbrales y accesos.

## Pruebas y criterios de aceptación
- Un aprendiz que cruza la puerta queda `PRESENTE` (modo AUTOMÁTICO) o "identificado" (ASISTIDO) una sola vez, aunque sea observado muchas veces.
- Cámara desconectada → "sin datos", flujo manual, ninguna ausencia automática.
- Sesión no iniciada → no se procesa vídeo.
- Persona fuera de la ficha → nunca se le asigna la identidad de un aprendiz por encima del umbral; caso medido en FAR.
- Descanso y salida autorizada no generan ausencia.
- Métricas de SOMBRA reproducibles: FAR, FRR y FTA por cámara, sector, franja horaria e iluminación; latencia de identificación.
- Aprendiz sin enrolar → aparece como "pendiente — confirmar manualmente".
- Prueba de arquitectura: `security_ops` no puede invocar `ClosedSetIdentifier`.

## ADR relacionadas
Modalidad de captura, retención biométrica, proveedor/modelo facial, hardware/edge y objetivos de precisión para pasar a ASISTIDO y AUTOMÁTICO (ver `specs/09-decisiones-abiertas.md`).
