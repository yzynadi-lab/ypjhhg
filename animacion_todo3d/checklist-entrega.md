# Checklist de entrega — animación 3D

Antes de decir «listo»:

## Construcción
- [ ] Estilo 3D confirmado con el usuario (personajes/animales/objetos, no motion graphics)
- [ ] Historia en 3–5 tiempos con Lead (personaje), Support (animal) y objetos vivos (cola, nubes, pájaros)
- [ ] `updateScene(t)` puro y determinista; orden de dependencias correcto (personaje → animal → objetos → cámara)
- [ ] Posiciones dependientes con `getWorldPosition`/`applyQuaternion` tras `updateWorldMatrix`

## Revisión visual (antes del render largo)
- [ ] `grab.js` corriendo con los tiempos clave de CADA acto
- [ ] Cada PNG abierto y corregido (poses, orientación de animales, manos, offsets)
- [ ] Animales orientados hacia donde se mueven (nunca correr de espaldas)
- [ ] Ninguna mano tapando caras ni cruces raros de brazos

## MP4
- [ ] `ffmpeg -i` confirma duración exacta (ej. `00:00:20.00`) y 1920×1080 @ 30 fps
- [ ] 2–3 frames extraídos **del MP4** comprobados visualmente
- [ ] Sin controles de UI ni glifos Unicode raros en pantalla

## Entrega
- [ ] MP4 subido a Google Drive y **enlace comprobado** (abre y reproduce)
- [ ] Enlace entregado al usuario
- [ ] Código + herramientas en GitHub (rama asignada por la plataforma)
- [ ] MP4 en GitHub solo si el usuario lo pidió explícitamente; si Drive falla, avisar y no borrar nada
