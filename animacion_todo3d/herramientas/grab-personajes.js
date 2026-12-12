// grab-personajes.js — renderiza los previews de las 9 cuentas (Estilo 2).
// Uso: node grab-personajes.js <url_base> <dir_salida>
//   ej: node grab-personajes.js "http://localhost:8002/codigo/personajes3d.html" /tmp/render/personajes
// Genera cuenta-01.png … cuenta-09.png. Requiere /tmp/render con puppeteer-core +
// @sparticuz/chromium (ver instalar-entorno.sh). Servir la raíz de animacion_todo3d/ por HTTP.
process.env.AWS_EXECUTION_ENV = "AWS_Lambda_nodejs22.x";

const Chromium = require("@sparticuz/chromium").default;
const { inflate } = require("@sparticuz/chromium");
const puppeteer = require("puppeteer-core");
const fs = require("fs");

const BASE = process.argv[2] || "http://localhost:8002/codigo/personajes3d.html";
const OUT = process.argv[3] || "/tmp/render/personajes";

(async () => {
  if (!fs.existsSync("/tmp/al2023/lib/libnspr4.so")) {
    await inflate("/tmp/render/node_modules/@sparticuz/chromium/bin/al2023.tar.br");
  }
  const env = {
    ...process.env,
    LD_LIBRARY_PATH: `/tmp/al2023/lib:${process.env.LD_LIBRARY_PATH || ""}`,
    FONTCONFIG_PATH: "/etc/fonts",
  };
  fs.mkdirSync(OUT, { recursive: true });

  const browser = await puppeteer.launch({
    args: Chromium.args,
    executablePath: await Chromium.executablePath(),
    headless: "shell",
    env,
    defaultViewport: { width: 1280, height: 800, deviceScaleFactor: 1 },
  });

  for (let n = 1; n <= 9; n++) {
    const page = await browser.newPage();
    page.on("pageerror", (e) => console.log("PAGE ERROR:", e.message));
    page.on("console", (m) => { if (m.type() === "error") console.log("CONSOLE:", m.text()); });
    await page.goto(`${BASE}?cuenta=${n}`, { waitUntil: "networkidle0", timeout: 30000 });
    await page.waitForFunction("window.__ready === true", { timeout: 15000 });
    const file = `${OUT}/cuenta-${String(n).padStart(2, "0")}.png`;
    await page.screenshot({ path: file });
    console.log("grab", file);
    await page.close();
  }
  await browser.close();
  console.log("personajes done");
})().catch((e) => { console.error("GRAB FAIL:", e); process.exit(1); });
