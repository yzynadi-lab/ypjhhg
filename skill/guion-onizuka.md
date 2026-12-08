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
10. **Dura lo que pide**: ~3,4 palabras por segundo ya acelerada. 10 s ≈ 34 palabras · 15 s ≈ 50 · 30 s ≈ 100 (con el cierre). Sin relleno.
11. **La forma sale del tema**: una historia se cuenta en orden y con tensión; un misterio, pregunta → pistas → respuesta; un cómo se hace, resultado y pasos. Acá: explicar un animal = gancho → cómo vive (pasos/escenas) → giro → cierre al gancho.
12. **Datos verdaderos**: cada dato de su fuente primaria, con fecha de corte anotada en `guion.md`. Una cifra dudosa no se dice. El video informa, no aconseja.

## 3. `momentos.json`: un momento por idea

De la misma skill: se escriben `guion.md`, `fuentes/investigacion.md` (en nuestro caso, las fuentes van dentro de `guion.md`) y `momentos.json` — *qué se ve en cada palabra*.

- Un momento por idea, cada **2–3 segundos** de voz (1–2 frases; ninguno de más de ~4 s / ~13 palabras: si una idea tarda más, se parte en dos).
- Cada momento se dispara en una **`palabra`** exacta del guion (de 1 a 3 palabras seguidas, tal cual están escritas).
- **Un protagonista** que vuelve en la mitad o más de los momentos y **cambia de estado** (nuestro cocodrilo: nada → periscopio → toma sol → caza → descansa; nuestra yegua: galopa → salta → sigue). Cinco cosas como mucho en todo el video: una escena que se va armando, no un objeto por idea.
- El primer momento es el primer cuadro: el protagonista **haciendo ya lo que sorprende**, en movimiento desde el cuadro cero. Una foto quieta de entrada no detiene a nadie.
- Cada cambio ocurre **cuando la voz lo dice** y en ese orden: el gancho no gasta lo que se explica después.
- Lo que se ve en pantalla dice **lo mismo que la voz en ese momento** (la misma cifra, la misma cosa). Lo que se desmiente queda atrás/apagado.
- Cada movimiento es lo que esa cosa hace en la vida real y lo que dice la voz en ese momento; si no hay movimiento real, ninguno (nada de «animaciones que no tienen que ver»).
- En Onizuka: 2–3 fotos reales como prueba después del gancho, personaje con poses (`susto`, `lentes`, `ladra`…), tarjetas de cifra/prueba/botón, cámara por momento. **Adaptación nuestra**: sin fotos ni tarjetas de prueba — la escena animada cumple ese rol, y las «poses» son las acciones del rig (mirada, quijada, salto, orejas).

Formato mínimo que usamos (ver los `momentos.json` de cada carpeta de video):

```json
{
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
