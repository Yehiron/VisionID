# Spec 09 — Registro de decisiones pendientes (no asumir)
- **ADR-001:** ~~pendiente~~ **APROBADA 2026-10-09** — base jurídica para biometría de mayores y menores declarada por el responsable del proyecto. Falta archivar la referencia documental (acta, autorización, DPIA).
- **ADR-002:** fuente de verdad para fichas, instructores y matrícula (importación SENA, API autorizada o administración).
- **ADR-003:** prueba de identidad inicial: quién valida que fotos/plantilla corresponden al aprendiz.
- **ADR-004:** ~~pendiente~~ **DECIDIDA 2026-10-09** — check-in pasivo por cámaras de aula, sin que el aprendiz se acerque; contingencia: confirmación del instructor; 1:1 desde el teléfono, opcional. Ver spec 14.
- **ADR-005:** regla de tardanza en escenarios de instructor tardío y horarios modificados.
- **ADR-006:** límite de justificación, autoridad de aprobación, criterios de apelación y coordinación.
- **ADR-007:** umbrales de alerta y si se cuentan sesiones, horas o porcentaje; diferenciar ausencias justificadas.
- **ADR-008:** plazos de conservación de imágenes/plantillas, ubicación de infraestructura y proveedores.
- **ADR-009:** disponibilidad, concurrencia y política offline institucional.
- **ADR-010:** alcance de voz/IA (P1) y visualización de cámaras (P2) conforme autorizaciones.
Cada ADR incluirá contexto, opciones, decisión, consecuencias, aprobador y fecha.

- **ADR-011:** especificación y ubicación exacta de cámara 360° (fisheye vs PTZ), video útil por rostro, condiciones de aula, servidor edge.
- **ADR-012:** objetivos cuantitativos de precisión (FAR/FRR/FTA, latencia) para pasar cada ambiente de SOMBRA → ASISTIDO → AUTOMÁTICO. El fundamento jurídico ya está aprobado (ADR-001).
