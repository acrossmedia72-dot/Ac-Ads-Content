// VOLT theme — holographic 3D layer. window.GL.render(t, T, S)
import * as THREE from './lib/three.module.js';
import { RoomEnvironment } from './lib/RoomEnvironment.js';
import { RoundedBoxGeometry } from './lib/RoundedBoxGeometry.js';

const W = 1080, H = 1920;
const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.setClearColor(0, 0);
const scene = new THREE.Scene();
const pm = new THREE.PMREMGenerator(renderer);
scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100); camera.position.set(0, 0, 14);
const kl = new THREE.DirectionalLight(0xffffff, 1.6); kl.position.set(3, 5, 6); scene.add(kl);
const lime = new THREE.PointLight(0xc8ff2e, 30, 20); lime.position.set(-3, -2, 4); scene.add(lime);
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = x => 1 - Math.pow(1 - x, 3);
const back = x => { const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const lerp = (a, b, x) => a + (b - a) * x;
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

// holographic material
const holo = (c = 0x222222) => new THREE.MeshPhysicalMaterial({ color: c, metalness: 0.85, roughness: 0.14, iridescence: 1, iridescenceIOR: 1.6, iridescenceThicknessRange: [200, 900], clearcoat: 1, clearcoatRoughness: 0.05, envMapIntensity: 1.8 });
const limeM = new THREE.MeshPhysicalMaterial({ color: 0xc8ff2e, roughness: 0.25, clearcoat: 1, emissive: 0x6a8f00, emissiveIntensity: 0.25 });
const blackM = new THREE.MeshPhysicalMaterial({ color: 0x0c0c0c, roughness: 0.2, clearcoat: 1, envMapIntensity: 1.2 });

// blob geometry (deformed icosphere)
function blobGeo(seed, amp = 0.22) { const g = new THREE.IcosahedronGeometry(1, 5); const p = g.attributes.position; const r = rng(seed); const ph = [r() * 6, r() * 6, r() * 6];
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); const n = Math.sin(x * 2.1 + ph[0]) * Math.sin(y * 2.3 + ph[1]) * Math.sin(z * 1.9 + ph[2]); const s = 1 + amp * n; p.setXYZ(i, x * s, y * s, z * s); }
  g.computeVertexNormals(); return g; }

const group = new THREE.Group(); scene.add(group);
const F = [
  [blobGeo(1), holo(0x1a1a1a), [-2.2, 3.2, -3.5], 0.75],
  [new THREE.TorusGeometry(0.7, 0.22, 48, 120), holo(0x2a2a2a), [2.3, 2.2, -4], 0.75],
  [blobGeo(2, .3), holo(0x111111), [2.2, -2.6, -2.5], 0.7],
  [new THREE.SphereGeometry(0.35, 48, 48), limeM, [-2.1, -1.2, -2.5], 1],
  [new THREE.TorusKnotGeometry(0.42, 0.14, 160, 24), holo(0x222222), [-1.8, -3.9, -3], 0.75],
  [new THREE.CapsuleGeometry(0.25, 0.9, 12, 32), blackM, [1.9, 4.2, -5], 0.8],
  [new THREE.SphereGeometry(0.22, 48, 48), limeM, [2.4, 0.6, -5], 1],
];
const floaters = F.map(([g, m, p, s], i) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.userData = { p, s, ph: i * 1.37 }; group.add(o); return o; });

// bursts
function makeBurst(n, seed, geoF, mat) { const r = rng(seed); const L = []; for (let i = 0; i < n; i++) { const m = new THREE.Mesh(geoF(r), mat); const a = r() * Math.PI * 2, sp = 2 + r() * 3.5; m.userData = { v: [Math.cos(a) * sp, Math.sin(a) * sp * .9 + 2.2, r() * 2.5], w: [r() * 10, r() * 10, r() * 10] }; m.visible = false; scene.add(m); L.push(m); } return L; }
const gold = new THREE.MeshStandardMaterial({ color: 0xffd36b, metalness: 1, roughness: 0.15 });
const coins = makeBurst(20, 7, () => new THREE.CylinderGeometry(0.32, 0.32, 0.07, 48), gold);
const sparks = makeBurst(24, 9, r => new THREE.OctahedronGeometry(0.08 + r() * 0.12), limeM);
const shards = makeBurst(22, 4, r => new THREE.TetrahedronGeometry(0.1 + r() * 0.2), holo(0x441111));
function burst(list, T, t0, o, g, life) { const dt = T - t0; list.forEach(m => { if (dt < 0 || dt > life) { m.visible = false; return; } m.visible = true; const v = m.userData.v, w = m.userData.w;
  m.position.set(o[0] + v[0] * dt, o[1] + v[1] * dt - .5 * g * dt * dt, o[2] + v[2] * dt); m.rotation.set(w[0] * dt, w[1] * dt, w[2] * dt);
  m.scale.setScalar(Math.max(.001, Math.min(1, dt * 8) * (1 - clamp((dt - life + .35) / .35)))); }); }

// hero slot: reels plug in their own hero builder
export const hero = new THREE.Group(); hero.visible = false; scene.add(hero);
export const lib = { THREE, RoundedBoxGeometry, holo, limeM, blackM, blobGeo, rng };

export function render(t, T, S) {
  group.rotation.y = Math.sin(t * 0.22) * 0.12 + S.sceneF * 0.05;
  group.position.y = Math.sin(t * .3) * .1;
  floaters.forEach(o => { const { p, s, ph } = o.userData; o.position.set(p[0] + Math.sin(t * .6 + ph) * .2, p[1] + Math.sin(t * .8 + ph * 1.3) * .25, p[2]); o.rotation.set(t * .35 + ph, t * .5 + ph * .7, t * .2); o.scale.setScalar(s * (1 + S.pulse * 0.06) * (S.hideFloat ? 0.001 : 1)); });
  lime.intensity = 30 + S.pulse * 40;
  const kinds = { coins, sparks, shards };
  for (const k in kinds) { const act = (S.bursts || []).filter(b => b[0] === k && T >= b[1] && T <= b[1] + 1.6).pop();
    if (act) burst(kinds[k], T, act[1], act[2], k === 'sparks' ? 4 : 7, 1.6); else kinds[k].forEach(m => m.visible = false); }
  if (window.HERO) window.HERO(t, T, S, hero);
  camera.position.set(S.shake[0] * .02, S.shake[1] * .02, 14 - S.pulse * 0.12 - (S.zoom || 0));
  camera.lookAt(0, 0, 0);
  renderer.render(scene, camera);
}
window.GL = { render, hero, lib };
window.GLready = true;
