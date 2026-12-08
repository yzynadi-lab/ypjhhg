# Tu cocodrilo no está dormido — Guion (30 segundos)

**Formato:** vertical 9:16 (720×1280), 24 fps, narración en español + subtítulos quemados.
**Estilo:** personajes 2D animados por código (el mismo sistema de caminata del video anterior), narrado en tercera persona con el cocodrilo como protagonista que cambia de estado.

## Método copiado de Onizuka

Leído de `onizuka.zip` (en `main`), sin ejecutar su código:

- **La idea** (`shared/ideas.ts`): el pipeline es *Demanda → Formatos → Ideas → Para grabar (esquema)*.
  Acá: demanda = «¿qué hacen los cocodrilos en el zoológico?»; formato = vertical de 30 s;
  idea central = contradecir lo que todos creen («está dormido»); esquema = `momentos.json`.
- **El guion** (`skills/video-explicativo/SKILL.md`, sección «Para que lo vean»):
  - **Gancho en la primera frase**, de menos de diez palabras, que contradice lo que el que mira ya cree.
    Nada de presentaciones («Hoy te cuento…», «¿Sabías que…?»).
  - **Un remate cada 8–10 segundos**: comparación absurda que también enseña («como un periscopio», «traga en trozos: no mastica»).
  - **Una idea por frase**, frases cortas, de tú, palabras de todos los días.
  - **Nombra lo que enseñas**: un término por video, el que alguien repetiría en la mesa → **«tercer párpado»**.
  - **No anunciar lo que vas a decir** (nada de «Dato curioso:»).
  - **El giro**: lo que se creía (duerme) y por qué no es así, con la prueba (el tercer párpado transparente).
  - **En cadena**: cada frase abre la pregunta que cierra la siguiente («¿Y por qué no se mueve?», «¿Y si se duerme?»).
  - **El final vuelve al principio** (el gancho resuelto y visible) y cierra con «Mándaselo a quien…» concreto.
  - **Duración**: ~3,4 palabras/segundo ya acelerada → 30 s ≈ 100 palabras con el cierre (acá 87 palabras; voz cruda de 33,9 s acelerada con `atempo=1.16` para entrar en los 30 s).
  - **Momentos** (`momentos.json`): un momento por idea, disparado por la palabra exacta del guion; un solo protagonista que cambia de estado (nada → periscopio → toma sol → caza → descansa), no un objeto nuevo por idea.
  - **Autoevaluación antes de la voz** (1–10: ¿se detiene? ¿se entiende? ¿divierte? ¿se queda? ¿se lleva algo nuevo?):
    detiene 9 · entiende 9 · divierte 8 · se queda 9 · se lleva algo nuevo 10 → promedio 9, no se reescribe.
- **Adaptaciones a este entorno** (declaradas): sin personaje-perro ni marca/cierre de canal (el cierre «Mándaselo a quien…» se conserva), sin fotos reales 2–3 (todo es dibujo 2D animado), y la voz es sintética de la plataforma en vez de la del usuario.

## Texto narrado (87 palabras)

> Tu cocodrilo no está dormido: está mirando. En el zoológico pasa horas en la laguna, con ojos y nariz fuera del agua, como un periscopio. ¿Y por qué no se mueve? Guarda energía para cazar y toma sol para calentarse. El guardián le trae carne y pescado, y él traga en trozos: no mastica. ¿Y si se duerme? Tiene un tercer párpado transparente y sigue viendo. Tu cocodrilo no está dormido: está esperando. Mándaselo a quien cree que solo duermen.

## Momentos (escena por idea)

| # | Palabra que dispara | Qué se ve (2D animado) | Acción del protagonista |
|---|---|---|---|
| 1 | «está mirando» | Cocodrilo quieto en la laguna, cabeza alta; el bebé detrás | Quietud que mira (el gancho) |
| 2 | «periscopio» | Se hunde hasta dejar solo ojos y nariz fuera del agua | Se sumerge a medias y avanza |
| 3 | «¿Y por qué no se mueve?» | Sale caminando a la roca y se estira a tomar sol | Camina, se acomoda, abre apenas la quijada |
| 4 | «no mastica» | El guardián llega con balde y pinzas, le tira un pescado y lo traga entero | Abre la quijada, caza al vuelo, traga en trozos |
| 5 | «tercer párpado» | Atardece; el párpado transparente barre el ojo y sigue viendo | Descansa con el ojo protegido |
| 6 | «está esperando» | De noche, ojo bien abierto de golpe, la cola golpea el agua una vez | Alerta (vuelve el gancho, resuelto) |
| 7 | «Mándaselo a quien…» | Plano abierto nocturno: cocodrilo y bebé en la orilla, luciérnagas | Cierre sereno |

Visitantes (adulto y niña) caminan por el sendero frente a la baranda durante todo el video; la niña señala al cocodrilo cuando caza.

## Fuentes (corte de datos: 2026-12-08)

| Dato del guion | Fuente |
|---|---|
| Ojos, nariz y oídos quedan sobre el agua aunque el cuerpo esté sumergido | Britannica, «Crocodile — Adaptations» — https://www.britannica.com/animal/crocodile-order/Form-and-function |
| La membrana nictitante (tercer párpado) es transparente, se cierra bajo el agua y aún permite ver | Britannica (misma) e IUCN Crocodile Specialist Group, «The science and evolution of the crocodilian body» — https://iucncsg.org/crocodylians/crocodilian-body/ |
| Termorregulación: se calienta tomando sol en tierra y se enfría en el agua; de noche queda en el agua porque la tierra se enfría | Guías de manejo de cocodrilos en cautiverio (DENR, Australia del Sur) — https://cdn.environment.sa.gov.au/environment/images/DENR-Crocodile-Guidelines.pdf |
| En el zoológico la laguna ocupa ~la mitad del recinto, con tierra para salir, caminar y tomar sol | Guías de manejo (misma) |
| Dieta en cautiverio: presas enteras (pescado, pollo, roedores…), variedad; nunca dar de comer con la mano (se usa pinzas/bucket) | Veterian Key, «Crocodilians» (cap. de medicina) — https://veteriankey.com/crocodilians-crocodiles-alligators-caiman-gharials/ |

Nota de producción: el guardián alimenta con pinzas y balde, nunca con la mano, como indican las guías de manejo.
