# Spec 07 — Seguridad, privacidad y permisos
## Matriz resumida
| Acción | Aprendiz | Instructor | Bienestar/Coord. | Superadmin |
|---|---|---|---|---|
| Ver propia asistencia | Sí | — | Según caso | Según finalidad |
| Ver aprendices por ficha | No | Solo asignadas | Según delegación | Según finalidad |
| Validar perfil en ficha | No | Asignadas | Sí | Administración excepcional |
| Crear/invitar instructor | No | No | Sí | Asignar permisos, no operación habitual |
| Revisar excusa | Crear propia | Asignadas | Casos/escalamiento | Solo con necesidad |
| Corregir registro | Solicitar | Solicitar | Autorizar/revisar | Supervisar/auditar |
| Configurar umbrales | No | No | Según delegación | Sí |
| Administrar permisos | No | No | Limitados | Sí |
| Biometría | Propia | No ver plantillas | No ver plantillas | No ver plantillas |
## Controles
RBAC+ABAC deny by default; MFA obligatorio para personal privilegiado; principio de mínimo privilegio y separación de funciones; detección de IDOR; auditoría append-only; protección de archivos; HTTPS; cifrado en tránsito y reposo; KMS; secret manager; protección de sesiones y CSRF; backups; retención y eliminación.
### Privacidad
La biometría está clasificada como dato sensible en Colombia. Validar Ley 1581 de 2012 y normas/aplicaciones sectoriales con asesoría jurídica institucional. Información clara, finalidad limitada, derechos de titulares, soporte de base jurídica y alternativas. No asumir que la inscripción del alumno legitima cualquier tratamiento de biometría.
### IA
Sólo funciones de lectura previamente autorizadas, ninguna respuesta sobre personas fuera de alcance, consultas registradas y enmascaradas, guardrails contra prompt injection y exportación masiva.
