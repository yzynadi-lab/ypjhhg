# Cuentas

**Contrato de entrada cuentas-v2:** leer `../../CUENTAS.md`. El renderer debe consumir el perfil; crear `personaje.json` sin cambiar al actor no cumple. Cuenta 3 nunca se sustituye por el castaño de remera negra.

Asignación fija aprobada por el usuario. **Cuenta 1** a **Cuenta 7** son identidades visuales, no credenciales ni conexiones a redes sociales. No hace falta conectar ninguna cuenta para seleccionar un personaje.

| Selección | Personaje permanente | Referencia aprobada |
|---|---|---|
| **Cuenta 1** | Cabello castaño corto con mechón; remera negra; pantalón oscuro. | [01-original.jpg](jpg/01-original.jpg) |
| **Cuenta 2** | Rulos negros; anteojos redondos; buzo mostaza; zapatillas claras. | [02-rulos-mostaza.jpg](jpg/02-rulos-mostaza.jpg) |
| **Cuenta 3** | Melena oscura hasta los hombros, raya al costado; campera violeta y remera clara. | [03-melena-violeta.jpg](jpg/03-melena-violeta.jpg) |
| **Cuenta 4** | Rubio peinado hacia arriba; campera de jean; remera marfil y pantalón oscuro. | [04-rubio-denim.jpg](jpg/04-rubio-denim.jpg) |
| **Cuenta 5** | Pelirrojo ondulado con pecas; remera verde y pantalón beige. | [05-pelirrojo-verde.jpg](jpg/05-pelirrojo-verde.jpg) |
| **Cuenta 6** | Cabello oscuro con rodete; aros pequeños; suéter bordó. | [06-rodete-bordo.jpg](jpg/06-rodete-bordo.jpg) |
| **Cuenta 7** | Cabello canoso corto; barba corta; camisa azul con mangas dobladas. | [07-canas-azul.jpg](jpg/07-canas-azul.jpg) |

## Cómo interpretar un pedido

- «Haz un video de qué es el amor con la cuenta 1» → protagonista **Cuenta 1**, no un corazón que lo reemplace ni un personaje nuevo. Los corazones pueden ser props de la escena.
- «Ahora sobre la amistad, cuenta 4» → **Cuenta 4**, independientemente de la cuenta usada en el video anterior.
- «Hazlo con Cuenta 7» → personaje canoso, camisa azul, barba y mangas dobladas en todos los planos.
- «Esto es un ejemplo: haz un video…» en una explicación de reglas **no** autoriza iniciar esa producción; solo ilustra cómo seleccionar.
- Si se solicita este sistema sin especificar una cuenta, preguntar cuál. Si el mismo encargo ya establece la cuenta inequívocamente, conservarla. No adivinar ni asumir que el número de escena o la duración es el número de cuenta.
- Cuenta fuera de 1–7 o varias cuentas ambiguas → aclarar antes de producir. Un pedido explícito de varios videos, uno por cuenta, se planifica por separado.

## Identidad que no cambia automáticamente

Mantener peinado, color de cabello y piel, prendas, paleta y accesorios del perfil durante todo el video y entre videos de esa cuenta. Poses, mirada, expresión, parpadeo, gestos, movimiento, props y entorno pueden variar según el guion. No dejar al personaje triste para siempre por haber tratado un tema triste; no quitar los anteojos o la barba por cambiar de escena.

Cambios de vestuario/identidad requieren una petición explícita. Una variación para un solo video no modifica el catálogo permanente. Para cambiar la identidad fija, confirmar que el cambio es permanente, versionar el perfil y conservar las referencias anteriores. Los personajes secundarios no sustituyen al protagonista asignado.

Estas cuentas no asignan automáticamente una voz: usar voz española y el flujo de selección/registro de voz de la skill. Tampoco autorizan publicar en plataformas.

## Recursos y uso técnico

- `perfiles.json`: fuente canónica de parámetros y asignaciones. Incluye checksum de cada JPG aprobado.
- `jpg/`: siete fichas aprobadas, idénticas a la entrega original. Abrir la ficha correspondiente antes de renderizar.
- `nijima_core.py`: copia adaptada del core Nijima con color de cabello/piel, torso, barba y pecas parametrizados.
- `render_modelos.py`: constructor `character(perfil)` que devuelve un sprite RGBA de cuerpo entero y `head(imagen, perfil)` con las siluetas y accesorios aprobados. Carga los parámetros del catálogo, sin una segunda lista de perfiles en código.
- `seleccionar.py`: selector estricto y registro de identidad para el nuevo proyecto.
- `render_actor.py`: adaptador con cuenta obligatoria, expresiones/parpadeo y validación de coincidencia entre cuenta y manifiesto. Sin fallback. No certifica visualmente un MP4 arbitrario.

Desde la raíz del repositorio, con la carpeta del nuevo video ya creada:

```sh
python3 animacion_nijima/cuentas/seleccionar.py --cuenta 1 \
  --salida video-amor-cuenta-1/personaje.json
```

Esto solo escribe la identidad, **no genera un video**. Rechaza sobrescribir el archivo. Copiar al proyecto el perfil seleccionado y la referencia si el ZIP de producción debe ser autónomo; indicar en el README de producción dónde quedó la referencia.

Para reutilizar el constructor en un render del repositorio:

```python
from pathlib import Path
import sys
sys.path.insert(0, str(Path('animacion_nijima/cuentas').resolve()))
from seleccionar import seleccionar
from render_actor import actor

perfil = seleccionar('Cuenta 3')
sprite = actor(cuenta=perfil['id'], t=0, expresion='sonrisa')  # RGBA, sin texto ni fondo de la ficha
```

El constructor base es una **pose estática**, no un rig animado completo. El adaptador añade expresiones y parpadeo, pero no implementa todas las acciones de un guion. Para el video copiar/adaptar el core de la skill y la construcción por capas de esta cuenta: mantener el perfil fijo, animar brazos/ropa juntos, piernas, respiración, cabello, cabeza y accesorios con sus respectivas transformaciones. Los ojos/boca/cejas del core ya admiten expresiones; conectar esos parámetros a la acción del guion. No convertir el video en un pase de JPG ni afirmar que el simple selector anima automáticamente al personaje.

Renderizar a la resolución de trabajo con supersampling suficiente; no agrandar un JPG o sprite pequeño para simular HD. Los JPG son referencias de diseño, no texturas para sustituir los personajes animados.

## Validación antes de entregar cada video

1. Guardar cuenta y perfil en `personaje.json`; incluirlos en el ZIP de producción.
2. Anotar la cuenta en `guion.md`, `momentos.json` y README de ese video.
3. Comparar al menos cuatro fotogramas ampliados con el JPG aprobado de esa cuenta.
4. Verificar cabello, ropa y accesorios después de cada corte del MP4 final.
5. Mantener todas las otras reglas: HD 720×1280/24fps, voz española, movimientos naturales, subtítulos y relojes independientes de escenas y fotos.
6. Conservar los MP4 y recursos previos; no borrar sin autorización explícita del usuario.

## Reproducir fichas sin tocar las aprobadas

```sh
python3 -m pip install -r animacion_nijima/cuentas/requirements.txt
python3 animacion_nijima/cuentas/render_modelos.py --salida /tmp/nuevas-fichas-cuentas
```

La carpeta de salida debe ser nueva. Esta operación no altera el catálogo ni las imágenes aprobadas.
