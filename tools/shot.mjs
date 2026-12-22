// Preview models with the game's own material:  node tools/shot.mjs out.jpg '{"items":[{"model":"fennel"}],"views":[[35,15],[0,5]]}'
// Shorthand:  node tools/shot.mjs out.jpg modelA modelB ...   (one tile per model)
import { chromium } from 'playwright-core'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const root = path.resolve(import.meta.dirname, '..'); const types = { '.js': 'text/javascript', '.html': 'text/html', '.glb': 'model/gltf-binary' };
const srv = http.createServer((q, s) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'content-type': types[path.extname(f)] ?? 'application/octet-stream' }); s.end(d); }); }).listen(0);
const [, , out, ...args] = process.argv; const b = await chromium.launch({ executablePath: process.env.CHROME ?? '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage(); p.on('console', m => m.type() === 'error' && console.log(m.text())); p.on('pageerror', e => console.log(e.message)); await p.goto(`http://localhost:${srv.address().port}/tools/viewer.html`); await p.waitForFunction('window.ready');
let spec; if (args[0].startsWith('{')) spec = JSON.parse(args[0]); else spec = null;
if (spec) fs.writeFileSync(out, Buffer.from((await p.evaluate(s => shoot(s), spec)).split(',')[1], 'base64'));
else { // contact sheet
  const url = await p.evaluate(async (names) => { const cols = Math.min(4, Math.ceil(Math.sqrt(names.length))); const w = 480, h = 400; const cv = document.createElement('canvas'); cv.width = cols * w; cv.height = Math.ceil(names.length / cols) * h; const cx = cv.getContext('2d'); for (let i = 0; i < names.length; i++) { const im = new Image(); im.src = await shoot({ items: [{ model: names[i] }], views: [[35, 18]], w, h }); await im.decode(); cx.drawImage(im, (i % cols) * w, Math.floor(i / cols) * h); cx.font = '20px sans-serif'; cx.fillText(names[i], (i % cols) * w + 10, Math.floor(i / cols) * h + 26); } return cv.toDataURL('image/jpeg', .9); }, args);
  fs.writeFileSync(out, Buffer.from(url.split(',')[1], 'base64')); }
await b.close(); srv.close();
