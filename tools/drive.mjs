// Opens the game in headless Chrome with the clock held, so scripts can step time and take pictures.
import { chromium } from 'playwright-core'; import { spawn } from 'node:child_process'; import path from 'node:path'; import fs from 'node:fs';
const root = path.resolve(import.meta.dirname, '..');
export async function start({ port = 8123, w = 1280, h = 720, query = '', touch = false, server = true, dpr = 1 } = {}) {
  let srv; if (server) { srv = spawn('node', [process.env.HOST ?? root + '/server/server.mjs'], { env: { ZOOMBERRY_DATA: fs.mkdtempSync('/tmp/zb-'), ...process.env, PORT: port }, stdio: ['ignore', 'pipe', 'inherit'] }); await new Promise(r => srv.stdout.once('data', r)); }
  const b = await chromium.launch({ executablePath: process.env.CHROME ?? '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
  const page = async (o = {}) => { const c = await b.newContext({ viewport: { width: o.w ?? w, height: o.h ?? h }, deviceScaleFactor: o.dpr ?? dpr, hasTouch: o.touch ?? touch, isMobile: o.touch ?? touch }); const p = await c.newPage(); p.on('pageerror', e => console.log('PAGE ERROR', e.stack?.slice(0, 600))); p.on('console', m => ['error', 'warning'].includes(m.type()) && !/GPU stall|swiftshader|GroupMarker/i.test(m.text()) && console.log('console:', m.text().slice(0, 700))); await p.goto(`http://localhost:${port}/?test${o.query ?? query}`); await p.waitForFunction('window.zb'); return p; };
  return { page, close: async () => { await b.close(); srv?.kill(); } };
}
export const shot = async (p, f) => { await p.evaluate(() => zb.draw()); await p.screenshot({ path: f, type: 'jpeg', quality: 88 }); };
export const run = (p, secs, dt = 1 / 30) => p.evaluate(([s, dt]) => { for (let t = 0; t < s; t += dt) zb.step(dt); }, [secs, dt]);
