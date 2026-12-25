// The race host. The same class runs inside the page for single player and on the laptop for wifi games.
// Each player's browser drives its own kart and reports it; the room drives rivals, power-ups, ranking and results.
import { TRACKS } from './tracks.js'; import { buildTrack } from './track.js'; import { add, sub, len, dot, norm, flat, mul, clamp, rng, cross } from './vec.js';
import { makeKart, placeKart, settleKart, stepKart, giveBoost, hitKart, bumpKarts, wrap, KARTS, DRIVERS, HATS, ST } from './kart.js'; import { makeAI, drive, LEVELS } from './ai.js';
import { TEAMS, LINEUPS, lineupFor, mixTeams, pickMate, PASS_TIME, METER, PICK_TIME, WARNING, HEAD_START, cleanScores, addScores } from './teams.js';
export const MAX_PLAYERS = 8, FIELDS = [4, 6, 8], POINTS = [10, 8, 6, 5, 4, 3, 2, 1];
export const ITEMS = {
  fizz:   { name: 'Fizz Pop',      hint: 'A shaken-up speed boost' }, jelly: { name: 'Jelly Wobble', hint: 'Drops a jelly that bounces karts' }, bee: { name: 'Buzz Bee', hint: 'Chases the kart ahead' }, snow: { name: 'Snowball', hint: 'Rolls ahead and freezes' },
  bubble: { name: 'Bubble Shield', hint: 'Blocks one hit' }, frog: { name: 'Frog Hook', hint: 'Pulls you to the kart ahead' }, disco: { name: 'Disco Blast', hint: 'Makes nearby karts dance' }, comet: { name: 'Comet Ride', hint: 'Zoom ahead on autopilot' },
};
const ODDS = [ // front of the field .. back of the field
  { jelly: 5, bubble: 4, snow: 2, fizz: 1.5 }, { jelly: 3, bubble: 2, snow: 3, fizz: 3, bee: 1.5, disco: .7 }, { snow: 2, fizz: 4, bee: 3, frog: 2, disco: 1.5, bubble: 1 }, { fizz: 4, bee: 2, frog: 3, disco: 2, comet: 1.6 }, { fizz: 3, frog: 2, disco: 1.5, comet: 4.5 }];
const r2 = (x) => Math.round(x * 100) / 100, r3 = (x) => Math.round(x * 1000) / 1000;
// kart state on the wire
export const packKart = (k) => [k.id, r2(k.p[0]), r2(k.p[1]), r2(k.p[2]), r2(k.v[0]), r2(k.v[1]), r2(k.v[2]), r3(k.f[0]), r3(k.f[1]), r3(k.f[2]), r3(k.u[0]), r3(k.u[1]), r3(k.u[2]), k.rib, r2(k.s), r2(k.d), r2(k.prog), (k.air ? 1 : 0) | (k.drift > 0 ? 2 : k.drift < 0 ? 4 : 0) | (k.boost > 0 ? 8 : 0) | (k.comet > 0 ? 16 : 0) | (k.safe > 0 ? 32 : 0) | (k.pull > 0 ? 64 : 0) | (k.done ? 128 : 0), k.st, k.tier, r2(k.steer), k.trick | 0];
export function unpackKart(a, k = {}) { k.id = a[0]; k.p = [a[1], a[2], a[3]]; k.v = [a[4], a[5], a[6]]; k.f = [a[7], a[8], a[9]]; k.u = [a[10], a[11], a[12]]; k.rib = a[13]; k.s = a[14]; k.d = a[15]; k.prog = a[16]; const b = a[17]; k.air = !!(b & 1); k.drift = b & 2 ? 1 : b & 4 ? -1 : 0; k.boost = b & 8 ? .3 : 0; k.comet = b & 16 ? .3 : 0; k.safe = b & 32 ? .3 : 0; k.pull = b & 64 ? .3 : 0; k.done = !!(b & 128); k.st = a[18]; k.tier = a[19]; k.steer = a[20]; k.trick = a[21]; k.speed = dot(k.v, k.f); return k; }
export function cleanProfile(p = {}) { const pick = (o, v, d) => Object.hasOwn(o, v) ? v : d; return { name: String(p.name ?? '').replace(/[^\p{L}\p{N} _.'!-]/gu, '').trim().slice(0, 14) || 'Racer', driver: pick(DRIVERS, p.driver, 'fennel'), kart: pick(KARTS, p.kart, 'citrus'), hat: pick(HATS, p.hat, 'none') }; }

export class Room {
  constructor(send, { solo = false, seed = Date.now(), scores = [], saveScores = () => { } } = {}) { this.scores = cleanScores(scores); this.saveScores = saveScores; this.sendTo = send; this.solo = solo; this.rand = rng(seed); this.players = new Map(); this.phase = 'lobby'; this.now = 0; this.next = 1; this.settings = { track: 'orrery', level: 'medium', laps: 3, field: 8, bots: true, mode: 'race', game: 'free', lineup: solo ? '3v3' : null }; this.karts = []; this.ents = []; this.acc = 0; this.snapT = 0; this.cup = null; }
  cast(m, except) { for (const p of this.players.values()) if (p.on && p.id !== except) this.sendTo(p.id, m); }
  host() { return [...this.players.values()].find(p => p.on && p.boss) ?? [...this.players.values()].find(p => p.on); }
  join(profile, token, { boss = false, watch = false } = {}) {
    let p = token && [...this.players.values()].find(q => q.token === token);
    if (p) { p.on = true; p.lost = 0; Object.assign(p, cleanProfile(profile)); const k = this.karts.find(k => k.key === 'p' + p.id); if (k && !p.watch) { k.owner = p.id; k.seen = this.now; } } // back in their own seat
    else { if (!watch && [...this.players.values()].filter(q => !q.watch).length >= MAX_PLAYERS) return null; p = { id: this.next++, token: token || Math.random().toString(36).slice(2), on: true, ready: false, watch, boss, ...cleanProfile(profile) }; this.players.set(p.id, p); }
    this.sendTo(p.id, { t: 'hi', id: p.id, token: p.token, now: this.now }); this.lobby(); this.sendTo(p.id, { t: 'scores', list: this.scores }); if (this.phase !== 'lobby') this.sendTo(p.id, this.raceInfo()); return p;
  }
  leave(id, gone = false) { const p = this.players.get(id); if (!p) return; p.on = false; p.lost = this.now; p.ready = false; const k = this.karts.find(k => k.owner === id); if (k) this.takeOver(k); if (gone || this.phase === 'lobby') this.players.delete(id); this.lobby(); }
  takeOver(k) { k.owner = 0; settleKart(k, this.T); k.ai ??= makeAI(this.rand, this.settings.level); }
  // ---------------------------------------------------------------- teams
  racers() { return [...this.players.values()].filter(p => p.on && !p.watch); }
  plan() { return this.phase !== 'lobby' && this.lineup ? this.lineup : lineupFor(this.settings.lineup, this.racers().length); }
  // everyone keeps the team they chose while it has room; the rest go where there are fewest people
  seatTeams() { const [size, n] = LINEUPS[this.plan()], c = Array(n).fill(0), rest = []; for (const p of this.players.values()) { if (p.watch) continue; if (p.team >= 0 && p.team < n && c[p.team] < size) c[p.team]++; else rest.push(p); } for (const p of rest) { const t = c.indexOf(Math.min(...c)); p.team = c[t] < size ? t : -1; if (p.team >= 0) c[t]++; } }
  lobby() { const h = this.host(); if (this.settings.game === 'team') this.seatTeams(); this.cast({ t: 'lobby', phase: this.phase, host: h?.id, settings: this.settings, lineup: this.plan(), cup: this.cup && { i: this.cup.i, n: this.cup.list.length }, players: [...this.players.values()].filter(p => p.on).map(({ id, name, driver, kart, hat, ready, watch, team }) => ({ id, name, driver, kart, hat, ready, watch, team })) }); }
  onMessage(id, m) {
    const p = this.players.get(id); if (!p || !m) return; const boss = this.host()?.id === id;
    if (m.t === 'ping') return this.sendTo(id, { t: 'pong', c: m.c, now: this.now });
    if (m.t === 'state') { const k = this.karts.find(k => k.owner === id); if (k && Array.isArray(m.k) && m.k.length > 20 && m.k.every(Number.isFinite)) { const prog = k.prog; unpackKart(m.k, k); k.id = k.slot; k.prog = clamp(k.prog, prog - 80, prog + 80); k.seen = this.now; } return; }
    if (m.t === 'use') { const k = this.karts.find(k => k.owner === id); if (k) this.useItem(k, m.back); return; }
    if (m.t === 'pass') { const k = this.karts.find(k => k.owner === id); if (k) this.pass(k); return; }
    if (m.t === 'pick') { const f = this.offers?.find(f => this.karts[f.k].owner === id); if (f) this.pick(f, m.i === 1 ? 1 : 0); return; }
    if (m.t === 'team' && this.phase === 'lobby') { const [size, n] = LINEUPS[this.plan()], t = m.team; if (Number.isInteger(t) && t >= 0 && t < n && t !== p.team && this.racers().filter(q => q.team === t).length < size) p.team = t; return this.lobby(); }
    if (m.t === 'hit') { const k = this.karts.find(k => k.owner === id); if (k && m.st > 0 && m.st < 5) this.hit(k, m.st | 0, -1); return; }
    if (m.t === 'loaded') { p.loaded = true; return; }
    if (m.t === 'profile' && this.phase === 'lobby') { Object.assign(p, cleanProfile(m.profile)); return this.lobby(); }
    if (m.t === 'ready' && this.phase === 'lobby') { p.ready = !!m.on; return this.lobby(); }
    if (m.t === 'watch' && this.phase === 'lobby') { if (!m.on && [...this.players.values()].filter(q => !q.watch).length >= MAX_PLAYERS) return; p.watch = !!m.on; return this.lobby(); }
    if (m.t === 'settings' && boss && this.phase === 'lobby') { const s = m.settings ?? {}; if (Object.hasOwn(TRACKS, s.track)) this.settings.track = s.track; if (Object.hasOwn(LEVELS, s.level)) this.settings.level = s.level; if ([1, 2, 3, 5].includes(s.laps)) this.settings.laps = s.laps; if (FIELDS.includes(s.field)) this.settings.field = s.field; if (typeof s.bots === 'boolean') this.settings.bots = s.bots; if (['race', 'cup'].includes(s.mode)) this.settings.mode = s.mode; if (['free', 'team'].includes(s.game)) this.settings.game = s.game; if (Object.hasOwn(LINEUPS, s.lineup)) this.settings.lineup = s.lineup; return this.lobby(); }
    if (m.t === 'start' && boss && this.phase === 'lobby') return this.start();
    if (m.t === 'next' && boss && this.phase === 'results') return this.cup && this.cup.i < this.cup.list.length - 1 ? (this.cup.i++, this.begin(this.cup.list[this.cup.i])) : this.toLobby();
    if (m.t === 'again' && boss && this.phase === 'results' && !this.cup) { if (this.lineup) this.lineup = lineupFor(this.settings.lineup, this.racers().length); return this.begin(this.settings.track); }
    if (m.t === 'quit' && boss && this.phase !== 'lobby') return this.toLobby();
    if (m.t === 'pause' && this.solo) { this.paused = !!m.on; }
  }
  toLobby() { this.phase = 'lobby'; this.paused = false; this.cup = null; this.lineup = null; this.karts = []; this.ents = []; for (const p of [...this.players.values()]) { p.ready = false; if (!p.on) this.players.delete(p.id); } this.lobby(); }
  start() { this.lineup = this.settings.game === 'team' ? this.plan() : null; if (this.settings.mode === 'cup') { const ids = Object.keys(TRACKS), i = ids.indexOf(this.settings.track); this.cup = { i: 0, list: ids.map((_, k) => ids[(i + k) % ids.length]), pts: {}, teams: [] }; this.begin(this.cup.list[0]); } else { this.cup = null; this.begin(this.settings.track); } }
  begin(track) { this.paused = false; // leaving from the pause menu must not hold up the next race
    const team = !!this.lineup; this.T = this.cacheT?.id === track && this.cacheT.changing === team ? this.cacheT : (this.cacheT = buildTrack(TRACKS[track], { changing: team })); this.T.changes = this.changes = {}; this.gifts = []; this.offers = []; this.meter = team ? Array(LINEUPS[this.lineup][1]).fill(0) : null; this.ents = []; this.eid = 1; this.berries = new Array(this.T.berries.length).fill(0); this.finished = 0; this.firstDone = 0; this.laps = this.settings.laps; this.karts = [];
    if (team) this.seatTeams(); const humans = this.racers().filter(p => !team || p.team >= 0); let roster = team ? this.teamRoster(humans) : this.cup?.roster;
    if (!roster) { const used = new Set(humans.map(p => p.driver)), usedK = new Set(humans.map(p => p.kart)); const mixd = (o) => Object.keys(o).map(k => [this.rand(), k]).sort((a, b) => a[0] - b[0]).map(x => x[1]); const free = mixd(DRIVERS).filter(d => !used.has(d)), fk = mixd(KARTS).filter(d => !usedK.has(d)), hats = mixd(HATS); roster = [];
      if (this.settings.bots || humans.length < 2) for (let i = 0; humans.length + roster.length < this.settings.field; i++) { const d = free[i] ?? mixd(DRIVERS)[0]; roster.push({ name: DRIVERS[d].name, driver: d, kart: fk[i] ?? mixd(KARTS)[0], hat: this.rand() < .45 ? hats[i % hats.length] : 'none', bot: true }); } if (this.cup) this.cup.roster = roster; }
    let all = [...roster.map((b, i) => ({ ...b, key: 'b' + i })), ...humans.map(p => ({ name: p.name, driver: p.driver, kart: p.kart, hat: p.hat, owner: p.id, key: 'p' + p.id, team: team ? p.team : -1 }))];
    if (team) { const by = this.meter.map((_, t) => all.filter(e => e.team === t).sort((a, b) => (a.owner ? 1 : 0) - (b.owner ? 1 : 0))); by.forEach((l, t) => l.t = t); by.sort((a, b) => (this.cup?.teams[a.t] ?? 0) - (this.cup?.teams[b.t] ?? 0)); all = mixTeams(by); } // the trailing team gets the front spot
    else if (this.cup && this.cup.i) all.sort((a, b) => (this.cup.pts[b.key] ?? 0) - (this.cup.pts[a.key] ?? 0)); // cup leaders start in front, others race order below
    all.forEach((e, slot) => { const k = makeKart(slot, e.kart); Object.assign(k, { slot, owner: e.owner ?? 0, key: e.key, who: e, team: e.team ?? -1, item: null, count: 0, mega: false, next: null, roll: 0, shield: 0, rank: slot + 1, lap: 0, done: false, time: 0, useAt: 0, ray: this.rand() }); placeKart(k, this.T, this.T.grid(slot)); if (!k.owner) { k.ai = makeAI(this.rand, this.settings.level); } this.karts.push(k); });
    for (const p of this.players.values()) p.loaded = false; this.phase = 'load'; this.loadAt = this.now; this.firstIn = 0; this.told = ''; this.go = 1e9; this.lobby(); this.cast(this.raceInfo());
  }
  // computer drivers for every empty seat; in a campaign the same ones stay on
  teamRoster(humans) { const [size, n] = LINEUPS[this.lineup], old = this.cup?.roster ?? [], mix = (o) => Object.keys(o).map(k => [this.rand(), k]).sort((a, b) => a[0] - b[0]).map(x => x[1]), out = [], D = mix(DRIVERS), K = mix(KARTS), H = mix(HATS), used = new Set([...humans, ...old].map(p => p.driver)), usedK = new Set([...humans, ...old].map(p => p.kart));
    for (let t = 0; t < n; t++) { const mine = old.filter(b => b.team === t); for (let i = humans.filter(p => p.team === t).length; i < size; i++) { let b = mine.shift(); if (!b) { const d = D.find(d => !used.has(d)) ?? D[out.length % D.length], k = K.find(d => !usedK.has(d)) ?? K[out.length % K.length]; used.add(d); usedK.add(k); b = { name: DRIVERS[d].name, driver: d, kart: k, hat: this.rand() < .45 ? H[out.length % H.length] : 'none', bot: true, team: t }; } out.push(b); } }
    if (this.cup) this.cup.roster = out; return out; }
  raceInfo() { return { t: 'race', lineup: this.lineup, meter: this.meter, changes: this.changes, phase: this.phase, track: this.T.id, laps: this.laps, go: this.go, now: this.now, cup: this.cup && { i: this.cup.i, n: this.cup.list.length }, berries: this.berries, karts: this.karts.map(k => ({ slot: k.slot, team: k.team, owner: k.owner, name: k.who.name, driver: k.who.driver, kart: k.kart, hat: k.who.hat, state: packKart(k) })) }; }
  // ---------------------------------------------------------------- time
  update(real) { if (this.paused) return; this.acc = Math.min(this.acc + real, .25); while (this.acc >= 1 / 60) { this.acc -= 1 / 60; this.tick(1 / 60); } }
  tick(dt) {
    this.now += dt; for (const p of [...this.players.values()]) if (!p.on && this.now - p.lost > 90) this.players.delete(p.id);
    if (this.phase === 'load') { const wait = [...this.players.values()].filter(p => p.on && !p.loaded); if (!this.firstIn && [...this.players.values()].some(p => p.on && p.loaded)) this.firstIn = this.now;
      const late = this.firstIn ? this.now - this.firstIn : 0; if (wait.length && late > 3) { const names = wait.map(p => p.name), s = names.join(); if (s !== this.told) { this.told = s; this.cast({ t: 'wait', names }); } }
      if (!wait.length || late > 25 || this.now - this.loadAt > 45) { // a sleeping phone can't hold everyone up; it joins when it wakes
         this.phase = 'race'; this.go = this.now + (this.fast ? 1 : 6.2); this.cast({ t: 'go', at: this.go, now: this.now }); } return; }
    if (this.phase !== 'race') return; const T = this.T, t = this.now - this.go, go = t >= 0;
    if (this.meter) this.teamTick(dt, t);
    const lead = Math.max(...this.karts.filter(k => k.owner).map(k => k.prog), -1e9), world = { berries: this.berries.map(b => b - this.go), traps: this.ents.filter(e => e.type === 'jelly') };
    for (const k of this.karts) {
      T.view(k.team, t);
      if (!k.owner) { const lv = LEVELS[this.settings.level]; const gap = lead > -1e8 ? clamp((lead - k.prog) / 160, -.8, 1) : 0; k.mul = lv.mul * (k.done ? .8 : 1 + gap * (gap > 0 ? .1 : .07)) * (.985 + .03 * k.ray);
        if (go || k.st) stepKart(k, go ? drive(k, k.ai, T, t, world) : {}, dt, T, Math.max(0, t), go);
        for (const e of k.ev) { if (e[0] === 'hazard') this.hit(k, e[1], -1); if (e[0] === 'fall') this.cast({ t: 'ev', e: 'fall', k: k.slot }); } k.ev.length = 0;
        for (const o of this.karts) if (o !== k) { const j = bumpKarts(k, o.p, o.v, o.weight); if (o.comet > 0 && j > 0) this.hit(k, ST.SPIN, o.slot); }
        if (k.item && !k.roll && go && t > k.useAt && !k.done && !k.st && !(k.share && this.pass(k))) this.think(k);
      } else if (k.owner && this.now - (k.seen ?? this.now) > 4 && go) { k.p = add(k.p, k.v, 0); }
      if (k.roll > 0) { k.roll -= dt; if (k.roll <= 0) { k.roll = 0; this.give(k); } }
      if (k.shield > 0) k.shield -= dt;
      if (!k.done && go) { const lap = Math.floor(k.prog / T.L); if (lap >= this.laps) { k.done = true; k.time = t; k.place = ++this.finished; k.item = k.next = null; k.mega = false; if (k.owner && !this.firstDone) this.firstDone = this.now; this.cast({ t: 'ev', e: 'done', k: k.slot, place: k.place, time: t }); } k.lap = lap; }
      if (go && !k.done && !k.item && !k.roll && k.st !== ST.RESCUE) for (let i = 0; i < T.berries.length; i++) { const b = T.berries[i]; if (this.berries[i] > this.now || b.rib !== k.rib || T.shut(b.rib)) continue; const g = wrap(b.s - k.s, T.L); if (Math.abs(g) < 3 && len(sub(b.p, k.p)) < 2.5) { this.berries[i] = this.now + 3.5; k.roll = 1.3; this.cast({ t: 'ev', e: 'berry', i, k: k.slot, until: this.berries[i] }); break; } }
      if (k.comet > 0) for (const o of this.karts) if (o !== k && len(sub(o.p, k.p)) < 3) this.hit(o, ST.SPIN, k.slot);
    }
    T.view(-1, t); this.moveEnts(dt, t); [...this.karts].sort((a, b) => a.done !== b.done ? (a.done ? -1 : 1) : a.done ? a.place - b.place : b.prog - a.prog).forEach((k, i) => k.rank = i + 1);
    this.snapT += dt; if (this.snapT >= (this.solo ? 1 / 61 : 1 / 30)) { this.snapT = 0; this.cast({ t: 's', n: r3(this.now), k: this.karts.map(k => packKart(k)), r: this.karts.map(k => k.rank), i: this.karts.map(k => [k.roll > 0 ? '?' : k.item ?? '', k.count, k.shield > 0 ? 1 : 0, k.mega ? 1 : 0, !k.next ? '' : k.next.wait ? '*' : k.next.item]), ...(this.meter && { m: this.meter.map(r3) }), e: this.ents.map(e => [e.id, e.type, r2(e.p[0]), r2(e.p[1]), r2(e.p[2]), r2(e.dir[0]), r2(e.dir[1]), r2(e.dir[2]), e.by, e.big ? 1 : 0]) }); }
    const hum = this.karts.filter(k => k.owner); if ((hum.length && hum.every(k => k.done) && this.now - Math.max(...hum.map(k => k.time + this.go)) > 4) || (this.firstDone && this.now - this.firstDone > 40) || (!hum.length && this.karts.every(k => k.done))) this.results();
  }
  results() { this.phase = 'results'; const order = [...this.karts].sort((a, b) => a.rank - b.rank); order.forEach((k, i) => { if (this.cup) this.cup.pts[k.key] = (this.cup.pts[k.key] ?? 0) + POINTS[i]; }); const teams = this.meter && this.teamResults(order); this.cast({ t: 'results', teams, order: order.map((k, i) => ({ slot: k.slot, time: k.done ? k.time : null, pts: this.cup || teams ? POINTS[i] : 0, total: this.cup?.pts[k.key] ?? 0 })), cup: this.cup && { i: this.cup.i, n: this.cup.list.length } }); this.lobby(); }
  teamResults(order) {
    const l = this.meter.map((_, team) => { const own = order.map((k, i) => ({ k, i })).filter(x => x.k.team === team), pts = own.reduce((a, x) => a + POINTS[x.i], 0), c = this.cup; if (c) c.teams[team] = (c.teams[team] ?? 0) + pts; return { team, pts, total: c ? c.teams[team] : pts, best: own[0].i, own }; }).sort((a, b) => b.total - a.total || b.pts - a.pts || a.best - b.best); // level on points: the better last race, then the better first finisher
    if (this.cup && this.cup.i === this.cup.list.length - 1) { const at = Date.now(), size = LINEUPS[this.lineup][0]; const add = l.map((e, i) => ({ team: e.team, size, races: this.cup.list.length, points: e.total, names: e.own.filter(x => x.k.who.owner).map(x => x.k.who.name), bots: e.own.filter(x => !x.k.who.owner).length, level: this.settings.level, won: i === 0, at: at + i })).filter(e => e.names.length); this.scores = addScores(this.scores, add); this.saveScores(this.scores); this.cast({ t: 'scores', list: this.scores, fresh: add.map(e => e.at) }); }
    return l.map(({ own, ...e }) => e);
  }
  // ---------------------------------------------------------------- passing and track changes
  pass(k) {
    const go = this.now - this.go >= 0; if (!this.meter || !go || !k.item || k.mega || k.roll || k.done || k.st === ST.RESCUE) return false; k.share = false; const to = pickMate(this.karts, k); if (!to) return false;
    to.next = { item: k.item, count: Math.min(2, k.count), wait: true }; this.gifts.push({ to: to.slot, at: this.now + PASS_TIME }); this.cast({ t: 'ev', e: 'pass', k: k.slot, to: to.slot, item: k.item }); this.shift(k); this.fill(k.team, METER.pass); return true;
  }
  shift(k) { const n = k.next && !k.next.wait ? k.next : null; k.item = n?.item ?? null; k.count = n?.count ?? 0; k.mega = !!n; if (n) { k.next = null; k.useAt = this.now - this.go + .8; } } // the waiting power-up moves up
  fill(team, x) { if (this.meter && team >= 0 && !this.offers.some(f => f.team === team)) this.meter[team] = Math.min(1, this.meter[team] + x * 3 / LINEUPS[this.lineup][0]); }
  teamTick(dt, t) {
    const T = this.T; this.gifts = this.gifts.filter(g => { if (this.now < g.at) return true; const k = this.karts[g.to]; if (!k.next || k.done) return false; k.next.wait = false; if (!k.item && !k.roll) this.shift(k); this.cast({ t: 'ev', e: 'gift', k: k.slot, item: k.mega ? k.item : k.next?.item }); return false; });
    if (t < 0) return; for (const k of this.karts) if (!k.done && !k.air && k.speed > 18) for (const o of this.karts) { if (o === k || o.team !== k.team) continue; const q = sub(o.p, k.p), a = dot(q, k.f); if (a > 3 && a < 15 && len(sub(q, mul(k.f, a))) < 2) { this.fill(k.team, METER.draft * dt); break; } }
    for (const f of [...this.offers]) if (this.now > f.until) this.pick(f, 0);
    this.meter.forEach((m, team) => { if (m < 1 || this.offers.some(f => f.team === team)) return; const own = this.karts.filter(k => k.team === team && !k.done).sort((a, b) => a.prog - b.prog), lead = Math.max(...this.karts.map(k => k.prog)); if (!own.length) { this.meter[team] = 0; return; }
      const left = Object.keys(T.def.changes ?? {}).filter(id => !this.changes[id] && !this.offers.some(f => f.opts.includes(id))).slice(0, 2); if (!left.length || lead > (this.laps - .3) * T.L) { this.meter[team] = 0; this.rush(team); return; } if (left.length < 2) left.push('rush');
      const k = own.find(k => k.owner) ?? own[0], f = { team, k: k.slot, opts: left, until: this.now + (k.owner ? PICK_TIME : 2) }; if (!k.owner && this.rand() < .5) left.reverse(); this.offers.push(f); this.cast({ t: 'ev', e: 'offer', ...f }); });
  }
  // the racer in last place on the team chose one of the two
  pick(f, i) { this.offers = this.offers.filter(x => x !== f); this.meter[f.team] = 0; const id = f.opts[i]; if (id === 'rush') return this.rush(f.team, f.k); const at = r2(this.now - this.go + WARNING); this.changes[id] = { at, free: at + HEAD_START, team: f.team }; this.cast({ t: 'ev', e: 'change', id, k: f.k, ...this.changes[id] }); }
  rush(team, by = -1) { for (const k of this.karts) if (k.team === team && !k.done) { k.shield = Math.max(k.shield, 7); if (!k.owner && !k.st) giveBoost(k, 2, 1.2); } this.cast({ t: 'ev', e: 'rush', team, by }); }
  mates(a, b) { return a !== b && a.team >= 0 && a.team === b?.team; }
  // ---------------------------------------------------------------- power-ups
  give(k) { this.pickItem(k); k.mega = false; const m = this.meter && !k.owner && pickMate(this.karts, k); k.share = !!m && this.rand() < (m.owner ? .6 : .4) + (k.rank < m.rank ? .1 : -.1); }
  pickItem(k) { const f = (k.rank - 1) / Math.max(1, this.karts.length - 1), row = ODDS[Math.min(ODDS.length - 1, Math.floor(f * ODDS.length))]; let x = this.rand() * Object.values(row).reduce((a, b) => a + b); for (const [n, w] of Object.entries(row)) if ((x -= w) <= 0) { k.item = n; break; } k.item ??= 'fizz'; k.count = ['fizz', 'jelly', 'snow'].includes(k.item) && this.rand() < .15 + f * .3 ? 3 : 1; k.useAt = this.now - this.go + LEVELS[this.settings.level].item * (.4 + this.rand()); }
  ahead(k, n = 0) { return this.karts.filter(o => o !== k && !o.done && o.prog > k.prog && !this.mates(k, o)).sort((a, b) => a.prog - b.prog)[n]; }
  think(k) { const T = this.T, a = this.ahead(k), gap = a ? a.prog - k.prog : 999, back = Math.min(...this.karts.filter(o => o.prog < k.prog && o !== k).map(o => k.prog - o.prog), 999); const bend = Math.abs(T.at(k.rib, k.s + 12).k); const ok = { fizz: bend < .012 && !k.air, jelly: back < 22, bee: gap < 120, snow: gap < 38 && bend < .01, bubble: back < 25 || gap < 15, frog: gap > 8 && gap < 80, disco: this.karts.some(o => o !== k && len(sub(o.p, k.p)) < 14), comet: k.rank > 3 && !k.air }[k.item]; if (ok || this.now - this.go > k.useAt + 9) { this.useItem(k); k.useAt = this.now - this.go + 1; } }
  useItem(k, back) {
    if (!k.item || k.st || k.done || k.roll) return; const type = k.item, big = k.mega, T = this.T; let to = -1; if (--k.count <= 0) this.shift(k); const up = add(k.p, k.u, .9);
    if (type === 'fizz') { if (!k.owner) giveBoost(k, big ? 2.6 : 1.5, big ? 1.35 : 1.15); }
    if (type === 'jelly') { const r = T.ribbons[k.rib], s = r.closed ? k.s - 3.2 : Math.max(0, k.s - 3.2), q = T.at(k.rib, s), d0 = clamp(k.d, -q.hw + 1, q.hw - 1); if (!q.a.gap) for (const x of big ? [-3.2, 0, 3.2] : [0]) { const d = d0 + x; if (Math.abs(d) < q.hw - .5) this.ents.push({ id: this.eid++, type, p: add(q.p, q.R, d), dir: q.T, rib: k.rib, s: ((s % r.L) + r.L) % r.L, d, by: k.slot, mega: big, born: this.now, life: 60 }); } }
    if (type === 'snow') { const v = back ? -26 : Math.max(20, k.speed) + 20, z = big ? 4 : 2.6; this.ents.push({ id: this.eid++, type, big, mega: big, p: add(up, k.f, back ? -z : z), v: mul(k.f, v), dir: [...k.f], rib: k.rib, i: T.project(k.rib, k.i ?? Math.floor(k.s / T.ribbons[k.rib].ds), k.p).i, by: k.slot, born: this.now, life: big ? 6.5 : 5 }); }
    if (type === 'bee') for (let i = 0; i < (big ? 2 : 1); i++) { const a = this.ahead(k, i); if (i && !a) break; if (!i) to = a ? a.slot : -1; this.ents.push({ id: this.eid++, type, mega: big, p: add(up, k.f, i * 1.6), dir: [...k.f], rib: k.rib, s: k.s, d: k.d + i * 1.5, to: a ? a.slot : -1, by: k.slot, born: this.now, life: 11 }); }
    if (type === 'bubble') for (const o of this.karts) if (o === k || (big && this.mates(k, o))) o.shield = big ? 12 : 10;
    if (type === 'frog') { const a = this.ahead(k); if (a && a.prog - k.prog < (big ? 260 : 110)) { to = a.slot; if (!k.owner) k.pull = big ? 2.4 : 1.4; if (!a.owner) a.slow = big ? 1.8 : 1; } else if (!k.owner) giveBoost(k, .8); }
    if (type === 'disco') { for (const o of this.karts) if (o !== k && len(sub(o.p, k.p)) < (big ? 36 : 20)) this.hit(o, ST.DANCE, k.slot, big); }
    if (type === 'comet') { if (!k.owner) { k.comet = big ? 6.2 : 4.2; k.st = 0; } else k.comet = .3; }
    this.cast({ t: 'ev', e: 'use', k: k.slot, item: type, to, big });
  }
  hit(k, st, by, mega) { const from = this.karts[by]; if (this.mates(k, from)) return false; if (k.st === ST.RESCUE || k.safe > 0 || k.comet > 0 || k.done || (k.lastHit ?? -9) > this.now - 1.2) return false; if (k.shield > 0) { k.shield = 0; k.lastHit = this.now; this.cast({ t: 'ev', e: 'pop', k: k.slot, by }); return true; } k.lastHit = this.now; if (!k.owner && !hitKart(k, st)) return false; if (from && from !== k) this.fill(from.team, mega ? METER.megaHit : METER.hit); this.cast({ t: 'ev', e: 'hit', k: k.slot, st, by }); return true; }
  moveEnts(dt, t) {
    const T = this.T; for (const e of this.ents) { const age = this.now - e.born; if (age > e.life) { e.dead = true; continue; }
      if (e.type === 'snow') { e.p = add(e.p, e.v, dt); let q = T.project(e.rib, e.i, e.p); if (q.over) { const o = T.find(e.p, { skip: e.rib, up: 2 }); if (o) { e.rib = o.rib; q = o; } else { e.dead = true; continue; } } e.i = q.i; if (q.gap) { e.v = add(e.v, [0, -24 * dt, 0]); if (q.h < -6) e.dead = true; } else { const L = q.hw - .7; if (Math.abs(q.d) > L) { const vd = dot(e.v, q.R); if (vd * q.d > 0) e.v = add(e.v, q.R, -2 * vd); e.p = add(e.p, q.R, Math.sign(q.d) * L - q.d); e.bounce = (e.bounce ?? 0) + 1; if (e.bounce > 4) e.dead = true; } e.p = add(e.p, q.U, .75 - q.h); const sp = len(e.v); e.v = mul(norm(flat(e.v, q.U)), sp); } e.dir = norm(e.v); }
      if (e.type === 'bee') { const tk = this.karts[e.to]; const sp = 41 * dt; const near = tk && !tk.done && len(sub(tk.p, e.p)); if (tk && near < 16) { const d = norm(sub(add(tk.p, tk.u, .8), e.p)); e.p = add(e.p, d, Math.min(near, (len(tk.v) + 14) * dt)); e.dir = d; e.rib = tk.rib; e.s = tk.s; } else { const n = T.ahead(e.rib, e.s, sp, (r) => tk && tk.rib === r); e.rib = n.rib; e.s = n.s; const q = T.at(n.rib, n.s); e.d = clamp(e.d + (Math.sin(this.now * 3) * 2 - e.d) * dt * 2, -q.hw + 1, q.hw - 1); const p = add(add(q.p, q.R, e.d), q.U, 1.5); e.dir = q.T; e.p = p; } }
      for (const k of this.karts) { if (e.dead) break; if (k.slot === e.by && (age < (e.type === 'jelly' ? 1.2 : .8) || e.type === 'bee')) continue; if (e.type === 'bee' && e.to >= 0 && k.slot !== e.to || this.mates(k, this.karts[e.by])) continue; const q = sub(k.p, e.p); if (len(q) < (e.big ? 3.6 : e.type === 'jelly' ? 1.9 : 2.0) && !k.done) { if (k.st === ST.RESCUE) continue; e.dead = !e.big; this.hit(k, { snow: ST.FREEZE, bee: ST.SPIN, jelly: ST.WOBBLE }[e.type], e.by, e.mega); } }
      if (!e.dead && e.type !== 'jelly') for (const o of this.ents) if (o !== e && o.type === 'jelly' && !o.dead && len(sub(o.p, e.p)) < (e.big ? 3 : 1.6)) { o.dead = true; e.dead = !e.big; }
    }
    if (this.ents.some(e => e.dead)) { for (const e of this.ents) if (e.dead) this.cast({ t: 'ev', e: 'gone', id: e.id, type: e.type, p: e.p.map(r2), big: !!e.big }); this.ents = this.ents.filter(e => !e.dead); }
  }
}
