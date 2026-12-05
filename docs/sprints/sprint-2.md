# Sprint 2 — "Identidad completa (cierre de M1)" **[PROPUESTA]**

Duración: 2 semanas · Rama base: `main` (tras fusionar `sprint-1/fundaciones`)
**Objetivo:** cerrar M1 (identidad y acceso): un usuario invitado activa su cuenta, recupera su contraseña sin enumeración, los roles privilegiados usan MFA y el inicio de sesión con Google queda disponible; Sprint 1 queda cerrado y documentado.

Estructura para Jira: 1 épica (M1) · historias · subtareas. Estimación en puntos (Fibonacci).

| Clave sugerida | Tipo | Resumen | Pts | Depende de | Criterio de aceptación |
|---|---|---|---|---|---|
| S2-00 | Historia | Cierre de Sprint 1: threat model STRIDE v0, sección de desarrollador en README, actualizar reporte, commit + PR | 3 | — | PR de `sprint-1/fundaciones` con CI verde; threat model en `docs/threat-model/` |
| S2-01 | Historia | Recuperación de contraseña sin enumeración | 5 | S2-00 | Respuesta idéntica exista o no la cuenta; token de un solo uso, hash en BD, expira en 30 min; revoca todas las sesiones al cambiar; correo vía Mailpit en dev; auditado |
| S2-02 | Historia | Invitaciones de alta institucional (Coordinación/superadmin) | 5 | S2-00 | Solo quien tiene `identity.users.invite` en el alcance invita; enlace de un solo uso; el invitado define su contraseña; no hay escalada de rol |
| S2-03 | Historia | MFA TOTP para roles privilegiados (**bloqueada por C11**: ¿obligatorio para instructores?) | 8 | S2-00 | Enrolamiento con QR, códigos de recuperación hasheados; secreto TOTP cifrado; throttle propio; obligatorio para superadmin (y según C11) |
| S2-04 | Historia | Inicio de sesión con Google OIDC | 8 | S2-02 | PKCE + state + nonce; solo vincula a cuentas existentes/invitadas (sin autoalta por OIDC); dominio permitido configurable |
| S2-05 | Historia | Gestión de sesiones: listar y cerrar mis sesiones; rotación de ID tras cambio de privilegios | 3 | S2-00 | Cerrar otra sesión surte efecto inmediato; auditado |
| S2-06 | Historia | Pantallas web: recuperar contraseña, aceptar invitación, MFA, "mis sesiones" | 5 | S2-01..05 | axe sin violaciones; mensajes neutros; responsive |
| S2-07 | Tarea | Pruebas de seguridad M1: IDOR, enumeración (tiempos), fuerza bruta en reset/MFA, CSRF en nuevas rutas | 3 | S2-01..05 | Suite en CI; prueba de arquitectura sigue exigiendo política en cada ruta |
| S2-08 | Tarea | Pista H: levantamiento de un aula piloto (medidas, iluminación, red) para M8 | 2 | — | Ficha de aula en `docs/research/` (no bloquea código) |

**Total:** 42 pts (S2-03 condicionado a C11; si no se decide, 34 pts).

**Riesgos:** C11 sin decidir (mitigación: superadmin obligatorio ya, el resto como configuración); credenciales OAuth de Google (requieren proyecto en Google Cloud del SENA o de prueba).
**Definition of Done:** CI verde, migraciones reversibles, cobertura ≥ 85 % en `identity/domain`, pruebas negativas, sin secretos en logs, ADR si cambia una decisión (OIDC, MFA).
**Fuera del sprint:** M2 directorio académico (Sprint 3), autorregistro de aprendices (M3).
