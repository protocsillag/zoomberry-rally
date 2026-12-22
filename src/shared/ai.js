// Computer drivers: look ahead on the road, lean to the inside of bends, chase berries, dodge trouble.
import { clamp, dot, sub, norm, cross, flat, add, len } from './vec.js'; import { wrap } from './kart.js'; import { hazardAt } from './track.js';
export const LEVELS = { easy: { name: 'Easy', mul: .86, slack: 1.5, drift: .3, item: 5 }, medium: { name: 'Medium', mul: .95, slack: .9, drift: .75, item: 3 }, hard: { name: 'Hard', mul: 1.015, slack: .45, drift: 1, item: 1.6 } };
export function makeAI(rand, level = 'medium') { return { lane: (rand() * 2 - 1), wob: rand() * 9, level: LEVELS[level], take: {}, seen: {}, rand, drift: 0, d: 0, stuck: 0 }; }
export function drive(k, ai, T, now, world = {}) {
  const v = Math.max(6, k.speed), take = (r) => { const lap = Math.floor(k.prog / T.L); const key = r + ':' + lap; return ai.take[key] ??= ai.rand() < (T.ribbons[r].def.ai ?? .35); };
  const look = 7 + v * .5, a = T.ahead(k.rib, k.s, look, take), q = T.at(a.rib, a.s), far = T.ahead(k.rib, k.s, look + 22, take), qf = T.at(far.rib, far.s), lv = ai.level;
  let want = q.line * .75 + (ai.lane + Math.sin(now * .35 + ai.wob) * .45) * lv.slack * 3;
  if (!k.item && world.berries) { let bd = 40; T.berries.forEach((b, i) => { if (b.rib !== a.rib || world.berries[i] > now) return; const g = wrap(b.s - k.s, T.L); if (g > 3 && g < bd - .01 + (Math.abs(b.d - k.d) < Math.abs((ai.bd ?? 99) - k.d) ? 3 : 0)) { bd = Math.min(bd, g); ai.bd = b.d; want = b.d; } }); if (bd === 40) ai.bd = undefined; }
  const dodge = (d, r, g) => { if (g > 2 && g < 34 && Math.abs(want - d) < r + 2) want = d + (want >= d && d + r + 2.4 < q.hw - 1 || d - r - 2.4 < -q.hw + 1 ? 1 : -1) * (r + 2.4); };
  let hold = false; for (const h of T.hazards) if (h.rib === k.rib && !T.calm(h)) { const g = wrap(h.s - k.s, T.ribbons[h.rib].L), z = hazardAt(T, h, now + clamp(g / v, 0, 3)); if (h.len) { if (z.on && Math.abs(z.d) < q.hw + h.len + 1 && g > 3 && g < 26) hold = true; } else if (z.on || h.type === 'vent') dodge(z.d, z.r, g); }
  for (const e of world.traps ?? []) if (e.rib === k.rib) dodge(e.d, 1.3, wrap(e.s - k.s, T.ribbons[e.rib].L));
  if (a.rib === k.rib && Math.abs(q.k) < .01) for (const p of T.pads) if (p.rib === k.rib) { const g = wrap(p.s - k.s, T.L); if (g > 2 && g < 32) want = p.d ?? 0; }
  want = clamp(want, -q.hw + 2, q.hw - 2); if (T.at(k.rib, k.s).a.gap || q.a.gap) want = clamp(want, -3, 3); ai.d = want;
  const aim = add(q.p, q.R, want), dir = norm(flat(sub(aim, k.p), k.u)), r = cross(k.f, k.u), err = Math.atan2(dot(dir, r), dot(dir, k.f)); let steer = clamp(err * 2.6, -1, 1);
  const bend = (Math.abs(q.k) + Math.abs(qf.k)) / 2, sg = Math.sign(q.k); if (!ai.drift && bend > .0155 && Math.sign(qf.k) === sg && steer * sg > .1 && k.speed > k.top * .7 && !k.air && !k.st) { ai.drift = ai.rand() < lv.drift * .12 ? sg : 0; ai.dt = 0; if (ai.drift) return { steer: sg * .5, gas: 1, brake: 0, drift: true }; }
  if (ai.drift) { ai.dt += 1 / 60; if ((Math.abs(qf.k) < .012 && ai.dt > .5) || steer * ai.drift < -.55 || Math.abs(k.d) > q.hw - 1.6 || Math.sign(q.k) !== ai.drift) ai.drift = 0; else steer = clamp(err * 2.8 - ai.drift * .35, -1, 1); }
  ai.stuck = k.speed < 2 && !k.st && now > 2 ? ai.stuck + 1 / 60 : 0; const back = ai.stuck > 1.2 && ai.stuck < 2; if (ai.stuck > 2.2) ai.stuck = 0;
  return { steer: back ? -steer : steer, gas: back || (hold && v > 7) ? 0 : 1, brake: back || (hold && v > 12) ? 1 : 0, drift: !!ai.drift || (k.air && k.canTrick && k.airT > .15 && k.airT < .25 && lv.drift > .5) };
}
