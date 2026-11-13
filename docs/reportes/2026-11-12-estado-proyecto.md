# SARA — Reporte de estado del proyecto

**Fecha:** 2026-11-12 · **Repositorio:** `github.com/Yehiron/VisionID` (rama principal, 1 commit: "documentacion")
**Fase actual:** diseño cerrado; **implementación sin iniciar** (esperando la aprobación del Sprint 1).

---

## 1. Resumen ejecutivo
| Área | Estado |
|---|---|
| Requisitos y specs | ✅ Revisados y actualizados a la v2.3 |
| Arquitectura | ✅ Aprobada (2026-10-09) |
| Base jurídica biométrica | ✅ Aprobada por el responsable del proyecto; falta archivar la referencia documental |
| Modelo de check-in | ✅ Definido: pasivo por cámaras de aula, sin que el aprendiz se acerque a nada |
| Investigación de cámaras | ✅ Recomendación lista (teórica, sin pruebas físicas) |
| Roadmap | 🟡 Propuesto (M0–M12), sin aprobación formal |
| Sprint 1 | 🟡 Planificado en detalle, **pendiente de aprobación** |
| Código | ⚪ 0 %: no hay código de aplicación, CI ni pruebas |
| Hardware | ⚪ Sin comprar, sin instalar, sin probar |

**Avance global estimado:** la fase de descubrimiento y diseño está terminada; la construcción está en 0 %.

---

## 2. Lo que está hecho

### 2.1 Diagnóstico y arquitectura — `docs/00-diagnostico-arquitectura-sprint1.md`
- Diagnóstico del repositorio y detección de **12 contradicciones** (C1–C12) y **14 vacíos** de requisitos.
- **Arquitectura aprobada:**
  - Monolito modular FastAPI con bounded contexts y hexagonal donde aporta.
  - Solo dos servicios separados: `services/biometric` (red aislada, plantillas cifradas) y `services/video-edge` (corre en la sede).
  - Sesión por cookie segura (BFF) + CSRF; RBAC + ABAC con deny-by-default y RLS en PostgreSQL.
  - Outbox transaccional, consumidores idempotentes y auditoría encadenada con hash.
  - SSE + Web Push.
- Estructura de carpetas, modelo de datos preliminar (~50 tablas por contexto), roadmap y evaluación de riesgos.

### 2.2 Decisiones tomadas (2026-10-09)
| Decisión | Resultado |
|---|---|
| C1 — 1:N en aula | Identificación de **conjunto cerrado**: solo la ficha de la sesión activa |
| C6 — Biometría y legal | Base jurídica aprobada (mayores y menores). **La biometría nunca bloquea** cuentas ni asistencia |
| Check-in | **Pasivo**. Modos por aula: SOMBRA → ASISTIDO → AUTOMÁTICO, según métricas medidas |
| Contingencia | Confirmación del instructor; 1:1 desde el teléfono del aprendiz, opcional y desactivado por defecto |
| C12 — SARA | Para **todos los roles**, siempre con los permisos de quien pregunta |
| CI | GitHub Actions |

### 2.3 Documentación actualizada a la v2.3
- `CLAUDE.md`, `plan.md` y `README.md`.
- Specs 01, 02, 03, 04, 05, 06, 08, 09, 10, 11, 13 y 14 (la 14 es el documento rector del check-in).
- Skills `reconocimiento-facial` y `camaras-edge`.

### 2.4 Investigación de cámaras — `docs/research/01-camaras-aula.md`
| Cámara | Función | Recomendada | Económica |
|---|---|---|---|
| A — Entrada | Identificación principal y hora de llegada | Axis P3278-LV (4K) | Domo 8 MP varifocal Hanwha/Hikvision |
| B — Panorámica frontal 180° | Reconfirmar presencia al inicio y tras descansos | Axis P3818-PVE | Hikvision DS-2CD2387G2P-LSU/SL |
| C — Fisheye 360° (opcional) | Conteo y ocupación | Axis M4318-PLVE | Hanwha XNF-9013RV |

Hallazgo clave (cálculo teórico): una fisheye 360° de techo solo alcanza resolución de reconocimiento a menos de 2 m. La combinación entrada + panorámica frontal cubre el aula con rostros frontales.

---

## 3. Lo que está pendiente

### 3.1 Bloquea el inicio del código (lo decides tú)
| # | Pendiente | Recomendación |
|---|---|---|
| 1 | Aprobar el **Sprint 1** | Aprobar |
| 2 | C2 — Unificar la numeración de ADR en `docs/adr/` | Sí |
| 3 | Celery o Dramatiq | Celery |
| 4 | C11 — MFA obligatorio para instructores | Sí (ven datos de menores) |

### 3.2 Propuestas sin confirmar (no bloquean el Sprint 1)
- **C3:** check-in pasivo, ya aplicado; falta el visto bueno formal.
- **C4 y C5:** roadmap único M0–M12, con sesiones antes que biometría.
- **C7:** "seguimiento" pasa a ser un caso, no un estado de matrícula; ¿existe el estado `SUSPENDIDO`?
- **C8:** agregar Vigilancia, Portería y Director de grupo a la matriz de permisos.
- **C9:** `organization_id` en todas las tablas (multi-institución).
- **C10:** tablas separadas para observaciones de cámara y check-in 1:1.

### 3.3 Información institucional (necesaria a partir de M2)
| Información | Se necesita en |
|---|---|
| Referencia del soporte jurídico (acta o fecha) | ADR de base jurídica |
| Fuente y formato de la matrícula (SOFIA Plus, CSV, API) | M2–M3 |
| Método de prueba de titularidad del aprendiz | M3 |
| Si los aprendices tienen cuenta Google institucional | M1 (OIDC) |
| Reglas de tardanza, descansos, umbral de inasistencias y plazos de excusas | M4–M6 |
| Política de retención por tipo de dato | M5–M6 |
| Infraestructura de despliegue y disponibilidad esperada | Staging/producción |

### 3.4 Hardware (frente paralelo)
- [ ] Levantamiento del aula piloto: medidas, puerta, tablero, ventanas, iluminación.
- [ ] Cotización local de las cámaras A y B, verificando las fichas oficiales.
- [ ] Switch PoE+ y VLAN.
- [ ] Nodo edge con GPU (dimensionarlo tras el benchmark de M8).

### 3.5 Decisiones técnicas futuras
Proveedor del modelo facial y del PAD; proveedor de LLM y STT para SARA; contrato de SMS o llamadas; metas de precisión (FAR/FRR/FTA) para cada cambio de modo.

---

## 4. Próximos pasos — Sprint 1 (2 semanas, al aprobarse)
**Objetivo:** un repositorio reproducible donde un usuario de prueba inicia sesión, consulta `/me`, recibe 403 fuera de su alcance y todo queda auditado, con el CI en verde.

1. Herramientas de calidad (pre-commit, gitleaks). El repositorio git y el remoto en GitHub ya existen.
2. Esqueletos de `apps/api` (FastAPI) y `apps/web` (React + Vite).
3. Docker Compose: PostgreSQL, Redis, MinIO, Mailpit.
4. Kernel compartido con logging que redacta secretos e imágenes.
5. Primera migración Alembic, reversible.
6. Auditoría append-only con hash encadenado.
7. Motor RBAC + ABAC: el CI falla si un endpoint no declara permiso.
8. Login local con Argon2id, cookie segura, CSRF y cooldown configurable (3 → 60 s).
9. Pipeline de GitHub Actions: lint, tipos, tests, migraciones, SAST y dependencias.
10. ADRs iniciales y threat model.

## 5. Roadmap completo
| Hito | Contenido | Estado |
|---|---|---|
| M0 | Fundaciones | ⏳ Sprint 1 |
| M1 | Identidad y acceso (login, MFA, Google, permisos) | ⏳ Sprint 1–2 |
| M2 | Directorio académico y matrícula | ⚪ |
| M3 | Autorregistro y perfil | ⚪ |
| M4 | Sesiones y asistencia manual | ⚪ |
| M5 | Servicio biométrico y enrolamiento | ⚪ |
| M6 | Excusas, alertas, notificaciones, reportes | ⚪ |
| M7 | PWA y push | ⚪ |
| M8 | Cámaras de aula: base técnica y mediciones | ⚪ (depende del hardware) |
| M9 | Check-in pasivo en producción | ⚪ |
| M10 | Centro de mando y zonas | ⚪ |
| M11 | SARA (todos los roles) | ⚪ |
| M12 | Robustez y expansión | ⚪ |

## 6. Riesgos principales vigentes
1. **Precisión del reconocimiento en el aula:** no está medida; depende de la ubicación de las cámaras y de la iluminación. Se mitiga con el modo SOMBRA y las mediciones de M8.
2. **Retraso en la fuente de matrícula:** bloquearía el autorregistro real; se mitiga con importación CSV.
3. **Hardware sin comprar:** retrasa M8–M9; conviene cotizar ya.
4. **Soporte jurídico sin archivar:** hay que registrar la referencia antes de usar rostros reales.
