// Tracks are ribbons: a smooth centre line with a width, a tilt and edges. The same data drives physics, rivals and drawing.
import { clamp, lerp, dot, cross, add, sub, mul, norm, mix, len, flat } from './vec.js';
const STEP = 1; // metres between samples

// direction of the road at sample k; a sheer drop leaves the road level at both ends
function along(S, k, closed) { const M = S.length, o = S[k]; let a = closed ? S[(k - 1 + M) % M] : S[Math.max(0, k - 1)], b = closed ? S[(k + 1) % M] : S[Math.min(M - 1, k + 1)]; if (a.drop && !o.drop) a = o; if (b.drop && !o.drop) b = o; return norm(sub(b.p, a.p)); }

function makeRibbon(def, id) {
  const pts = def.pts, n = pts.length, closed = !!def.closed, segs = closed ? n : n - 1;
  const P = pts.map(q => q.p), at = (a, i) => closed ? a[(i + n) % n] : a[clamp(i, 0, n - 1)];
  const chord = (i) => Math.max(1e-3, len(sub(at(P, i + 1), at(P, i))));
  const tan = (i, side) => { if (at(pts, i).kink || at(pts, i).gap) return norm(side > 0 ? sub(at(P, i + 1), at(P, i)) : sub(at(P, i), at(P, i - 1))); // chord-length weighted tangents: no overshoot when points are unevenly spaced
    if (!closed && i === 0) return norm(sub(P[1], P[0])); if (!closed && i === n - 1) return norm(sub(P[n - 1], P[n - 2]));
    const a = chord(i - 1), b = chord(i), u = mul(sub(at(P, i), at(P, i - 1)), 1 / a), v = mul(sub(at(P, i + 1), at(P, i)), 1 / b); return mix(u, v, a / (a + b));
  };
  const curve = (i, t) => { const a = at(P, i), b = at(P, i + 1), h = chord(i), m = tan(i, 1), q = tan(closed ? (i + 1) % n : i + 1, -1), t2 = t * t, t3 = t2 * t; return [0, 1, 2].map(k => (2 * t3 - 3 * t2 + 1) * a[k] + (t3 - 2 * t2 + t) * h * m[k] + (3 * t2 - 2 * t3) * b[k] + (t3 - t2) * h * q[k]); };
  const raw = []; // dense points, then even spacing
  for (let i = 0; i < segs; i++) { const N = Math.ceil(chord(i) * 2); for (let j = 0; j < N; j++) raw.push([curve(i, j / N), i, j / N]); }
  raw.push([closed ? P[0] : P[n - 1], segs - 1, 1]);
  const acc = [0]; for (let i = 1; i < raw.length; i++) acc.push(acc[i - 1] + len(sub(raw[i][0], raw[i - 1][0])));
  const L = acc.at(-1), N = Math.max(4, Math.round(L / STEP)), ds = L / N, M = closed ? N : N + 1, S = [];
  const val = (i, t, k, d) => { const a = at(pts, i)[k] ?? d, b = at(pts, i + 1)[k] ?? d, e = t * t * (3 - 2 * t); return Array.isArray(a) ? mix(a, b, e) : lerp(a, b, e); };
  for (let k = 0, j = 0; k < M; k++) {
    const s = Math.min(k * ds, L); while (j < raw.length - 2 && acc[j + 1] < s) j++;
    const f = (s - acc[j]) / (acc[j + 1] - acc[j] || 1), a = raw[j], b = raw[j + 1], i = a[1], t = b[1] === i ? lerp(a[2], b[2], f) : lerp(a[2], 1, f), q = at(pts, i);
    S.push({ p: mix(a[0], b[0], f), hw: val(i, t, 'w', def.w ?? 9), bank: val(i, t, 'bank', 0), hint: val(i, t, 'up', [0, 1, 0]), i, t, gap: !!q.gap, drop: !!q.drop, hop: !!q.hop, wl: q.wl ?? q.wall ?? def.wall ?? true, wr: q.wr ?? q.wall ?? def.wall ?? true, tag: q.tag ?? def.tag ?? '' });
  }
  if (def.lift) for (const o of S) o.p[1] += Math.sin(Math.abs(o.bank) * Math.PI / 180) * o.hw; // tilted bends sit on the ground instead of cutting into it
  S.forEach((o, k) => { o.T = along(S, k, closed); });
  S.forEach(o => { let R = norm(cross(o.T, o.hint)), U = cross(R, o.T); const c = Math.cos(o.bank * Math.PI / 180), s = Math.sin(o.bank * Math.PI / 180); o.R = add(mul(R, c), U, -s); o.U = add(mul(U, c), R, s); }); // positive bank lowers the right side
  S.forEach((o, k) => { const a = S[closed ? (k - 3 + M) % M : Math.max(0, k - 3)], b = S[closed ? (k + 3) % M : Math.min(M - 1, k + 3)]; o.k = dot(sub(b.T, a.T), o.R) / (6 * ds); });
  // racing line: lean to the inside of the bend, smoothed along the road
  const W = 14; S.forEach((o, k) => { let a = 0; for (let j = -W; j <= W; j++) a += S[closed ? (k + j + M) % M : clamp(k + j, 0, M - 1)].k; o.line = clamp(a / (2 * W + 1) * 190, -1, 1) * (o.hw - 3); });
  return { id, name: def.name, S, M, ds, L, closed, def, from: 0, to: 0 };
}

export function buildTrack(def, { changing = false } = {}) { // changing: include the roads and obstacles that teams can switch on
  if (changing && def.extra) { const x = def.extra; def = { ...def, ribbons: [...def.ribbons, ...x.ribbons], ...Object.fromEntries(['pads', 'berries', 'hazards'].map(k => [k, [...def[k], ...x[k]]])) }; }
  const T = { def, changing, id: def.id, name: def.name, laps: def.laps ?? 3 }; T.ribbons = def.ribbons.map(makeRibbon); const main = T.main = T.ribbons[0]; T.L = main.L;
  const nearest = (r, p) => { let b = 0, bd = 1e9; r.S.forEach((o, i) => { const d = len(sub(o.p, p)); if (d < bd) { bd = d; b = i; } }); return b; };
  for (const r of T.ribbons.slice(1)) { r.from = nearest(main, r.S[0].p) * main.ds; r.to = nearest(main, r.S[r.M - 1].p) * main.ds; if (r.to < r.from) r.to += T.L; }
  // where a side road leaves or joins, lay it flush on the main road so the two surfaces never poke through each other
  for (const r of T.ribbons.slice(1)) { r.S.forEach((o, i) => { if (Math.min(i, r.M - 1 - i) * r.ds > 60) return; const m = main.S[nearest(main, o.p)], q = sub(o.p, m.p), d = dot(q, m.R), h = dot(q, m.U), w = clamp((m.hw + 9 - Math.abs(d)) / 7, 0, 1); if (!w || Math.abs(h) > 4) return; const e = w * w * (3 - 2 * w); o.p = add(o.p, m.U, -h * e); o.U = norm(mix(o.U, m.U, e)); });
    r.S.forEach((o, k) => { o.T = along(r.S, k, false); o.R = norm(cross(o.T, o.U)); o.U = cross(o.R, o.T); }); }
  // changes made during the race: { id: { at, free, team } }. The choosing team gets a new road first and new obstacles last. T.open shows every road, for building the scenery.
  T.changes = {}; T.open = false; T.team = -1; T.now = 0; T.view = (team, now) => { T.team = team; T.now = now; };
  T.shut = (rib) => { const n = T.ribbons[rib].def.need; if (!n || T.open) return false; const c = T.changes[n]; return !c || T.now < (T.team === c.team || T.team < 0 ? c.at : c.free); };
  T.calm = (h) => { if (!h.need) return false; const c = T.changes[h.need]; return !c || T.now < (T.team === c.team ? c.free : c.at); };
  // grid of samples for finding a ribbon under any point
  const C = 24, grid = new Map(); T.ribbons.forEach((r, ri) => r.S.forEach((o, i) => { if (i % 4) return; const k = Math.floor(o.p[0] / C) + ',' + Math.floor(o.p[2] / C); (grid.get(k) ?? grid.set(k, []).get(k)).push([ri, i]); }));
  const start = def.start ?? 0; T.start = nearest(main, main.S[0].p) + start;
  T.at = (rib, s) => { const r = T.ribbons[rib]; let u = s / r.ds; if (r.closed) u = ((u % r.M) + r.M) % r.M; else u = clamp(u, 0, r.M - 1.001); const i = Math.floor(u), f = u - i, a = r.S[i], b = r.S[(i + 1) % r.M]; const U = norm(mix(a.U, b.U, f)), Tn = norm(mix(a.T, b.T, f)); return { p: mix(a.p, b.p, f), T: Tn, U, R: norm(cross(Tn, U)), hw: lerp(a.hw, b.hw, f), k: lerp(a.k, b.k, f), line: lerp(a.line, b.line, f), a, i, f }; };
  // where is point p relative to ribbon rib, searching from sample i0?
  T.project = (rib, i0, p) => {
    const r = T.ribbons[rib], S = r.S, M = r.M; let i = i0, f = 0;
    for (let n = 0; n < 90; n++) { const a = S[i]; f = dot(sub(p, a.p), a.T) / r.ds; if (f >= 1) { const j = i + Math.max(1, Math.min(8, Math.floor(f))); if (r.closed) i = j % M; else if (i >= M - 2) { f = Math.min(f, 1); break; } else i = Math.min(M - 2, j); } else if (f < 0) { const j = i - Math.max(1, Math.min(8, Math.ceil(-f))); if (r.closed) i = (j + M) % M; else if (i <= 0) { break; } else i = Math.max(0, j); if (f > -1e-6) { break; } } else break; }
    const over = !r.closed && (f > .999 && i >= M - 2 ? 1 : f < -.01 && i <= 0 ? -1 : 0); f = clamp(f, 0, 1); const a = S[i], n = S[(i + 1) % M], b = n.drop && !a.drop ? { ...a, p: add(a.p, a.T, r.ds) } : n /* level up to the very edge of a drop */, c = mix(a.p, b.p, f), U = norm(mix(a.U, b.U, f)), Tn = norm(mix(a.T, b.T, f)), R = cross(Tn, U), q = sub(p, c);
    return { rib, i, f, s: (i + f) * r.ds, d: dot(q, R), h: dot(q, U), c, U, T: Tn, R, hw: lerp(a.hw, b.hw, f), gap: a.gap, drop: a.drop, edge: n.drop && !a.drop && f >= 1, hop: a.hop, wl: a.wl, wr: a.wr, k: a.k, tag: a.tag, over };
  };
  // best ribbon under or near p. skip: ribbon to ignore
  T.find = (p, { skip = -1, up = 1.2, down = 1e9, margin = 0 } = {}) => {
    let best = null; const cx = Math.floor(p[0] / C), cz = Math.floor(p[2] / C), seen = new Map();
    for (let x = cx - 1; x <= cx + 1; x++) for (let z = cz - 1; z <= cz + 1; z++) for (const [ri, i] of grid.get(x + ',' + z) ?? []) { if (ri === skip || T.shut(ri)) continue; const o = T.ribbons[ri].S[i], d = len(sub(o.p, p)); const key = ri + ':' + Math.floor(i / 40), c = seen.get(key); if (!c || d < c[2]) seen.set(key, [ri, i, d]); }
    for (const [ri, i] of seen.values()) { const q = T.project(ri, i, p); if (q.gap || q.edge || q.over || Math.abs(q.d) > q.hw + margin || q.h < -up || q.h > down) continue; if (!best || Math.abs(q.h) < Math.abs(best.h)) best = q; }
    return best;
  };
  T.mainS = (rib, s) => { const r = T.ribbons[rib]; return rib === 0 ? s : (r.from + (r.to - r.from) * clamp(s / r.L, 0, 1)) % T.L; };
  // walk `dist` metres on from (rib, s); take(ribbon index) says whether to turn off onto a side road
  T.ahead = (rib, s, dist, take) => {
    if (rib === 0) { for (let k = 1; k < T.ribbons.length; k++) { const r = T.ribbons[k]; if (T.shut(k)) continue; const g = ((r.from - s) % T.L + T.L) % T.L; if (g <= dist && take?.(k)) return dist - g > r.L ? { rib: 0, s: (r.to + dist - g - r.L) % T.L } : { rib: k, s: dist - g }; } return { rib: 0, s: (s + dist) % T.L }; }
    const r = T.ribbons[rib]; return s + dist > r.L ? { rib: 0, s: (r.to + s + dist - r.L) % T.L } : { rib, s: s + dist };
  };
  const place = (o) => { const rib = o.rib ?? 0; const s = o.s ?? (o.f * T.ribbons[rib].L); return { ...o, rib, s }; };
  T.pads = (def.pads ?? []).map(place); T.hazards = (def.hazards ?? []).map((h, i) => ({ id: i, ...place(h) }));
  T.berries = []; for (const row of (def.berries ?? []).map(place)) for (const d of row.d ?? [-5.4, -1.8, 1.8, 5.4]) { const q = T.at(row.rib, row.s); T.berries.push({ rib: row.rib, s: row.s, d, ms: T.mainS(row.rib, row.s), p: add(add(q.p, q.R, d), q.U, 1.15) }); }
  T.killY = def.killY ?? Math.min(...T.ribbons.flatMap(r => r.S.map(o => o.p[1]))) - 30;
  T.grid = (slot) => { const row = Math.floor(slot / 2), s = T.L - 7 - row * 5.5 - (slot % 2) * 2.4, d = slot % 2 ? 3.4 : -3.4; const q = T.at(0, s); return { s: s % T.L, p: add(q.p, q.R, d), T: q.T, U: q.U }; };
  return T;
}

// Moving obstacles are pure functions of race time, so every screen agrees without sending anything.
export function hazardAt(T, h, t) {
  const q = T.at(h.rib, h.s); let d = h.d ?? 0, on = true, k = 0;
  if (h.type === 'vent') { const u = ((t + (h.phase ?? 0)) % (h.period ?? 5)) / (h.period ?? 5); k = u; on = u > .66 && u < .94; }          // k<.66 calm, .5-.66 rumble, then erupts
  if (h.type === 'roll') d = (h.d ?? 0) + Math.sin(t * (h.speed ?? .7) + (h.phase ?? 0)) * (h.amp ?? 5);
  if (h.type === 'cross') { const P = h.period ?? 9, u = ((t + (h.phase ?? 0)) % P) / P; d = lerp(-h.amp, h.amp, clamp(u * 1.6, 0, 1)) * (h.dir ?? 1); on = u < .62; k = u; }
  return { p: add(q.p, q.R, d), d, U: q.U, T: q.T, R: q.R, on, k, r: h.r ?? 1.6 };
}
