# Spec 06 — Reconocimiento facial (v2.3)

> La **modalidad de check-in** la rige `14-checkin-camara-360.md` (check-in pasivo por cámaras de aula, identificación 1:N de conjunto cerrado por ficha). Esta spec regula el **enrolamiento**, el servicio biométrico, la protección de plantillas y el **1:1 + PAD**, que queda como contingencia opcional.

## Objetivo y límites
- **Enrolamiento:** captura única y guiada del rostro del aprendiz durante el registro, para construir su plantilla.
- **Identificación en aula (spec 14):** compara los rostros observados **solo** contra la galería de la ficha de la sesión activa.
- **1:1 + PAD (contingencia, deshabilitado por defecto):** el aprendiz, desde su propio teléfono y con sesión autenticada, verifica que es la persona enrolada. Solo cuando el instructor o coordinación lo habilitan para una sesión.
- **Excluido:** 1:N contra toda la base, identificación en pasillos o CCTV, búsqueda de personas entre cámaras, vigilancia continua, reconocimiento de emociones.

## Base jurídica
Aprobada por el responsable del proyecto el 2026-10-09 para mayores y menores (con autorización de su representante); la referencia se archiva en el ADR de base jurídica. Se mantienen: aviso, finalidad explícita (asistencia), revocación, derechos del titular y auditoría de accesos.

## Requisitos funcionales
- **Enrolamiento** desde el teléfono del aprendiz durante el registro, o asistido por Bienestar/instructor: instrucciones, una sola cara, calidad (pose, iluminación, nitidez), varias vistas (frontal y ligeramente laterales, para parecerse a lo que verán las cámaras del aula) y PAD en la captura.
- **Vinculación de identidad:** el instructor valida que la persona enrolada corresponde al aprendiz de su ficha (validación de pertenencia, HU-05). Método exacto: ADR de prueba de identidad.
- **No bloqueante:** sin enrolamiento, la cuenta puede estar `ACTIVA` y la asistencia se registra por el flujo manual del instructor.
- **Re-enrolamiento** cuando la calidad de identificación en aula baje de forma sostenida, o a petición del aprendiz.
- Plantillas cifradas (cifrado de sobre con KMS) y segregadas en la base del servicio biométrico. Las imágenes de enrolamiento son efímeras: se descartan tras generar la plantilla, salvo fundamento documentado.
- **Galería por sesión:** el servicio biométrico entrega al edge un paquete cifrado con las plantillas de la ficha, con expiración igual al fin de la sesión; el edge lo mantiene solo en memoria.
- Umbrales calibrados en el aula real; medir FAR/FRR/FTA por cámara, sector y condiciones, y diferencias entre grupos, sin almacenar etiquetas sensibles innecesarias.
- Si la identificación falla o es inconclusa: revisión del instructor; nunca sanción ni ausencia automática.
- Revocación del consentimiento → borrado de la plantilla y salida de las galerías futuras; derechos de acceso, corrección y supresión; auditoría de accesos.
- Sin datos de producción en desarrollo o demos; usar datos sintéticos o de participantes que consintieron.

## Interfaz interna (servicio biométrico)
- `POST /internal/biometric/enroll` — captura → plantilla; responde `enrolled | rejected | inconclusive` y un código.
- `POST /internal/biometric/verify` — 1:1 con nonce de desafío (contingencia).
- `POST /internal/biometric/session-gallery` — galería cifrada de la ficha para un nodo edge autenticado (mTLS) y una sesión `INICIADA`.
- `DELETE /internal/biometric/subjects/{ref}` — revocación y borrado.
- Ninguna respuesta incluye embeddings ni imágenes.

## Amenazas y mitigaciones
Suplantación en el enrolamiento (PAD y validación del instructor), foto o pantalla frente a la cámara del aula (múltiples observaciones y cámaras, revisión de anomalías), nodo edge comprometido (galería mínima y efímera, mTLS, disco cifrado), robo de plantillas, fugas en S3, identificación incorrecta, sesgo, pérdida de conectividad. Defensa por capas y pruebas red-team.

## Puertas
- **Jurídica/institucional:** aprobada (ver arriba).
- **Técnica:** el paso de modo SOMBRA → ASISTIDO → AUTOMÁTICO depende de las métricas (spec 14).
- **Operativa:** formación a instructores, plan de incidentes y calendario de retención.

## Elección de proveedor/modelo
Comparar alternativas por: rendimiento a baja resolución y con pose no frontal (crítico para el aula), licencia comercial, ejecución local en el edge, PAD probado para el enrolamiento, FAR/FRR y costo. No afirmar "antisuplantación garantizada".
