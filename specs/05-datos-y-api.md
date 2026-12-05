# Spec 05 — Modelo de datos y API (propuesta)
## Entidades y restricciones
`users(id, email unique, status, auth_provider_id, created_at)`
`roles`, `permissions`, `user_roles`, `role_permissions`, `user_permission_overrides`
`programs`, `cohorts/fichas(id, code unique, program_id, campus_id, term)`, `cohort_memberships(user_id, cohort_id, status)`
`instructor_assignments(user_id, cohort_id, module_id, term, active)`
`profiles(user_id, legal_name, document_ref, progress_percent, validated_at, validated_by)`
`biometric_consents(user_id, version, legal_basis, captured_at, revoked_at)` — registrar cumplimiento jurídico, no inferir que el consentimiento siempre basta.
`biometric_enrollments(user_id, template_ref, algorithm_version, status, created_at, expires_at)` — plantilla separada y cifrada, no en DB pública.
`schedules`, `class_sessions(id, cohort_id, instructor_id, scheduled_start, actual_start, actual_end, state, room_id)`
`session_observations(id, session_id, learner_id, camera_id, observed_at, score, quality, idempotency_key unique)` — check-in pasivo, sin imágenes.
`room_camera_modes(room_id, mode SOMBRA|ASISTIDO|AUTOMATICO, thresholds, approved_by, metrics_report_ref, changed_at)`
`checkin_attempts(id, session_id, user_id, outcome, reason_code, created_at)` — solo 1:1 de contingencia; sin fotos ni logs crudos.
`attendance_events(id, session_id, learner_id, event_type, actor, reason, occurred_at, idempotency_key unique)`
`attendance_current(session_id, learner_id unique composite, state, updated_at)` — proyección reconstruible.
`excuses(id, attendance_id, text, status, submitted_at, decided_by, decided_at)`
`evidence_files(id, object_key, mime, checksum, retention_until)`
`appeals`, `alerts`, `alert_rules`, `notifications`, `messages`, `message_recipients`, `audit_events`, `outbox`.
## Implementado (contrato vigente)
Prefijo `/api/v1`. Sesión por cookie `__Host-sara_session` (ADR-0002); toda ruta POST/PUT/PATCH/DELETE exige `X-CSRF-Token` y `Origin` propio. Errores RFC 9457 (`application/problem+json`).

| Método y ruta | Política | Respuestas | Historia |
|---|---|---|---|
| `GET /auth/csrf` | pública | 200 | VID-2 |
| `POST /auth/login` | pública + CSRF | 200 · 401 neutral · 429 + `Retry-After` | VID-2 |
| `POST /auth/logout` | pública + CSRF | 204 | VID-15 |
| `POST /auth/password-reset` | pública + CSRF | 202 neutral (exista o no la cuenta) · 429 | VID-56 |
| `POST /auth/password-reset/confirm` | pública + CSRF | 204 (revoca todas las sesiones) · 400 enlace inválido/vencido · 422 `violations[]` · 429 | VID-56 |
| `GET /me` | `identity.self.read` | 200 · 401 · 403 | VID-2 |
| `GET /organizations/{id}/audit-events` | `platform.audit.read` (alcance: organización de la ruta) | 200 · 403 | VID-16 |

**Entidades implementadas:** `platform.organizations`, `platform.audit_events` (append-only, cadena de hash), `platform.outbox`, `identity.users`, `identity.local_credentials`, `identity.auth_sessions` (solo hash del token), `identity.roles`, `identity.permissions`, `identity.role_permissions`, `identity.role_grants` (alcance plataforma/organización/sede/ficha), `identity.password_reset_tokens` (solo hash, un solo uso, 30 min).

**Recuperación de contraseña (VID-56):** el enlace lleva el token en el fragmento (`/restablecer#token=…`), nunca en la query. El token lo genera el worker al procesar el evento `identity.password_reset_requested` del outbox, de modo que no existe en claro en ninguna tabla. Política de contraseña: mínimo 12 caracteres, sin incluir el correo, sin un único carácter repetido (NIST SP 800-63B).

## API orientativa
- `POST /auth/register/apprentice`, `POST /auth/login`, `POST /auth/verify-email`
- `GET /me`, `PATCH /me/profile`, `GET /me/profile-completeness`
- `POST /biometrics/enroll/start`, `POST /biometrics/enroll/verify`, `POST /biometrics/enroll/revoke`
- `GET /cohorts/my`, `GET /cohorts/{id}/learners`, `POST /cohorts/{id}/validate-profile`
- `POST /sessions/{id}/start`, `POST /sessions/{id}/close`, `GET /sessions/my`
- `POST /internal/edge/observations` (edge → API, mTLS, idempotency-key)
- `GET /sessions/{id}/roll` (lista prellenada para el instructor), `POST /sessions/{id}/roll/confirm`
- `POST /sessions/{id}/check-in/face` (1:1 de contingencia, solo si está habilitado para la sesión; PAD, idempotency-key)
- `PATCH /rooms/{id}/camera-mode` (MFA, informe de métricas obligatorio)
- `GET /me/attendance`, `GET /cohorts/{id}/attendance`
- `POST /attendance/{id}/excuses`, `POST /excuses/{id}/decide`, `POST /attendance/{id}/appeals`
- `GET /alerts`, `POST /alerts/{id}/resolve`, `GET /reports/attendance`
- `POST /messages`, `GET /notifications`, `PATCH /notifications/{id}/read`
- `GET /admin/audit`, `PATCH /admin/users/{id}/permissions`
## Normas API
OpenAPI contract-first; UUIDs; cursor pagination; UTC DB with America/Bogota for display; RFC 9457 errors (sucesor de RFC 7807); row-level authorization; optimistic versioning for reviews; CSRF protection if cookies; never put tokens in query strings.
