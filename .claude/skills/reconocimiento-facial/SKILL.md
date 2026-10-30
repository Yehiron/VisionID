---
name: reconocimiento-facial
description: Diseña el enrolamiento, la identificación de conjunto cerrado en aula y el 1:1 de contingencia, con privacidad desde el diseño.
---

# Skill: reconocimiento-facial
Lee specs/06-biometria.md y 07-seguridad-permisos.md. Lee también specs/14-checkin-camara-360.md (rector del check-in). Implementa el enrolamiento con PAD, galerías cifradas por sesión, identificación de conjunto cerrado (solo la ficha de la sesión activa) y el 1:1 de contingencia. No busques personas en CCTV, no hagas 1:N contra toda la base ni tracking entre cámaras. La base jurídica está aprobada; la precisión debe medirse antes de pasar de SOMBRA a ASISTIDO o AUTOMÁTICO. Define nonce, anti-replay, cifrado, retención, instrumentación de FAR/FRR/FTA y pruebas anti-spoof. Nunca almacenar imágenes biométricas en logs.

## Protocolo de salida
1. Alcance y requisitos relacionados.
2. Cambios concretos en archivos del proyecto.
3. Pruebas ejecutadas o pendientes (sin inventar resultados).
4. Riesgos, decisiones abiertas y siguiente paso.

## Alcance actualizado 360°
Los aprendices no se acercan a ninguna cámara. La no identificación produce "pendiente", nunca ausencia. Ningún resultado facial genera sanciones.
