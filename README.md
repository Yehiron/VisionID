# Asistencia Inteligente — paquete para Claude Code

Documentación de arranque (sin código de aplicación), basada en el levantamiento de requisitos. El reconocimiento facial **es requisito obligatorio del producto**, sujeto a validación jurídica, consentimiento/base habilitante, minimización y alternativa cuando no pueda utilizarse legalmente o falle.

## Uso
1. Descomprime este ZIP en la raíz del repositorio.
2. Abre Claude Code en esa carpeta.
3. Pide: `Lee CLAUDE.md y plan.md; revisa specs/. Presenta el plan para el primer sprint y desarrolla solo la primera tarea del MVP con pruebas.`
4. Las skills viven en `.claude/skills/<nombre>/SKILL.md`. Claude puede cargarlas por contexto o invocarlas con `/arquitectura`, `/backend`, `/frontend`, `/reconocimiento-facial`, `/seguridad-privacidad`, `/testing-qa`, `/product-owner`.
5. No se presupone acceso a cámaras reales, datos biométricos reales, credenciales institucionales ni aprobación del SENA.

## Archivos principales
- `plan.md`: estrategia, fases, arquitectura, dependencias y criterios de salida.
- `specs/01-producto-y-alcance.md`: requisitos y decisiones.
- `specs/02-historias-usuario.md`: backlog y criterios de aceptación.
- `specs/03-flujos-y-estados.md`: procesos y máquinas de estados.
- `specs/04-arquitectura.md`: servicios y despliegue.
- `specs/05-datos-y-api.md`: esquema lógico y endpoints propuestos.
- `specs/06-biometria.md`: verificación facial, consentimiento, riesgos y fallbacks.
- `specs/07-seguridad-permisos.md`: autorización, auditoría y privacidad.
- `specs/08-pruebas-y-done.md`: matriz de pruebas, calidad y entregas.
- `specs/09-decisiones-abiertas.md`: ADR y dudas por validar.

## Actualización v2.0
Incluye plan por hitos H0–H7, centro de mando con dos cámaras piloto, zonas restringidas mediante detección de persona + verificación de autorización, SARA, PWA y alertas; seguridad OIDC, ciclo de vida, 3 nuevas specs y 5 nuevas skills. El reconocimiento facial es requisito obligatorio del MVP.

**Identidad aprobada:** SARA. Consultar `specs/13-patrones-y-condiciones.md` para patrones y condiciones del sistema.

## Actualización 2.2 — Cámara 360°
**v2.3:** check-in pasivo por cámaras de aula (el aprendiz solo entra), con identificación de conjunto cerrado por ficha y modos SOMBRA → ASISTIDO → AUTOMÁTICO. Base jurídica aprobada. SARA para todos los roles. CI en GitHub Actions. Lee `specs/14-checkin-camara-360.md`. No debe confundirse con reconocimiento continuo en zonas de vigilancia.
