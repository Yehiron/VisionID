# Spec 03 — Flujos y estados (v2.3)
## A. Registro de cuenta
`INVITADO → CUENTA_PENDIENTE_VERIFICACION → PERFIL_INCOMPLETO → PENDIENTE_VALIDACION_FICHA → ACTIVO`
Ramas: `RECHAZADO` por identidad o ficha incorrecta; nunca bloquear indefinidamente sin soporte.

**Estado biométrico (paralelo, no bloquea `ACTIVO`):**
`NO_ENROLADO → ENROLAMIENTO_EN_CURSO → ENROLADO → (REENROLAMIENTO_REQUERIDO) / REVOCADO`; rama `ENROLAMIENTO_FALLIDO → REVISION_MANUAL`.
Porcentaje de completitud ≠ validación de pertenencia ≠ estado biométrico.

## B. Sesión
`PROGRAMADA → INICIADA → (EN_DESCANSO ↔ INICIADA) → CERRADA` o `PROGRAMADA → INCIDENCIA → REPROGRAMADA/CANCELADA`.
Configurable: T+15 min alerta al instructor, T+25 escalamiento a coordinación (solo ejemplos). El inicio tardío del instructor no debe falsear las tardanzas de los aprendices.

## C. Check-in pasivo por cámara (spec 14)
`OBSERVADO (cámara, t, score, calidad) → IDENTIFICADO / NO_CONCLUYENTE`.
Según el modo del ambiente:
- `SOMBRA`: solo métricas, sin efecto.
- `ASISTIDO`: `IDENTIFICADO → SUGERIDO → CONFIRMADO_POR_INSTRUCTOR`.
- `AUTOMÁTICO`: `IDENTIFICADO (score ≥ umbral alto) → REGISTRO_CONFIRMADO`; `NO_CONCLUYENTE → REVISION`.
Deduplicación por `session_id + learner_id`: la primera observación válida fija la llegada.

**Contingencia 1:1 (opcional, desactivada por defecto):** `INTENTO → PAD_OK/ERROR → MATCH_OK/ERROR → REGISTRO_CONFIRMADO/REVISION`.
**Manual:** `MARCA_INSTRUCTOR` (siempre disponible).

## D. Asistencia
`SIN_MARCA → PRESENTE / TARDE / TARDE_PROVISIONAL / PENDIENTE_REVISION / SIN_DATOS_CAMARA → AUSENCIA_PROVISIONAL → AUSENCIA_CONFIRMADA`.
- `SIN_DATOS_CAMARA` y `PENDIENTE_REVISION` nunca pasan a ausencia sin la revisión del instructor.
- Salida anticipada y permisos: evento `SALIDA_AUTORIZADA` registrado por una persona; modifica el tiempo computable, no el estado de llegada.
- Justificación independiente: `NO_ENVIADA → ENVIADA → EN_REVISION → APROBADA/RECHAZADA → APELADA/RESUELTA`.
Una ausencia justificada **no** equivale a presencia. Toda corrección genera un evento con autorización.

## E. Alertas
Una regla periódica idempotente consulta las ausencias *sin justificar* por periodo y alcance. Crea `alert_rule_hit` y notifica a los destinatarios. Las alertas pasan por `ABIERTA → ATENDIDA/DESCARTADA` con razón. Sin castigo automático.

## F. Mensajes
`BORRADOR → ENVIADO → ENTREGADO → LEIDO`; conservar error y reintento cuando aplique; limitar envíos.
