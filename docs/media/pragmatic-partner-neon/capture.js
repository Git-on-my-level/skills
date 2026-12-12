// Usage: node capture.js <variant> <width> <height> <fps> <outdir> [t1,t2,...]
// Opens $ANIM (default anim.html) and calls window.render(t) per frame,
// writing f00000.png..., or key-<t>.png for each listed time.
// Env: ANIM (page beside this script), SPEED (time multiplier), CHROME (browser path).
// The page must define window.render(t) and window.DURATION() (seconds).
const puppeteer = require("puppeteer-core");
const path = require("path");
const fs = require("fs");
const {pathToFileURL} = require("url");

const DEFAULT_CHROME = process.platform === "darwin"
  ? "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
  : "/usr/bin/google-chrome";

(async () => {
  const [variant, w, h, fps, outdir, times] = process.argv.slice(2);
  if (!outdir) { console.error("usage: node capture.js <variant> <w> <h> <fps> <outdir> [t1,t2,...]"); process.exit(2); }
  fs.mkdirSync(outdir, {recursive: true});
  const speed = +(process.env.SPEED || 1);
  const browser = await puppeteer.launch({executablePath: process.env.CHROME || DEFAULT_CHROME,
    headless: true, args: ["--disable-gpu", "--hide-scrollbars"]});
  const timer = setTimeout(() => { console.error("capture timed out"); process.exit(3); }, 20 * 60 * 1000);
  try {
    const page = await browser.newPage();
    await page.setViewport({width: +w, height: +h, deviceScaleFactor: 1});
    page.on("pageerror", e => { console.error("page error:", e.message); process.exit(4); });
    const url = pathToFileURL(path.resolve(__dirname, process.env.ANIM || "anim.html")).href + "?v=" + variant;
    await page.goto(url);
    await page.evaluate(() => document.fonts.ready);
    const list = times
      ? times.split(",").map(Number)
      : [...Array(Math.round((await page.evaluate(() => DURATION())) * fps / speed)).keys()].map(i => i / fps * speed);
    for (let i = 0; i < list.length; i++) {
      await page.evaluate(t => { render(t); }, list[i]);
      const name = times ? `key-${String(list[i]).replace(".", "_")}.png` : `f${String(i).padStart(5, "0")}.png`;
      await page.screenshot({path: path.join(outdir, name)});
    }
    console.log(`captured ${list.length} frames to ${outdir}`);
  } finally {
    clearTimeout(timer);
    await browser.close();
  }
})();
