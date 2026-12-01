// Three.js glass + chrome layer — deterministic: GL.render(t, T, theme)
import * as THREE from './lib/three.module.js';
import { RoomEnvironment } from './lib/RoomEnvironment.js';
import { RoundedBoxGeometry } from './lib/RoundedBoxGeometry.js';

const W = 1080, H = 1920;
const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.setClearColor(0x000000, 0);

const scene = new THREE.Scene();
const pm = new THREE.PMREMGenerator(renderer);
scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
camera.position.set(0, 0, 14);

const key = new THREE.DirectionalLight(0xbfd3ff, 2.2); key.position.set(3, 5, 6); scene.add(key);
const rim = new THREE.DirectionalLight(0x6f8dff, 1.6); rim.position.set(-5, -2, -3); scene.add(rim);

function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

const glass = (c = 0xbfd0ff) => new THREE.MeshPhysicalMaterial({ color: c, metalness: 0, roughness: 0.06, transmission: 1, thickness: 1.4, ior: 1.45, iridescence: 0.6, iridescenceIOR: 1.3, clearcoat: 1, clearcoatRoughness: 0.05, envMapIntensity: 1.6, transparent: true });
const chrome = (c = 0xffffff, r = 0.12) => new THREE.MeshStandardMaterial({ color: c, metalness: 1, roughness: r, envMapIntensity: 1.8 });

// ---------- floaters ----------
const group = new THREE.Group(); scene.add(group);
const gMat = glass(), gMat2 = glass(0xd6e2ff), cMat = chrome(0xdfe6f2, 0.1), cMatB = chrome(0x8fb0ff, 0.18);
const kraft = new THREE.MeshStandardMaterial({ color: 0xc8955a, roughness: 0.62, metalness: 0, envMapIntensity: 1.0 });
const orangeM = new THREE.MeshPhysicalMaterial({ color: 0xff4d17, roughness: 0.32, clearcoat: 0.6, envMapIntensity: 1.1 });
const inkM = new THREE.MeshPhysicalMaterial({ color: 0x151515, roughness: 0.25, clearcoat: 1, envMapIntensity: 1.2 });
const creamM = new THREE.MeshStandardMaterial({ color: 0xfff6e8, roughness: 0.5 });
const F = [
  [new RoundedBoxGeometry(1.2, 0.85, 0.95, 5, 0.08), kraft, [-2.15, 3.1, -3.5], 0.75],
  [new THREE.SphereGeometry(0.55, 64, 64), orangeM, [2.25, 2.4, -3.5], 0.8],
  [new RoundedBoxGeometry(1.0, 0.7, 0.8, 5, 0.07), kraft, [2.2, -1.0, -2.5], 0.8],
  [new THREE.TorusGeometry(0.5, 0.2, 40, 100), inkM, [-2.2, -1.4, -3], 0.75],
  [new THREE.SphereGeometry(0.32, 48, 48), creamM, [-1.7, -3.6, -2.5], 0.9],
  [new RoundedBoxGeometry(0.9, 0.6, 0.7, 5, 0.06), kraft, [1.8, -3.7, -2], 0.8],
  [new THREE.CylinderGeometry(0.35, 0.35, 0.5, 48), orangeM, [-0.2, 4.9, -5], 0.7],
  [new THREE.SphereGeometry(0.28, 48, 48), inkM, [0.5, -5.0, -4], 0.9],
];
const floaters = F.map(([g, m, p, s], i) => { const o = new THREE.Mesh(g, m); o.position.set(...p); o.userData = { p, s, ph: i * 1.37 }; group.add(o); return o; });

// ---------- coin burst ----------
const coinGeo = new THREE.CylinderGeometry(0.34, 0.34, 0.07, 64);
const gold = chrome(0xffc65a, 0.16), silver = chrome(0xf2f4f8, 0.1);
const coins = [];
{ const r = rng(7); for (let i = 0; i < 22; i++) { const m = new THREE.Mesh(coinGeo, r() > .4 ? gold : silver); const a = r() * Math.PI * 2, sp = 2.2 + r() * 3.2; m.userData = { v: [Math.cos(a) * sp * .8, 3.5 + r() * 4.2, (r() - .3) * 3], w: [r() * 9 - 4.5, r() * 9 - 4.5, r() * 9 - 4.5] }; m.visible = false; scene.add(m); coins.push(m); } }

// ---------- red glass shards ----------
const shardMat = glass(0xff3b3b); shardMat.iridescence = 0.2; shardMat.attenuationColor = new THREE.Color(0xff2020); shardMat.attenuationDistance = 0.6;
const shards = [];
{ const r = rng(42); for (let i = 0; i < 26; i++) { const g = new THREE.TetrahedronGeometry(0.12 + r() * 0.22); const m = new THREE.Mesh(g, shardMat); const a = r() * Math.PI * 2; const sp = 2 + r() * 4; m.userData = { v: [Math.cos(a) * sp, Math.sin(a) * sp * .8 + 1.5, r() * 3], w: [r() * 12, r() * 12, r() * 12] }; m.visible = false; scene.add(m); shards.push(m); } }

// ---------- green orbs (booked) ----------
const orbMat = glass(0x2bd96f); orbMat.attenuationColor = new THREE.Color(0x10c050); orbMat.attenuationDistance = 0.8;
const orbs = [];
{ const r = rng(9); for (let i = 0; i < 18; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.1 + r() * 0.16, 32, 32), orbMat); const a = r() * Math.PI * 2, sp = 1.8 + r() * 3; m.userData = { v: [Math.cos(a) * sp, Math.sin(a) * sp + 2, r() * 2] }; m.visible = false; scene.add(m); orbs.push(m); } }

// ---------- CTA rings ----------
const ringA = new THREE.Mesh(new THREE.TorusGeometry(1.12, 0.035, 32, 200), chrome(0xeef2ff, 0.06));
const ringB = new THREE.Mesh(new THREE.TorusGeometry(1.3, 0.022, 32, 200), chrome(0x9fb8ff, 0.1));
ringA.visible = ringB.visible = false; scene.add(ringA, ringB);


// ---------- 3D tooth (pearl) ----------
const pearl = new THREE.MeshPhysicalMaterial({ color: 0xf6f8ff, roughness: 0.16, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.06, sheen: 1, sheenColor: new THREE.Color(0xcfe0ff), sheenRoughness: 0.4, iridescence: 0.55, iridescenceIOR: 1.35, envMapIntensity: 1.5, transmission: 0.08, thickness: 0.6 });
const tooth = new THREE.Group();
{ const crown = new THREE.Mesh(new THREE.SphereGeometry(0.62, 72, 72), pearl); crown.scale.set(1.12, 0.8, 0.98); crown.position.y = 0.12; tooth.add(crown);
  [[0.26,0.36,0.2],[-0.26,0.36,0.2],[0.26,0.36,-0.2],[-0.26,0.36,-0.2]].forEach(p => { const c = new THREE.Mesh(new THREE.SphereGeometry(0.29, 48, 48), pearl); c.position.set(...p); c.scale.set(1, .7, 1); tooth.add(c); });
  [[-0.26, 0.2], [0.26, -0.2]].forEach(([x, rz]) => { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.08, 1.0, 48, 1), pearl); r.position.set(x, -0.6, 0); r.rotation.z = rz; tooth.add(r); const tip = new THREE.Mesh(new THREE.SphereGeometry(0.08, 24, 24), pearl); tip.position.set(x * 1.75, -1.09, 0); tooth.add(tip); });
}
tooth.visible = false; scene.add(tooth);
// sparkle stars around tooth
const starMat = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xcfe0ff, emissiveIntensity: 2, metalness: .2, roughness: .2 });
const stars = []; { const r = rng(11); for (let i = 0; i < 6; i++) { const m = new THREE.Mesh(new THREE.OctahedronGeometry(0.09, 0), starMat); m.userData = { a: r() * 6.28, rr: 1.0 + r() * .5, y: (r() - .5) * 1.4, sp: .6 + r() }; m.visible = false; scene.add(m); stars.push(m); } }

// ---------- 3D glass calendar with check ----------
const cal = new THREE.Group();
{ const body = new THREE.Mesh(new RoundedBoxGeometry(1.7, 1.8, 0.26, 6, 0.12), glass(0xe8f0ff)); cal.add(body);
  const top = new THREE.Mesh(new RoundedBoxGeometry(1.7, 0.42, 0.3, 6, 0.12), chrome(0x6f95ff, 0.2)); top.position.y = 0.72; cal.add(top);
  [-0.45, 0.45].forEach(x => { const ring = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.04, 16, 48), chrome(0xffffff, 0.08)); ring.position.set(x, 0.98, 0); ring.rotation.y = Math.PI / 2; cal.add(ring); });
}
const chkPath = new THREE.CatmullRomCurve3([new THREE.Vector3(-0.42, -0.12, 0.25), new THREE.Vector3(-0.12, -0.42, 0.25), new THREE.Vector3(0.48, 0.28, 0.25)], false, 'catmullrom', 0.05);
const chkGeo = new THREE.TubeGeometry(chkPath, 64, 0.11, 24, false);
const chk = new THREE.Mesh(chkGeo, new THREE.MeshPhysicalMaterial({ color: 0x22d468, roughness: 0.12, clearcoat: 1, metalness: 0.1, emissive: 0x0a8f3a, emissiveIntensity: 0.25 }));
cal.add(chk); cal.visible = false; scene.add(cal);

// ---------- dust ----------
const dustGeo = new THREE.BufferGeometry(); { const r = rng(3); const a = new Float32Array(260 * 3); for (let i = 0; i < 260; i++) { a[i * 3] = (r() - .5) * 7; a[i * 3 + 1] = (r() - .5) * 11; a[i * 3 + 2] = (r() - .5) * 6; } dustGeo.setAttribute('position', new THREE.BufferAttribute(a, 3)); }
const dustMat = new THREE.PointsMaterial({ color: 0xcfe0ff, size: 0.035, transparent: true, opacity: 0.55, depthWrite: false });
const dust = new THREE.Points(dustGeo, dustMat); scene.add(dust);

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eo = x => 1 - Math.pow(1 - x, 3);
const lerp = (a, b, x) => a + (b - a) * x;
const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;

function burst(list, T, t0, origin, g, life, spin = true, s0 = 1) {
  const dt = T - t0;
  list.forEach(m => {
    if (dt < 0 || dt > life) { m.visible = false; return; }
    m.visible = true; const v = m.userData.v;
    m.position.set(origin[0] + v[0] * dt, origin[1] + v[1] * dt - 0.5 * g * dt * dt, origin[2] + v[2] * dt);
    if (spin && m.userData.w) { const w = m.userData.w; m.rotation.set(w[0] * dt, w[1] * dt, w[2] * dt); }
    const sc = Math.min(1, dt * 8) * (1 - clamp((dt - life + .35) / .35)) * s0; m.scale.setScalar(Math.max(0.001, sc));
  });
}

const tint = { dark: new THREE.Color(0xbfd0ff), light: new THREE.Color(0xffffff), blue: new THREE.Color(0xcfe0ff) };
export function render(t, T, S) {
  // S: {sceneIdx, sceneBlend, lightAmt, blueAmt, pulse, shake:[x,y], D}
  const rotTarget = S.sceneF * 0.85;
  group.rotation.y = Math.sin(rotTarget * 1.3) * 0.15 + Math.sin(t * 0.25) * 0.05;
  group.rotation.x = Math.sin(t * 0.18) * 0.06;
  group.position.y = Math.sin(t * .3) * .1;
  floaters.forEach((o, i) => {
    const { p, s, ph } = o.userData;
    o.position.set(p[0] + Math.sin(t * .6 + ph) * .18, p[1] + Math.sin(t * .8 + ph * 1.3) * .25, p[2]);
    o.rotation.set(t * .35 + ph, t * .5 + ph * .7, t * .2);
    o.scale.setScalar(s * (1 + S.pulse * 0.05) * (1 + S.whip * 0.25));
  });
  const c = new THREE.Color().copy(tint.dark).lerp(tint.light, S.lightAmt).lerp(tint.blue, S.blueAmt);
  gMat.color.copy(c); gMat2.color.copy(c).offsetHSL(0, 0, .03);
  cMatB.color.set(S.lightAmt > .5 ? 0xb9c6dc : 0x8fb0ff);
  renderer.toneMappingExposure = 1.05 - S.lightAmt * 0.1;
  dustMat.opacity = 0.0;
  dust.rotation.y = t * 0.03; dust.position.y = (t * 0.05) % 1;

  burst(coins, T, 6.3, [0, -0.6, 2.5], 7.5, 1.8); if (T > 27.5 && T < 30) burst(coins, T, 27.95, [0.6, -0.2, 2.8], 7.5, 1.7);
  burst(shards, T, 13.75, [0.7, 0.9, 3], 6, 1.3);
  burst(orbs, T, 20.55, [0.3, -0.4, 3.2], 5, 1.4, false);


  // tooth hero S1 (+ cameo S4)
  const back = x => { const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  let tv = false;
  if (false) { tv = true; const k = back(clamp(T / 0.8)); const m = eio(clamp((T - 2.5) / 0.7)); const out = clamp((T - 6.95) / .25);
    tooth.position.set(lerp(0, -1.42, m), lerp(0.35, 1.3, m) + Math.sin(t * 1.6) * .08, lerp(2.2, 1.0, m));
    tooth.scale.setScalar(Math.max(.001, k * lerp(1.12, 0.62, m) * (1 + S.pulse * .04) * (1 - out)));
    tooth.rotation.set(0.25 + Math.sin(t * .9) * .12, t * 1.2, Math.sin(t * .7) * .1); }
  else if (false) { tv = true; const k = back(clamp((T - 26.9) / 0.7)); const out = clamp((T - 29.45) / .25);
    tooth.position.set(1.3, 0.95 + Math.sin(t * 1.6) * .06, 1.5); tooth.scale.setScalar(Math.max(.001, k * .55 * (1 - out))); tooth.rotation.set(.2, t * 1.4, .15); }
  tooth.visible = tv;
  stars.forEach((m, i) => { m.visible = tv; if (!tv) return; const u = m.userData; const a = u.a + t * u.sp; m.position.set(tooth.position.x + Math.cos(a) * u.rr * tooth.scale.x, tooth.position.y + u.y * tooth.scale.x, tooth.position.z + Math.sin(a) * u.rr * tooth.scale.x); m.scale.setScalar(Math.max(.001, tooth.scale.x * (0.6 + 0.6 * Math.abs(Math.sin(t * 3 + i))))); m.rotation.set(t * 2, t * 3, 0); });
  // calendar S4
  const cv = false; cal.visible = cv;
  if (cv) { const k = back(clamp((T - 26.55) / .8)); const out = clamp((T - 29.45) / .25);
    cal.position.set(-0.2, 0.78 + Math.sin(t * 1.3) * .06, 0.6); cal.scale.setScalar(Math.max(.001, k * 0.95 * (1 + S.pulse * .03) * (1 - out)));
    cal.rotation.set(0.12 + Math.sin(t * .8) * .05, -0.35 + Math.sin(t * .6) * .12, 0.05);
    const d = clamp((T - 28.85) / .45); chkGeo.setDrawRange(0, Math.floor(eo(d) * chkGeo.index.count / 6) * 6); chk.visible = d > 0; }

  const rv = false;
  ringA.visible = ringB.visible = rv;
  if (rv) {
    const k = eo(clamp((T - 32.0) / .8));
    ringA.position.set(0, 1.62, -0.5); ringB.position.copy(ringA.position);
    ringA.rotation.set(1.15 + Math.sin(t) * .1, t * .7, 0); ringB.rotation.set(1.35, -t * .5, .4 + Math.sin(t * .8) * .1);
    ringA.scale.setScalar(Math.max(.001, k * (1 + S.pulse * .04))); ringB.scale.setScalar(Math.max(.001, k * (1 + S.pulse * .06)));
  }
  camera.position.set(S.shake[0] * .02, S.shake[1] * .02, 14 - S.whip * 1.5 - S.pulse * 0.12);
  camera.lookAt(0, 0, 0);
  renderer.render(scene, camera);
}
window.GL = { render };
window.GLready = true;
