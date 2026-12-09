# Serie de 7 reels verticales (1:10) — cuentas 1 a 7

Siete videos verticales de 1:10, uno por cuenta, con el tema asignado a cada una.
720×1280, 24 fps, voz en español, subtítulos con palabra clave en caja roja y seis fotos
licenciadas superpuestas arriba.

| Cuenta | Tema | Archivo | Peso | Subtítulos | atempo |
|---|---|---|---|---|---|
| 1 | 5 señales de que alguien te está manipulando con gaslighting | `video-gaslighting-cuenta-1/gaslighting-cuenta-1.mp4` | 4.23 MB | 29 | 1.26 |
| 2 | ¿Sabías que...? 7 datos que parecen mentira pero son reales | `video-datos-cuenta-2/datos-cuenta-2.mp4` | 5.14 MB | 27 | 1.26 |
| 3 | 5 películas de cine de culto que casi nadie vio y te van a volar la cabeza | `video-cine-culto-cuenta-3/cine-culto-cuenta-3.mp4` | 4.31 MB | 28 | 1.28 |
| 4 | 5 herramientas de IA gratis que parecen ilegales de lo buenas que son | `video-ia-gratis-cuenta-4/ia-gratis-cuenta-4.mp4` | 4.53 MB | 27 | 1.27 |
| 5 | Antes vs ahora: cómo cambiaron 5 grupos de K-pop desde su debut | `video-kpop-cuenta-5/kpop-cuenta-5.mp4` | 4.82 MB | 28 | 1.30 |
| 6 | El caso real que nunca se resolvió y que todavía da escalofríos (Parte 1) | `video-caso-real-cuenta-6/caso-real-cuenta-6.mp4` | 4.42 MB | 29 | 1.25 |
| 7 | 7 animes poco conocidos que son mejores que los famosos | `video-animes-cuenta-7/animes-cuenta-7.mp4` | 4.18 MB | 29 | 1.30 |

## Cómo se hicieron

1. `serie.json` — guiones definitivos (171–178 palabras) con el gancho al inicio y el cierre
   que invita a comentar, más el plan de escenas, íconos y gestos.
2. `preparar.py` — genera por video `personaje.json` (cuenta fija), `escenas.json`,
   `momentos.json` y `guion.md` con las fuentes de cada dato.
3. `fotos.py` — baja seis fotos por video (Pexels/Unsplash), las divide en dos juegos
   disjuntos y escribe `referencias.json` con URL y licencia de cada una.
4. `audio_sync.py` — ajusta la voz al reloj con atempo ≤ 1,30, reparte pausas y escribe
   `timings.json` (ventanas de subtítulo) y `subtitulos.srt`.
5. `render_serie.py` — render procedural 1440×2560 con supersampling 2× del personaje de
   cada cuenta, fondos temáticos, íconos y gestos; cámara fija por escena.
6. `animacion_nijima/scripts/overlay_subs_reel_hd.py` — quema los subtítulos en mayúsculas.
7. `armar.py` — codifica H.264 + AAC, aplica el retardo de la voz, normaliza a −16 LUFS y
   superpone las fotos con `agregar_imagenes_referenciales.py`.
8. `documentar.py` y `empaquetar.py` — README, fuentes, verificación y ZIP de cada proyecto.

## Verificación

Cada carpeta tiene `verificacion.json` con las métricas reales del MP4: 70,00 s, 720×1280,
24 fps, 1680 frames, audio activo de 0,4 s al final y los seis chequeos en verde
(cuenta correcta, resolución, fps, duración, audio completo, fotos que no tapan la cara).

## Fotografías

Todas las fotos son de Pexels o Unsplash, con licencia de uso libre incluido comercial.
La lista completa con URL y licencia está en `fuentes.md` y `referencias.json` de cada video.

## Descargas

Carpeta en Drive con todo (MP4 + ZIP): https://drive.google.com/drive/folders/1CF2nW-CiKyw-yCud4QUboqGh-KsQoS2i

| Cuenta | Tema | Enlaces |
|---|---|---|
| 1 | 5 señales de que alguien te está manipulando con gaslighting | [MP4](https://raw.githubusercontent.com/yzynadi-lab/ypjhhg/arena/35ce671f-ypjhhg/video-gaslighting-cuenta-1/gaslighting-cuenta-1.mp4) · [Drive](https://drive.google.com/file/d/1GhNo_wqk9t45szKNI0Z3Ej99prguA77e/view) · [proyecto ZIP](https://drive.google.com/file/d/1vTV2E4Br77M7v1WtJWxlhs54v2ZA1a1T/view) |
| 2 | ¿Sabías que...? 7 datos que parecen mentira pero son reales | [MP4](https://raw.githubusercontent.com/yzynadi-lab/ypjhhg/arena/35ce671f-ypjhhg/video-datos-cuenta-2/datos-cuenta-2.mp4) · [Drive](https://drive.google.com/file/d/194My8QUlHPhRH8KcnfDd8y23mh4RGepH/view) · [proyecto ZIP](https://drive.google.com/file/d/1yeHLse69OxAn1BqlsLpX0BZHnUhW9ha6/view) |
| 3 | 5 películas de cine de culto que casi nadie vio y te van a volar la cabeza | [MP4](https://raw.githubusercontent.com/yzynadi-lab/ypjhhg/arena/35ce671f-ypjhhg/video-cine-culto-cuenta-3/cine-culto-cuenta-3.mp4) · [Drive](https://drive.google.com/file/d/1XUcXO5gZ2GBvBB5qfld-7Jz0I-wTuVPG/view) · [proyecto ZIP](https://drive.google.com/file/d/1_s2lXMshMvhNmV59TwN6EYX5ri-C7UmC/view) |
| 4 | 5 herramientas de IA gratis que parecen ilegales de lo buenas que son | [MP4](https://raw.githubusercontent.com/yzynadi-lab/ypjhhg/arena/35ce671f-ypjhhg/video-ia-gratis-cuenta-4/ia-gratis-cuenta-4.mp4) · [Drive](https://drive.google.com/file/d/1smoaxFdHbmnhn73_Glb9QQbZvOWmRNMf/view) · [proyecto ZIP](https://drive.google.com/file/d/1Km1WJjHNCYKB8UkGMC86CyBMwrTuMVYz/view) |
| 5 | Antes vs ahora: cómo cambiaron 5 grupos de K-pop desde su debut | [MP4](https://raw.githubusercontent.com/yzynadi-lab/ypjhhg/arena/35ce671f-ypjhhg/video-kpop-cuenta-5/kpop-cuenta-5.mp4) · [Drive](https://drive.google.com/file/d/11z00nuMz53YwGI3mIar7DKFEn1jl_JFC/view) · [proyecto ZIP](https://drive.google.com/file/d/1ktJbNK73pwN2v3JBy4GCdN01nRaSwM7G/view) |
| 6 | El caso real que nunca se resolvió y que todavía da escalofríos (Parte 1) | [MP4](https://raw.githubusercontent.com/yzynadi-lab/ypjhhg/arena/35ce671f-ypjhhg/video-caso-real-cuenta-6/caso-real-cuenta-6.mp4) · [Drive](https://drive.google.com/file/d/1LjFtiJZt-oqVNveaFb1hF83IgPDpuoL-/view) · [proyecto ZIP](https://drive.google.com/file/d/1jt25-_xB_rMEQ4UzyRm6VqI09kZSzgys/view) |
| 7 | 7 animes poco conocidos que son mejores que los famosos | [MP4](https://raw.githubusercontent.com/yzynadi-lab/ypjhhg/arena/35ce671f-ypjhhg/video-animes-cuenta-7/animes-cuenta-7.mp4) · [Drive](https://drive.google.com/file/d/1SwmOOz4OQbsDpGYCWrAJhLstrGz3hzev/view) · [proyecto ZIP](https://drive.google.com/file/d/1LhzQaHeTGoFr01t3U0ZNW5KTr8TPI1aU/view) |

Los enlaces `raw` apuntan a la rama `arena/35ce671f-ypjhhg` del repositorio.
