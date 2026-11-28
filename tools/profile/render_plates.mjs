// node render_plates.mjs PLATES_JSON OUT_DIR   (runs on the lab server)
// Renders each typographic plate in four variants: desktop/mobile x light/dark, transparent background.
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PW_CORE || '/home/lzq/piai-render/tools/pw/node_modules/playwright-core');
const plates = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = path.resolve(process.argv[3]); fs.mkdirSync(out, { recursive: true });

const THEME = {
  light: { ink: '#1f2328', sub: '#3d444d', muted: '#656d76', brand: '#012E78', rule: '#d8dee4' },
  dark:  { ink: '#f0f6fc', sub: '#d1d7e0', muted: '#9198a1', brand: '#8fb4ff', rule: '#30363d' },
};
// d = desktop README column (846 CSS px), m = phone column (292 CSS px)
const SIZE = {
  d: { w: 846, dpr: 2, eyebrow: 12, statement: 27, row: 11.5, top: 88, rule: 30, num: 13, title: 34, sub: 19, quote: 30, qpad: 84 },
  m: { w: 292, dpr: 3, eyebrow: 10.5, statement: 19, row: 9.5, top: 52, rule: 20, num: 11.5, title: 25, sub: 15, quote: 20.5, qpad: 52 },
};
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');

function html(p, s, t) {
  const base = `
  *{margin:0;padding:0;box-sizing:border-box}
  html,body{background:transparent}
  body{width:${s.w}px;-webkit-font-smoothing:antialiased;font-kerning:normal;text-rendering:geometricPrecision}
  #plate{width:${s.w}px}
  .eyebrow,.num,.row{font-family:'Inter';font-weight:600;font-variant-numeric:tabular-nums}
  .display{font-family:'Inter Display'}`;
  if (p.kind === 'mission') return `<style>${base}
    #plate{text-align:center;padding:${s.top * 0.55}px 0 ${s.top * 0.35}px}
    .eyebrow{font-size:${s.eyebrow}px;letter-spacing:.24em;color:${t.brand}}
    .statement{margin:${s.statement * 0.75}px auto 0;max-width:${s.w === 846 ? 720 : s.w}px;font-size:${s.statement}px;line-height:1.36;
      font-weight:500;letter-spacing:-.012em;color:${t.ink};text-wrap:balance}
    .row{margin-top:${s.statement * 1.05}px;font-size:${s.row}px;letter-spacing:.2em;color:${t.muted}}
    .row i{font-style:normal;display:inline-block;margin:0 .9em;color:${t.rule}}
    </style><div id="plate"><div class="eyebrow">MISSION</div>
    <div class="statement display">${esc(p.text)}</div>
    <div class="row">INFRASTRUCTURE<i>|</i>MODELS<i>|</i>AGENTS</div></div>`;
  if (p.kind === 'section') return `<style>${base}
    #plate{padding:${s.top}px 0 ${s.top * 0.12}px}
    .rule{height:1px;background:${t.rule};margin-bottom:${s.rule}px}
    .num{font-size:${s.num}px;letter-spacing:.04em;color:${t.brand}}
    .title{margin-top:${s.num * 0.8}px;font-size:${s.title}px;line-height:1.12;font-weight:600;letter-spacing:-.022em;color:${t.ink}}
    .sub{margin-top:${s.sub * 0.6}px;max-width:${s.w === 846 ? 760 : s.w}px;font-size:${s.sub}px;line-height:1.42;font-weight:400;
      letter-spacing:-.006em;color:${t.muted};text-wrap:balance}
    </style><div id="plate"><div class="rule"></div><div class="num">${esc(p.num)}</div>
    <div class="title display">${esc(p.title)}</div>${p.sub ? `<div class="sub display">${esc(p.sub)}</div>` : ''}</div>`;
  if (p.kind === 'quote') return `<style>${base}
    #plate{text-align:center;padding:${s.qpad}px 0 ${s.qpad * 0.2}px}
    .quote{margin:0 auto;max-width:${s.w === 846 ? 740 : s.w}px;font-size:${s.quote}px;line-height:1.3;font-weight:500;
      letter-spacing:-.016em;color:${t.ink};text-wrap:balance}
    </style><div id="plate"><div class="quote display">${esc(p.text)}</div></div>`;
  throw new Error('unknown plate kind ' + p.kind);
}

const browser = await chromium.launch({ executablePath: process.env.CHROME_FULL, args: ['--no-sandbox', '--font-render-hinting=none'] });
for (const [sk, s] of Object.entries(SIZE)) for (const [tk, t] of Object.entries(THEME)) {
  const ctx = await browser.newContext({ viewport: { width: s.w, height: 800 }, deviceScaleFactor: s.dpr });
  const page = await ctx.newPage();
  for (const p of plates) {
    await page.setContent(`<!doctype html><meta charset="utf-8">${html(p, s, t)}`);
    await page.evaluate(() => document.fonts.ready);
    await page.locator('#plate').screenshot({ path: path.join(out, `${p.id}-${sk}-${tk}.png`), omitBackground: true });
  }
  await ctx.close();
}
await browser.close();
console.log('rendered', plates.length * 4, 'plates');
