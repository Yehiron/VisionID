# Spec 04 — Arquitectura y topología
## Componentes
- `apps/web`: React TS + Vite + TanStack Query + React Router; cámara vía Web APIs con HTTPS y consentimiento informado.
- `apps/api`: FastAPI modular (auth, enrollment, directory, assignments, sessions, attendance, excuses, notifications, reports, admin).
- `services/biometric`: servicio privado separado; enrolamiento con PAD, plantillas cifradas, galerías por sesión para el edge, 1:1 de contingencia, calibración y versionado de modelo.
- `services/video-edge`: nodo en la sede; ingesta RTSP/ONVIF, salud de cámaras, identificación de conjunto cerrado con la galería de la sesión, envío de observaciones (sin vídeo) a la API.
- `workers`: jobs de cierre de sesión, cálculo de umbrales, recordatorios, email, limpieza/retención.
- PostgreSQL: identidades, autorizaciones, eventos, estados, alertas, auditoría.
- Redis: broker/caché/locks/rate limit; no almacenamiento permanente de biometría.
- S3 privado: archivos con cifrado, antivirus, enlaces cortos; nunca publicar URL.
- SSE/WebSocket: bandeja en tiempo real; sistema tolera desconexión y reintentos.
## Boundaries
- API pública expone eventos/estados, nunca embedding/plantilla biométrica.
- Servicio biométrico accesible solo por API interna autenticada/mTLS cuando viable.
- Workers usan cuenta de servicio con mínimos permisos.
- Permisos RBAC + ABAC por ficha/campus/programa; no confiar en filtros frontend.
## Eventos
`ApprenticeRegistered`, `ProfileValidated`, `BiometricEnrolled`, `SessionStarted`, `LearnerObserved`, `AttendanceSuggested`, `AttendanceRecorded`, `SessionClosed`, `ExcuseSubmitted`, `ExcuseDecided`, `AlertTriggered`.
Outbox transaccional para evitar pérdida/duplicación de notificaciones.
## DevOps
Docker Compose local, CI con lint/typecheck/tests/SAST/dependency scan/migrations; ambientes dev/staging/prod; secretos fuera del repo; backups y restauración probados; protección de endpoints biométricos.
## Diagramas
```mermaid
flowchart LR
  W[React Web] --> A[FastAPI]
  A --> P[(PostgreSQL)]
  A --> R[(Redis)]
  A --> S[(Objetos privados)]
  A --> B[Servicio biométrico interno]
  B -->|galería cifrada por sesión| E[Edge de aula]
  E -->|observaciones| A
  A --> Q[Workers y eventos]
  Q --> P
  Q --> N[Notificaciones SSE/WebSocket]
  N --> W
```
## Escalabilidad
Primero monolito modular + servicio biométrico segregado. Medir latencia y concurrencia antes de escalar; no introducir microservicios por anticipación.
