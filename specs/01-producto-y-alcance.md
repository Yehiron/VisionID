# Spec 01 — Producto, usuarios y alcance (v2.3)
## Problema
Asistencias e inasistencias dispersas; excusas difíciles de auditar; inconsistencias de horario y de visibilidad; tiempo de clase perdido llamando lista. Se busca un registro de asistencia **automático por cámaras de aula**, sin que el aprendiz tenga que hacer nada más que entrar.
## Personas y permisos
- Aprendiz: autorregistro, perfil, progreso, enrolamiento facial único, consulta de su asistencia y sus observaciones, excusas y apelaciones. No interactúa con cámaras para marcar asistencia.
- Instructor: solo fichas asignadas; verifica perfil y pertenencia; inicia y cierra la formación; revisa la lista prellenada por las cámaras y los pendientes; revisa excusas; ve alertas limitadas.
- Bienestar/Coordinación: altas e invitaciones de instructores, fichas y asignaciones según delegación, excepciones, apelaciones, incidencias y escalamiento.
- Superadmin: configura permisos, políticas y modos de cámara; acceso global controlado, reportes, mensajes, auditoría. No sustituye el rol operativo de altas.
- Vigilancia/Portería y Director de grupo: ver spec 07 y 10.
- SARA: asistente disponible para varios roles según su alcance (spec 11).
## Requisitos no funcionales
Disponibilidad objetivo por definir; UX web adaptable a móvil (PWA); accesibilidad WCAG 2.2 AA como objetivo; historial inmutable de eventos; aislamiento de biometría; despliegue reproducible; backups cifrados; observabilidad y minimización de datos.
## Éxito del piloto
Check-in pasivo medido (FAR/FRR/FTA por ambiente), tiempo de llamado de lista reducido, registros trazables, revisión operativa de pendientes, cero exposición de fichas cruzadas, gestión completa de excusas y alertas sin duplicados.
## Exclusiones
Identificación 1:N fuera del aula o contra toda la base; reconocimiento facial en CCTV, pasillos o portería; búsqueda o seguimiento de personas entre cámaras; sanción automática; reconocimiento de emociones; evaluación personal automatizada. El 1:N de **conjunto cerrado por ficha durante la sesión** en el aula **sí** está en alcance (spec 14).
