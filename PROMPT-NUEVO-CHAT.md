# Prompt para arrancar un chat nuevo con la Skill Universal

Copiá y pegá el bloque **Prompt completo** en un chat nuevo (con Google Drive conectado,
si es posible). Reemplazá lo que está entre `[ ]` y mandá.

---

## Prompt completo (recomendado)

```
Quiero que hagas un video siguiendo MI Skill Universal, que está en mi Google Drive.
Leela primero, completa, antes de escribir una sola línea de guion.

Carpeta principal (pública):
https://drive.google.com/drive/folders/1o_CbU-SkWcqjlNNjOEBJWEv01Hy_LXSd

Archivos que tenés que leer sí o sí, en este orden:
1. Skill Universal/SKILL.md
   https://drive.google.com/file/d/1oRD_9ISS0ia6cmDRmmZySf1E4JZrMzEJ/view
2. Skill Universal/pipeline-produccion.md (el paso a paso)
   https://drive.google.com/file/d/1j7agHg-B_cQPFCFVXRNzMNzkPlxGPdLo/view
3. Skill Universal/guion-onizuka.md (estructura del guion)
   https://drive.google.com/file/d/12o2TCKCWCNR-MdvVOyydJaAhLuxqH32L/view
4. Skill Universal/lecciones.md (errores que ya cometimos: no los repitas)
   https://drive.google.com/file/d/1fDdj-8b5oCBzQYXUybJdPg1Sl5ERpstf/view
5. Skill Universal/checklist-entrega.md (nada se entrega sin pasar esto)
   https://drive.google.com/file/d/1RlbkbUahMigTbNMWw0zgB9DdNNt0GXa-/view
6. animacion_nijima/SKILL.md y animacion_nijima/cuentas/perfiles.json
   (cómo se dibuja el personaje y qué cuenta usa qué perfil)
   https://drive.google.com/file/d/1IY3dMZsUrZIgO0OuiQScI-aHpIbRNGHl/view
   https://drive.google.com/file/d/1M0uQe-k-NBV382aaXqbjpZS1DcdLthUf/view

Los scripts que la skill manda usar están en:
- animacion_nijima/scripts/ (render_chibi_3d, render_modelos, cronologia_video,
  overlay_subs_reel_hd, overlay_subs_reel, agregar_imagenes_referenciales)
- Skill Universal/scripts/

Si no podés abrir los links, decímelo y te los paso de otra forma; no inventes la skill.

EL VIDEO QUE QUIERO:
- Tema: [TEMA DEL VIDEO]
- Cuenta / personaje: [1 a 7]
- Duración: [1:10 si es parte de la serie de 7 / ~10 s si es suelto]
- Tono: [informativo / historia / dato curioso]

Reglas que ya están en la skill y quiero que respetes al pie de la letra:
- Voz en español, sin música de fondo. Nunca aceleres por encima de 1,30.
- Subtítulos en MAYÚSCULAS, contorno negro y la palabra clave en caja roja.
- Fotos solo de Pexels o Unsplash, con licencia libre, y no se repite la misma imagen.
- Formato vertical 720x1280.
- El audio de la voz sale del archivo de Drive que te indique
  (si te digo "audio_1", usá solo los primeros 10 s, sin inventar ni sustituir la voz).
- Antes de entregar, pasá el checklist-entrega.md completo y mostrame el resultado.
- Entregá el MP4 en Drive (carpeta de la serie o del video) y dejá también la copia
  en el repo: no se borra de GitHub.

Empezá mostrándome el guion y el plan (escenas, fotos, timing) ANTES de renderizar.
```

---

## Prompt corto (si querés ir rápido)

```
Leé mi Skill Universal de Drive y hacé un video con ella:
https://drive.google.com/drive/folders/1o_CbU-SkWcqjlNNjOEBJWEv01Hy_LXSd
(entrá a Skill Universal/SKILL.md y seguí el pipeline-produccion.md)

Video: [TEMA], cuenta [1-7], duración [1:10 / 10 s], vertical 720x1280,
voz en español sin música, subtítulos en mayúsculas con palabra clave en caja roja,
fotos de Pexels o Unsplash. Mostrame el guion antes de renderizar y entregá el MP4
en Drive sin borrar la copia del repo.
```

---

## Si querés la skill entera de una

Paquete completo (skills + scripts + tests + modelos + documentación):

https://drive.google.com/file/d/1yuMfMJ1tSmfoWXo-usfGQKqGttVpD4Ay/view

Árbol completo del proyecto:

https://drive.google.com/drive/folders/1VurTXg-sU-FWP5As24THi9_ZexQYPGnu

---

## Tres cosas que evitan el 90% de los problemas

1. **Que lea la skill primero.** Si empieza a escribir el guion antes de abrir `SKILL.md`,
   se saltea la estructura de Onizuka y el resultado no se parece a tus videos.
2. **Que te muestre el guion y el plan antes de renderizar.** Cambiar el guion cuesta
   un mensaje; cambiar el video cuesta 20 minutos de render.
3. **Que entregue en Drive y en GitHub.** Drive para compartir, GitHub como respaldo.
