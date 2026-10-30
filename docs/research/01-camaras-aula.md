# Research — Cámaras para check-in pasivo en aula

**Fecha:** 2026-10-09 · **Estado:** recomendación para compra del piloto; **ninguna cámara ha sido probada todavía**.
**Fuentes:** fichas de fabricante y distribuidores (ver §7). Las cifras de cobertura son **cálculos teóricos** que deben validarse en el aula real (M8).

---

## 1. El criterio que manda: píxeles por metro sobre el rostro

| Nivel | Densidad | ≈ píxeles sobre un rostro de 16 cm | Uso |
|---|---|---|---|
| IEC 62676-4 "identificación" (2014) / "characterize" (2025) | 250 px/m | ~40 px | Reconocimiento por un **humano** que revisa |
| Recomendación habitual para reconocimiento **automático** | ~500 px/m | ~80 px | Software de reconocimiento facial |

La norma IEC 62676-4 está pensada para operadores humanos; para analítica por software la propia literatura de Axis indica que aplican otras definiciones, y ~500 px/m es una referencia secundaria, no un requisito normativo. **Usaremos 500 px/m como objetivo de diseño y 250 px/m como mínimo para revisión humana.**

Fórmula aproximada (centro de la imagen, cámara de frente):

```
px/m ≈ (píxeles horizontales ÷ campo de visión en grados) × (57,3 ÷ distancia en metros)
```

## 2. Comparativa teórica de tipos de cámara

| Tipo | Ejemplo | Resolución / FOV | px/grado | Distancia máx. a **500 px/m** | Distancia máx. a **250 px/m** |
|---|---|---|---|---|---|
| Fisheye 360° 12 MP (techo) | Hanwha XNF-9013RV, Axis M4318-PLVE | 3008×3008 / ~182–187° | ~16 | **~1,8 m** | ~3,7 m |
| Panorámica multisensor 180° 13 MP | Axis P3818-PVE | 5120×2560 / 180° | ~28 | **~3,3 m** | ~6,5 m |
| Panorámica dual 180° 8 MP | Hikvision DS-2CD2387G2P-LSU/SL | 5120×1440 / 180° | ~28 | **~3,3 m** | ~6,5 m |
| Domo 4K varifocal, gran angular | Axis P3278-LV (sucesor de P3268-LV) | 3840×2160 / ~100° | ~38 | **~4,4 m** | ~8,8 m |
| Domo 4K varifocal, angular cerrado | ídem a ~53° | 3840×2160 / ~53° | ~72 | **~8,3 m** | ~16 m |

### Conclusiones
1. **Una fisheye 360° de techo, sola, no es adecuada para identificar a todo el grupo.** Con 12 MP solo alcanza ~500 px/m a menos de 2 m; además, en el techo ve coronillas y rostros inclinados, y la proyección fisheye comprime los bordes. El dewarping corrige la geometría, pero no añade píxeles. Sirve muy bien para **conteo de personas, cobertura y evidencia de ocupación**.
2. **En un aula, los aprendices miran hacia el tablero.** Una cámara en la pared frontal recibe rostros frontales; una de techo, no. La ubicación pesa más que los megapíxeles.
3. **La puerta es el mejor punto de captura:** todos pasan por ella de frente, a 2–4 m, de uno en uno o en grupos pequeños. Es un check-in **sin acercarse a nada**: el aprendiz solo entra. Además da la **hora real de llegada**, que una cámara panorámica no garantiza (alguien puede estar ocluido durante 20 minutos y aparecer "tarde").

## 3. Configuración recomendada para el aula piloto

| Cámara | Función | Ubicación | Recomendación premium | Alternativa económica |
|---|---|---|---|---|
| **A — Entrada** (principal para check-in) | Identificar a cada persona al entrar y registrar la hora de llegada | Interior del aula, frente a la puerta, a 2,3–2,6 m de altura, encuadre de 2–4 m de profundidad | Axis P3278-LV (4K, varifocal motorizado) | Domo 8 MP varifocal motorizado Hanwha serie X/P o Hikvision serie DeepinView/AcuSense (verificar ficha) |
| **B — Panorámica frontal** (cubre el "360° útil" del aula) | Reconfirmar presencia al inicio y tras descansos; cubrir a quien entró sin ser identificado | Pared frontal (lado del tablero), 2,3–2,6 m, mirando a los aprendices | Axis P3818-PVE (13 MP, 180°) | Hikvision DS-2CD2387G2P-LSU/SL (8 MP, 180°) — confirmar montaje en pared y firmware |
| **C — Fisheye 360° techo** (opcional, para comparar) | Conteo, ocupación y medición comparativa de la modalidad 360° pedida originalmente | Centro del techo | Axis M4318-PLVE (12 MP) | Hanwha XNF-9013RV / QNF-C9010 (12 MP) |

**Recomendación:** comprar **A + B** para el piloto. Añadir **C** solo si se quiere documentar con mediciones propias que la fisheye no alcanza para identificar (es lo que pide la spec 14), o si se va a usar para conteo. Si el aula mide más de ~7 m de fondo, B no cubrirá las últimas filas a 500 px/m: hay que añadir un segundo domo 4K en la pared frontal, con un ángulo más cerrado hacia el fondo.

> Nota: llamamos "cobertura 360° del aula" al resultado de A + B (todo el espacio queda cubierto y todos los que entran pasan por A). No depende de una única lente fisheye.

## 4. Ficha técnica mínima (neutral para cotización/licitación)
- RTSP y **ONVIF Profile S** (y T si se requiere H.265 por ONVIF). Verificar la conformidad en la base de productos de ONVIF por número de modelo.
- H.264 y H.265; mínimo **15 fps** a resolución completa con WDR activo.
- **WDR ≥ 120 dB** real (las ventanas generan contraluz).
- Enfoque y zoom **motorizados** en los domos (calibración remota sin escalera).
- PoE (802.3af/at) y montaje en pared o techo según la ubicación.
- Seguridad: firmware firmado, arranque seguro, HTTPS, 802.1X, usuarios con contraseñas únicas, desactivar servicios cloud/P2P del fabricante, compromiso de actualizaciones de firmware.
- Sin audio (no se capturará audio; desactivar micrófono si existe).
- Analítica en cámara **no requerida**: el reconocimiento corre en el edge de SARA. La detección de personas en cámara es útil, pero opcional.

## 5. Resto del kit del piloto
| Elemento | Recomendación | Comentario |
|---|---|---|
| Switch | PoE+ gestionable, VLAN dedicada a cámaras | Las cámaras sin salida a Internet |
| Nodo edge | Equipo con GPU NVIDIA (p. ej. Jetson Orin NX 16 GB o mini-PC con GPU de gama media) | **No dimensionar sin medir**: el benchmark con 2–3 streams es la primera tarea de M8 |
| Iluminación | Medir lux en los puestos; cortinas o reubicación si hay contraluz | Afecta más que la resolución |
| NVR | No necesario | Política de no grabación por defecto |

## 6. Consideraciones de proveedor
- **Hikvision y Dahua:** buena disponibilidad y precio en Colombia. Tienen restricciones de compra en EE. UU. (NDAA) y un historial de vulnerabilidades de firmware. Es relevante para la línea comercial futura, y obliga a reforzar el aislamiento de red.
- **Axis y Hanwha:** precio superior (el P3818-PVE y el M4318-PLVE rondan los USD 1.000 en distribuidores de EE. UU.; el precio local está por cotizar). Tienen mejores funciones de ciberseguridad (por ejemplo, Axis Edge Vault) y documentación.
- En cualquier caso, el diseño de SARA es **agnóstico al fabricante** (adaptador RTSP/ONVIF).

## 7. Fuentes
- Axis — Pixel density based on IEC 62676-4:2025: https://whitepapers.axis.com/en/pixel-density-based-on-iec-62676-4-2025
- Axis — Pixel density based on IEC 62676-4:2014: https://whitepapers.axis.com/en-us/pixel-density-based-on-iec-62676-4-2014
- Axis P3818-PVE: https://www.axis.com/en-au/products/axis-p3818-pve
- Axis M4318-PLVE (distribuidor): https://ipsecuritydepot.com/axis-m4318-plve-12mp-ai-ir-ultra-high-definition-panoramic-outdoor-ip-camera-02511-001/02511-001
- Axis P3268-LV / sucesor P3278-LV: https://www.networkwebcams.co.uk/axis-p3268-lv-indoor-varifocal-dome-ip-camera/
- Hanwha XNF-9013RV (datasheet): https://download.securityrussia.com/DataSheet_XNF-9013RV_240304_RU.pdf
- Hanwha QNF-C9010: https://www.123securityproducts.com/brand-highlights/hanwha/hanwha-wisenet/wisenet-q-series/qnfc9010.html
- Hikvision DS-2CD2387G2P-LSU/SL: https://www.use-ip.co.uk/hikvision/turret/hikvision-ds-2cd2387g2p-lus-sl.html
- ONVIF perfiles: https://www.onvif.org/profiles/

**Pendiente de verificar con las fichas oficiales del fabricante antes de comprar:** lente exacta, conformidad ONVIF, fps con WDR, montaje en pared (Hikvision) y precios locales.
