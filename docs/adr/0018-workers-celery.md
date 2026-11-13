# ADR-0018 — Workers con Celery + Redis

- **Estado:** Aceptada
- **Fecha:** 2026-11-12
- **Aprobador:** responsable del proyecto
- **Specs relacionadas:** 04, 13

## Contexto
Se necesitan tareas en segundo plano (relay del outbox, recordatorios de sesión no iniciada, cierres, retención) y tareas programadas.

## Opciones consideradas
1. Celery + Redis (con beat para programación).
2. Dramatiq + APScheduler.

## Decisión
Celery + Redis como broker. El worker comparte el código de `apps/api` (entrypoint `sara.worker`). El outbox transaccional sigue siendo la fuente de verdad: Celery transporta, no garantiza exactly-once; los consumidores son idempotentes.

## Consecuencias
- Ecosistema maduro, reintentos y beat incluidos.
- Configuración conservadora: `acks_late`, `task_reject_on_worker_lost`, prefetch 1, serializador JSON.
