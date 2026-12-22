// Arcade kart handling. Runs in each player's browser for their own kart and on the host for computer rivals.
import { clamp, lerp, damp, dot, cross, add, sub, mul, norm, mix, len, flat } from './vec.js';
import { hazardAt } from './track.js';
export const KARTS = {
  citrus:   { name: 'Citrus Comet',   speed: 3, accel: 3, turn: 4, weight: 3, blurb: 'Zesty all-rounder' },
  bumble:   { name: 'Bumble Buggy',   speed: 2, accel: 5, turn: 4, weight: 2, blurb: 'Buzzes off the line' },
  tub:      { name: 'Tub Thumper',    speed: 3, accel: 4, turn: 3, weight: 3, blurb: 'Squeaky clean cornering' },
  saucer:   { name: 'Star Skipper',   speed: 4, accel: 3, turn: 5, weight: 1, blurb: 'Floaty and nimble' },
  crunch:   { name: 'Crunch Wagon',   speed: 5, accel: 1, turn: 2, weight: 5, blurb: 'Slow start, huge finish' },
  shark:    { name: 'Shark Racer',    speed: 5, accel: 2, turn: 3, weight: 3, blurb: 'Fast with a big grin' },
  sprinkle: { name: 'Sprinkle Cycle', speed: 3, accel: 4, turn: 5, weight: 1, blurb: 'Sugar-rush steering' },
  kettle:   { name: 'Kettle Express', speed: 4, accel: 2, turn: 3, weight: 4, blurb: 'Full steam ahead' },
};
export const DRIVERS = {
  fennel: { name: 'Fennel', kind: 'Desert fox', color: '#f58a35' }, lotl: { name: 'Lotl', kind: 'Axolotl', color: '#ff7fa8' }, bolt: { name: 'Bolt', kind: 'Robot', color: '#2f6bff' }, zizi: { name: 'Zizi', kind: 'Alien', color: '#8d4df0' },
  nimbus: { name: 'Nimbus', kind: 'Yeti', color: '#9fc6ef' }, honk: { name: 'Honk', kind: 'Goose', color: '#f2efe4' }, tuk: { name: 'Tuk', kind: 'Golem', color: '#6fae3c' }, olive: { name: 'Olive', kind: 'Octopus', color: '#f2453d' },
  fizzwick: { name: 'Fizzwick', kind: 'Storm cloud', color: '#2fb8a6' },
};
export const HATS = { none: 'No hat', party: 'Party hat', crown: 'Crown', wizard: 'Wizard hat', propeller: 'Propeller cap', top: 'Top hat', chef: 'Chef hat', viking: 'Horned helm', cowboy: 'Cowboy hat', pineapple: 'Pineapple', headphones: 'Headphones' };
export const ST = { OK: 0, SPIN: 1, FREEZE: 2, WOBBLE: 3, DANCE: 4, RESCUE: 5 };
const DUR = { 1: 1.15, 2: 1.5, 3: 1.05, 4: 1.7, 5: 1.7 };
export const TIERS = [.75, 1.6, 2.7]; const TIER_BOOST = [.7, 1.25, 1.9];
const G = 30, BASE = 28.5;

export function makeKart(id, kart = 'citrus') {
  const c = KARTS[kart] ?? KARTS.citrus;
  return { id, kart, top: BASE + (c.speed - 3) * .75, acc: 13 + c.accel * 1.9, turn: 1 + (c.turn - 3) * .055, weight: 1 + (c.weight - 3) * .16,
    p: [0, 0, 0], v: [0, 0, 0], f: [0, 0, 1], u: [0, 1, 0], rib: 0, i: 0, s: 0, d: 0, prog: 0, air: false, airT: 0, speed: 0, steer: 0,
    drift: 0, charge: 0, tier: 0, boost: 0, boostK: 0, st: 0, stT: 0, safe: 0, comet: 0, pull: 0, pullTo: null, slow: 0, trick: 0, trickT: 0, draft: 0, held: false, ev: [], lastS: 0, offT: 0, mul: 1, hop: 0, wrong: 0 };
}
// after taking over a kart from another driver: find it on the road again, so its distance carries on from here
export function settleKart(k, T) { const r = T.ribbons[k.rib]; k.i = Math.min(r.M - 1, Math.max(0, Math.floor(k.s / r.ds))); k.lastS = k.ms = k.safeS = T.mainS(k.rib, k.s); }
export function placeKart(k, T, g) { k.p = [...g.p]; k.f = [...g.T]; k.u = [...g.U]; k.v = [0, 0, 0]; k.rib = 0; const q = T.project(0, Math.floor(g.s / T.main.ds) % T.main.M, k.p); k.i = q.i; k.s = q.s; k.d = q.d; k.ms = k.lastS = q.s; k.prog = q.s - T.L; k.air = false; k.speed = 0; }
export function giveBoost(k, t, power = 1) { k.boost = Math.max(k.boost, t); k.boostK = Math.max(k.boost > 0 ? k.boostK : 0, power); const v = dot(k.v, k.f), want = k.top * (1 + .28 * power); if (v < want) k.v = add(k.v, k.f, Math.min(want - v, 9 * power)); k.ev.push(['boost', power]); }
export function hitKart(k, st) { if (k.safe > 0 || k.comet > 0 || k.st === ST.RESCUE) return false; k.st = st; k.stT = DUR[st]; k.drift = 0; k.charge = 0; k.tier = 0; k.boost = 0; k.pull = 0; k.trick = 0; if (st === ST.WOBBLE && !k.air) { k.v = add(mul(k.v, .5), k.u, 8); k.air = true; k.airT = 0; } k.ev.push(['hit', st]); return true; }
export function rescue(k, T) { k.st = ST.RESCUE; k.stT = DUR[5]; k.boost = k.pull = k.comet = 0; k.drift = k.charge = k.tier = 0; k.ev.push(['fall']);
  let rib = 0, s = k.ms ?? 0; for (let j = 0; j < 60; j++) { const a = T.at(0, s + j).a; if (a.gap) { let e = j; while (T.at(0, s + e).a.gap) e++; s += e + 5; break; } } // fell at a jump: carry on after it
  let g = 0; while (T.at(0, s).a.tag === 'loop' && g++ < 200) s += 1;
  const q = T.at(rib, s); k.p = add(q.p, q.U, 3.2); k.f = [...q.T]; k.u = [...q.U]; k.v = [0, 0, 0]; k.rib = 0; const z = T.project(0, q.i, k.p); k.i = z.i; k.s = z.s; k.d = 0; k.air = true; k.airT = 0; }

export function stepKart(k, inp, dt, T, now, go = true) {
  const can = go && (k.st === ST.OK); let steer = clamp(inp.steer || 0, -1, 1), gas = clamp(inp.gas || 0, 0, 1), brake = clamp(inp.brake || 0, 0, 1); if (!can) { steer = 0; gas = brake = 0; }
  k.steer = damp(k.steer, steer, 14, dt); for (const t of ['safe', 'slow', 'hop', 'comet']) if (k[t] > 0) k[t] -= dt;
  if (k.st) { k.stT -= dt; if (k.stT <= 0) { if (k.st !== ST.RESCUE) k.safe = 1.6; else k.safe = 1.2; k.st = ST.OK; k.ev.push(['ok']); } }
  if (k.st === ST.RESCUE) { const q = T.at(k.rib, k.s); k.p = add(q.p, q.U, .05 + 3 * clamp(k.stT / 1.1, 0, 1)); k.speed = 0; k.u = q.U; k.f = q.T; k.air = k.stT > 0.05; k.v = [0, 0, 0]; return; }
  // ---- grip, engine and drift
  const fwd = k.f, n = k.u, r = cross(fwd, n); let vF = dot(k.v, fwd), vR = dot(k.v, r), vN = dot(k.v, n);
  const boosting = k.boost > 0 || k.comet > 0 || k.pull > 0; let top = k.top * k.mul * (k.slow > 0 ? .72 : 1) * (1 + (k.draft > .8 ? .07 : 0)); if (k.boost > 0) top *= 1 + .3 * k.boostK; if (k.pull > 0) top *= 1.5; if (k.comet > 0) top = 50;
  if (k.boost > 0) k.boost -= dt; if (k.pull > 0) k.pull -= dt;
  const pressed = inp.drift && !k.held; k.held = !!inp.drift;
  if (!k.air) {
    if (pressed && can) { k.hop = .18; k.ev.push(['hop']); }
    if (inp.drift && can && !k.drift && Math.abs(steer) > .25 && vF > k.top * .42) { k.drift = Math.sign(steer); k.charge = 0; k.tier = 0; }
    if (k.drift && (!inp.drift || vF < k.top * .3 || !can)) { if (k.tier && can) { giveBoost(k, TIER_BOOST[k.tier - 1], .8 + .15 * k.tier); k.ev.push(['mini', k.tier]); } k.drift = 0; k.charge = 0; k.tier = 0; }
    if (gas > 0 || boosting) { if (vF < top) vF += k.acc * (boosting ? 2.4 : 1) * Math.max(.12, 1 - vF / top) * dt * (boosting ? 1 : gas) * 1.6; } else vF -= Math.sign(vF) * Math.min(Math.abs(vF), 9 * dt);
    if (brake > 0 && !boosting) vF = vF > .5 ? Math.max(0, vF - 42 * brake * dt) : Math.max(-9, vF - 14 * brake * dt);
    if (vF > top) vF = damp(vF, top, boosting ? 1 : 1.9, dt);
    if (k.st) vF = damp(vF, 0, k.st === ST.FREEZE ? 5 : 2.6, dt);
    const t = clamp(Math.abs(vF) / k.top, 0, 1.4); let yaw = lerp(2.5, 1.5, clamp(t, 0, 1)) * clamp(Math.abs(vF) / 7, 0, 1) * k.turn * k.steer * (vF < -.5 ? -1 : 1);
    if (k.drift) { const into = k.steer * k.drift; yaw = k.drift * (1.32 + .82 * into) * k.turn; k.charge += dt * (.72 + .55 * Math.max(0, into)); const z = TIERS.findLastIndex(q => k.charge > q) + 1; if (z > k.tier) { k.tier = z; k.ev.push(['tier', z]); } }
    k.f = norm(add(fwd, r, yaw * dt)); const r2 = cross(k.f, n), v2 = add(mul(fwd, vF), r, vR); vF = dot(v2, k.f); vR = dot(v2, r2); const keep = Math.hypot(vF, vR); vR = damp(vR, 0, k.drift ? 3.4 : k.st ? 3 : 11, dt); if (vF > 5) vF = Math.max(vF, lerp(vF, Math.sqrt(Math.max(0, keep * keep - vR * vR)), .85));
    const down = -G * .22 * k.f[1]; vF += down * dt; k.v = add(mul(k.f, vF), r2, vR);
  } else {
    k.airT += dt; const g = k.st === ST.WOBBLE ? G * .9 : G * (k.airT < 2.5 ? .8 : 1.1); k.v = [k.v[0], k.v[1] - g * dt, k.v[2]]; k.f = norm(add(k.f, r, k.steer * .9 * dt)); k.v = add(k.v, r, k.steer * 9 * dt); k.u = norm(mix(k.u, [0, 1, 0], 1 - Math.exp(-1.6 * dt))); k.f = norm(flat(k.f, k.u));
    if (pressed && can && !k.trick && k.airT < .55 && k.airT > .02 && k.canTrick) { k.trick = 1 + Math.floor(now * 7) % 3; k.trickT = 0; k.ev.push(['trick', k.trick]); } if (k.trick) k.trickT += dt;
  }
  // ---- move and stay on (or leave) the road
  k.p = add(k.p, k.v, dt); let q = T.project(k.rib, k.i, k.p);
  const lim = (z) => z.hw - .95;
  if (!k.air) {
    if (q.over || Math.abs(q.d) > lim(q)) { const o = T.find(k.p, { skip: k.rib, up: 1, down: 1.4, margin: -.8 }); if (o) { k.rib = o.rib; q = o; } }
    const wall = q.d > 0 ? q.wr : q.wl;
    if (q.gap || q.over || (Math.abs(q.d) > q.hw + .3 && !wall)) takeOff(k, q);
    else {
      if (wall) bounce(k, q, lim(q));
      const need = q.h / (dt * dt); if (q.hop && need > G * 1.6 && dot(k.v, k.f) > 14) takeOff(k, q);
      else { k.p = add(k.p, q.U, -q.h); const sp = dot(k.v, k.f), vv = flat(k.v, q.U), l = len(vv); if (l > .01) k.v = mul(vv, len(k.v) / l * (sp < 0 ? 1 : 1)); k.u = norm(mix(k.u, q.U, 1 - Math.exp(-16 * dt))); k.f = norm(flat(k.f, k.u)); }
    }
  } else {
    if (q.drop) k.guided = true; if (k.guided && !q.over) guide(k, q, lim(q));
    const cur = !q.gap && !q.edge && !q.over && Math.abs(q.d) <= q.hw + .6 && q.h > -2.6 ? q : null;
    if (cur && (q.d > 0 ? q.wr : q.wl) && q.h < 4) bounce(k, q, lim(q));
    const o = T.find(k.p, { up: 2.6, down: .06, margin: .5 }) ?? (cur && cur.h <= .06 ? cur : null);
    if (o && o.h <= .06 && dot(k.v, o.U) < 1.5 && !(k.guided && k.airT < .2)) {
      const skip = Math.abs(wrap(T.mainS(o.rib, o.s) - k.ms, T.L)) > 190; if (skip) { rescue(k, T); return; }
      const imp = -dot(k.v, o.U); k.rib = o.rib; q = o; k.p = add(k.p, o.U, -o.h); const sp = len(k.v); let fl = flat(k.v, o.U); fl = mul(norm(fl), Math.min(sp, Math.max(len(fl), sp * .9))); k.v = fl; k.air = false; k.u = [...o.U]; k.f = norm(flat(k.f, k.u)); const along = norm(fl); if (dot(along, k.f) > .3 && !k.drift) k.f = norm(mix(k.f, along, .5)); k.ev.push(['land', imp]);
      if (k.trick) { giveBoost(k, .9, .9); k.trick = 0; } k.canTrick = false;
    } else if (k.p[1] < T.killY || k.airT > 4.5 || q.h < -16) { rescue(k, T); return; }
  }
  k.i = q.i; k.s = q.s; k.d = q.d; k.k = q.k; k.speed = dot(k.v, k.f); k.tag = q.tag;
  const ms = T.mainS(k.rib, k.s), de = wrap(ms - k.lastS, T.L); if (Math.abs(de) < 190) k.prog += de; k.lastS = k.ms = ms; if (!k.air) k.safeS = ms;
  k.wrong = (!k.air && dot(k.f, q.T) < -.35 && k.speed > 3) ? k.wrong + dt : 0;
  if (!k.air) for (const b of T.pads) if (b.rib === k.rib && Math.abs(wrap(k.s - b.s, T.ribbons[b.rib].L)) < (b.len ?? 5) / 2 + 1 && Math.abs(k.d - (b.d ?? 0)) < (b.w ?? 4) / 2 + .6 && k.boost < .55) giveBoost(k, b.time ?? 1, b.power ?? 1);
  for (const h of T.hazards) { if (T.calm(h) || h.rib !== k.rib || Math.abs(wrap(k.s - h.s, T.ribbons[h.rib].L)) > 8 || k.safe > 0 || k.st || k.comet > 0) continue; const z = hazardAt(T, h, now); const e = h.len ? clamp(k.d - z.d, -h.len, h.len) : 0, hp = e ? add(z.p, z.R, e) : z.p; if (z.on && len(sub(hp, k.p)) < z.r + 1 && Math.abs(dot(sub(k.p, z.p), z.U)) < 2.6) k.ev.push(['hazard', h.type === 'vent' ? ST.WOBBLE : ST.SPIN]); }
}
export const wrap = (d, L) => d - L * Math.round(d / L);
function takeOff(k, q) { k.air = true; k.guided = q.drop || q.edge; k.airT = 0; k.canTrick = true; k.trick = 0; if (k.drift) { k.drift = 0; k.charge = 0; k.tier = 0; } k.ev.push(['jump']); }
// off the end of a sheer drop: slide along the edge instead of flying past the landing
function guide(k, q, lim) { const ex = Math.abs(q.d) - lim; if (ex <= 0) return; const s = Math.sign(q.d), vd = dot(k.v, q.R) * s; k.p = add(k.p, q.R, -s * ex); q.d = s * lim; if (vd > 0) k.v = add(k.v, q.R, -s * vd); }
function bounce(k, q, lim) {
  const ex = Math.abs(q.d) - lim; if (ex <= 0) return; const s = Math.sign(q.d); k.p = add(k.p, q.R, -s * ex); q.d = s * lim; const vd = dot(k.v, q.R) * s;
  if (vd > 0) { const hard = clamp(vd / 14, 0, 1); k.v = mul(add(k.v, q.R, -s * vd * 1.3), 1 - hard * .32); const away = dot(k.f, q.R) * s; if (away > 0) k.f = norm(add(add(k.f, q.R, -s * away * .35), q.T, .06 * Math.sign(dot(k.f, q.T)))); if (vd > 3.5) k.ev.push(['bump', hard]); if (hard > .6 && k.drift) { k.drift = 0; k.charge = 0; k.tier = 0; } }
}
// push two karts apart; returns how hard they touched. Only moves `a`.
export function bumpKarts(a, bp, bv, bw = 1, bComet = false) {
  const q = sub(a.p, bp), lo = dot(q, a.f), d = Math.hypot(len(sub(q, mul(a.f, lo))), lo * .74); if (d > 2.1 || d < .01 || a.st === ST.RESCUE) return 0; // karts are longer than wide
  let n = flat(q, a.u); if (len(n) < .05) n = cross(a.f, a.u); n = norm(n); a.p = add(a.p, n, (2.1 - d) * .5); const rel = dot(sub(a.v, bv), n), share = clamp(bw / (a.weight + bw), .2, .8);
  if (rel < 0) { const j = -rel * 1.5 * share + 1.2; a.v = add(a.v, n, j); return j; } return 0;
}
