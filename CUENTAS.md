# Cuentas — contrato obligatorio v2

**Esta regla se aplica desde cualquier entrada:** Skill Universal, `skill/`, `/animacion_nijima` o un pedido de video directamente. Versión: `cuentas-v2`.

## Selección antes del guion y del render

Si el usuario pide un video para **Cuenta N**, el protagonista es el personaje asignado a N. No es un número de escena, estilo, voz ni plataforma. No usar el personaje original como reemplazo por conveniencia. La regla de cuenta tiene prioridad sobre el pelo castaño/remera negra de los ejemplos antiguos.

| Cuenta | Identidad que DEBE aparecer |
|---|---|
| 1 | Castaño corto con mechón, remera negra, pantalón oscuro. |
| 2 | Rulos negros, anteojos redondos, buzo mostaza. |
| **3** | **Melena oscura hasta los hombros, raya al costado, campera VIOLETA y remera clara. NO el castaño de remera negra.** |
| 4 | Rubio hacia arriba, campera de jean, remera marfil. |
| 5 | Pelirrojo ondulado, pecas, remera verde, pantalón beige. |
| 6 | Rodete oscuro, aros pequeños, suéter bordó. |
| 7 | Canoso, barba corta, camisa azul con mangas dobladas. |

## Puerta de control: NO comenzar el render largo sin estos pasos

1. Resolver la cuenta indicada. Si falta en un pedido por cuenta, está fuera de 1–7 o es ambigua, preguntar. No cambiar la cuenta indicada por una usada antes. Una frase presentada como ejemplo de instrucciones no inicia un video.
2. Leer `animacion_nijima/cuentas/README.md` y el perfil en `animacion_nijima/cuentas/perfiles.json`. Abrir **el JPG de esa cuenta** con el visor. No basta leer la tabla o mencionar la cuenta en el título.
3. Crear la carpeta nueva del video y guardar `personaje.json` con el selector. Comparar su número con el pedido; no aceptar un manifiesto de otro proyecto.
4. Usar `animacion_nijima/cuentas/render_actor.py` o adaptar **la construcción completa por capas de ese perfil**. El renderer debe consumir el perfil seleccionado. Prohibido usar `make_head()`/`make_torso()` de un ejemplo con sus parámetros por defecto y decir que es otra cuenta; cambiar únicamente un texto o la remera tampoco cumple.
5. Renderizar una prueba del personaje y un frame de la escena real antes de la voz/render largo. Revisar cabello, prenda, paleta y accesorios contra el JPG aprobado. Si no coincide, detenerse y corregir. La prueba de actor sola no certifica que el renderer del video lo utilice.
6. Durante la animación se pueden cambiar expresiones, poses, movimiento y entorno, no la identidad fija. Si una prenda o accesorio requiere adaptar la animación, hacerlo: no eliminarlo para reutilizar el personaje antiguo. No sustituir la animación por un JPG estático.
7. Revisar al menos cuatro frames del **MP4 final**, incluyendo después de cambios de escena, contra la referencia de la cuenta. Registrar el resultado en `revision.md` y conservar `personaje.json` en el ZIP de producción. El selector y los tests no reconocen automáticamente la identidad visual de un video arbitrario: la revisión visual es obligatoria.

### Comandos desde la raíz del paquete o repositorio

```sh
mkdir video-ejemplo-cuenta-3
python3 animacion_nijima/cuentas/seleccionar.py --cuenta 3 \
  --salida video-ejemplo-cuenta-3/personaje.json
python3 animacion_nijima/cuentas/render_actor.py --cuenta 3 \
  --manifiesto video-ejemplo-cuenta-3/personaje.json
```

El segundo comando imprime la ruta de una prueba PNG transparente en `/tmp`. No genera el video. Para el renderer real importar `actor` y pasar **explícitamente** la cuenta, el tiempo y la expresión; integrar las acciones del guion con las capas del personaje. No existe una cuenta por defecto en ese adaptador.

## Falta un recurso: detenerse, nunca sustituir

Si no existen el catálogo, la referencia o el constructor, **no generar con Cuenta 1**. Pedir el paquete completo actualizado o recuperar los archivos de la versión correcta del repositorio. Tampoco afirmar que una cuenta quedó aplicada solo porque el manifiesto contiene su número.

## Uso en otro chat

Las conversaciones y los archivos que ya cargaron no se actualizan retroactivamente. Los cambios de una rama de trabajo tampoco aparecen automáticamente en `main`.

- Cargar/descomprimir **`skills-cuentas-v2.zip`** completo; no enviar solo un `SKILL.md` ni mezclarlo con archivos antiguos.
- Este paquete incluye `Skill Universal/`, `skill/` y `animacion_nijima/` con el catálogo y los siete JPG. También están sincronizados los ZIP de nombres habituales.
- Pedir: «Usa la versión cuentas-v2. Haz [tema] con Cuenta 3. Antes de producir confirma el perfil y revisa la referencia». Debe identificar melena oscura y campera violeta.
- En un checkout Git, verificar que contiene esta versión y `animacion_nijima/cuentas/perfiles.json`; no asumir que `main` ya está actualizado. No cambiar de rama sin autorización de la plataforma.

Las referencias aprobadas y los videos anteriores no se modifican con esta corrección. Los ZIP de skill previos a esta versión se conservan en `versiones-anteriores-skills/pre-cuentas-v2/`.
