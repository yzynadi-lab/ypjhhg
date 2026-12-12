// grab.js — captura fotogramas puntuales para revisión visual rápida.
// Uso: node grab.js <url?capture=1> <dir_salida> <t1,t2,...>
//   ej: node grab.js "http://localhost:8001/index.html?capture=1" /tmp/render/check "0,6.5,12,19.5"
// Requisitos: /tmp/render con puppeteer-core + @sparticuz/chromium (ver instalar-entorno.sh).
process.env.AWS_EXECUTION_ENV = "AWS_Lambda_nodejs22.x";

const Chromium = require("@sparticuz/chromium").default;
const { inflate } = require("@sparticuz/chromium");
const puppeteer = require("puppeteer-core");
const fs = require("fs");

const URL_ = process.argv[2] || "http://localhost:8001/index.html?capture=1";
const OUT = process.argv[3] || "/tmp/render/check";
const TIMES = (process.argv[4] || "0,2,6.5,9.3,12,17,19.5").split(",").map(Number);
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
  page.on("console", (m) => { if (m.type() === "error") console.log("CONSOLE:", m.text()); });
  await page.goto(URL_, { waitUntil: "networkidle0", timeout: 30000 });
  await page.waitForFunction("typeof window.__seek === 'function'", { timeout: 15000 });

  for (const t of TIMES) {
    await page.evaluate((tt) => window.__seek(tt), t);
    await page.screenshot({ path: `${OUT}/t_${String(t).replace(".", "_")}.png` });
    console.log("grab t=" + t);
  }
  await browser.close();
  console.log("grabs done");
})().catch((e) => { console.error("GRAB FAIL:", e); process.exit(1); });
