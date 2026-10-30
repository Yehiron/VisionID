# Spec 02 — Historias de usuario priorizadas
Formato: `ID [Prioridad] Como <rol> quiero <capacidad> para <valor>. AC: ...`

## Identidad y fichas
- **HU-01 [P0]** Aprendiz: autorregistrarme con datos mínimos y ficha válida. **AC:** correo único/verificado; rechazo de ficha inexistente; no elevar rol.
- **HU-02 [P0]** Aprendiz: completar mi perfil por etapas. **AC:** porcentaje según campos obligatorios definidos; muestra pendientes; se conserva avance.
- **HU-03 [P0]** Aprendiz: enrolar mi rostro una sola vez mediante captura guiada desde mi teléfono. **AC:** aviso y base jurídica visibles; varias vistas; comprobación de calidad y PAD; transporte seguro; error recuperable; **no bloquea la activación de la cuenta**.
- **HU-04 [P0]** Instructor: ver solo mis fichas y aprendices. **AC:** filtrado backend, prueba negativa de acceso cruzado y control también en exportaciones.
- **HU-05 [P0]** Instructor: validar pertenencia y perfil de aprendices asignados. **AC:** estado separado de porcentaje, acción auditada, rechazo con motivo.
- **HU-06 [P0]** Bienestar: invitar o crear instructores. **AC:** solo personal autorizado; invitación expira; nadie elige rol instructor en registro público.
- **HU-07 [P0]** Superadmin: otorgar y revocar permisos. **AC:** cambios auditados, efecto inmediato, separación de funciones, no autorizar escalada de privilegios accidental.
## Sesiones y check-in pasivo (spec 14)
- **HU-08 [P0]** Instructor: iniciar/cerrar sesión correspondiente al horario. **AC:** no sesiones duplicadas; inicio real y programado; incidencia si inicia tarde.
- **HU-09 [P0]** Aprendiz: quedar registrado como presente **solo con entrar al aula**, sin acercarme a ninguna cámara. **AC:** identificación de conjunto cerrado contra la ficha de la sesión; registro único por sesión; hora de llegada de la cámara de entrada; consulta de mi registro en "Mi asistencia"; operación idempotente.
- **HU-10 [P0]** Aprendiz: si las cámaras no me reconocen, que el instructor me confirme sin que yo haga trámites. **AC:** quedo como "pendiente" (nunca ausente) hasta la revisión del instructor; respuesta trazable; si no estoy enrolado, entro directamente al flujo manual.
- **HU-11 [P0]** Sistema: calcular presente/tarde/ausente provisional. **AC:** umbrales configurables; no penalizar retraso del instructor; exclusiones por cancelación.
- **HU-12 [P0]** Sistema: avisar sesión no iniciada. **AC:** recordatorio tras umbral, escalamiento después de segundo umbral, cancelación de alerta al resolver, sin duplicar notificaciones.
- **HU-13 [P0]** Sistema: ignorar observaciones y check-ins repetidos en la misma sesión. **AC:** unicidad aprendiz/sesión; la primera observación válida fija la llegada; idempotencia ante eventos duplicados del edge y concurrencia.
## Excusas
- **HU-14 [P0]** Aprendiz: consultar faltas y plazos. **AC:** distinción provisional/confirmada; fechas y reglas visibles.
- **HU-15 [P0]** Aprendiz: adjuntar justificación y explicación. **AC:** escaneo de archivos, límite tipo/tamaño, sello temporal, acuse.
- **HU-16 [P0]** Instructor: revisar excusas de sus fichas. **AC:** decisión y razón auditadas, notificación al aprendiz, ausencia original intacta.
- **HU-17 [P0]** Aprendiz: apelar una ausencia o decisión. **AC:** canal dentro del plazo, cambio por autoridad competente y rastro completo.
- **HU-18 [P0]** Sistema: contar inasistencias sin justificar y alertar. **AC:** umbral por horas/sesiones parametrizable, alcance del instructor condicionado por permiso; comité nunca automático.
## Comunicación y administración
- **HU-19 [P0]** Superadmin/rol autorizado: enviar mensajes a fichas. **AC:** destinatarios validados, permisos, entrega/lectura, auditoría.
- **HU-20 [P0]** Instructor: ver tablero por ficha/periodo. **AC:** métricas consistentes con eventos, filtros seguros.
- **HU-21 [P0]** Coordinación: resolver incidencias de horario, suplencia o ausencia de instructor. **AC:** sesión suspendida o reprogramada no genera falta al aprendiz.
- **HU-22 [P0]** Superadmin: consultar auditoría. **AC:** actor, acción, objeto, instante, contexto, sin datos biométricos en el log.
## Evolución
- **HU-23 [P1]** Cualquier rol: consultar a SARA por voz o texto dentro de mi alcance. **AC:** herramientas según el rol (spec 11); SARA actúa con mis permisos; confirmación de filtros; escrituras solo con confirmación (y MFA si son de alto impacto); sin SQL arbitrario; rechazo de consultas fuera de alcance.
- **HU-24 [P1]** Aprendiz: evaluar experiencia del instructor al cerrar trimestre. **AC:** única respuesta por periodo, controles antiabuso, visibilidad restringida a bienestar.
- **HU-25 [P2]** Admin autorizado: acceder a streaming de cámara institucional. **AC:** consentimiento/aviso conforme corresponda, bitácora y mínimo privilegio, sin búsqueda facial.
- **HU-26 [P2]** Portería: registrar visitantes para zonas restringidas con credenciales. **AC:** zona con control de autorización y alerta, sin rastreo biométrico remoto.

- **HU-27 [P0]** Instructor: al iniciar la sesión, ver la lista de mi ficha llenándose sola con quienes las cámaras identifican. **AC:** cámaras vinculadas al ambiente; estado de salud visible; "sin datos de cámara" si hay desconexión; nunca marcado de ausencia por no visibilidad; en modo ASISTIDO confirmo con un toque.
- **HU-28 [P0]** Equipo técnico/Superadmin: operar cada ambiente en modo SOMBRA → ASISTIDO → AUTOMÁTICO según métricas. **AC:** FAR/FRR/FTA por cámara, sector, franja e iluminación; latencia; informe adjunto a cada cambio de modo; cambio con MFA y auditado; en SOMBRA no hay efecto académico.
- **HU-29 [P0]** Instructor/Coordinación: resolver pendientes y no concluyentes desde el panel; opcionalmente habilitar para una sesión el 1:1 + PAD desde el teléfono del aprendiz. **AC:** ninguna decisión disciplinaria automática; 1:1 desactivado por defecto; evento idempotente y auditado.
