// Shared scenery builders: height-mapped land that keeps clear of the road, tunnels that follow it, and drifting specks in the air.
import * as THREE from 'three'; import { roadTime } from './road.js'; import { NOISE } from './world.js'; import { add, clamp } from '../shared/vec.js';
const h2 = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
export const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return (h2(i, j) * (1 - u) + h2(i + 1, j) * u) * (1 - v) + (h2(i, j + 1) * (1 - u) + h2(i + 1, j + 1) * u) * v; };
export const fbm = (x, y, o = 4) => { let a = .5, s = 0; for (let i = 0; i < o; i++) { s += a * vn(x, y); x = x * 2.03 + 7.1; y = y * 2.03 + 3.7; a *= .5; } return s; };
// base(x,z) gives the wild height; open road carves it down, road tagged `cover` pushes it up so a tunnel fits underneath
export function heights(T, base, { cover = 'cave', roof = 15, below = 2.2, slope = 1.3 } = {}) {
  const S = T.ribbons.flatMap(r => r.S.filter((_, i) => i % 3 === 0)), cv = S.filter(o => o.tag === cover), op = S.filter(o => o.tag !== cover);
  return (x, z) => { let h = base(x, z);
    for (const o of cv) { const dx = x - o.p[0], dz = z - o.p[2]; if (dx * dx + dz * dz > 3600) continue; const a = Math.abs(dx * o.T[0] + dz * o.T[2]), d = Math.abs(dx * o.T[2] - dz * o.T[0]); if (a < 3 + d * .15) h = Math.max(h, o.p[1] + roof - Math.max(0, d - o.hw - 6) * .9); }
    for (const o of op) { const dx = x - o.p[0], dz = z - o.p[2]; if (dx * dx + dz * dz > 4900) continue; const a = Math.abs(dx * o.T[0] + dz * o.T[2]), d = Math.abs(dx * o.T[2] - dz * o.T[0]); if (a < 3 + d * .15) h = Math.min(h, o.p[1] - below + Math.max(0, d - o.hw - 5) * slope); }
    return h; };
}
// true when a patch of land would stand in the way of a road (the step in the height map at a tunnel mouth)
export const blocksRoad = (T, tall = 9) => { const S = T.ribbons.flatMap(r => r.S.filter((_, i) => i % 3 === 0)); return (lo, hi, x, z) => hi - lo > 1.5 && S.some(o => hi > o.p[1] - .3 && lo < o.p[1] + tall && (x - o.p[0]) ** 2 + (z - o.p[2]) ** 2 < (o.hw + 2.6) ** 2); };
export function landMesh(H, { x0, x1, z0, z1, step, mat, paint, skip }) {
  const nx = Math.ceil((x1 - x0) / step), nz = Math.ceil((z1 - z0) / step), P = new Float32Array((nx + 1) * (nz + 1) * 3), C = new Float32Array(P.length), G = new Float32Array(P.length / 3), I = [];
  for (let j = 0, k = 0; j <= nz; j++) for (let i = 0; i <= nx; i++, k++) { const x = x0 + i * step, z = z0 + j * step; P[k * 3] = x; P[k * 3 + 1] = H(x, z); P[k * 3 + 2] = z; }
  const y = (i, j) => P[(clamp(j, 0, nz) * (nx + 1) + clamp(i, 0, nx)) * 3 + 1];
  for (let j = 0, k = 0; j <= nz; j++) for (let i = 0; i <= nx; i++, k++) { const sx = (y(i + 1, j) - y(i - 1, j)) / (2 * step), sz = (y(i, j + 1) - y(i, j - 1)) / (2 * step), [c, g] = paint(P[k * 3], P[k * 3 + 1], P[k * 3 + 2], Math.hypot(sx, sz)); C.set(c, k * 3); G[k] = g ?? 0; if (i < nx && j < nz) { const a = k, b = k + nx + 1; const hs = [P[a * 3 + 1], P[a * 3 + 4], P[b * 3 + 1], P[b * 3 + 4]]; if (skip?.(Math.min(...hs), Math.max(...hs), P[k * 3] + step / 2, P[k * 3 + 2] + step / 2)) continue; I.push(a, b, a + 1, a + 1, b, b + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('aHot', new THREE.BufferAttribute(G, 1)); g.setIndex(I); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; return m;
}
// painted rock: colour from the mesh, broken up by noise in world space, with flowing glow where aHot is above zero
export function rockMaterial({ hot = '#ff4a08', bump = .35, params, veins = false, lift = 0 } = {}) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85, side: THREE.DoubleSide, ...params }), uH = { value: new THREE.Color(hot) };
  m.onBeforeCompile = (s) => { s.uniforms.uT = roadTime; s.uniforms.uHot = uH; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aHot;varying float vHot;varying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvHot=aHot;vW=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying float vHot;varying vec3 vW;uniform float uT;uniform vec3 uHot;${NOISE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\nfloat nA=fbm(vW.xz*.21+vW.y*.17),nB=vn(vec2(vW.x+vW.z,vW.y*1.6)*.55);diffuseColor.rgb*=.55+nA*.75+nB*.35;`)
      .replace('#include <emissivemap_fragment>', `${lift ? `totalEmissiveRadiance+=diffuseColor.rgb*vec3(.85,.62,.75)*${lift.toFixed(2)};` : ''}${veins ? 'vec2 vq=vec2(vW.x+vW.z*.6,vW.y+vW.z*.35)*.16;float vr=abs(fbm(vq+fbm(vq*1.7)*.9)-.47),vk=smoothstep(.022,.0,vr)*smoothstep(.42,.62,vn(vq*.55+3.))*(.7+.3*sin(uT*1.4+vW.x*.2));totalEmissiveRadiance+=vec3(1.,.33,.05)*vk*2.;' : ''}if(vHot>.01){float f=fbm(vec2(vW.x+vW.z*.7,vW.y*.6+uT*2.2)*.18);float r=smoothstep(.25,.75,vHot+f*.55-.2);totalEmissiveRadiance+=(uHot*1.5+vec3(.9,.45,.05)*smoothstep(.55,1.,vHot*f*2.))*r;diffuseColor.rgb*=1.-r;}`)
      .replace('#include <normal_fragment_maps>', `vec3 dX=dFdx(-vViewPosition),dY=dFdy(-vViewPosition);float hh=(nA+nB*.6)*${(bump * 4).toFixed(2)}*smoothstep(110.,25.,length(vViewPosition));vec3 r1=cross(dY,normal),r2=cross(normal,dX);float dt=dot(dX,r1);normal=normalize(abs(dt)*normal-sign(dt)*(dFdx(hh)*r1+dFdy(hh)*r2));`); };
  m.customProgramCacheKey = () => 'rock' + bump + veins + lift; return m;
}
// arch-shaped tunnel along every stretch of ribbon with this tag; panels that would block another road are left out
export function tunnels(T, { tag = 'cave', height = 10.5, side = 1.6, over = 4, rough = 1.1, color, mat, seg = 12 }) {
  const G = new THREE.Group(), col = new THREE.Color(), K = seg;
  T.ribbons.forEach((r, ri) => { const N = r.closed ? r.M : r.M - 1, on = (i) => { for (let k = -over; k <= over; k++) { const j = r.closed ? (i + k + r.M) % r.M : clamp(i + k, 0, r.M - 1); if (r.S[j].tag === tag) return true; } return false; };
    const P = [], C = [], H = [], I = []; let prev = -1;
    for (let i = 0; i <= N; i += 2) { const o = r.S[i % r.M]; if (!on(i % r.M)) { prev = -1; continue; } const row = P.length / 3; for (let j = 0; j <= K; j++) { const a = Math.PI * j / K, c = Math.cos(a), s = Math.sin(a), n = (vn(i * .35 + ri * 9, j * 1.1) - .35) * rough, w = o.hw + side + n, hh = height + n; const x = Math.sign(c) * Math.abs(c) ** .62 * w, y = s ** .75 * hh - (j === 0 || j === K ? 3 : 0); P.push(...add(add(o.p, o.R, x), o.U, y)); const [q, g] = color(j / K, i, vn(i * .22, j * .9), col); C.push(q.r, q.g, q.b); H.push(g); } if (prev >= 0) for (let j = 0; j < K; j++) I.push(prev + j, prev + j + 1, row + j, prev + j + 1, row + j + 1, row + j); prev = row; }
    if (!I.length) return; const v = (i) => [P[i * 3], P[i * 3 + 1], P[i * 3 + 2]], keep = []; for (let k = 0; k < I.length; k += 6) { const c = [I[k], I[k + 1], I[k + 2], I[k + 4]].map(v).reduce((a, b) => [a[0] + b[0] / 4, a[1] + b[1] / 4, a[2] + b[2] / 4], [0, 0, 0]); const f = T.find([c[0], c[1], c[2]], { skip: ri, up: 3, down: height - 1.6, margin: side - .3 }); if (f) continue; keep.push(...I.slice(k, k + 6)); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('aHot', new THREE.Float32BufferAttribute(H, 1)); g.setIndex(keep); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.castShadow = true; G.add(m); });
  return G;
}
// specks that wrap around the camera: embers rise, petals fall
export function specks(w, { n = 260, color = '#ff9a3c', size = .16, rise = 2.2, sway = 1.4, box = 46, add = true, hot = 1.6 }) {
  const P = new Float32Array(n * 3), S = new Float32Array(n); for (let i = 0; i < n; i++) { P.set([Math.random() * box, Math.random() * box * .6, Math.random() * box], i * 3); S[i] = Math.random(); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aS', new THREE.BufferAttribute(S, 1)); const c = new THREE.Color(color);
  const m = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { uT: roadTime, uC: { value: c }, uH: w.uH ??= { value: 600 } }, vertexShader: `attribute float aS;varying float vA;varying float vS;uniform float uT;uniform float uH;void main(){vec3 b=vec3(${box.toFixed(1)},${(box * .6).toFixed(1)},${box.toFixed(1)});vec3 p=position;p.y+=uT*${rise.toFixed(2)}*(.5+aS);p.x+=sin(uT*(.5+aS)+aS*40.)*${sway.toFixed(2)};p.z+=cos(uT*(.4+aS*.8)+aS*70.)*${sway.toFixed(2)};p=mod(p-cameraPosition+b*.5,b)-b*.5;vec4 v=viewMatrix*vec4(p+cameraPosition,1.);gl_Position=projectionMatrix*v;gl_PointSize=min(26.,${size.toFixed(3)}*(.5+aS)*uH*projectionMatrix[1][1]/-v.z);vA=smoothstep(1.5,5.,-v.z)*smoothstep(${(box * .5).toFixed(1)},${(box * .3).toFixed(1)},length(p));vS=aS;}`, fragmentShader: `varying float vA;varying float vS;uniform float uT;uniform vec3 uC;void main(){float d=length(gl_PointCoord*2.-1.);float a=smoothstep(1.,.3,d)*vA*(${add ? '.6+.4*sin(uT*6.+vS*50.)' : '1.'});gl_FragColor=vec4(uC*${hot.toFixed(2)}*mix(.7,1.2,vS),a);\n#include <colorspace_fragment>\n}` })); m.frustumCulled = false; m.renderOrder = 4; return w.add(m);
}
