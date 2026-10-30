# Spec 10 — Centro de mando y cámaras (función comprometida, despliegue por etapas)

## Escenarios
- Dos cámaras piloto: una panorámica 360° en aula con autorización institucional y otra en acceso/zona restringida de prueba. Visualización de streams para operadores autorizados; diagnóstico de estado y conectividad.
- Zonas con polígonos por cámara, horario de control, restricciones y destinatarios; eventos de detección de **persona** sin identificar rostro.
- Cruce con registro de visitantes o credenciales para sugerir revisión de acceso; cuando el estado es desconocido, el mensaje debe decir **«verificar autorización»**, no «intruso confirmado».
- Roles: vigilancia puede reconocer y resolver casos en cámaras asignadas, coordinación puede validar excepciones, superadmin configura reglas; todos auditados.

## Pipeline
Cámara IP RTSP/ONVIF → Gateway NVR edge aislado → detector objeto/zona → MQTT/event adapter → FastAPI event engine → caso persistente → dashboard + PWA push → ack/escalamiento. Vídeo en navegador vía gateway WebRTC/HLS sujeto a tokens temporales. No poner stream RTSP crudo en frontend.

## Hardware y sizing
Auditar inventario antes de comprar. Ver compatibilidad ONVIF Profile S/T, RTSP, PoE, códecs, resolución real, lente, FOV, ubicación, lux, movimiento, red y coste de analítica. 4K o 360° sólo si pruebas lo justifican. Dimensionar servidor edge por FPS simultáneo, codec y modelo; probar exactamente dos streams primero.

## AC
1. Se ven dos streams autorizados; un usuario sin permiso no abre ni adivina URL.
2. Una persona entra en polígono de prueba y se crea un incidente **revisable**, idempotente, sin identificar su nombre.
3. Vigilante puede confirmar autorizado/falsa alarma/escalado con motivo.
4. Notificación llega a los destinos configurados cuando canal habilitado; si falla, queda pendiente y escala según política.
5. Cámaras desconectadas indican falta de datos, nunca «zona vacía».
6. No capturar audio ni retener vídeo por defecto; retención y señalización dependen de política aprobada.
7. Evidencia de test de falsas alarmas, notificación tardía y pérdida de red.

## Capacidad separada y condicionada
Localizar a alguien específico consultando múltiples cámaras por su cara, reconocimiento 1:N de transeúntes y seguimiento persistente **no son equivalentes al check-in de aula de conjunto cerrado**. Exigen revisión institucional de finalidad, derechos, necesidad, proporcionalidad, precisión, oposición y alternativas. No construir identificación masiva sin autorización y diseño específico.

## Dependencia con check-in de aula
El aula usa sus propias cámaras y el edge para el check-in pasivo (ver `docs/research/01-camaras-aula.md`), pero el centro de mando de vigilancia NO hereda permisos ni plantillas de reconocimiento facial del módulo académico. Ver `14-checkin-camara-360.md`.
