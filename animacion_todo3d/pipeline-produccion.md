# Pipeline de producción — animación 3D por código

Paso a paso técnico reproducible en cualquier sandbox de Arena con Node ≥ 20 y Python 3. Todo funciona **sin sudo** y **sin CDNs externos** (solo `registry.npmjs.org` y `pypi.org`).

## 1. Entorno (una sola vez)

```bash
bash herramientas/instalar-entorno.sh
```

Lo que hace y por qué:

| Componente | De dónde sale | Por qué así |
|---|---|---|
| Chromium headless | `npm i puppeteer-core @sparticuz/chromium` | El binario viaja **dentro** del paquete npm (73 MB `.br`); la descarga de Playwright/Chrome está bloqueada |
| Librerías del sistema (libnss3, libnspr4…) | `@sparticuz/chromium/bin/al2023.tar.br` | El paquete solo las extrae en AWS Lambda: hay que hacer `inflate()` manual y poner `LD_LIBRARY_PATH=/tmp/al2023/lib` |
| ffmpeg | `pip install --user --break-system-packages imageio-ffmpeg` | El binario está dentro del wheel de PyPI (`imageio_ffmpeg.get_ffmpeg_exe()`) |
| three.js | `npm i three` → copiar `build/three.module.js` y `three.core.js` a `codigo/vendor/` | Versionado dentro del proyecto: la escena carga `./vendor/three.module.js` sin internet |
| Fuentes del sistema | `FONTCONFIG_PATH=/etc/fonts` | El config de sparticuz (`/tmp/fonts`) solo ve Open Sans; con el config del sistema hay DejaVu (sans + serif) |

Puntos críticos del lanzamiento de Chromium (ver `capture3d.js`):

```js
process.env.AWS_EXECUTION_ENV = "AWS_Lambda_nodejs22.x"; // dispara la configuración del paquete
const Chromium = require("@sparticuz/chromium").default;  // el export ES una clase (.default)
const { inflate } = require("@sparticuz/chromium");
if (!fs.existsSync("/tmp/al2023/lib/libnspr4.so")) {
  await inflate(".../node_modules/@sparticuz/chromium/bin/al2023.tar.br");
}
// env del hijo: LD_LIBRARY_PATH=/tmp/al2023/lib y FONTCONFIG_PATH=/etc/fonts
```

## 2. Estructura de la escena (`codigo/index.html`)

```
index.html
├── CSS           (overlay: timecode, crédito, controles — ocultables)
└── <script type="module">
    import * as THREE from "./vendor/three.module.js";
    ├── utilidades: clamp01, seg(t,a,b), easeOutCubic, easeInOutCubic, lerp
    ├── renderer + escena: cielo (canvas gradiente), niebla, luces, sombras
    ├── entorno: suelo, sol, nubes, árboles, rocas, flores, pelota
    ├── rigs: char (cabeza, torso, brazos/PIVOTES, piernas/PIVOTES), dog, birds
    ├── cameraAt(t): keyframes {t,pos,look} con easeInOutCubic por tramo
    ├── updateScene(t): TODO el movimiento, función pura del tiempo
    └── controles / modo captura (?capture=1 → window.__seek)
```

**Contrato del modo captura** (la pieza que hace el render determinista):

```js
if (captureMode) {
  document.getElementById("controls").style.display = "none"; // nada de UI en el video
  window.__seek = (t) => { updateScene(t); renderer.render(scene, camera); showTime(t); };
}
```

Reglas del `updateScene(t)`:

1. **Puro**: mismo `t` ⇒ misma imagen, siempre. Sin `Date.now()`, sin `Math.random()` sin semilla, sin estado arrastrado entre llamadas.
2. **Orden de dependencias**: quien es referenciado se mueve primero. En la referencia: nubes → pájaros → personaje → perro → **pelota** (lee mano del personaje y cabeza del perro) → cámara.
3. Antes de leer posiciones de mundo: `obj.updateWorldMatrix(true, true)` y luego `obj.getWorldPosition(v)` / `v.applyQuaternion(obj.quaternion)`.
4. La cámara va al final: `cameraAt(t)`.

## 3. Revisión visual rápida (antes del render largo)

```bash
cd /tmp/render
node grab.js "http://localhost:8001/index.html?capture=1" /tmp/render/check "0,2,6.5,9.3,12,17,19.5"
```

- Levantar antes un servidor estático de la carpeta de la escena: `python3 -m http.server 8001 --bind 0.0.0.0 --directory <carpeta-escena>`. **Obligatorio**: los módulos ESM (`import`) no cargan desde `file://`.
- `grab.js` abre la página, llama `window.__seek(t)` por cada tiempo pedido y guarda PNG. Abrir cada PNG y corregir lo que se vea mal (poses, orientaciones, offsets). Ver `lecciones.md` para los fallos típicos.

## 4. Render completo

```bash
bash herramientas/renderizar.sh "http://localhost:8001/index.html?capture=1" salida.mp4 /tmp/render/frames3d
```

Equivalente en dos pasos:

```bash
node capture3d.js "http://localhost:8001/index.html?capture=1" /tmp/render/frames3d   # 600 PNG ~5 min
"$FFMPEG" -y -framerate 30 -i /tmp/render/frames3d/f_%04d.png \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart salida.mp4
```

Ajustes habituales:

| Parámetro | Dónde | Valor por defecto |
|---|---|---|
| Duración | `DUR` en `index.html` y `capture3d.js` | 20 s |
| FPS | `FPS` en `capture3d.js` (`-framerate` en ffmpeg) | 30 |
| Resolución | `defaultViewport` en `capture3d.js` | 1920×1080 |
| Calidad | `-crf` (más bajo = mejor) | 18 |
| Vertical 9:16 | viewport 1080×1920 + adaptar layout CSS | — |

Tiempo de referencia: ~0.5 s por frame en SwiftShader (600 frames ≈ 5 min).

## 5. Verificación del MP4 (obligatoria)

```bash
"$FFMPEG" -i salida.mp4 2>&1 | grep -E "Duration|Stream"
# esperado: Duration: 00:00:20.00 ... Video: h264 ... 1920x1080 ... 30 fps
"$FFMPEG" -y -ss <t-interes> -i salida.mp4 -frames:v 1 check.png   # mirar el frame
```

Comprobar: duración exacta, resolución/fps, y 2–3 frames extraídos **del propio MP4** (no de los PNG intermedios).

## 6. Entrega

1. **Google Drive** (canal del video): subir el MP4 con `upload_file` y entregar el `webViewLink`.
2. **GitHub**: carpeta `animacion-<tema>/` con `index.html`, `vendor/` y las herramientas usadas. El MP4 solo se commitea si el usuario lo pide explícitamente.
3. Si Drive falla: avisar y dejar el MP4 en el repo (nunca borrar antes de confirmar la copia en Drive).
