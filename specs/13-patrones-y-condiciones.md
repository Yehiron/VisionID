# Spec 13 — Patrones de diseño y condiciones de operación

## Principios obligatorios
- Modular monolith como punto de partida, con arquitectura hexagonal / Ports & Adapters en componentes críticos y segregación de biometría y vídeo edge.
- DDD ligero: bounded contexts `Identity`, `AcademicDirectory`, `Sessions`, `Attendance`, `Biometrics`, `Cases`, `Communications`, `SecurityOperations`, `Reporting`.
- SOLID, DRY sin abstracción prematura, convenciones consistentes y dependency injection para DB, reloj, proveedores de correo, vídeo, biometría y notificaciones.
- Patrón Repository + Unit of Work donde dé valor; transacciones ACID para operaciones de asistencia/justificación; API y dominio desacoplados de ORM.
- State Machine explícita para cuenta, matrícula, sesión, check-in, justificación, alerta y incidente de seguridad; transiciones autorizadas, versionadas y auditadas.
- Domain Events + Transactional Outbox + consumers idempotentes; reintento con backoff y dead-letter queue para tareas fallidas. No prometer exactly-once en sistemas distribuidos.
- Strategy para reglas configurables (tardanza, jornada, descansos, cómputo horas, escalamiento); Specification/Policy para permisos RBAC+ABAC por ficha/sede y finalidad.
- Adapter para autenticación OIDC, cámara ONVIF/RTSP, proveedor de liveness, push/SMS/llamada, almacenamiento S3, exportadores PDF/CSV.
- CQRS **ligero** cuando convenga: escritura de eventos + proyecciones reconstruibles; sin imponer event sourcing completo como requisito inicial.
- Observer/pub-sub para eventos notificables; circuit breaker, timeout y retries solo para dependencias remotas; rate limiting y bulkhead para biometría/vídeo.
- Pruebas contractuales de adapters, arquitectura modular (no dependencias cíclicas), cobertura de transiciones y permisos negativos.

## Condiciones y reglas del producto (configurables)
1. **Matrícula**: debe existir en fuente institucional verificada y vincular ficha+documento+prueba adicional de titularidad; prohibido elevar permisos desde auto-registro.
2. **Intentos de login local**: tras 3 fallos, cooldown inicial de 60 s; hasta 6 errores, reto adicional y restricción progresiva con protección contra bloqueo abusivo; recuperación siempre disponible por token efímero. Google OIDC gestiona sus propios fallos de contraseña.
3. **Permisos**: deny-by-default y mínima visibilidad por ficha; director de grupo tiene permiso global por fichas autorizadas, no acceso universal. MFA para cuentas privilegiadas.
4. **Asistencia**: check-in pasivo por cámaras de aula (conjunto cerrado por ficha, spec 14), modo por ambiente y deduplicación. Una observación no significa permanencia de toda la clase. Un resultado inconcluso o la falta de datos abren revisión del instructor, sin ausencia automática.
5. **Horario**: programado vs real separados. Descansos/salidas individuales o colectivas autorizadas alteran tiempo computable sin falsear tardanzas.
6. **Falta del instructor**: recordatorio T+15 y escalamiento T+25 son valores ejemplo. Ningún alumno debe ser marcado tarde por demora del docente.
7. **Ausencias**: aplicar política institucional verificada; ejemplo de 3 sin justificar activa seguimiento, **no** comité o sanción automática.
8. **Justificaciones**: estados pendientes/revisadas/apeladas, el historial original no se borra; adjuntos malware-scanned y privados.
9. **Aplazados/retirados**: no borrar a 30/90 días automáticamente; aplicar retención institucional; suspensión no cuenta como falta.
10. **Cámaras**: piloto de 2 cámaras IP; inventario ONVIF/RTSP, latencia, ancho de banda, ubicación, seguridad edge, política de grabación y aceptación institucional. 4K/360 no obligatorio sin justificación óptica.
11. **Zonas**: detectar presencia y correlacionar autorización mediante credencial/registro de visitantes o vigilancia, no identificar personas al azar por CCTV. Incidente requiere revisión antes de acusación o intervención.
12. **Notificaciones**: entrega de Web Push best effort y bandeja persistente, confirmación de incidentes críticos, reintentos y escalamiento externo mediante proveedor contratado; no garantizar timbre/sonido si OS lo silencia.
13. **SARA**: asistente por voz/texto del superadmin; push-to-talk, acceso exclusivamente a tools autorizadas, validación de scope y confirmación explícita para acciones de alto impacto; nada de SQL libre.
14. **Pruebas obligatorias**: multiusuario concurrente, fallas de red/worker/cámara, IDOR por ficha, suplantación biométrica, permisos revocados, notificaciones duplicadas, recuperación abusiva, borrado/retención.

## Arquitectura de carpetas propuesta
```text
apps/web/src/{features,shared,app}
apps/api/src/{domain,application,infrastructure,presentation}
services/identity-verification/
services/video-edge/
workers/
packages/contracts/
infra/{docker,observability,deploy}
specs/
.claude/skills/
```

## Decisiones ADR pendientes
`ADR-011`: proveedor y liveness; `ADR-012`: límites y política de retención biométrica; `ADR-013`: hardware/RTSP para piloto; `ADR-014`: RTO/RPO; `ADR-015`: origen oficial matrícula; `ADR-016`: modo de autenticación institucional Google; `ADR-017`: escalamiento SMS/llamada y costo.
