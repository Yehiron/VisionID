# PLAN DE DESARROLLO — Asistencia Inteligente
**Versión:** 2.3 | **Fecha:** 2026-10-09 | **Estado:** arquitectura aprobada; base jurídica biométrica aprobada

## 1. Objetivo
Construir una plataforma web de control de asistencia a formación con **check-in facial pasivo por cámaras de aula como capacidad central del MVP** (el aprendiz solo entra al aula), perfiles de aprendiz, instructor, Bienestar/Coordinación y superadministrador; fichas restringidas por asignación; justificaciones, alertas, reportes y auditoría. Se prioriza automatizar el seguimiento, no automatizar decisiones disciplinarias.

## 2. Decisiones confirmadas en la reunión
- El aprendiz se registra solo; puede guardar progreso incompleto y subir fotografías para enrolamiento.
- El instructor ve únicamente sus fichas; monitorea porcentaje de completitud y valida pertenencia.
- Bienestar/Coordinación crea o invita instructores y gestiona altas institucionales.
- El superadministrador gestiona roles, permisos, configuración, reportes globales y comunicaciones.
- El instructor inicia la sesión de asistencia; si no lo hace, se notifica y después se escala a coordinación según tiempos configurables.
- El sistema cuenta ausencias sin justificación y avisa automáticamente al superar umbrales configurables.
- La justificación lleva evidencia y seguimiento. La ausencia original permanece; toda corrección es auditada.
- La mensajería interna soporta comunicación por ficha y grupos autorizados.
- El reconocimiento facial es requisito obligatorio del producto. **Las cámaras del aula registran la asistencia sin que el aprendiz se acerque a nada** (identificación de conjunto cerrado por ficha, spec 14).
- (2026-10-09) Base jurídica para biometría de mayores y menores **aprobada** por el responsable del proyecto. La biometría nunca bloquea una cuenta ni la asistencia.
- (2026-10-09) Arquitectura aprobada (`docs/00-diagnostico-arquitectura-sprint1.md`). SARA disponible para todos los roles con su alcance. CI en GitHub Actions.
- El seguimiento entre cámaras y el 1:N fuera del aula siguen fuera de alcance.

## 3. Alcance MVP (P0)
1. Login, recuperación, RBAC/ABAC por ficha, sede y programa.
2. Catálogos: programas, fichas, aprendices, instructores, asignaciones, ambientes, horarios y sesiones.
3. Autorregistro de aprendiz, verificación de correo, enrolamiento facial único y no bloqueante, barra de progreso, validación por instructor.
4. Check-in pasivo por cámaras de aula (entrada + panorámica frontal): ingesta RTSP/ONVIF, identificación de conjunto cerrado en el edge, observaciones deduplicadas, lista prellenada para el instructor y modos SOMBRA → ASISTIDO → AUTOMÁTICO según métricas. Contingencia: confirmación del instructor; 1:1 + PAD desde el teléfono, opcional.
5. Inicio/cierre de sesión por instructor; presentes, tardanzas y ausencias con estados trazables.
6. Justificaciones con adjuntos seguros, revisión, notificaciones y apelación.
7. Alertas de sesiones no iniciadas y ausencias recurrentes; reglas configurables y gestión de excepciones.
8. Paneles por rol, exportación autorizada, auditoría y controles de privacidad.
9. Notificaciones en app y mensajes dirigidos a fichas.
10. Pruebas funcionales, seguridad, accesibilidad y biometría con datos autorizados/sintéticos cuando sea viable.

## 4. Alcance del PRODUCTO COMPLETO: funciones comprometidas, ejecución por incrementos
Las funciones no son descartables: **SARA por voz**, cámaras conectadas, **centro de mando**, **zonas restringidas**, **vigilancia/portería**, **avisos al móvil y escalamiento**, horarios variables, salidas, suspensiones, director de grupo, archivo de aprendices, Google OIDC, PWA, evaluaciones trimestrales y reportes PDF forman parte del roadmap comprometido. Cada incremento es entregable y tiene dependencia comprobable. Una función prevista no implica acceso inmediato a datos sensibles ni despliegue sin autorización.

- **Entrega A — base académica (MVP obligatorio):** roles, matrícula validada, Google OIDC/login local, registro, sesiones, check-in pasivo por cámaras de aula con modos por ambiente, confirmación del instructor como contingencia (1:1 + PAD opcional), incidencias, excusas, reportes, eventos y auditoría.
- **Entrega B — operación completa:** descansos y salidas con reglas por sesión, director de grupo, estados aplazado/retirado, mensajes, notificaciones PWA, seguimiento de casos especiales con acceso restringido, evaluaciones de instructor.
- **Entrega C — experiencia inteligente:** SARA por voz/texto para todos los roles, con su alcance, para reportes, apertura de vistas autorizadas, explicación de alertas y confirmaciones para acciones sensibles. Microfono bajo activación explícita, no escucha permanente.
- **Entrega D — centro de mando con dos cámaras piloto (una 360° en aula):** streaming autorizado, monitor de cámaras, detector de presencia en zona, avisos a coordinación y vigilantes, reconocimiento/confirmación manual de incidentes, control de acceso con credenciales o registro de visitante. Toda identificación facial cruzada entre cámaras y búsqueda de localización individual es una **línea condicionada a autorización institucional y evaluación de impacto reforzada**, no una función para habilitar por defecto ni para deducir culpabilidad.
- **Entrega E — extensión institucional y comercial:** expansión a múltiples cámaras/sedes previa verificación de capacidad, configuración por organización y políticas específicas; costos y aprobación SENA antes de despliegue.

La función de 'alerta cuando hay una persona en zona restringida' se implementa de modo verificable: detector de persona en polígono + reglas de horarios + correlación con autorización de entrada controlada o validación por vigilancia. **Una cámara que ve una persona NO demuestra que está no autorizada.**


## 5. Arquitectura propuesta
Monorepo modular: `apps/web` React + TypeScript + Vite; `apps/api` FastAPI + Pydantic + SQLAlchemy + Alembic; PostgreSQL 16+; Redis para colas/caché/limitadores; worker Celery para jobs; almacenamiento de objetos privado compatible S3 para evidencias; WebSocket o SSE para notificaciones; gateway reverse-proxy TLS; observabilidad OpenTelemetry/Prometheus/Grafana según escala.
**Biometría aislada** mediante `services/biometric` interno: enrolamiento, PAD, plantillas cifradas, galerías temporales por sesión para el edge y 1:1 de contingencia. Nunca exponer plantillas por API pública. La identificación de conjunto cerrado corre en `services/video-edge` del aula, separada de la vigilancia de seguridad. Detalle en `docs/00-diagnostico-arquitectura-sprint1.md`.

## 6. Flujo prioritario
1. Coordinación importa/asocia ficha y usuarios autorizados → aprendiz se registra con código/ficha verificada.
2. Aprendiz completa datos, recibe el aviso legal y se enrola una sola vez desde su teléfono (con PAD). Si no se enrola, la cuenta igual se activa.
3. Instructor valida pertenencia y completitud; coordinación atiende discrepancias.
4. Instructor inicia sesión; las cámaras del aula identifican a los aprendices al entrar (galería de la ficha). La lista se llena sola; según el modo del ambiente, el sistema registra la presencia (AUTOMÁTICO), la sugiere para confirmar (ASISTIDO) o solo mide (SOMBRA). No reconocidos → "pendiente" para el instructor.
5. Motor de asistencia determina presente/tarde/pendiente considerando horario efectivo y excepciones.
6. Al cierre, ausencia provisional → notificación al aprendiz → carga justificación → revisión instructor/instancia autorizada.
7. Motor de reglas cuenta ausencias sin justificar, notifica, y escala sin sancionar automáticamente.

## 7. Dependencias y orden de trabajo
- **Puerta 0, institucional y jurídica:** **aprobada 2026-10-09** (mayores y menores). Pendiente: archivar la referencia documental, la política de retención y los contratos con proveedores.
- **Orden vigente:** ver roadmap M0–M12 en `docs/00-diagnostico-arquitectura-sprint1.md` §6 (sustituye la lista de sprints siguiente, que se conserva como referencia histórica).
- **Sprint 0:** repo, CI, Docker dev, ADR, Threat Model, OpenAPI, esquema base y fixtures ficticios.
- **Sprint 1:** cuentas, roles, fichas, asignaciones, autorización horizontal y auditoría.
- **Sprint 2:** autorregistro, progreso, validación, almacenamiento seguro, flujo legal de biometría.
- **Sprint 3:** integración cámara 360°, dewarping y pruebas de iluminación/resolución/distancia; verificación 1:1 con liveness como contingencia; prototipo de identificación en vídeo únicamente con datos sintéticos o participantes autorizados y sin efectos académicos; métricas y validación antes de automatizar.
- **Sprint 4:** sesiones, tardanzas, cierre, excepciones, ausencias provisionales.
- **Sprint 5:** justificaciones, apelaciones, notificaciones y reglas.
- **Sprint 6:** paneles, reportes y mensajería; hardening, pruebas integrales y piloto supervisado.
Una funcionalidad no se considera lista sin pruebas, control de acceso, auditoría y criterios de aceptación cumplidos.

## 8. Calidad y aceptación del MVP
- Ningún aprendiz o instructor accede a fichas ajenas; test de control de acceso horizontal obligatorio.
- El check-in repetido no duplica asistencia; todo evento incorpora `idempotency_key`.
- Fallo facial, dispositivo sin cámara o negativa de biometría no equivale a ausencia confirmada.
- Se puede reconstruir cada decisión con historial de eventos sin borrar hechos originales.
- Fotos y plantillas biométricas cifradas, privadas, con retención y eliminación verificables.
- No se expone información sensible en logs ni prompts al asistente IA.
- Las alertas son idempotentes; días no lectivos, suspensiones y sustituciones no producen falsas incidencias.
- Rendimiento, accesibilidad y exactitud se validan en piloto, no se presuponen.

## 9. Entregables por sprint
Issue/trazabilidad → migración → API documentada → UI → pruebas unitarias/integración/e2e → revisión de seguridad → demo y decisión de aceptación.

## 10. Riesgos críticos
Biometría (privacidad, sesgo, falsos rechazos, suplantación), conectividad, datos maestros de fichas, discrepancia entre inicio planificado/real, excesos de permisos, retención de imágenes, infraestructura institucional y legitimidad de decisiones disciplinarias. Consultar `specs/09-decisiones-abiertas.md` antes de cerrar implementación.

## 11. Seguridad y acceso refinados
- Google OIDC mediante flujo seguro, verificar `iss`, `aud`, `exp`, `nonce` y `sub`; vinculación con matrícula por documento+ficha preexistentes y prueba adicional de titularidad. Usuario no elige roles privilegiados.
- Contraseñas locales con Argon2id, recuperación por token de uso único con expiración corta y respuesta neutral. MFA obligatorio para superadmin, coordinación y vigilancia. Cookies HttpOnly Secure SameSite / CSRF según arquitectura.
- Política inicial **configurable**: 3 fallos → enfriamiento 60 s; hasta 6 fallos → escalamiento de desafío/restricción temporal. Recuperación disponible, pero no bloqueo irreversible provocado por terceros. Protecciones por cuenta, IP y dispositivo sin exponer existencia de usuarios.
- Reautenticación para cambios de permisos, consultas sensibles, emisión de credenciales y accesos a cámaras; logs de acceso y alertas, sin datos faciales.
- Cumplir Ley 1581 de 2012, valorar autorización explícita y vías alternativas, DPIA e intervención jurídica de entidad; ninguna sanción automática derivada de vídeo/biometría.

## 12. Arquitectura adicional de vídeo y centro de mando
- **Hardware**: primero inventariar cámaras IP existentes, modelos, alimentación PoE, RTSP/ONVIF, códec H.264/H.265, ancho de banda, óptica, iluminación, ubicación, permisos y red VLAN; **4K y 360° no son requisitos universales**. Si son incompatibles, usar dispositivos IP apropiados para piloto.
- **Gateway de vídeo local (edge)**: ingesta RTSP vía NVR/gateway bajo red segmentada, proxy de visualización para dashboard (WebRTC/HLS según latencia), autenticación; no exponer RTSP en Internet.
- **Analítica de zonas**: detección de personas en regiones configuradas por cámara mediante motor local (por ejemplo Frigate) y eventos MQTT; correlación con acceso por credencial, visitante registrado, calendario o verificación humana; throttling para evitar avalanchas de alarmas.
- **Centro de mando**: panel con cámaras autorizadas, estado, zonas, incidentes, confirmar/autorizado, falsa alarma, evidencia mínima y trazabilidad; rol vigilancia limitado a áreas asignadas.
- **Notificaciones**: event bus → deduplicación y prioridad → bandeja persistente + Web Push PWA → confirmación/timeout → escalamiento SMS/llamada a proveedor externo autorizado si la entrega es crítica. No prometer sonido obligatorio ni llamada gratuita.
- **Escalabilidad**: una cámara por aula y otra por zona de prueba; probar FPS, latencia, GPU/CPU edge, red, caída de conexión, incidencias falsas. No transmitir toda la videoteca al VPS pequeño; vídeo y analítica intensiva preferiblemente en edge dimensionado.
- **Separación de finalidades**: verificación facial de asistencia activa 1:1 aislada de monitoreo por cámaras; no crear base de rostros universal que habilite rastreo invisible. Si la institución pretende identificación remota 1:N, tratarlo como subproyecto con autorización expresa, revisión legal, criterios de necesidad/proporcionalidad, evaluación técnica de sesgo y mecanismo de oposición; no implementar por inferencia.

## 13. Backlog detallado por hitos y puertas de calidad
1. **H0 Requisitos/habilitación**: responsable del tratamiento, actores, mapa de cámaras, origen matrícula, escenarios de descanso/salida, protocolos de alertas y retención. Salida: ADR y firmas responsables.
2. **H1 Seguridad/identidad**: OIDC, local, límites login, MFA, matrícula, RBAC+ABAC, recuperación y auditoría. Pruebas de enumeración, IDOR, abuso.
3. **H2 Core académico**: fichas, programas, asignaciones, director grupo, estado de aprendiz, calendario, inicio/retraso sesión, descansos, salidas y reglas.
4. **H3 Biometría asistencia**: enrolamiento verificado con PAD, galerías por sesión, check-in pasivo de conjunto cerrado, modos SOMBRA/ASISTIDO/AUTOMÁTICO, revisión del instructor, métricas FAR/FRR/FTA; 1:1 de contingencia.
5. **H4 Seguimiento**: excusas, apelaciones, reportes/PDF, cuentas de ausencias, permisos excepcionales, notificaciones y mensajes.
6. **H5 PWA y SARA**: push + confirmación/escalamiento, lectura por voz de métricas autorizadas, herramientas de solo lectura y confirmación para cambios.
7. **H6 Piloto cámaras**: cámaras de aula (check-in pasivo, ver H3), cámara de acceso controlado, streams, zona, detector, credenciales, vigilante, resolución y auditoría.
8. **H7 Robustez y expansión**: carga de 2 cámaras, caídas/offline, redimensionamiento hardware, revisión legal, revisión de seguridad, costos e instalación en más áreas.

Cada hito requiere evidencia reproducible, pruebas negativas y positivas, control de permisos, datos de prueba, revisión de privacidad y aceptación funcional. Los hitos pueden solaparse en prototipos, no sus puertas de producción.

## 14. Definición de reportes, notificaciones y alertas
- Reporte: consulta agregada histórica con filtros fecha/ficha/instructor/sede y PDF/CSV.
- Aviso: comunicado dirigido, informativo, sin exigencia de respuesta.
- Notificación: evento o tarea persistente en la bandeja hasta leído/gestionado.
- Alerta: incidencia con severidad, destinatario, tiempo de respuesta, acuse, resolución y escalamiento; evita duplicados.
- Casos de subsidio/contrato: etiquetas administrativas con fuente autorizada y acceso limitado; no inferir automáticamente consecuencias contractuales.

## 15. Referencias verificadas
- ONVIF perfiles e interoperabilidad: https://www.onvif.org/profiles/
- Frigate zonas y MQTT: https://docs.frigate.video/configuration/zones/ ; https://docs.frigate.video/integrations/mqtt/
- Apple Web Push para PWA: https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/
- OWASP autenticación: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
- Ley 1581 de 2012: https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=49981

## 16. Patrones y condiciones de negocio
Implementar arquitectura modular hexagonal, dominio por contextos, estados explícitos, outbox, políticas de permisos, idempotencia, adapters y pruebas de arquitectura. Requisitos y condiciones concretas en `specs/13-patrones-y-condiciones.md`. El asistente se llama **SARA** en todo el producto.

## 17. Corrección v2.2 — cámara 360° y check-in en aula
- **Objetivo de producto decidido (v2.3):** el aprendiz no se acerca a ninguna cámara. Configuración recomendada: cámara de entrada + panorámica frontal 180°; fisheye 360° de techo opcional para conteo (ver `docs/research/01-camaras-aula.md`).
- **Diferencias técnicas:** una cámara fisheye 360° capta simultáneamente un área, pero distorsiona y reduce los píxeles útiles de rostro; una PTZ gira y amplía detalles, pero no ve todo simultáneamente. 4K/360° no asegura reconocimiento confiable.
- **Pipeline:** IP/PoE/RTSP/ONVIF → edge → dewarping (si aplica) → detección y calidad facial → identificación de conjunto cerrado → observaciones deduplicadas → decisión según el modo del ambiente → panel del instructor y pendientes.
- **No registrar ausencias por desaparición visual**: descanso, ocultación, cámara desconectada, iluminación o salida autorizada no equivalen a ausencia. Un rostro detectado una vez tampoco demuestra horas de permanencia.
- **Primera prueba física:** una 360° en salón, segunda cámara de zona de acceso; inventario y prueba del modelo real, distancia máxima a rostros, iluminación, FPS, red, oclusiones, falsas coincidencias, falsos rechazos y capacidad edge. Nunca dimensionar GPU sin mediciones.
- **Condición de producción:** el respaldo jurídico está aprobado; el paso a ASISTIDO o AUTOMÁTICO en cada ambiente exige métricas que cumplan el ADR de precisión. El seguimiento entre cámaras sigue excluido.
- **Documento rector:** `specs/14-checkin-camara-360.md`; la spec 06 regula el enrolamiento, las plantillas y el 1:1 de contingencia.
