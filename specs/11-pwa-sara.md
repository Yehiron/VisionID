# Spec 11 — PWA, avisos y SARA (v2.3)
## PWA
Manifest, service worker, instalación, canal Web Push con suscripción VAPID, baja de dispositivos, bandeja persistente, acuse, reintentos y reconciliación tras reconectar. iOS: Web Push está soportado en web apps agregadas a la pantalla de inicio (iOS 16.4+) y requiere el permiso del usuario. Una push no garantiza lectura ni sonido.
## Política de entrega
`EVENT_CREATED → DISPATCHED → DELIVERED_UNCONFIRMED → ACKED/ESCALATED/FAILED`; tras una ventana configurable y un evento crítico, escalar a un segundo destinatario y, opcionalmente, a SMS o llamada contratada (costo y permisos). No presentar la llamada automática como gratuita o garantizada.
## SARA — asistente por voz y texto, multi-rol
SARA está disponible para **todos los roles**. Cada usuario solo accede a las herramientas de su rol y a los datos de su alcance ABAC: SARA actúa **con los permisos del usuario**, nunca con permisos propios.

| Rol | Herramientas (lectura salvo indicación) |
|---|---|
| Aprendiz | Mi asistencia, mis faltas y plazos, estado de mis excusas, horario, cómo justificar |
| Instructor | Asistencia de mis fichas, pendientes de revisión de la sesión, sesiones no iniciadas, excusas por revisar, resumen por aprendiz de mis fichas |
| Bienestar/Coordinación | Reportes por ficha/sede, alertas abiertas, incidencias de horario, casos en seguimiento de su alcance |
| Vigilancia | Incidentes abiertos de sus zonas, estado de sus cámaras (abrir stream autorizado, sin identificar personas) |
| Superadmin | Todo lo anterior a nivel global, más auditoría y configuración (lectura) |

Reglas comunes:
- Push-to-talk (micrófono solo tras pulsar), transcripción, confirmación de filtros y mostrar fuente, fecha y filtros aplicados.
- **Acciones de escritura** (por ejemplo, aprobar una excusa o confirmar un pendiente) solo mediante una herramienta específica, con confirmación explícita en pantalla; las de alto impacto (permisos, umbrales, modos de cámara) además requieren MFA.
- Sin SQL libre, sin acceso a plantillas ni imágenes faciales, sin escucha de fondo.
- Las respuestas se limitan a datos agregados o de personas dentro del alcance del usuario. Las consultas quedan auditadas, con los datos sensibles enmascarados en los registros.
- Guardrails contra prompt injection: el contenido de los datos (nombres, textos de excusas) se trata como datos, nunca como instrucciones.
## AC
Solicitar permisos solo tras una interacción; funcionar sin micrófono; no incluir información privada en el payload de push; las notificaciones críticas requieren persistencia en el servidor; los prompts adversariales no saltan RBAC/ABAC; un aprendiz que pregunta por otro aprendiz recibe un rechazo; un instructor que pregunta por una ficha ajena recibe un rechazo.
