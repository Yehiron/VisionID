# Modelo de amenazas STRIDE v0 — Identidad y plataforma

**Alcance:** lo implementado en la rama `sprint-1/fundaciones`: login local, sesión, CSRF, autorización RBAC+ABAC, auditoría, outbox/worker, logging y entorno Docker. **No cubre** biometría, cámaras, SARA ni PWA; cada uno tendrá su propio modelo antes de implementarse.
**Fecha:** 2026-12-05 (actualizado con VID-56) · **Estado:** v0, revisión obligatoria al cerrar cada hito (M1, M2, M5, M8).
**Leyenda:** ✅ implementado y con prueba automatizada · 🟡 parcial · ⏳ pendiente (con hito).

## 1. Activos
| Activo | Sensibilidad |
|---|---|
| Credenciales locales (hash Argon2id) | Alta |
| Tokens de sesión y CSRF | Alta |
| Asignaciones de rol (`role_grants`) | Alta: definen qué ve cada persona |
| Registro de auditoría | Alta: evidencia ante reclamos |
| `SARA_SECRET_KEY` (HMAC de identificadores) | Alta |
| Correos y nombres de usuarios | Media (dato personal) |

## 2. Fronteras de confianza
1. **Navegador ↔ API** (HTTP, internet/LAN institucional). Todo lo que llega es no confiable.
2. **API ↔ PostgreSQL / Redis** (red interna de Docker). Credenciales por variables de entorno.
3. **Worker Celery ↔ PostgreSQL / Redis** (red interna).
4. **Desarrollador ↔ repositorio / CI** (GitHub).

## 3. Amenazas por categoría

### S — Suplantación
| Amenaza | Control | Estado |
|---|---|---|
| Fuerza bruta de contraseñas | Throttle por cuenta (3 fallos → 60 s, escalamiento hasta 900 s) y por IP (umbral 30, pensado para aulas que comparten IP) | ✅ |
| Enumeración de cuentas por mensaje o tiempo | Misma respuesta 401 para cuenta inexistente o clave errada; verificación Argon2 ficticia cuando no existe la cuenta; el bloqueo aplica igual a correos inexistentes | ✅ |
| Robo de cookie de sesión por XSS | Cookie `__Host-` HttpOnly, Secure, SameSite=Lax; CSP `default-src 'none'` en la API; lint web prohíbe `dangerouslySetInnerHTML` y `localStorage` | ✅ |
| Fijación de sesión | Token nuevo de 256 bits en cada login; CSRF rotado en login | ✅ |
| Reutilización de cookie tras logout | Sesión revocada en BD; prueba con la cookie conservada → 401 | ✅ |
| Robo de credenciales de cuentas privilegiadas | MFA TOTP, obligatorio para superadmin, coordinación y vigilancia (plan.md) | ⏳ VID-14 (C11: decidir si también instructores) |
| Recuperación de contraseña como vector | Respuesta 202 idéntica exista o no la cuenta; token de 256 bits generado por el worker (nunca en claro en BD ni outbox), solo hash, un solo uso, 30 min; enlace en el fragmento `#`; límite por correo e IP; revoca todas las sesiones | ✅ VID-56 |

### T — Manipulación
| Amenaza | Control | Estado |
|---|---|---|
| CSRF | Double-submit cookie (SameSite=Strict) + cabecera `X-CSRF-Token` + verificación de `Origin`/`Referer`; prueba de arquitectura exige CSRF en toda ruta insegura | ✅ |
| Alterar o borrar auditoría | Cadena de hash + trigger que bloquea UPDATE/DELETE/TRUNCATE; `verify_chain` detecta manipulación | ✅ |
| Bombardeo de correos de recuperación a una víctima | 3 solicitudes por correo y ventana; luego espera creciente | ✅ VID-56 |
| Inyección SQL | SQLAlchemy Core con parámetros; sin SQL concatenado | ✅ |
| Asignación masiva (campos extra en el body) | Modelos Pydantic explícitos | ✅ |
| Dependencias comprometidas | `uv.lock` / `package-lock.json`, `pip-audit`, `npm audit` en CI | 🟡 7 avisos moderados en dependencias de lint (dev), sin parche disponible |

### R — Repudio
| Amenaza | Control | Estado |
|---|---|---|
| Negar un login, logout o intento denegado | Evento auditado con actor, resultado, `request_id` e IP pseudonimizada (HMAC) | ✅ |
| Negar cambios de rol | Auditoría de cambios de asignación | ⏳ VID-16 (no hay API de asignación aún) |

### I — Divulgación de información
| Amenaza | Control | Estado |
|---|---|---|
| Contraseñas o tokens en logs | Redacción obligatoria por claves y patrones; pruebas que buscan contraseña, token de sesión y token de recuperación en los logs; verificado también en los logs reales de Docker (API y worker) | ✅ |
| Eco del input en errores de validación | Los errores 422 nunca devuelven lo enviado (RFC 9457) | ✅ |
| Acceso horizontal entre organizaciones (IDOR) | ABAC por `organization_id` resuelto desde la ruta; prueba 403 contra otra organización | ✅ |
| Datos personales en auditoría | Contexto redactado; sin correos en claro (prueba) | ✅ |
| Documentación de la API expuesta | `/docs` deshabilitado en staging y producción | ✅ |
| Fuga entre organizaciones por error de código | Row-Level Security en PostgreSQL como segunda barrera | ⏳ M2 |
| Secretos en el repositorio | gitleaks en pre-commit y CI; `.env` ignorado | ✅ |

### D — Denegación de servicio
| Amenaza | Control | Estado |
|---|---|---|
| Bloquear la cuenta de otra persona a propósito | Sin bloqueo permanente: solo enfriamientos temporales | ✅ |
| Agotar CPU con Argon2 | Throttle por IP antes de verificar; parámetros configurables | 🟡 falta límite global de peticiones en el proxy |
| Evento del outbox que falla siempre | Backoff exponencial y dead-letter tras 8 intentos | ✅ |
| Caída de Redis | `/health/ready` lo reporta | 🟡 sin Redis el login responde 500 (falla cerrado, nadie entra); falta un mensaje de indisponibilidad claro |

### E — Elevación de privilegios
| Amenaza | Control | Estado |
|---|---|---|
| Ruta sin política de acceso | Prueba de arquitectura: toda ruta declara exactamente una política (`public()` o `require()`) | ✅ |
| Permisos en caché tras revocarlos | Los permisos se cargan en cada petición; prueba de revocación inmediata | ✅ |
| Usuario sin rol accede a algo | Deny-by-default; prueba con usuario sin roles → 403 | ✅ |
| Dominio acoplado a infraestructura | import-linter con 3 contratos en CI | ✅ |
| Contenedor como root | Imagen de API con usuario no root `sara` | ✅ |

## 4. Riesgos residuales aceptados en v0
1. 7 avisos moderados de `npm audit` en dependencias de desarrollo (no llegan a producción).
2. Sin rate limit global en el borde: se resolverá con el proxy de despliegue (decisión de infraestructura pendiente).
3. Sin MFA: ninguna cuenta privilegiada real existe todavía; solo datos ficticios.

## 5. Próxima revisión
Al cerrar el Sprint 2 (recuperación de contraseña, MFA, sesiones), o antes si cambia una frontera de confianza.
