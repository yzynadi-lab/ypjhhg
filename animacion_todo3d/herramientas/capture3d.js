// capture3d.js — render determinista completo de una escena 3D (?capture=1) a frames PNG.
// Uso: node capture3d.js <url?capture=1> <dir_frames> [fps] [duracion_segundos]
//   ej: node capture3d.js "http://localhost:8001/index.html?capture=1" /tmp/render/frames3d
// Tamaño de frame: por defecto 1920×1080. Para vertical (reels de cuenta) usar
//   FRAME_W=720 FRAME_H=1280 node capture3d.js ... (y ffmpeg igual de salida).
// Cada frame hace window.__seek(i/fps) y guarda PNG: mismo t ⇒ misma imagen.
// Requisitos: /tmp/render con puppeteer-core + @sparticuz/chromium (ver instalar-entorno.sh).
process.env.AWS_EXECUTION_ENV = "AWS_Lambda_nodejs22.x";

const Chromium = require("@sparticuz/chromium").default;
const { inflate } = require("@sparticuz/chromium");
const puppeteer = require("puppeteer-core");
const fs = require("fs");

const URL_ = process.argv[2];
const OUT = process.argv[3];
const FPS = Number(process.argv[4] || 30);
const DUR = Number(process.argv[5] || 20);
const FRAME_W = Number(process.env.FRAME_W || 1920);
const FRAME_H = Number(process.env.FRAME_H || 1080);

(async () => {
  if (!fs.existsSync("/tmp/al2023/lib/libnspr4.so")) {
    await inflate("/tmp/render/node_modules/@sparticuz/chromium/bin/al2023.tar.br");
  }
  const env = {
    ...process.env,
    LD_LIBRARY_PATH: `/tmp/al2023/lib:${process.env.LD_LIBRARY_PATH || ""}`,
    FONTCONFIG_PATH: "/etc/fonts",
  };
  fs.rmSync(OUT, { recursive: true, force: true });
  fs.mkdirSync(OUT, { recursive: true });

  const browser = await puppeteer.launch({
    args: Chromium.args,
    executablePath: await Chromium.executablePath(),
    headless: "shell",
    env,
    defaultViewport: { width: FRAME_W, height: FRAME_H, deviceScaleFactor: 1 },
  });
  const page = await browser.newPage();
  page.on("pageerror", (e) => console.log("PAGE ERROR:", e.message));
  await page.goto(URL_, { waitUntil: "networkidle0", timeout: 30000 });
  await page.waitForFunction("typeof window.__seek === 'function'", { timeout: 15000 });

  const total = Math.round(FPS * DUR);
  const t0 = Date.now();
  for (let i = 0; i < total; i++) {
    await page.evaluate((tt) => window.__seek(tt), i / FPS);
    await page.screenshot({ path: `${OUT}/f_${String(i).padStart(4, "0")}.png` });
    if (i % 60 === 0) console.log(`frame ${i}/${total} (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
  }
  await browser.close();
  console.log(`frames done: ${total}`);
})().catch((e) => { console.error("CAPTURE FAIL:", e); process.exit(1); });
