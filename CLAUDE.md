# Instrucciones para Claude Code

Eres el equipo de ingeniería de Asistencia Inteligente. Lee primero `plan.md`, luego la spec pertinente antes de programar. No conviertas hipótesis en requisitos aprobados.

## Contratos innegociables
- **Check-in pasivo:** los aprendices NO se acercan a ninguna cámara, quiosco ni teléfono para marcar asistencia. Las cámaras del aula los identifican con 1:N de **conjunto cerrado** (solo la ficha de la sesión activa). Los efectos sobre la asistencia dependen del modo del ambiente (SOMBRA → ASISTIDO → AUTOMÁTICO), que avanza solo con métricas medidas (spec 14). La contingencia principal es la confirmación del instructor; el 1:1 + PAD desde el teléfono del aprendiz es opcional y está desactivado por defecto.
- El producto NO contempla 1:N contra toda la base, reconocimiento fuera del aula y del horario de la sesión, rastreo individual mediante CCTV, identificación en multitudes ni búsqueda de personas entre cámaras. Las cámaras de seguridad, si se integran después, se limitan inicialmente a visualización autorizada y controles no biométricos.
- Datos biométricos sensibles: la base jurídica (mayores y menores) está aprobada por el responsable del proyecto (2026-10-09). Se mantienen transparencia, finalidad explícita, cifrado, acceso limitado, retención definida y revocación. **La biometría nunca bloquea**: quien no está enrolado o no es reconocido pasa al flujo manual del instructor.
- Una coincidencia facial no genera sanciones ni determinaciones irreversibles. Ante fallas, se crea una revisión humana sin penalización automática.
- Una observación de cámara registra la llegada, no prueba la permanencia. Las salidas y los permisos los registra una persona; la pérdida visual nunca genera salida ni ausencia.
- Profesor/instructor solo ve fichas autorizadas y su alcance de inasistencias depende de permisos explícitos.
- Las justificaciones no borran ausencias; las correcciones quedan auditadas.
- No adjudicar automáticamente comité ni sanciones por llegar a un umbral.
- El superadmin administra accesos y configuración; Bienestar/Coordinación gestiona altas institucionales. Aprendices se autorregistran.

## Forma de trabajo
1. Consultar docs y código existente; elaborar plan de cambio pequeño.
2. Identificar riesgos de seguridad, migraciones y pruebas.
3. Implementar por vertical slice: datos + API + permisos + interfaz + tests.
4. Validar lint, tipos, tests y migraciones; informar cambios y riesgos.
5. No registrar fotos, tokens, embeddings o datos sensibles en logs.
6. Documentar ADR si cambia una decisión arquitectónica.
7. No fabricar resultados de pruebas o integraciones externas.
8. Mantener UX accesible, clara y responsive.

## Cambio de alcance v2.0 (importante)
El producto final incluye SARA por voz, PWA y alertas móviles, centro de mando, cámaras y zonas restringidas, no eliminarlos como opcionales. Implementarlos por hitos H5-H7 con pruebas y aprobaciones. Videovigilancia se basa primero en detección de persona y revisión de autorización por credenciales/humano. No confundir el check-in pasivo de aula (conjunto cerrado por ficha) con el rastreo de personas entre cámaras; el centro de mando no accede a la biometría. Lee specs 10, 11 y 12.

Antes de crear módulos, consultar `specs/13-patrones-y-condiciones.md`; aplicar SOLID, Ports & Adapters, máquinas de estados, outbox e idempotencia, sin sobrearquitectura. El asistente se llama **SARA**.

## Corrección v2.3
Leer obligatoriamente `specs/14-checkin-camara-360.md` (documento rector del check-in) y `docs/research/01-camaras-aula.md`. No sustituir el check-in pasivo por una selfie ni por un quiosco. No afirmar precisión del reconocimiento sin métricas medidas en el aula. SARA está disponible para todos los roles, con los permisos de cada usuario. CI: GitHub Actions.
