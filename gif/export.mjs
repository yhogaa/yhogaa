// Renders gif/pencil.svg frame by frame into PNGs; gif/frames.py turns them into assets/pencil.gif.
// Needs Playwright with Chrome: node gif/export.mjs <path-to-playwright>
const pw = (await import(process.argv[2] ?? "playwright")).default; const { chromium } = pw;
import { mkdirSync } from "node:fs";
const dir = new URL("./frames/", import.meta.url).pathname; mkdirSync(dir, { recursive: true });
const b = await chromium.launch({ channel: "chrome" });
const p = await b.newPage({ viewport: { width: 896, height: 214 }, deviceScaleFactor: 1 });
await p.goto(new URL("./pencil.svg", import.meta.url).href);
const FPS = 25, LOOP = 6000;
for (let i = 0; i < (LOOP / 1000) * FPS; i++) {
  await p.evaluate((t) => document.getAnimations().forEach((a) => { a.pause(); a.currentTime = t; }), (i * 1000) / FPS);
  await p.screenshot({ path: `${dir}${String(i).padStart(3, "0")}.png` });
}
await b.close();
