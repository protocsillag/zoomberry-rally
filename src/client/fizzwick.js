// Fizzwick is the one racer with a skeleton: an idle loop, and a charge-up that lights the antennae and throws sparks between them.
import * as THREE from 'three'; import { clips } from './assets.js'; import { toyMaterial } from './toymat.js'; import { clamp, damp } from '../shared/vec.js';
const sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, LEN = 2.4, SEG = 9;
const sparkMat = new THREE.MeshBasicMaterial({ color: new THREE.Color('#b98bff').multiplyScalar(2.2), side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, fog: false });
function sparkMesh() { const g = new THREE.BufferGeometry(), I = []; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array((SEG + 1) * 6), 3).setUsage(THREE.DynamicDrawUsage)); for (let i = 0; i < SEG; i++) { const a = i * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } g.setIndex(I); const m = new THREE.Mesh(g, sparkMat); m.frustumCulled = false; m.visible = false; m.renderOrder = 4; return m; }
export class Fizz {
  constructor(d, D) {
    this.d = d; this.D = D; this.mat = toyMaterial({ rim: 0x2a3a66, glow: .25 }); d.traverse(m => { if (m.isMesh) m.material = this.mat; }); this.mix = new THREE.AnimationMixer(d); const c = Object.fromEntries(clips('fizzwick').map(c => [c.name, c])); this.idle = this.mix.clipAction(c.idle); this.idle.time = Math.random() * 2; this.idle.play(); this.up = this.mix.clipAction(c.charge); this.up.setLoop(THREE.LoopOnce); this.up.clampWhenFinished = true;
    this.t = 9; this.level = 0; this.bend = ['antenna_L1', 'antenna_R1', 'body'].map(n => [D[n], D[n].quaternion.clone()]); this.sparks = [sparkMesh(), sparkMesh()]; d.add(...this.sparks); this.flick = 0; this.a = new THREE.Vector3(); this.b = new THREE.Vector3(); this.q = new THREE.Quaternion(); this.e = new THREE.Euler();
  }
  // start a charge-up unless one is running
  charge() { if (this.t < (this.rest ?? LEN + .3)) return false; this.t = 0; this.up.reset().play(); this.up.crossFadeFrom(this.idle.reset().play(), .15, false); return true; }
  update(dt, { steer = 0, lean = 0, bob = 0, speed = 0 }) {
    const was = this.t; this.t += dt; if (was < LEN - .25 && this.t >= LEN - .25) { this.idle.reset().play(); this.idle.crossFadeFrom(this.up, .25, false); }
    for (const [o, q] of this.bend) o.quaternion.copy(q); this.mix.update(dt); for (const [o, q] of this.bend) q.copy(o.quaternion); // the lean below goes on top of the clip
    const back = clamp(speed, 0, 1.3) * .34 + bob * .5; for (const [o] of this.bend.slice(0, 2)) o.quaternion.premultiply(this.q.setFromEuler(this.e.set(-back, 0, lean * .7))); this.bend[2][0].quaternion.multiply(this.q.setFromEuler(this.e.set(0, -steer * .32, -steer * .10)));
    const c = this.level = this.t < LEN ? sm(.17, 1.17, this.t) * (1 - sm(1.83, LEN, this.t)) : 0; this.mat.userData.glow.value = .25 + c * (2.6 + .7 * Math.sin(this.t * 41)); this.mat.userData.rim.value.setRGB(.022 + c * .16, .042 + c * .07, .133 + c * .5);
    this.flick -= dt; const on = c > .35; if (on && this.flick <= 0) { this.flick = .05; this.d.updateWorldMatrix(true, true); this.sparks.forEach((m, k) => { m.visible = Math.random() < .5 + c * .5; if (m.visible) this.zig(m, k ? 'L2' : 'L3', k ? 'R2' : 'R3', c); }); } if (!on) for (const m of this.sparks) m.visible = false;
  }
  zig(m, l, r, c) { const p = m.geometry.attributes.position, A = this.d.worldToLocal(this.D['antenna_' + l].getWorldPosition(this.a)), B = this.d.worldToLocal(this.D['antenna_' + r].getWorldPosition(this.b)); for (let i = 0; i <= SEG; i++) { const u = i / SEG, e = i === 0 || i === SEG ? 0 : 1, x = A.x + (B.x - A.x) * (u + e * (Math.random() - .5) * .06), y = A.y + (B.y - A.y) * u + Math.sin(u * Math.PI) * .16 + e * (i % 2 ? .07 : -.07) * (.5 + Math.random()), z = A.z + (B.z - A.z) * u + e * (Math.random() - .5) * .08, w = .011 + .010 * c; p.setXYZ(i * 2, x, y - w, z); p.setXYZ(i * 2 + 1, x, y + w, z); } p.needsUpdate = true; }
  dispose() { this.mix.stopAllAction(); this.mat.dispose(); for (const m of this.sparks) m.geometry.dispose(); }
}
