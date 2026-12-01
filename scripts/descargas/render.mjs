/* AKAN — render de descargas con Chromium headless (Playwright).
   Uso: node scripts/descargas/render.mjs jobs.json
   jobs.json: [{"svg":"a.svg","w":2017,"h":727,"png":[["a-4000.png",4000]],"pdf":"a.pdf","bg":null},
               {"html":"scripts/manual-pdf.html","pdf":"manual.pdf"}]
   Playwright se toma de NODE_PATH o de ~/Projects/tony-brand (máquina de Lucas). */
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
const req = createRequire(process.env.PW_FROM || '/Users/lucasnapoli/Projects/tony-brand/package.json');
const { chromium } = req('playwright');
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const b = await chromium.launch();
for (const j of jobs) {
  if (j.html) {
    const p = await b.newPage();
    await p.goto('file://' + path.resolve(j.html), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: j.pdf, preferCSSPageSize: true, printBackground: true });
    await p.close(); continue;
  }
  const svg = fs.readFileSync(j.svg, 'utf8');
  const bg = j.bg || 'transparent';
  const doc = (W, H) => `<!doctype html><html><head><style>html,body{margin:0;padding:0;background:${bg}}
    svg{display:block;width:${W}px;height:${H}px}</style></head><body>${svg}</body></html>`;
  for (const [out, W] of (j.png || [])) {
    const H = Math.round(W * j.h / j.w);
    const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
    await p.setContent(doc(W, H));
    await p.screenshot({ path: out, omitBackground: !j.bg, clip: { x: 0, y: 0, width: W, height: H } });
    await p.close();
  }
  if (j.pdf) {
    const p = await b.newPage();
    await p.setContent(doc(j.w, j.h));
    await p.pdf({ path: j.pdf, width: j.w + 'px', height: (j.h + 1) + 'px', printBackground: true, pageRanges: '1' });
    await p.close();
  }
}
await b.close();
