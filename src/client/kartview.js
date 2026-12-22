// A kart with its driver and hat on screen: wheels, steering, leaning, blinking, ears, tricks and hit reactions.
import * as THREE from 'three'; import { get, has } from './assets.js'; import { clamp, damp, lerp } from '../shared/vec.js'; import { ST, TIERS } from '../shared/kart.js'; import { flameMesh, bubbleMesh, blobShadow } from './fx.js';
export const SCALE = 1.12; const v3 = (a) => new THREE.Vector3(a[0], a[1], a[2]); export const TIER_COL = ['#9fe86a', '#ffb02e', '#ff4fa0'];
export function modelNames({ driver, kart, hat }) { return ['kart_' + kart, driver, ...(hat && hat !== 'none' ? ['hat_' + hat] : [])]; }
export function assemble({ driver, kart, hat }) { // static figure used in the garage and in races
  const root = new THREE.Group(), k = get('kart_' + kart), d = get(driver), n = {}; k.traverse(o => n[o.name] = o); const D = {}; d.traverse(o => D[o.name] = o); d.scale.setScalar(1.15); (n.seat ?? k).add(d); root.add(k);
  if (hat && hat !== 'none') { const h = get('hat_' + hat); D.hat?.add(h); h.traverse(o => { if (o.name.startsWith('spin_')) n[o.name] = o; }); if (D.wob_sprout) D.wob_sprout.visible = false; }
  const parts = { root, kart: k, driver: d, n, D, wheels: [], spins: [], flaps: [], rest: new Map() }; for (const [name, o] of Object.entries(n)) { if (name.startsWith('wheel_')) { const b = new THREE.Box3().setFromObject(o); const piv = new THREE.Group(); piv.position.copy(o.position); o.parent.add(piv); o.position.set(0, 0, 0); piv.add(o); parts.wheels.push({ o, piv, r: Math.max(.2, (b.max.y - b.min.y) / 2), front: name[6] === 'F' }); } if (name.startsWith('spin_')) parts.spins.push(o); if (name.startsWith('flap_')) parts.flaps.push(o); }
  for (const o of [...Object.values(D), n.steer, ...parts.spins, ...parts.flaps].filter(Boolean)) parts.rest.set(o, { q: o.quaternion.clone(), p: o.position.clone(), s: o.scale.clone() }); return parts;
}
const qx = new THREE.Quaternion(), E = new THREE.Euler();
const turn = (parts, o, x, y, z) => { if (o) o.quaternion.copy(parts.rest.get(o).q).multiply(qx.setFromEuler(E.set(x, y, z))); };
export function idle(parts, t, dt, mood = {}) { // breathing, blinking, looking around
  const { D, n } = parts; const seed = parts.seed ??= Math.random() * 99, b = (t + seed) % 3.7; const blink = b < .13 ? .12 : 1; if (D.eyes) D.eyes.scale.set(1, damp(D.eyes.scale.y, blink, 40, dt), 1);
  const s = mood.steer ?? 0, up = mood.cheer ?? 0; turn(parts, D.head, (mood.nod ?? 0) + Math.sin(t * 2.1 + seed) * .025, -s * .42 + (mood.look ?? Math.sin(t * .6 + seed) * .12), -s * .08 + (mood.tilt ?? 0));
  const wave = Math.sin(t * 11) * .25; for (const [a, sg] of [['arm_L', 1], ['arm_R', -1]]) turn(parts, D[a], -up * 2.0 + sg * s * .28, 0, -sg * up * (.5 + wave * sg)); if (n.steer) turn(parts, n.steer, 0, -s * 1.1 * (n.steer.position.y > .9 && parts.trike ? .3 : 1), 0);
  const j = parts.jig ??= { x: 0, v: 0, y: 0, w: 0 }; const ax = (mood.ax ?? 0), ay = mood.ay ?? 0; j.v += (-j.x * 130 - j.v * 9 + ax * 22) * dt; j.x += j.v * dt; j.w += (-j.y * 130 - j.w * 9 + ay * 22) * dt; j.y += j.w * dt; const jx = clamp(j.x, -.7, .7), jy = clamp(j.y, -.6, .6), sp = mood.speed ?? 0, fl = Math.sin(t * 17 + seed) * .05 * sp;
  for (const [name, o] of Object.entries(D)) if (/^(ear_|tail|wob_)/.test(name)) turn(parts, o, jy * .6 + sp * .22 * (name[0] === 'e' ? -1 : .3) + fl, 0, jx + fl * .6 + (name === 'tail' ? Math.sin(t * 3 + seed) * .16 : 0));
  for (const o of parts.spins) o.rotateY(dt * (o.name.includes('ring2') ? -3 : 4) * (1 + 3 * sp)); for (const o of parts.flaps) turn(parts, o, 0, 0, Math.sin(t * (18 + 30 * sp)) * .16 * (o.name.endsWith('L') ? 1 : -1));
}
export class KartView {
  constructor(who, scene, q) {
    this.who = who; this.g = new THREE.Group(); this.tilt = new THREE.Group(); this.g.add(this.tilt); const a = this.a = assemble(who); a.trike = who.kart === 'sprinkle'; a.root.scale.setScalar(SCALE); this.tilt.add(a.root); scene.add(this.g); this.scene = scene;
    this.blob = blobShadow(); scene.add(this.blob); this.flames = ['exhaust_L', 'exhaust_R'].map(n => { const f = flameMesh(); a.n[n]?.add(f); f.visible = false; f.scale.setScalar(.01); return f; }); this.bub = bubbleMesh(); this.bub.position.y = .9; this.bub.visible = false; this.tilt.add(this.bub); this.ice = has('it_ice') ? get('it_ice') : new THREE.Group(); this.ice.visible = false; this.g.add(this.ice);
    this.p = new THREE.Vector3(); this.q = new THREE.Quaternion(); this.f = new THREE.Vector3(0, 0, 1); this.u = new THREE.Vector3(0, 1, 0); this.yaw = 0; this.roll = 0; this.pitch = 0; this.sq = 0; this.sqv = 0; this.spin = 0; this.cheer = 0; this.stT = 0; this.trickA = 0; this.lastV = new THREE.Vector3(); this.seen = false; this.drops = 0;
  }
  // k: kart state (p, f, u, v ...). snap: place exactly, else ease towards it (other players)
  update(k, dt, t, fx, { snap, shield, T, quality }) {
    const p = v3(k.p), f = v3(k.f), u = v3(k.u); if (snap || !this.seen || p.distanceToSquared(this.p) > 400) { this.p.copy(p); this.f.copy(f); this.u.copy(u); } else { this.p.addScaledVector(v3(k.v), dt); this.p.lerp(p, 1 - Math.exp(-11 * dt)); const e = 1 - Math.exp(-13 * dt); this.f.lerp(f, e).normalize(); this.u.lerp(u, e).normalize(); } this.seen = true;
    const z = this.f.clone().addScaledVector(this.u, -this.f.dot(this.u)).normalize(), x = this.u.clone().cross(z); this.g.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, this.u, z)); this.g.position.copy(this.p);
    const v = v3(k.v), sp = clamp(Math.abs(k.speed) / 30, 0, 1.4), acc = v.clone().sub(this.lastV).divideScalar(Math.max(dt, .004)); this.lastV.copy(v); const ax = clamp(acc.dot(x) / 40, -1, 1), az = clamp(acc.dot(z) / 40, -1, 1), ay = clamp(acc.dot(this.u) / 60, -1, 1);
    // reactions
    if (k.st !== this.st) { this.st = k.st; this.stT = 0; if (k.st === ST.FREEZE) fx?.burst(14, () => ({ p: [this.p.x, this.p.y + 1, this.p.z], v: [(Math.random() - .5) * 7, Math.random() * 6, (Math.random() - .5) * 7], color: '#bfeaff', s: .35, life: .7, g: 9, shape: 'square', vr: 8 })); } this.stT += dt;
    let spin = 0, bob = 0, hop = 0; if (k.st === ST.SPIN) spin = (1 - Math.pow(1 - clamp(this.stT / 1.1, 0, 1), 2)) * Math.PI * 4; if (k.st === ST.DANCE) { spin = Math.sin(this.stT * 9) * .7; hop = Math.abs(Math.sin(this.stT * 9)) * .45; if (fx && Math.random() < dt * 14) fx.add({ p: [this.p.x + (Math.random() - .5) * 2, this.p.y + 1.6, this.p.z + (Math.random() - .5) * 2], v: [0, 2.4, 0], color: ['#ff4fa0', '#2fd3e0', '#ffd02e', '#8d4df0'][Math.random() * 4 | 0], s: .5, life: .8, shape: 'star', vr: 4 }); } if (k.st === ST.WOBBLE) bob = Math.sin(this.stT * 22) * .32 * (1 - this.stT / 1.2);
    if (k.trick) { this.trickA = Math.min(1, this.trickA + dt * 2.0); } else this.trickA = this.trickA > 0 && k.air ? Math.min(1, this.trickA + dt * 2) : 0; const tr = this.trickA * this.trickA * (3 - 2 * this.trickA) * Math.PI * 2;
    this.yaw = damp(this.yaw, k.drift ? -k.drift * .42 - k.steer * .12 : -k.steer * .1 * Math.min(1, sp * 2), 9, dt); this.roll = damp(this.roll, k.drift ? k.drift * .07 : k.steer * .05 * sp, 9, dt); this.pitch = damp(this.pitch, k.air ? clamp(-v.y * .012, -.3, .35) : -az * .06 - (k.boost > 0 || k.comet > 0 ? .06 : 0), 7, dt);
    this.sqv += (-this.sq * 260 - this.sqv * 14) * dt; this.sq += this.sqv * dt; const s = clamp(this.sq + bob, -.4, .4);
    this.tilt.rotation.set(this.pitch + (k.trick === 1 ? -tr : 0), this.yaw + spin + (k.trick === 2 ? tr : 0), this.roll + (k.trick === 3 ? tr : 0), 'YXZ'); const lift = this.a.wheels.length ? 0 : Math.sin(t * 3 + (this.a.seed ?? 0)) * .05; this.tilt.position.y = hop + lift + (k.hopV ?? 0); this.tilt.scale.set(1 - s * .5, 1 + s, 1 - s * .5);
    for (const w of this.a.wheels) { w.o.rotateX(k.speed * dt / (w.r * SCALE) * (w.o.position.x < 0 ? 1 : 1)); if (w.front) w.piv.rotation.y = -(k.steer * (this.a.trike ? .1 : .38) + (k.drift ? k.drift * -.3 : 0)); }
    this.cheer = damp(this.cheer, k.done || k.trick || k.st === ST.DANCE ? 1 : 0, 9, dt); idle(this.a, t, dt, { steer: k.steer + k.drift * .3, cheer: this.cheer, ax: ax + (k.st === ST.SPIN ? .6 : 0), ay: ay, speed: sp, look: 0, nod: -az * .08, tilt: k.st === ST.SPIN ? Math.sin(t * 20) * .2 : 0 });
    const boost = k.boost > 0 || k.comet > 0 || k.pull > 0; for (const fl of this.flames) { const s = damp(fl.scale.x, boost ? 1.25 : 0, boost ? 18 : 9, dt); fl.scale.set(s, s, s * (1.1 + Math.random() * .5)); fl.visible = s > .05; fl.material.uniforms.uC.value.set(k.comet > 0 ? '#38b6ff' : '#ff6a14'); }
    this.bub.visible = !!shield || k.st === ST.RESCUE; if (this.bub.visible) this.bub.scale.setScalar(1 + Math.sin(t * 5) * .025); this.ice.visible = k.st === ST.FREEZE; const blink = k.safe > 0 && !k.comet && Math.sin(t * 34) > .3; this.a.root.visible = !blink;
    this.blob.visible = !k.st || k.st !== ST.RESCUE; if (k.blob) { this.blob.position.set(...k.blob.p); this.blob.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, v3(k.blob.u), z)); this.blob.scale.setScalar(clamp(1.1 - k.blob.h * .06, .3, 1.1)); this.blob.material.opacity = clamp(1 - k.blob.h / 14, 0, 1); } else this.blob.visible = false;
    if (fx) this.emit(k, dt, fx, x, z, sp, boost);
  }
  emit(k, dt, fx, x, z, sp, boost) {
    const at = (r, b, h = .12) => [this.p.x + x.x * r + z.x * b + this.u.x * h, this.p.y + x.y * r + z.y * b + this.u.y * h, this.p.z + x.z * r + z.z * b + this.u.z * h], vb = (m, sx, up) => [k.v[0] * m + x.x * sx + this.u.x * up, k.v[1] * m + x.y * sx + this.u.y * up, k.v[2] * m + x.z * sx + this.u.z * up], R = Math.random;
    if (k.drift && !k.air) { const n = dt * (k.tier ? 95 : 30); for (let i = 0; i < n; i++) if (R() < n) { const sd = R() < .5 ? -1 : 1, c = k.tier ? TIER_COL[k.tier - 1] : '#e8e2f2'; fx.add({ p: at(sd * .85, -.9), v: vb(.55, sd * (1 + R() * 3) + k.drift * 2, 1.5 + R() * 3.5), color: c, s: k.tier ? .20 + .05 * k.tier : .35, life: .25 + R() * .25, g: k.tier ? 12 : -1, shape: k.tier ? 'star' : 'soft', glow: k.tier > 0, hot: 1.3, a: k.tier ? 1 : .35, s1: k.tier ? .05 : 1.1 }); } if (k.tier) for (const sd of [-1, 1]) if (R() < dt * 30) fx.add({ p: at(sd * .85, -.95, .15), v: vb(.95, 0, 0), color: TIER_COL[k.tier - 1], s: 1.2 + k.tier * .25, life: .12, glow: 1, a: .5 }); }
    if (boost && R() < dt * 50) fx.add({ p: at((R() - .5) * .7, -1.5, .6), v: vb(.3, (R() - .5) * 2, R()), color: k.comet > 0 ? ['#7fe0ff', '#fff', '#ffd76a'][R() * 3 | 0] : ['#ffb02e', '#ff5a1f', '#fff0c0'][R() * 3 | 0], s: .55, s1: .1, life: .4, glow: 1, shape: k.comet > 0 ? 'star' : 'soft' });
    if (!k.air && sp > .3 && R() < dt * 5) fx.add({ p: at((R() < .5 ? -1 : 1) * .8, -.9), v: vb(.2, 0, .8), color: this.dust ?? '#cfe4ff', s: .3, s1: 1.1, life: .5, a: .16 });
  }
  land(imp) { this.sqv -= clamp(imp, 2, 14) * .45; }
  bounce(a) { this.sqv += a; }
  dispose() { this.scene.remove(this.g, this.blob); }
}
