# Lecciones — errores reales y su arreglo

Cada punto pasó produciendo «Un paseo en el parque». No repetirlos.

## 1. Confirmar qué significa «animación» para el usuario

El pedido fue «hazme una animación de 20 segundos» y se construyó una pieza de **motion graphics / tipografía cinética**. El usuario quería **animación 3D de personajes, animales y objetos**. Se rehizo todo. **Regla:** si el usuario no especifica el estilo, preguntar en una línea antes de construir (3D con personajes vs motion graphics vs video IA). Cuesta un mensaje; rehacer costó media hora.

## 2. El Chromium de `@sparticuz/chromium` no arranca «tal cual»

- `require("@sparticuz/chromium")` devuelve la clase en `.default` (`executablePath` es método estático, no función del objeto raíz).
- El paquete **solo extrae sus librerías del sistema (al2023.tar.br) cuando detecta AWS Lambda**. Fuera de Lambda falla con `libnspr4.so: cannot open shared object file`. **Arreglo:** `inflate()` manual de `bin/al2023.tar.br` + `LD_LIBRARY_PATH=/tmp/al2023/lib` en el env del hijo + `FONTCONFIG_PATH=/etc/fonts` para que haya fuentes del sistema (DejaVu). Ver `pipeline-produccion.md` §1.
- Las descargas de Playwright (`playwright install`) y de Chrome de Puppeteer están **bloqueadas** (CDNs no permitidos). No intentar más de una vez.

## 3. Módulos ESM no cargan desde `file://`

`<script type="module">` con `import * as THREE from "./vendor/three.module.js"` da error de CORS en `file://`. **Arreglo:** servir la carpeta con `python3 -m http.server 8001 --bind 0.0.0.0 --directory <carpeta>` y cargar `http://localhost:8001/index.html`. En el navegador del usuario (preview de Arena) funciona igual.

## 4. No validar JavaScript con el parser de Python

`python3 -c "import ast; ast.parse(script_js)"` lanza errores falsos («invalid decimal literal» en un comentario). **Arreglo:** extraer el JS y correr `node --check archivo.js`. (`sed -n '/^<script>/,/^<\/script>/p' index.html | sed '1d;$d' > /tmp/x.js`)

## 5. Orden de dependencias en `updateScene(t)`

La pelota «en la boca del perro» se calculaba con la posición del perro **antes** de que el perro se moviera en ese frame: en saltos directos (seek a t=12) aparecía en cualquier lado. **Arreglo:** mover primero al personaje y al perro, y calcular la pelota **al final** (antes de la cámara), con `dog.updateWorldMatrix(true, true)` + `dogHeadG.getWorldPosition(v)` + offset `applyQuaternion(dog.quaternion)`.

## 6. Las patas de un animal que corre por +x se mueven en `rotation.z`

Con `rotation.x` las patas oscilan **de lado** (baile raro). El swing adelante/atrás para un cuerpo alineado al eje X es `rotation.z` del pivote de la pata. Ojo: para el **personaje** que mira a +z (cámara) el swing correcto es `rotation.x`. Depende de la orientación del cuerpo.

## 7. El perro «no arrancaba» a perseguir la pelota

`easeInOutCubic` empieza muy lento: a 0.4 s del inicio apenas se había movido un 3 %. Se veía como si ignorara la pelota. **Arreglo:** `easeOutCubic` para la persecución (arranque rápido) y subir el ramp del ciclo de patas (`seg(t, 8.75, 8.95)`).

## 8. Brazo que cruza el pecho (Euler XYZ aplica Rz primero)

El saludo con `rotation.z` negativo metía la mano hacia el centro del cuerpo (gesto de «saludo militar» tapando la cara). Para un brazo derecho, **`rotation.z` positivo lo abre hacia afuera**. Fórmula verificada: saludo `rotation.x≈-2.55`, `rotation.z≈+0.7` (mano arriba, al lado de la cabeza); caricia `rotation.x≈-1.0`, `rotation.z≈+0.55`. Calcular siempre la posición final de la mano con la cadena de rotaciones antes de dar por buena la pose.

## 9. «Sentado» que parecía desmayo

`dogBody.rotation.z = -0.32` hundía la nariz en el césped. Para un perro orientado a +x, el sentado es `rotation.z` **positivo** (nariz arriba) + patas traseras plegadas (`rotation.z≈1.15`) + leve descenso del cuerpo.

## 10. La pelota «flotaba» en la mano

Offset fijo `charX + 0.42` sin considerar la rotación del personaje (al girar hacia la cámara la mano se desplaza). **Arreglo:** guardar la mano como `pivot.userData.hand` y leer su `getWorldPosition` cada frame. El «recogido» del suelo se hace como `lerpVectors(suelo, mano, easeOutCubic(seg(t, 4.15, 4.45)))` para que se vea intencional y no un teletransporte.

## 11. La UI nunca va en el MP4

Los botones «repetir/pausa» y el glifo ⏸ (que sale como **caja** con DejaVu, que no trae U+23F8) quedaron en el primer render. **Arreglo:** en modo captura, `controls.style.display = "none"`. Y en overlays: solo texto plano, sin glifos Unicode raros.

## 12. WAAPI: un solo reloj, easing por keyframe

Dos animaciones sobre la misma propiedad con `fill: both` se pisan (la segunda mantiene su estado inicial desde t=0). **Arreglo:** una sola animación por elemento de duración = pieza completa, con offsets en fracción y `easing` **por keyframe** (gobierna el tramo que empieza ahí). Igual sirve el `updateScene(t)` a mano (lo que usa esta skill): es más legible para escenas 3D.

## 13. Nubes que se iban todas a un lado

Wrap mal escrito: `x = -22 + (… % 44) + 22` daba `[0, 44)`. **Arreglo:** `x = ((i·8.5 + t·speed) % 44 + 44) % 44 - 22` (doble módulo por si el término es negativo).

## 14. Costumbre de entrega

Primero subir el MP4 a Drive y **comprobar el enlace**, y solo entonces hablar de borrar del repo. Los MP4 no se commitean salvo petición explícita del usuario («guárdalo en el repo»). Ver `checklist-entrega.md`.
