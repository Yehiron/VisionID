# Spec 08 — Testing y Definition of Done
## Pirámide
- Unit: reglas, porcentajes, umbrales, cálculos temporales, estados.
- Integration: API+DB, políticas permisos, workers, S3 fake, outbox.
- Contract: OpenAPI, web/API, API/biometric-service.
- E2E: registro → enrolamiento → sesión iniciada → observación simulada del edge → lista prellenada → confirmación → justificación → decisión → reporte.
- Security: IDOR, spoofing, CSRF, rate limits, adjuntos maliciosos, acceso directo a objetos, revocación permisos.
- Biometric: PAD/spoof datasets autorizados, cambios de luz/pose/cámara, fallos, sesiones duplicadas, precisión calibrada.
- Accessibility: teclado, lector pantalla, contraste y rutas alternativas.
## Escenarios obligatorios
1. Instructor A recibe 403 consultando ficha de instructor B.
2. Aprendiz no se asigna rol instructor manipulando request.
3. Observaciones duplicadas o concurrentes del edge (y doble POST de check-in) crean un único evento válido.
4. Sesión no iniciada T+15/T+25 genera alerta y escala una sola vez.
5. Sesión cancelada o docente suplente evita faltas falsas.
6. Justificación rechazada mantiene ausencia y permite apelación.
7. Se revoca permiso y acceso cae inmediatamente.
8. PAD/biometría inconclusos crean revisión, no ausencia definitiva.
9. Retención borra o anonimiza artefactos según política.
10. Un mensaje no puede ser enviado a fichas no autorizadas.
## Definition of Done
AC cubiertos; tests verificables; logs sin PII/biometría; métricas; migraciones reversibles; riesgos tratados; revisión privacidad y seguridad; docs actualizadas; sin datos reales en fixtures.

## Pruebas extra v2.2 para 360°
- Cámara offline, caída RTSP, baja iluminación, rostro pequeño u ocluido: nunca transformar en inasistencia confirmada.
- Medir por puesto tamaño útil de rostro y resultados antes de seleccionar modelo/infraestructura.
- En modo SOMBRA las observaciones no alteran la asistencia; el cambio a ASISTIDO/AUTOMÁTICO exige un informe de métricas.
- Persona fuera de la galería nunca recibe identidad por encima del umbral (medido en FAR).
- Aprendiz no enrolado o no reconocido queda "pendiente", nunca ausente.
