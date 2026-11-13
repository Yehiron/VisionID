# ADR-0001 — Monolito modular con servicios segregados

- **Estado:** Aceptada
- **Fecha:** 2026-10-09
- **Aprobador:** responsable del proyecto
- **Specs relacionadas:** 04, 13, 14; `docs/00-diagnostico-arquitectura-sprint1.md` §3

## Contexto
Equipo pequeño, dominio con varios contextos (identidad, académico, asistencia, biometría, cámaras, comunicaciones) y dos componentes con exigencias distintas: el dato biométrico (sensible) y el procesamiento de vídeo (corre en la sede).

## Opciones consideradas
1. Microservicios por contexto.
2. Monolito modular + servicios separados solo donde lo exige la seguridad o la ubicación física.

## Decisión
Opción 2. `apps/api` (FastAPI) es un monolito modular con paquetes por bounded context; hexagonal (domain / application / infrastructure / presentation) en los contextos críticos. Solo dos servicios aparte: `services/biometric` (red aislada, plantillas cifradas) y `services/video-edge` (nodo en la sede). Los workers comparten el código del monolito.

## Consecuencias
- Despliegue y pruebas simples; transacciones ACID entre contextos del núcleo.
- Las fronteras entre contextos se vigilan con `import-linter` en CI.
- Si un contexto necesita escalar aparte, se podrá extraer siguiendo sus puertos.
