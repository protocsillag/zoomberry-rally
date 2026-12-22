// One shared material for every modelled asset. Colour, ambient occlusion, roughness, metalness and glow come from vertex data.
import * as THREE from 'three';
export function toyMaterial(opts = {}) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 1, ...opts.params });
  m.userData.rim = { value: new THREE.Color(opts.rim ?? 0x000000) }; m.userData.glow = { value: opts.glow ?? 2.2 }; m.userData.flash = { value: 0 };
  m.onBeforeCompile = (s) => {
    s.uniforms.uRim = m.userData.rim; s.uniforms.uGlow = m.userData.glow; s.uniforms.uFlash = m.userData.flash;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aSurf; attribute float aGlow; varying vec3 vSurf; varying float vAO;')
      .replace('#include <color_vertex>', '#include <color_vertex>\n vAO = color.a; vColor.a = 1.0; vSurf = vec3(aSurf, aGlow);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vSurf; varying float vAO; uniform vec3 uRim; uniform float uGlow; uniform float uFlash;')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vSurf.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vSurf.y;')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += diffuseColor.rgb * vSurf.z * uGlow + uFlash * vec3(1.0,.95,.8);')
      .replace('#include <aomap_fragment>', `reflectedLight.indirectDiffuse *= vAO; reflectedLight.indirectSpecular *= mix(vAO, 1.0, .25); reflectedLight.directDiffuse *= mix(.45, 1.0, vAO); reflectedLight.directSpecular *= vAO;
        float rimF = pow(1.0 - saturate(dot(normalize(vViewPosition), normal)), 3.0); totalEmissiveRadiance += uRim * rimF * (.4 + .6 * vAO);`);
  };
  m.customProgramCacheKey = () => 'toy'; return m;
}
export function adoptGeometry(g) { // glTF names to ours
  if (g.attributes.uv) { g.setAttribute('aSurf', g.attributes.uv); g.deleteAttribute('uv'); }
  if (g.attributes.uv1) { const a = g.attributes.uv1; g.setAttribute('aGlow', a.isInterleavedBufferAttribute ? new THREE.InterleavedBufferAttribute(a.data, 1, a.offset, a.normalized) : new THREE.BufferAttribute(new a.array.constructor(Array.from({ length: a.count }, (_, i) => a.array[i * a.itemSize])), 1, a.normalized)); g.deleteAttribute('uv1'); }
  return g;
}
