# ADR-0006 — Check-in pasivo por cámaras de aula

- **Estado:** Aceptada
- **Fecha:** 2026-10-09
- **Aprobador:** responsable del proyecto
- **Specs relacionadas:** 14 (rectora), 06, 03

## Contexto
El objetivo es que los aprendices no se acerquen a ninguna cámara, quiosco ni teléfono para registrar asistencia.

## Opciones consideradas
1. Selfie 1:1 desde el teléfono.
2. Quiosco en el aula.
3. Identificación pasiva por cámaras del aula.

## Decisión
Opción 3: identificación 1:N de **conjunto cerrado** (solo la ficha de la sesión activa), ejecutada en el edge. Cada ambiente opera en modo SOMBRA → ASISTIDO → AUTOMÁTICO; el avance exige métricas (ADR-0014). Contingencia: confirmación del instructor; 1:1 + PAD desde el teléfono, opcional y desactivado por defecto.

## Consecuencias
- Requiere cámaras bien ubicadas (ADR-0013) y medición en campo.
- Una observación registra llegada, no permanencia; la no identificación produce "pendiente", nunca ausencia.
