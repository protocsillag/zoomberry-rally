// Keyboard, gamepad and touch, merged into one steering state.
import { clamp } from '../shared/vec.js';
const down = new Set(); let useQ = 0, on = false; export const touch = matchMedia('(pointer: coarse)').matches || new URLSearchParams(location.search).has('touch'); export const tp = { steer: 0, gas: false, drift: false, brake: false, on: touch };
const MAP = { ArrowLeft: 'L', KeyA: 'L', ArrowRight: 'R', KeyD: 'R', ArrowUp: 'G', KeyW: 'G', ArrowDown: 'B', KeyS: 'B', Space: 'D', ShiftLeft: 'D', ShiftRight: 'D', KeyE: 'U', Enter: 'U', KeyX: 'U', ControlLeft: 'U', KeyC: 'V', KeyQ: 'V' }; const handlers = {};
export const onKey = (n, f) => handlers[n] = f; export const enable = (v) => { on = v; if (!v) { down.clear(); tp.steer = 0; tp.gas = tp.drift = tp.brake = false; useQ = 0; } };
const typing = (e) => /INPUT|TEXTAREA|SELECT/.test(e.target?.tagName ?? '');
addEventListener('keydown', (e) => { if (typing(e)) return; if (!e.repeat && (e.code === 'Escape' || e.code === 'KeyP')) handlers.pause?.(); const m = MAP[e.code]; if (!m || !on) return; e.preventDefault(); if (m === 'U' && !e.repeat) useQ = 1; down.add(m); }); addEventListener('keyup', (e) => { const m = MAP[e.code]; if (m) down.delete(m); }); addEventListener('blur', () => down.clear());
let padUse = false, padStart = false;
export function read(opt) {
  let steer = (down.has('R') ? 1 : 0) - (down.has('L') ? 1 : 0), gas = down.has('G') ? 1 : 0, brake = down.has('B') ? 1 : 0, drift = down.has('D'), look = down.has('V');
  if (tp.on) { steer = clamp(steer + tp.steer, -1, 1); drift ||= tp.drift; if (tp.gas) gas = 1; if (tp.brake) brake = 1; } if (opt.auto && !brake) gas = 1;
  let gp = null; try { gp = [...(navigator.getGamepads?.() ?? [])].find(Boolean); } catch { /* not allowed here */ }
  if (gp) { const x = gp.axes[0] ?? 0, b = (i) => gp.buttons[i]?.pressed; if (Math.abs(x) > .12) steer = clamp(x * 1.15, -1, 1); if (b(14)) steer = -1; if (b(15)) steer = 1; if (b(0) || gp.buttons[7]?.value > .2) gas = 1; if (b(1) || gp.buttons[6]?.value > .2) brake = 1; drift ||= b(5) || b(4); look ||= b(3); const u = b(2); if (u && !padUse) useQ = 1; padUse = u; const p = b(9); if (p && !padStart) handlers.pause?.(); padStart = p; }
  const use = useQ; useQ = 0; return { steer, gas, brake, drift, use, look };
}
export const tapItem = () => { useQ = 1; };
// touch: drag anywhere on the left to steer, big buttons on the right
export function bindTouch(root) { const pad = root.querySelector('.t-steer'), knob = pad.querySelector('i'); let id = null, x0 = 0; const R = 58; const mv = (e) => { const d = clamp((e.clientX - x0) / R, -1, 1); tp.steer = Math.sign(d) * Math.abs(d) ** 1.25; knob.style.transform = `translateX(${d * R * .8}px)`; }; const end = (e) => { if (e.pointerId !== id) return; id = null; tp.steer = 0; knob.style.transform = ''; pad.classList.remove('on'); };
  pad.addEventListener('pointerdown', (e) => { if (id !== null) return; id = e.pointerId; pad.setPointerCapture(id); x0 = e.clientX; const r = pad.getBoundingClientRect(); pad.style.setProperty('--x', clamp(e.clientX - r.left, 80, r.width - 80) + 'px'); pad.classList.add('on'); mv(e); e.preventDefault(); }); pad.addEventListener('pointermove', (e) => e.pointerId === id && mv(e)); pad.addEventListener('pointerup', end); pad.addEventListener('pointercancel', end);
  // one right thumb works Gas, Drift and Brake: the buttons touch, and gas stays on while the thumb rolls over to Drift
  const B = ['gas', 'drift', 'brake'].map(k => ({ k, el: root.querySelector('.t-' + k) })), held = new Map();
  const apply = () => { for (const { k, el } of B) { tp[k] = [...held.values()].some(h => h[k]); el.classList.toggle('on', tp[k]); } };
  const over = (e, h) => { const n = {}; for (const { k, el } of B) { const r = el.getBoundingClientRect(); if (r.width) n[k] = Math.hypot(e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2) < r.width / 2 + 10; } n.gas = !n.brake && (n.gas || n.drift || !!h?.gas); return n; };
  for (const { el } of B) { el.addEventListener('pointerdown', (e) => { el.setPointerCapture(e.pointerId); held.set(e.pointerId, over(e)); apply(); e.preventDefault(); }); el.addEventListener('pointermove', (e) => { if (held.has(e.pointerId)) { held.set(e.pointerId, over(e, held.get(e.pointerId))); apply(); } }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) el.addEventListener(n, (e) => { held.delete(e.pointerId); apply(); }); }
  root.querySelector('.t-item').addEventListener('pointerdown', (e) => { tapItem(); e.preventDefault(); }); root.addEventListener('contextmenu', (e) => e.preventDefault()); }
