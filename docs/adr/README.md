# Registro de decisiones de arquitectura (ADR)

Fuente única de ADR del proyecto. **Numeración secuencial de 4 dígitos (`ADR-0001`).** Las referencias antiguas de las specs 09 y 13 (ADR-001…017, con números duplicados) quedan sustituidas por esta tabla (C2, aprobada el 2026-11-12).

Cada ADR decidido tiene su archivo (`NNNN-titulo.md`) a partir de la [plantilla](0000-plantilla.md). Los pendientes solo figuran aquí hasta que se decidan.

| ADR | Tema | Estado | Archivo | Antes era |
|---|---|---|---|---|
| ADR-0001 | Monolito modular + hexagonal + servicios segregados (biometría, edge) | Aceptada 2026-10-09 | [0001](0001-monolito-modular.md) | spec 04/13 |
| ADR-0002 | Sesión en servidor con cookie (BFF) + CSRF, sin JWT en el navegador | Aceptada 2026-10-09 | [0002](0002-sesion-cookie-bff.md) | nuevo |
| ADR-0003 | Base jurídica del tratamiento biométrico (mayores y menores) | Aceptada 2026-10-09 — **falta referencia documental** | [0003](0003-base-juridica-biometria.md) | 09/ADR-001 |
| ADR-0004 | Fuente de verdad de la matrícula | Pendiente | — | 09/ADR-002, 13/ADR-015 |
| ADR-0005 | Prueba de identidad para el enrolamiento | Pendiente | — | 09/ADR-003 |
| ADR-0006 | Check-in pasivo por cámaras de aula | Aceptada 2026-10-09 | [0006](0006-checkin-pasivo.md) | 09/ADR-004 |
| ADR-0007 | Reglas de tardanza, descansos y salidas | Pendiente | — | 09/ADR-005 |
| ADR-0008 | Justificaciones y apelaciones | Pendiente | — | 09/ADR-006 |
| ADR-0009 | Umbrales de alertas de inasistencia | Pendiente | — | 09/ADR-007 |
| ADR-0010 | Retención biométrica y ubicación de infraestructura | Pendiente | — | 09/ADR-008, 13/ADR-012 |
| ADR-0011 | Disponibilidad, RTO/RPO y operación offline | Pendiente | — | 09/ADR-009, 13/ADR-014 |
| ADR-0012 | Proveedor de modelo facial y PAD | Pendiente | — | 13/ADR-011 |
| ADR-0013 | Hardware de cámaras y nodo edge | Propuesta (ver `docs/research/01-camaras-aula.md`) | — | 09/ADR-011, 13/ADR-013 |
| ADR-0014 | Objetivos de precisión para los modos SOMBRA → ASISTIDO → AUTOMÁTICO | Pendiente | — | 09/ADR-012 |
| ADR-0015 | Google OIDC institucional | Pendiente | — | 13/ADR-016 |
| ADR-0016 | Escalamiento por SMS/llamada | Pendiente | — | 13/ADR-017 |
| ADR-0017 | Alcance de SARA (voz/LLM) | Parcial: multi-rol aceptado 2026-10-09; proveedor LLM/STT pendiente | [0017](0017-sara-multirol.md) | 09/ADR-010 |
| ADR-0018 | Workers con Celery + Redis | Aceptada 2026-11-12 | [0018](0018-workers-celery.md) | nuevo |
| ADR-0019 | CI en GitHub Actions | Aceptada 2026-10-09 | [0019](0019-ci-github-actions.md) | nuevo |
