# Checklist de entrega

## Bloqueo por cuenta (cuentas-v2)

- [ ] Cuenta pedida coincide con `personaje.json`; no se tomó la de un video anterior.
- [ ] JPG aprobado abierto, constructor disponible y renderer conectado al perfil correcto.
- [ ] Frame de escena real aprobado ANTES de render largo; no basta la ficha estática.
- [ ] Cabello, ropa, colores y accesorios comprobados en al menos cuatro frames del MP4 final.
- [ ] Si es Cuenta 3: melena oscura + campera violeta + remera clara; NO personaje original.
- [ ] Si faltan recursos, no se entrega un personaje sustituto; se pide el paquete completo.


Estas son las reglas por defecto. Si el usuario pide explícitamente otra cadencia, disposición o formato, registrar y aplicar esa excepción.

## Guion y planificación
- [ ] Gancho de menos de 10 palabras que contradiga una creencia; remate, cadena de preguntas, término memorable y cierre que vuelve al gancho
- [ ] Guion autoevaluado al menos 9 en `guion.md`; datos verdaderos con fuente y fecha, sin afirmaciones dudosas
- [ ] Guion, duración y `momentos.json` escritos, con una idea y palabra de disparo por momento
- [ ] Cortes de escena cada 6 s: 6, 12, 18… solo si son anteriores al final; último tramo parcial si corresponde
- [ ] Cambios de **las tres fotos** cada 5 s: 5, 10, 15… independientemente de las escenas
- [ ] Momentos de acciones sincronizados con palabras del guion y movimientos planificados en cada escena

## Imágenes referenciales
- [ ] Abierta `imagenes_superpuesta_oficial.png`: 3 rectángulos horizontales arriba, grandes a pequeños de izquierda a derecha, alineados por abajo
- [ ] Tres fotos web relevantes al tema y a lo narrado en cada intervalo; las tres del grupo siguiente son diferentes de las tres anteriores
- [ ] Fotografías legibles, sin marcas de agua, fuente exacta, licencia verificada, autor si aparece y fecha documentados en `fuentes.md`
- [ ] `referencias.json` correcto: `ceil(duración/5)` grupos de 3, rutas existentes, URLs y licencias; último grupo parcial cuando corresponda
- [ ] Fotos recortadas sin deformarse, borde fino y exterior transparente; personajes y subtítulos no tapados

## Animación y voz
- [ ] Render directo 720×1280 @24 fps, nunca upscale desde 540×960; en Nijima: 2× + LANCZOS y render adaptado de un ejemplo
- [ ] Escenas diferentes cada 6 s, con movimientos naturales y relevantes; las fotos no reemplazan a la animación
- [ ] Al menos cuatro frames clave ampliados ×2 revisados; correcciones y re-render (2–3 vueltas); pies apoyados, sombras suaves y nada tapa las caras
- [ ] Si hay vuelo, alas distinguibles de cola y patas replegadas; el clímax visual cae en la frase correspondiente
- [ ] Voz registrada en este chat, duración y actividad real medidas; `atempo` objetivo ≤1,30 y nunca >1,35
- [ ] `timings.json` y SRT comprobados y ajustados con la voz (el reparto proporcional es solo una estimación); líneas legibles y sin cortar
- [ ] Para Nijima, mayúsculas bold, contorno negro y caja roja en `hl`, `--text-y 1000`; para otros estilos, texto debajo de los personajes

## Montaje final y verificación
- [ ] Video base terminado con voz/subtítulos; las tres fotos se añaden después sin perder audio
- [ ] MP4 final de duración exacta, 720×1280, 24 fps, H.264/yuv420p y AAC verificados
- [ ] Frames del MP4 final, con `-ss` después de `-i`, revisados en inicio, final y a ambos lados de cada corte (6 s: 143/144) y cambio de fotos (5 s: 119/120)
- [ ] Las tres fotos están siempre presentes y cambian efectivamente; posiciones, acciones, subtítulos y audio correctos
- [ ] Frames y paneles solo en `/tmp`; ningún `__pycache__` ni temporal en el repositorio

## Entrega descargable
- [ ] Carpeta y ZIP de producción completos, con fuentes y referencias; ZIP sin MP4 ni cachés
- [ ] MP4 subido a Google Drive, enlace y tamaño comprobados, carpeta publicada y enlace anotado en el `README.md` del video
- [ ] MP4 eliminado del repo (`git rm`) **después** de la subida verificada; `git ls-files '*.mp4'` no lo lista
- [ ] `git fetch` antes del push; rebase si el remoto avanzó, nunca force-push; trabajar solo en la rama asignada
- [ ] ZIP verificado mediante `gh api`; enlaces de Drive entregados y MP4 abierto con `present_file`
- [ ] Mensaje con duración, enlace de Drive y confirmación de que el MP4 ya no está en GitHub
