# ADR-0002 — Sesión en servidor con cookie (BFF) y CSRF

- **Estado:** Aceptada
- **Fecha:** 2026-10-09
- **Aprobador:** responsable del proyecto (aprobación de arquitectura)
- **Specs relacionadas:** 07, 12

## Contexto
La web es la única consumidora de la API. Guardar JWT o refresh tokens en el navegador (localStorage) los expone a XSS y complica la revocación inmediata exigida por HU-07.

## Opciones consideradas
1. JWT de acceso + refresh token en el navegador.
2. Sesión opaca en servidor, cookie HttpOnly, protección CSRF.

## Decisión
Opción 2.
- Token de sesión aleatorio (256 bits); en BD solo se guarda su SHA-256.
- Cookie `__Host-sara_session`: HttpOnly, Secure, SameSite=Lax, Path=/.
- CSRF: double-submit con cookie `__Host-sara_csrf` + cabecera `X-CSRF-Token`, más verificación de `Origin` en métodos no seguros. El token se rota al iniciar sesión.
- Expiración absoluta y por inactividad, ambas configurables; revocación inmediata al cerrar sesión o al cambiar permisos.
- OIDC (Google) se resolverá en el backend (Authorization Code + PKCE) y terminará en esta misma sesión.

## Consecuencias
- Revocación inmediata y sin tokens accesibles desde JavaScript.
- La web y la API deben servirse desde el mismo sitio (proxy); en desarrollo, Vite hace de proxy.
- Una futura app nativa necesitará otro mecanismo (ADR nueva).
