# Guion e idea: el método Onizuka destilado

Fuente: `onizuka.zip` (raíz de la rama `main` de este repo), leído como datos:
`shared/ideas.ts` (cómo arma la idea) y `skills/video-explicativo/SKILL.md` §«Para que lo vean» y §`momentos.json` (cómo arma el guion). Abajo va destilado para aplicar sin releer los 25 KB originales; ante duda, volver a esa fuente.

## 1. Cómo arma la idea (`shared/ideas.ts`)

La sección Ideas de Onizuka trabaja en 4 etapas, cada una con su archivo:

1. **Demanda** (`demanda.md`) — qué busca la gente: la pregunta/necesidad real, con evidencia (videos que ya pegan del tema).
2. **Formatos** (`formatos.md`) — en qué formato se cuenta mejor (vertical corto / YouTube largo / serie).
3. **Ideas** (`ideas.json`) — ideas concretas con su evidencia, no ocurrencias sueltas.
4. **Para grabar** (`esquema-*.md`) — el esquema de rodaje del video elegido.

Traducción a nuestro trabajo: antes de escribir, responder en una línea cada etapa —
*demanda:* ¿qué pregunta hace el usuario? · *formato:* ¿cuántos segundos, vertical? · *idea:* ¿cuál es la frase-gancho que contradice una creencia? · *esquema:* la tabla de momentos.

## 2. Cómo arma el guion (`video-explicativo/SKILL.md` → «Para que lo vean»)

> Lo que decide si alguien se queda es el guion. Antes de pedir la voz, léelo como alguien que va pasando videos y no sabe nada del tema, y ponle de 1 a 10: ¿se detendría?, ¿lo entiende a la primera?, ¿se ríe?, ¿se queda hasta el final?, ¿se lleva algo que no sabía? Lo que no llegue a 9, reescríbelo antes de pedir la voz: es lo más barato de cambiar.

Reglas (todas aplican también a nuestros videos de 10–30 s):

1. **El gancho, en la primera frase**, de menos de diez palabras, sobre algo que todos conocen: el dato que no se cree, la promesa que suena demasiado bien. Nada de presentaciones («Hoy te cuento…», «¿Sabías que…?»). Que contradiga lo que el que mira ya cree. Ejemplos de la fuente: «Tu tamal lleva cal.» / «Tu cuchillo te hace llorar» (la culpa no es de la cebolla).
2. **Un remate cada 8 o 10 segundos**: las últimas palabras de una frase giran lo que venía (comparación absurda, exageración) — y el remate **también enseña**. Ejemplos: «como un periscopio», «traga en trozos: no mastica», «con funda es correr un maratón con chamarra». Una broma que no sale del tema, o que lo estira, se va. Lo que hace reír es una escena que se puede dibujar.
3. **Una situación de allá, muy concreta**: lugar, gente y hora reconocibles («el cuchillo que heredaste de tu abuela, el que también corta el pan y abre las latas» se reconoce; «tu cuchillo» a secas, no).
4. **Una idea por frase, frases cortas**, palabras de todos los días, de tú. Cada cifra en letra («sesenta y nueve por ciento»): la voz no sabe decir dígitos.
5. **Nombra lo que enseñas**: un término por video, el que alguien repetiría en la mesa («capsaicina»). Lo de laboratorio se dice con palabras comunes («un sensor de calor»). Sin nombre, el video no deja nada que repetir.
6. **No anuncies lo que vas a decir: dilo.** Nada de «Lo peor:…», «Dato curioso:…», «Ahora, la parte buena».
7. **El giro**: lo que el que mira creía, y por qué no es así, con la prueba (quién lo dice y cuándo).
8. **En cadena**: cada frase abre la pregunta que cierra la siguiente («Entonces… pero en cuanto te asomas, te ven. Entonces…»), en segunda persona y con algo que el que mira ya vivió.
9. **El final vuelve al principio**: el gancho, ya resuelto y visible en pantalla; luego «Mándaselo a quien…» (a alguien concreto: «a quien cree que una trinchera es solo una zanja») y la frase de cierre de la marca (en nuestro caso, sin marca: el cierre es esa frase de envío).
10. **Dura lo que pide**: la referencia Onizuka estima ~3,4 palabras/s, pero nuestra voz sintética puede ser más lenta. Empezar aproximadamente con 20–25 palabras para 10 s, 30–40 para 15 s y 60–75 para 30 s; medir la actividad real. Sin relleno ni `atempo` >1,35.
11. **La forma sale del tema**: una historia se cuenta en orden y con tensión; un misterio, pregunta → pistas → respuesta; un cómo se hace, resultado y pasos. Acá: explicar un animal = gancho → cómo vive (pasos/escenas) → giro → cierre al gancho.
12. **Datos verdaderos**: cada dato de su fuente primaria, con fecha de corte anotada en `guion.md`. Una cifra dudosa no se dice. El video informa, no aconseja.

## 3. `momentos.json`: un momento por idea

De la misma skill: se escriben `guion.md`, `fuentes/investigacion.md` (en nuestro caso, las fuentes van dentro de `guion.md`) y `momentos.json` — *qué se ve en cada palabra*.

- Un momento por idea, cada **2–3 segundos** de voz (1–2 frases; ninguno de más de ~4 s / ~13 palabras: si una idea tarda más, se parte en dos). Son momentos dentro de las escenas, no sustituyen los cortes de escena cada 6 s ni el cambio de fotos cada 5 s.
- Cada momento se dispara en una **`palabra`** exacta del guion (de 1 a 3 palabras seguidas, tal cual están escritas).
- **Un protagonista** que vuelve en la mitad o más de los momentos y **cambia de estado** (nuestro cocodrilo: nada → periscopio → toma sol → caza → descansa; nuestra yegua: galopa → salta → sigue). Cinco cosas como mucho en todo el video: una escena que se va armando, no un objeto por idea.
- El primer momento es el primer cuadro: el protagonista **haciendo ya lo que sorprende**, en movimiento desde el cuadro cero. Una foto quieta de entrada no detiene a nadie.
- Cada cambio de acción dentro de una escena ocurre **cuando la voz lo dice** y en ese orden: el gancho no gasta lo que se explica después. Los cortes de escena y las fotos conservan sus relojes de 6 y 5 s; planificar el guion para que coincidan de forma natural.
- Lo que se ve en pantalla dice **lo mismo que la voz en ese momento** (la misma cifra, la misma cosa). Lo que se desmiente queda atrás/apagado.
- Cada movimiento debe ser natural y pertinente al tema y a la voz. Incluso en reposo se pueden animar respiración, parpadeos o cámara; nada de movimientos ajenos a lo que se explica.
- En nuestra adaptación actual: **tres fotos referenciales web simultáneas**, relevantes para la narración y dispuestas según `imagenes_superpuesta_oficial.png`. Las tres se renuevan cada 5 s independientemente de los cortes cada 6 s. Las poses y movimientos del rig (mirada, quijada, salto, orejas) continúan detrás; citar fuentes y licencias.

Formato mínimo que usamos (ver los `momentos.json` de cada carpeta de video):

```json
{
  "duracion": 20,
  "cortes_escena_segundos": [6, 12, 18],
  "cambios_de_tres_fotos_segundos": [5, 10, 15],
  "paleta": { "oscuro": "#14204d", "claro": "#f7ecd2", "luz": "#ffb347" },
  "cosas": { "cocodrilo": { "modelo": "protagonista 2D", "props": ["quijada", "tercer párpado"] } },
  "momentos": [
    { "palabra": "está mirando", "cosa": "cocodrilo", "accion": "quieto en la laguna, cabeza alta" },
    { "palabra": "periscopio", "cosa": "cocodrilo", "accion": "se hunde: solo ojos y nariz fuera del agua" }
  ]
}
```

## 4. Autoevaluación (obligatoria antes de sintetizar la voz)

Puntuar el guion 1–10 en: **¿se detiene? · ¿se entiende a la primera? · ¿divierte? · ¿se queda hasta el final? · ¿se lleva algo que no sabía?**
Si algo no llega a 9, reescribir esa parte antes de gastar en voz/render. Dejar la puntuación escrita en `guion.md`.
Ejemplos reales de este repo: cocodrilos 9/9/8/9/10 (promedio 9); caballos: gancho «no corre por miedo: corre por alegría» + término *crin*.
