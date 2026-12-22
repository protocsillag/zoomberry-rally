// Loads the Blender models and hands out cheap copies that share geometry and one material.
import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { toyMaterial, adoptGeometry } from './toymat.js';
export const toy = toyMaterial({ rim: 0x223344 }); export const glassMat = new THREE.MeshStandardMaterial({ vertexColors: true, transparent: true, opacity: .34, roughness: .05, metalness: .1, depthWrite: false });
const loader = new GLTFLoader(), cache = new Map(), packs = new Map();
// Models travel in a few packs instead of a hundred small files: [index length][index json][files...]
const packOf = (n) => ({ sp: 'space', vo: 'lava', ci: 'city' })[n.slice(0, 2)] && n[2] === '_' ? { sp: 'space', vo: 'lava', ci: 'city' }[n.slice(0, 2)] : 'racers';
function pack(id) { if (!packs.has(id)) packs.set(id, fetch(`models/${id}.bin`).then(r => { if (!r.ok) throw new Error('missing pack ' + id); return r.arrayBuffer(); }).then(b => { const n = new DataView(b).getUint32(0, true), ix = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))); return (name) => { const [o, l] = ix[name]; return b.slice(4 + n + o, 4 + n + o + l); }; }).catch(e => { packs.delete(id); throw e; })); return packs.get(id); }
export function load(name) { if (!cache.has(name)) cache.set(name, pack(packOf(name)).then(f => loader.parseAsync(f(name), '')).then(g => { g.scene.traverse(m => { if (!m.isMesh) return; adoptGeometry(m.geometry); m.material = m.material.name === 'glass' ? glassMat : toy; m.castShadow = m.material === toy; m.receiveShadow = true; }); g.scene.updateMatrixWorld(true); return g.scene; })); return cache.get(name); }
export async function loadAll(names, onStep) { let n = 0; const u = [...new Set(names)]; await Promise.all(u.map(x => load(x).then(() => onStep?.(++n / u.length)))); }
const ready = new Map(); export async function prepare(names, onStep) { await loadAll(names, onStep); for (const n of names) ready.set(n, await load(n)); }
export function get(name) { const s = ready.get(name); if (!s) throw new Error('model not loaded: ' + name); return s.clone(true); }
export const has = (n) => ready.has(n);
// many copies of one model in a single draw call per part
export function instanced(name, mats, { shadow = true } = {}) { const src = ready.get(name), g = new THREE.Group(); src.traverse(m => { if (!m.isMesh) return; const I = new THREE.InstancedMesh(m.geometry, m.material, mats.length), t = new THREE.Matrix4(); mats.forEach((x, i) => I.setMatrixAt(i, t.multiplyMatrices(x, m.matrixWorld))); I.castShadow = shadow && m.castShadow; I.receiveShadow = true; I.computeBoundingSphere(); g.add(I); }); return g; }
