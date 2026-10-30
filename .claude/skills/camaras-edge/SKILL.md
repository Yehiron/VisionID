---
name: camaras-edge
description: Integra RTSP/ONVIF, gateway local y monitor de vídeo con permisos, sin exposición de streams.
---
# Skill: camaras-edge
Lee `plan.md` y las specs `10-centro-de-mando-y-camaras.md`, `11-pwa-sara.md`, `12-seguridad-registro-ciclo-vida.md` cuando correspondan.

## Trabajo
Integra RTSP/ONVIF, gateway local y monitor de vídeo con permisos, sin exposición de streams.
Implementa cambios mínimos y verificables con pruebas unitarias, integrales, negativas y de autorización. Nunca asumas disponibilidad de cámaras, GPU, contrato SMS, aprobación de biometría o credenciales institucionales. No conectes los sistemas de verificación facial individual con identificación/seguimiento de personas en videovigilancia. Asegura auditoría y reversibilidad.

## Salida
Diseño, dependencias, cambios, pruebas ejecutadas y pendientes, evidencia, amenazas y decisiones bloqueantes.

## Requisito de aula 360°
Consulta `specs/14-checkin-camara-360.md`. Diseña ingesta RTSP/ONVIF, evaluación fisheye/dewarping y mediciones por sector; no asumas que 4K permite reconocer a todos. Ubicación recomendada en `docs/research/01-camaras-aula.md` (entrada + panorámica frontal). Las observaciones afectan la asistencia solo según el modo del ambiente (SOMBRA/ASISTIDO/AUTOMÁTICO).
