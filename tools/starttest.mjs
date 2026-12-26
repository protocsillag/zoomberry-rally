// Every way to start a solo race must reach "Go!": first race, after leaving from the pause menu, race again,
// next campaign race, hidden tab, quitting while a track loads. Usage: node tools/starttest.mjs [track]
import { start } from './drive.mjs'; const track = process.argv[2] ?? 'grumble'; let bad = 0;
const g = await start({ port: 8171, w: 960, h: 540, query: '&norender' }), p = await g.page();
{ const d = await p.evaluate(() => [document.getElementById('view').width, innerWidth * devicePixelRatio]), ok = d[0] >= d[1] * .7; if (!ok) bad++; console.log(ok ? 'ok    ' : 'BLOCKY', 'menu picture on first load', d.join(' of '), 'dots wide'); }
 await p.evaluate(() => { zb.app.hold = true; window.rm = () => zb.app.link.room; });
const go = async (what) => { await p.waitForFunction(() => zb.race?.ready, null, { timeout: 90000 }); const r = await p.evaluate(() => { for (let i = 0; i < 270; i++) zb.step(1 / 30); return { phase: rm().phase, t: +zb.race.t().toFixed(1), clock: document.querySelector('.clock')?.textContent, ui: zb.ui.screen }; }); const ok = r.phase === 'race' && r.t > 1 && r.t < 20; if (!ok) bad++; console.log(ok ? 'ok    ' : 'FROZEN', what, JSON.stringify(r)); };
const send = (m) => p.evaluate((m) => zb.app.send(m), m), leave = () => p.evaluate(() => { zb.app.pause(true); zb.app.quit(); }), ends = () => p.evaluate(() => { const r = rm(); for (const k of r.karts) { k.prog = r.T.L * r.laps + 5; } if (zb.race.k) zb.race.k.prog = r.T.L * r.laps + 5; for (let i = 0; i < 300 && r.phase !== 'results'; i++) zb.step(1 / 30); return r.phase; });
await p.evaluate(() => zb.app.solo()); await send({ t: 'settings', settings: { track, laps: 1 } }); await send({ t: 'start' }); await go('first race');
await leave(); await send({ t: 'start' }); await go('after pausing and leaving');
await p.evaluate(() => { zb.app.pause(true); zb.app.pause(false); }); await go('pause and carry on'); console.log('       ended:', await ends()); await send({ t: 'again' }); await go('race again');
await leave(); await send({ t: 'settings', settings: { mode: 'cup' } }); await send({ t: 'start' }); await go('campaign, race 1'); console.log('       ended:', await ends()); await send({ t: 'next' }); await go('campaign, race 2');
await leave(); await send({ t: 'settings', settings: { mode: 'race', game: 'team' } }); await send({ t: 'start' }); await go('team race after leaving a campaign');
await leave(); await p.evaluate(() => { zb.app.send({ t: 'start' }); zb.app.quit(); zb.app.send({ t: 'start' }); }); await go('quit while the track loads, then start');
await p.evaluate(() => { zb.app.quit(); zb.app.send({ t: 'start' }); Object.defineProperty(document, 'hidden', { value: true, configurable: true }); document.dispatchEvent(new Event('visibilitychange')); }); await p.waitForFunction(() => zb.race?.ready); await p.evaluate(() => { Object.defineProperty(document, 'hidden', { value: false, configurable: true }); document.dispatchEvent(new Event('visibilitychange')); }); await go('tab hidden while the track loads');
await p.evaluate(() => { zb.app.pause(true); zb.app.home(); zb.app.solo(); zb.app.send({ t: 'start' }); }); await go('paused, home, new solo game');
console.log(bad ? `${bad} checks failed` : 'every start works'); await g.close(); process.exit(bad ? 1 : 0);
