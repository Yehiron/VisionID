# ADR-0019 — CI en GitHub Actions

- **Estado:** Aceptada
- **Fecha:** 2026-10-09
- **Aprobador:** responsable del proyecto

## Decisión
Pipeline en `.github/workflows/ci.yml`: lint, tipos, pruebas con PostgreSQL y Redis reales, migraciones (upgrade → downgrade → upgrade), fronteras de módulos, auditoría de dependencias, SAST (Semgrep) y detección de secretos (gitleaks). Un fallo bloquea el merge.
