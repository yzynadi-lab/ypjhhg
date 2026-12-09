# Siete personajes para siete cuentas

Propuestas visuales numeradas del 01 al 07. Cada JPG muestra un personaje de cuerpo entero, con igual pose, iluminación y escala para comparar identidades.

## Entrega

`../modelos-siete-cuentas-jpg.zip` contiene **solo los siete JPG individuales**, sin imágenes de revisión, código ni videos. Resolución de cada JPG: **1080 × 1440**, RGB, calidad 96, sin submuestreo cromático. Render interno 2160 × 2880 y reducción LANCZOS.

1. Original: mechón castaño, remera negra.
2. Rulos & mostaza: rulos negros, buzo y anteojos redondos.
3. Melena violeta: cabello oscuro a los hombros y campera violeta.
4. Rubio denim: cabello levantado, campera de jean y remera marfil.
5. Pelirrojo verde: ondas cobrizas, pecas, remera verde y pantalón beige.
6. Rodete bordó: rodete oscuro, aros pequeños y suéter bordó.
7. Canas & azul: cabello canoso, barba corta y camisa de mangas dobladas.

Son **fichas JPG de diseño**, no modelos de malla 3D, archivos Blender ni rigs animados. El sombreado por normales y las proporciones vienen del core Nijima utilizado en los videos. Las variantes se implementan en este proyecto separado; no se han sustituido personajes de los videos existentes. La asignación a cuentas y la aprobación del usuario están pendientes.

## Reproducir las fichas

Python 3.11+ y fuente DejaVu Sans / DejaVu Sans Bold en `/usr/share/fonts/truetype/dejavu/`.

```sh
python3 -m pip install -r requirements.txt
PYTHONDONTWRITEBYTECODE=1 python3 render_modelos.py
```

`nijima_core.py` adapta las funciones de cabeza, sombreado, torso y brazos de `video-mascaras-paz/render_mascaras.py`. `render_modelos.py` define siluetas de cabello, accesorios, ropa y presentación. `perfiles.json` conserva la paleta y descripción de los siete diseños. El script regenera exclusivamente los JPG de esta carpeta.

## Revisión

Se revisaron los siete JPG de cuerpo entero y ampliaciones ×2 de los personajes 02, 03, 06 y 07. Se quitaron líneas de cabello que cruzaban la cara, se corrigió el color de piel de los brazos, se limitaron las líneas del tejido al interior del suéter, se suavizó/texturizó la barba y se elevó el flequillo lateral para despejar las cejas. Los textos están dentro de márgenes; todos los personajes tienen pies, cabello y accesorios completos.

No se usaron fotos, imágenes externas ni generadores de imágenes. Recursos anteriores conservados sin modificaciones.
