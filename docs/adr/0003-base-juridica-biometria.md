# ADR-0003 — Base jurídica del tratamiento biométrico

- **Estado:** Aceptada (declaración del responsable del proyecto)
- **Fecha:** 2026-10-09
- **Aprobador:** responsable del proyecto
- **Specs relacionadas:** 06, 07, 14

## Contexto
Los datos biométricos son datos sensibles (Ley 1581 de 2012). El check-in pasivo trata datos de mayores y de menores de edad.

## Decisión
El responsable del proyecto declara que cuenta con la autorización para el tratamiento biométrico de mayores y de menores (estos últimos mediante su representante).

**Referencia documental: PENDIENTE** (número/fecha de acta, autorizaciones, evaluación de impacto). Debe registrarse aquí antes de procesar rostros reales.

## Consecuencias
- Se habilita el diseño y la implementación del enrolamiento y del check-in pasivo.
- Se mantienen: aviso en el aula, finalidad explícita (asistencia), revocación, derechos del titular, cifrado, retención definida (ADR-0010) y auditoría.
- La biometría nunca bloquea: sin enrolamiento o sin reconocimiento se usa el flujo manual del instructor.
- Antes de incluir a un menor en una galería de sesión, el sistema debe verificar que su autorización está registrada.
