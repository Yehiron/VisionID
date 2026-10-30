# Spec 12 — Autenticación, registro institucional y ciclo de vida
- Google OpenID Connect (comprobar issuer, audience, exp, nonce y sub), vinculación segura a matrícula, nunca autoprovisión como instructor.
- Cuenta aprendiz: ficha y documento existentes en listado institucional autorizado, más canal de validación de titularidad; respuestas anti-enumeración y bloqueo de documentos duplicados.
- Login local: propuesta 3 fallos → 60s de cooling; a 6 → desafío adicional o retraso creciente. No recuperación forzada universal que permita bloquear usuarios; recuperación con token único, corta expiración, respuestas neutrales, rate limit.
- MFA a privilegiados y para cambios críticos; revocación inmediata, sesiones expirables, bitácora de accesos.
- Estados matrícula `ACTIVO`, `APLAZADO`, `EN_SEGUIMIENTO`, `RETIRADO`, `FINALIZADO`, `ARCHIVADO`. Suspensión no implica eliminación; definir custodia y conservación por aprobación institucional.
- Autorización ABAC por `organization_id`, `site_id`, `cohort_id`, `session_id`; director de grupo es alcance adicional configurable, no acceso indiscriminado.
- Tiempo de descanso y salida por sesión; regla de salida individual/grupal, actor, hora efectiva, motivo y aprobación; jamás inferir abandono por pérdida visual de cara.
- Personas bajo manejo académico especial sólo se clasifican cuando un encargado autorizado suministra la fuente oficial y valida políticas; no etiquetar «sospechoso» por falla.
