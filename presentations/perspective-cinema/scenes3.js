// Cinematic 3D scenes for the story deck: gradient skies, golden-hour light, bloom, vignette.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";

const C = {
  aub: 0x2a1b3d, plum: 0x3a2752, deep: 0x5a3e85, violet: 0x7b5ea7, lav: 0xb9a3d6, lilac: 0xdccfea,
  pale: 0xf6f1f8, rose: 0xe0607e, blush: 0xf3c6d0, gold: 0xf2b77a, peach: 0xf7c6a3, warm: 0xffd9a8,
};
let SHIFT = 0;

function makeSky(scene, top, mid, bottom, sunDir, sunColor = 0xfff0d8, sunSize = 0.035) {
  const geo = new THREE.SphereGeometry(400, 48, 24);
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color(top) }, mid: { value: new THREE.Color(mid) }, bottom: { value: new THREE.Color(bottom) }, sunDir: { value: sunDir.clone().normalize() }, sunColor: { value: new THREE.Color(sunColor) }, sunSize: { value: sunSize } },
    vertexShader: `varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `uniform vec3 top; uniform vec3 mid; uniform vec3 bottom; uniform vec3 sunDir; uniform vec3 sunColor; uniform float sunSize; varying vec3 vDir;
      void main(){ float h = vDir.y; vec3 c = h > 0.0 ? mix(mid, top, pow(smoothstep(0.0, 0.6, h), 0.8)) : mix(mid, bottom, smoothstep(0.0, 0.15, -h));
        float d = max(dot(normalize(vDir), sunDir), 0.0);
        c += sunColor * (pow(d, 900.0) * 2.2 + pow(d, 60.0) * 0.22) * step(-0.02, h);
        gl_FragColor = vec4(c, 1.0); }`,
  });
  const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; scene.add(m); return m;
}
function setup(w, h, o = {}) {
  const canvas = document.createElement("canvas"); canvas.width = w; canvas.height = h;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, alpha: !!o.alpha });
  if (o.alpha) renderer.setClearColor(0, 0);
  renderer.setPixelRatio(1); renderer.setSize(w, h, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = o.exposure ?? 0.88;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  if (o.bg !== undefined) scene.background = new THREE.Color(o.bg);
  if (o.fog) scene.fog = new THREE.Fog(...o.fog);
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = o.env ?? 0.3;
  const hemi = new THREE.HemisphereLight(o.skyCol ?? 0xcfc0ff, o.groundCol ?? 0x7a5a6a, o.hemi ?? 0.45); scene.add(hemi);
  const sun = new THREE.DirectionalLight(o.sunCol ?? 0xffd2a8, o.sunI ?? 2.2);
  sun.position.copy(o.sunPos ?? new THREE.Vector3(-20, 14, -30));
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  const sc = sun.shadow.camera; sc.left = -40; sc.right = 40; sc.top = 40; sc.bottom = -40; sc.near = 1; sc.far = 200;
  sun.shadow.radius = 5; sun.shadow.bias = -0.0004; scene.add(sun);
  const camera = new THREE.PerspectiveCamera(o.fov ?? 50, w / h, 0.1, 1000);
  return { renderer, scene, camera, sun, w, h, o };
}
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, metalness: 0, ...o });
const glowM = (c, i = 2.5) => new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: i, roughness: 1 });
function add(scene, geo, m, pos, rot, shadow = true) {
  const mesh = new THREE.Mesh(geo, m); mesh.position.set(...pos); if (rot) mesh.rotation.set(...rot);
  mesh.castShadow = shadow; mesh.receiveShadow = true; scene.add(mesh); return mesh;
}
const rbox = (w, h, d, r = 0.08) => new RoundedBoxGeometry(w, h, d, 4, Math.min(r, w / 2.1, h / 2.1, d / 2.1));
function ground(scene, c, size = 600) { const g = add(scene, new THREE.PlaneGeometry(size, size), mat(c, { roughness: 0.95 }), [0, 0, 0], [-Math.PI / 2, 0, 0]); g.castShadow = false; return g; }
function tree(scene, x, z, s = 1, col = 0x8a6fb8) {
  add(scene, new THREE.CylinderGeometry(0.12 * s, 0.16 * s, 1.4 * s, 12), mat(0x5a3e4a), [x, 0.7 * s, z]);
  add(scene, new THREE.SphereGeometry(0.85 * s, 24, 16), mat(col, { roughness: 0.8 }), [x, 1.9 * s, z]);
  add(scene, new THREE.SphereGeometry(0.6 * s, 24, 16), mat(col, { roughness: 0.8 }), [x + 0.35 * s, 2.45 * s, z + 0.1]);
}
function lamp(scene, x, z, hgt = 3.6) {
  add(scene, new THREE.CylinderGeometry(0.06, 0.09, hgt, 12), mat(C.aub, { metalness: 0.5, roughness: 0.4 }), [x, hgt / 2, z]);
  add(scene, new THREE.SphereGeometry(0.2, 20, 12), glowM(C.warm, 4), [x, hgt + 0.1, z], null, false);
  const pl = new THREE.PointLight(C.warm, 6, 8, 2); pl.position.set(x, hgt, z); scene.add(pl);
}
function building(scene, x, z, w, h, d, col, lit = 0.6, rotY = 0, faceSign = 1) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = rotY; scene.add(g);
  const b = new THREE.Mesh(rbox(w, h, d, 0.1), mat(col)); b.position.y = h / 2; b.castShadow = b.receiveShadow = true; g.add(b);
  const cap = new THREE.Mesh(rbox(w + 0.2, 0.25, d + 0.2, 0.05), mat(C.rose)); cap.position.y = h + 0.1; g.add(cap);
  const winOn = glowM(C.warm, 1.0), winOff = mat(C.plum, { roughness: 0.3, metalness: 0.2 });
  const cols = Math.max(1, Math.floor(w / 1.1)), rows = Math.max(1, Math.floor((h - 0.8) / 1.3));
  let seed = Math.abs(Math.sin(x * 12.9 + z * 78.2)) * 1000;
  const rnd = () => (seed = (seed * 9301 + 49297) % 233280) / 233280;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const on = rnd() < lit;
    const m = new THREE.Mesh(rbox(0.55, 0.75, 0.06, 0.02), on ? winOn : winOff);
    m.position.set(-w / 2 + (c + 0.5) * w / cols, 0.9 + r * 1.3, faceSign * (d / 2 + 0.02)); g.add(m);
    [-1, 1].forEach(sd => {
      const m2 = new THREE.Mesh(rbox(0.06, 0.75, 0.55, 0.02), rnd() < lit ? winOn : winOff);
      m2.position.set(sd * (w / 2 + 0.02), 0.9 + r * 1.3, -d / 2 + (c + 0.5) * d / cols); g.add(m2);
    });
  }
  return g;
}
function cloud(scene, x, y, z, s = 1, col = 0xffffff) {
  const m = mat(col, { roughness: 1, emissive: col, emissiveIntensity: 0.15 });
  [[0, 0, 0, 1.3], [1.2, -0.2, 0, 1.0], [-1.2, -0.3, 0, 0.9], [0.5, 0.6, 0, 0.9]].forEach(([a, b, c, r]) => add(scene, new THREE.SphereGeometry(r * s, 20, 14), m, [x + a * s, y + b * s, z + c * s], null, false));
}
function level(cam, x, y, z) { cam.position.set(x, y, z); cam.lookAt(x, y, z - 100); }
function finish(r, { bloom = 0.45, vignette = 0.35, returnRect } = {}) {
  const { renderer, scene, camera, w, h } = r;
  if (SHIFT) camera.setViewOffset(w, h, SHIFT * w, 0, w, h);
  const comp = new EffectComposer(renderer);
  comp.addPass(new RenderPass(scene, camera));
  if (bloom) comp.addPass(new UnrealBloomPass(new THREE.Vector2(w, h), bloom * 0.6, 0.5, 0.93));
  comp.addPass(new OutputPass());
  comp.render();
  const c2 = document.createElement("canvas"); c2.width = w; c2.height = h;
  const g = c2.getContext("2d"); g.drawImage(renderer.domElement, 0, 0);
  if (vignette && !r.o.alpha) {
    const grd = g.createRadialGradient(w / 2, h / 2, h * 0.35, w / 2, h / 2, h * 1.05);
    grd.addColorStop(0, "rgba(20,10,30,0)"); grd.addColorStop(1, `rgba(20,10,30,${vignette})`);
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
  }
  const url = c2.toDataURL("image/png");
  if (!returnRect) return url;
  const pts = returnRect.map(p => { const v = p.clone().project(camera); return [(v.x + 1) / 2, (1 - v.y) / 2]; });
  const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  return { url, rect: [Math.min(...xs), Math.min(...ys), Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)] };
}

const S = {};
// ---------- W0: city street at dusk, one vanishing point (portal at the end of the street)
S.street = (w, h) => {
  const r = setup(w, h, { fog: [0x4a3260, 35, 170], sunCol: 0xffb48a, sunI: 1.4, sunPos: new THREE.Vector3(0, 6, -60), hemi: 0.45, skyCol: 0x8f7ad0, exposure: 1.0 });
  makeSky(r.scene, 0x1c1236, 0xe78a8a, 0x2a1b3d, new THREE.Vector3(0, 0.03, -1), 0xffd2a0, 0.05);
  ground(r.scene, 0x2e2240);
  add(r.scene, new THREE.PlaneGeometry(6, 300), mat(0x3a2b4e, { roughness: 0.5, metalness: 0.2 }), [0, 0.01, -140], [-Math.PI / 2, 0, 0]).castShadow = false;
  for (let z = 4; z > -150; z -= 4) add(r.scene, new THREE.PlaneGeometry(0.18, 1.6), glowM(C.rose, 0.6), [0, 0.02, z], [-Math.PI / 2, 0, 0], false);
  [-1, 1].forEach(s => add(r.scene, new THREE.BoxGeometry(2.2, 0.2, 300), mat(0x4a3a60), [s * 4.1, 0.1, -140]));
  const cols = [C.lav, C.violet, C.deep, 0x9d86c9, C.lilac];
  for (let i = 0; i < 16; i++) {
    const z = -2 - i * 9;
    [-1, 1].forEach((s, k) => {
      const hh = 6 + ((i * 7 + k * 5) % 6) * 2.2, ww = 7, dd = 8;
      building(r.scene, s * (5.2 + ww / 2), z - 4, ww, hh, dd, cols[(i + k) % 5], 0.55, 0, 1).children.forEach(() => {});
    });
    if (i < 12) [-1, 1].forEach(s => lamp(r.scene, s * 3.3, z));
  }
  tree(r.scene, -3.6, 1.5, 1.1, 0x7b5ea7); tree(r.scene, 3.7, -3, 1.0, 0x8c6cc0);
  level(r.camera, 0, 1.6, 9);
  return finish(r, { bloom: 0.7, vignette: 0.45 });
};
// fix building windows facing the street: buildings on each side face inward
// ---------- N1: spheres on a sunset terrace
S.spheres = (w, h) => {
  const r = setup(w, h, { fog: [0xf3c2b8, 30, 160], sunPos: new THREE.Vector3(30, 10, -50), sunI: 2.6, hemi: 0.7 });
  makeSky(r.scene, 0x7a6bc4, 0xf7c0a8, 0xe8d0dc, new THREE.Vector3(0.5, 0.12, -0.85), 0xfff0d0, 0.05);
  ground(r.scene, 0xd0bcdd);
  for (let x = -40; x <= 40; x += 2) add(r.scene, new THREE.PlaneGeometry(0.04, 300), mat(C.lav), [x, 0.01, -100], [-Math.PI / 2, 0, 0], false);
  for (let i = 0; i < 10; i++) add(r.scene, new THREE.SphereGeometry(1, 64, 48), mat(C.violet, { roughness: 0.35 }), [2.2 - i * 0.55, 1, 1 - i * 5.2]);
  cloud(r.scene, -30, 20, -120, 4, 0xfbe0e6); cloud(r.scene, 25, 26, -140, 5, 0xfbe0e6);
  r.camera.position.set(-1.2, 2.2, 7); r.camera.lookAt(-1.6, 1.4, -12);
  return finish(r, { bloom: 0.5 });
};
// ---------- W1: baptistery in a golden-hour piazza
S.baptistery = (w, h) => {
  const r = setup(w, h, { fog: [0xf0c9b5, 30, 140], sunPos: new THREE.Vector3(-30, 14, 10), sunI: 3.2 });
  makeSky(r.scene, 0x6f7fd0, 0xf9d2b6, 0xd8c8e8, new THREE.Vector3(-0.8, 0.15, -0.5));
  ground(r.scene, 0xd6c3e0);
  for (let x = -12; x < 12; x++) for (let z = -24; z < 8; z++) if ((x + z) % 2 === 0) add(r.scene, new THREE.PlaneGeometry(1.5, 1.5), mat(C.lilac, { roughness: 0.9 }), [x * 1.5 + 0.75, 0.01, z * 1.5 + 0.75], [-Math.PI / 2, 0, 0], false);
  const B = [0, 0, -12];
  add(r.scene, new THREE.CylinderGeometry(4, 4, 5, 8), mat(0xf7f0f6), [0, 2.5, -12], [0, Math.PI / 8, 0]);
  for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4 + Math.PI / 8 + Math.PI / 8; add(r.scene, rbox(0.25, 5, 0.25, 0.04), mat(C.lav), [Math.sin(a) * 3.85, 2.5, -12 + Math.cos(a) * 3.85]); }
  add(r.scene, new THREE.CylinderGeometry(3.6, 4.05, 2.2, 8), mat(C.lav), [0, 6.1, -12], [0, Math.PI / 8, 0]);
  add(r.scene, new THREE.ConeGeometry(3.7, 2.4, 8), mat(C.violet), [0, 8.4, -12], [0, Math.PI / 8, 0]);
  add(r.scene, new THREE.CylinderGeometry(0.45, 0.45, 1.2, 8), mat(0xf7f0f6), [0, 10, -12]);
  add(r.scene, new THREE.ConeGeometry(0.55, 0.9, 8), mat(C.rose), [0, 11, -12]);
  add(r.scene, rbox(1.4, 2.6, 0.3, 0.05), mat(C.plum), [0, 1.3, -8.3]);
  building(r.scene, -16, -22, 8, 9, 6, C.lilac, 0.15); building(r.scene, 15, -24, 8, 11, 6, 0xcbb8e3, 0.15); building(r.scene, 22, -10, 6, 7, 8, C.lav, 0.1);
  building(r.scene, -22, -8, 6, 6, 8, 0xe4d6ef, 0.1);
  [[-7, -4], [7, -5], [-9, -14], [9, -16]].forEach(([x, z]) => tree(r.scene, x, z, 1.4, 0x9a7fc9));
  cloud(r.scene, -25, 24, -90, 4, 0xfff2f0); cloud(r.scene, 30, 30, -110, 5, 0xfff2f0);
  r.camera.position.set(0, 1.6, 7); r.camera.lookAt(0, 4.0, -12);
  return finish(r, { bloom: 0.4 });
};
// ---------- W2: Alberti's room with a window (returns window opening rect for the nested scene)
S.room = (w, h) => {
  const r = setup(w, h, { sunPos: new THREE.Vector3(8, 10, -20), sunI: 1.2, hemi: 0.8, env: 0.45, exposure: 1.05 });
  const wall = mat(0xcdb6df, { roughness: 0.9 }), D = -6;
  // back wall with a 16:9 opening (4.8 x 2.7) centred at x=-1.2, y=2.4
  const ow = 4.8, oh = 2.7, ox = -1.2, oy = 2.45, W = 20, H = 7;
  const parts = [[(-W / 2 + (ox - ow / 2)) / 2, H / 2, (ox - ow / 2) + W / 2, H], [((ox + ow / 2) + W / 2) / 2, H / 2, W / 2 - (ox + ow / 2), H], [ox, (oy - oh / 2) / 2, ow, oy - oh / 2], [ox, (oy + oh / 2 + H) / 2, ow, H - (oy + oh / 2)]];
  parts.forEach(([x, y, ww, hh]) => add(r.scene, new THREE.BoxGeometry(ww, hh, 0.3), wall, [x, y, D]));
  // window frame (plum) with cross bars
  const fm = mat(C.aub, { roughness: 0.4 });
  add(r.scene, rbox(ow + 0.4, 0.2, 0.4, 0.05), fm, [ox, oy + oh / 2 + 0.1, D + 0.1]); add(r.scene, rbox(ow + 0.4, 0.3, 0.6, 0.05), fm, [ox, oy - oh / 2 - 0.15, D + 0.2]);
  add(r.scene, rbox(0.2, oh + 0.4, 0.4, 0.05), fm, [ox - ow / 2 - 0.1, oy, D + 0.1]); add(r.scene, rbox(0.2, oh + 0.4, 0.4, 0.05), fm, [ox + ow / 2 + 0.1, oy, D + 0.1]);
  // floor, side wall, ceiling
  add(r.scene, new THREE.PlaneGeometry(W, 16), mat(0x8f6fa8, { roughness: 0.6 }), [0, 0, D + 8], [-Math.PI / 2, 0, 0]).castShadow = false;
  for (let x = -10; x <= 10; x += 0.8) add(r.scene, new THREE.PlaneGeometry(0.02, 16), mat(0x9a7fb3), [x, 0.005, D + 8], [-Math.PI / 2, 0, 0], false);
  add(r.scene, new THREE.BoxGeometry(0.3, H, 16), wall, [-W / 2 + 2.5, H / 2, D + 8]);
  add(r.scene, new THREE.PlaneGeometry(W, 16), mat(0xe9dcef, { roughness: 1 }), [0, H, D + 8], [Math.PI / 2, 0, 0], false);
  add(r.scene, new THREE.BoxGeometry(W, 0.6, 0.1), mat(C.plum), [0, 0.3, D + 0.2]);
  // outside light coming through the window
  const sl = new THREE.SpotLight(0xffe2c0, 60, 30, 0.5, 0.6, 1.5); sl.position.set(ox, oy + 1, D - 6); sl.target.position.set(ox + 1, 0, D + 6); sl.castShadow = true; r.scene.add(sl); r.scene.add(sl.target);
  // furniture: table with vase, easel, plant
  add(r.scene, rbox(2.6, 0.12, 1.3, 0.04), mat(0x8a5a6a), [3.3, 1.15, D + 2.6]);
  [[-1.1, -0.5], [1.1, -0.5], [-1.1, 0.5], [1.1, 0.5]].forEach(([a, b]) => add(r.scene, new THREE.CylinderGeometry(0.05, 0.05, 1.1, 8), mat(0x8a5a6a), [3.3 + a, 0.55, D + 2.6 + b]));
  add(r.scene, new THREE.CylinderGeometry(0.18, 0.28, 0.6, 24), mat(C.rose, { roughness: 0.3 }), [3.0, 1.5, D + 2.5]);
  add(r.scene, new THREE.SphereGeometry(0.28, 20, 12), mat(0x9a7fc9), [3.0, 1.95, D + 2.5]);
  add(r.scene, rbox(0.7, 0.9, 0.06, 0.02), mat(0xf7f0f6), [4.0, 1.7, D + 2.3], [-0.2, -0.3, 0]);
  // easel with a small canvas
  [-0.5, 0.5].forEach(a => add(r.scene, new THREE.CylinderGeometry(0.04, 0.04, 3, 8), mat(0x6a4a3a), [-5 + a, 1.45, D + 3.8], [0, 0, a * 0.25]));
  add(r.scene, rbox(1.5, 1.1, 0.06, 0.02), mat(0xf7f0f6), [-5, 2.0, D + 3.85], [-0.12, 0.25, 0]);
  add(r.scene, rbox(1.2, 0.8, 0.02, 0.01), mat(C.lav), [-4.98, 2.0, D + 3.9], [-0.12, 0.25, 0]);
  add(r.scene, new THREE.CylinderGeometry(0.35, 0.28, 0.6, 20), mat(C.plum), [5.5, 0.3, D + 4.5]);
  add(r.scene, new THREE.SphereGeometry(0.75, 20, 14), mat(0x7b9a7a, { roughness: 0.8 }), [5.5, 1.1, D + 4.5]);
  add(r.scene, new THREE.PlaneGeometry(6, 3.5), mat(C.rose, { roughness: 1 }), [0.5, 0.01, D + 4.5], [-Math.PI / 2, 0, 0], false);
  add(r.scene, rbox(2.4, 0.12, 0.5, 0.03), mat(0x8a5a6a), [5.6, 3.6, D + 0.3]);
  [[4.9, C.violet], [5.3, C.rose], [5.9, C.lav]].forEach(([x, c], k) => add(r.scene, rbox(0.28, 0.7 - k * 0.1, 0.35, 0.03), mat(c), [x, 4.0 - k * 0.05, D + 0.3]));
  // hanging lamp
  add(r.scene, new THREE.CylinderGeometry(0.02, 0.02, 2, 8), mat(C.aub), [2.5, 6.0, D + 3]);
  add(r.scene, new THREE.ConeGeometry(0.5, 0.5, 24, 1, true), mat(C.rose, { side: THREE.DoubleSide }), [2.5, 4.9, D + 3]);
  add(r.scene, new THREE.SphereGeometry(0.15, 16, 10), glowM(C.warm, 4), [2.5, 4.75, D + 3], null, false);
  const pl = new THREE.PointLight(C.warm, 8, 10, 2); pl.position.set(2.5, 4.6, D + 3); r.scene.add(pl);
  r.scene.background = new THREE.Color(0xffffff);
  level(r.camera, 0, 2.45, 6.5);
  const rect = [new THREE.Vector3(ox - ow / 2, oy - oh / 2, D), new THREE.Vector3(ox + ow / 2, oy + oh / 2, D)];
  return finish(r, { bloom: 0.35, vignette: 0.3, returnRect: rect });
};
// ---------- N2: the landscape outside the window: grid to the horizon (three elements)
S.elements = (w, h) => {
  const r = setup(w, h, { fog: [0xf6c9bf, 45, 230], sunPos: new THREE.Vector3(-20, 8, -60), sunI: 2.4 });
  makeSky(r.scene, 0x6a5fc0, 0xf7c4b0, 0xe9dcec, new THREE.Vector3(-0.25, 0.04, -1));
  ground(r.scene, 0xd2bfe0);
  const g = new THREE.GridHelper(400, 200, C.violet, C.lav); g.material.transparent = true; g.material.opacity = 0.55; g.position.y = 0.01; r.scene.add(g);
  add(r.scene, rbox(2, 2, 2, 0.12), mat(C.violet), [-1.4, 1, -5]);
  add(r.scene, new THREE.SphereGeometry(0.8, 64, 48), mat(C.rose, { roughness: 0.35 }), [1.9, 0.8, -8]);
  add(r.scene, new THREE.ConeGeometry(0.6, 1.6, 48), mat(C.lav), [3.6, 0.8, -13]);
  cloud(r.scene, -30, 18, -150, 5, 0xfde6ea); cloud(r.scene, 35, 22, -170, 6, 0xfde6ea);
  level(r.camera, 0, 1.6, 6);
  return finish(r, { bloom: 0.45 });
};
// ---------- W3: sunlit colonnade, one point
S.colonnade = (w, h) => {
  const r = setup(w, h, { fog: [0xf6d6c8, 25, 130], sunPos: new THREE.Vector3(25, 30, -10), sunI: 3.4, fov: 55 });
  makeSky(r.scene, 0x7d7fd6, 0xfadcc6, 0xe9dcec, new THREE.Vector3(0, 0.05, -1), 0xfff2dc, 0.05);
  ground(r.scene, 0xd9c7e4);
  for (let z = 6; z > -80; z -= 2) for (let x = -3; x < 3; x++) if (((z / 2) + x) % 2 === 0) add(r.scene, new THREE.PlaneGeometry(1, 2), mat(C.lilac, { roughness: 0.8 }), [x + 0.5, 0.01, z - 1], [-Math.PI / 2, 0, 0], false);
  for (let i = 0; i < 20; i++) {
    const z = 2 - i * 3.5;
    [-1, 1].forEach(s => {
      add(r.scene, new THREE.CylinderGeometry(0.3, 0.34, 4.4, 32), mat(0xfbf6fb), [s * 2.6, 2.2, z]);
      add(r.scene, rbox(0.85, 0.28, 0.85, 0.04), mat(C.lav), [s * 2.6, 4.5, z]);
      add(r.scene, rbox(0.85, 0.2, 0.85, 0.04), mat(C.lav), [s * 2.6, 0.1, z]);
    });
    add(r.scene, rbox(6.2, 0.35, 0.55, 0.05), mat(i % 2 ? C.violet : C.rose), [0, 4.8, z]);
  }
  [-1, 1].forEach(s => { for (let i = 0; i < 8; i++) tree(r.scene, s * 6.5, -2 - i * 8, 1.6, 0x9a7fc9); });
  level(r.camera, 0, 1.7, 8);
  return finish(r, { bloom: 0.55 });
};
// ---------- W4: street corner, two point
S.corner = (w, h) => {
  const r = setup(w, h, { fog: [0xf3cfc4, 30, 150], sunPos: new THREE.Vector3(-25, 16, 15), sunI: 3.2 });
  makeSky(r.scene, 0x6b78d0, 0xf8cdb8, 0xe6d8ea, new THREE.Vector3(-0.6, 0.1, -0.8));
  ground(r.scene, 0xc8b4da);
  const g = building(r.scene, 0, -7, 6, 9, 6, C.lav, 0.35, Math.PI / 4.4, 1);
  add(r.scene, new THREE.PlaneGeometry(200, 3), mat(0x4a3a60, { roughness: 0.6 }), [0, 0.012, 2.5], [-Math.PI / 2, 0, 0], false);
  building(r.scene, -14, -22, 6, 12, 6, C.violet, 0.3, Math.PI / 4.4); building(r.scene, 14, -24, 7, 10, 6, 0xcbb8e3, 0.3, Math.PI / 4.4);
  tree(r.scene, -4.6, -2.0, 1.3); tree(r.scene, 4.8, -2.6, 1.2, 0x9a7fc9); lamp(r.scene, -2.8, 0.6, 3.4); lamp(r.scene, 3.2, 0.4, 3.4);
  add(r.scene, rbox(1.2, 1.2, 1.2, 0.1), mat(C.rose), [-6.5, 0.6, 1.5], [0, 0.6, 0]);
  cloud(r.scene, -20, 22, -100, 5, 0xfff0f0); cloud(r.scene, 26, 26, -110, 4, 0xfff0f0);
  level(r.camera, 0.3, 1.7, 10.5);
  return finish(r, { bloom: 0.45 });
};
// ---------- W5: towers from below, three point
S.towers = (w, h) => {
  const r = setup(w, h, { fog: [0xb8a8e6, 60, 200], sunPos: new THREE.Vector3(-20, 60, 20), sunI: 3.0, fov: 75 });
  makeSky(r.scene, 0x5a4aa8, 0xc4b0ec, 0xf4c6c0, new THREE.Vector3(-0.3, 0.9, -0.2), 0xfff0e0, 0.06);
  ground(r.scene, 0xd8c8e6);
  const cols = [C.lav, C.lilac, C.violet, 0xf4eef8];
  [[-7, -6, 30], [7, -5, 26], [-4, -15, 38], [5, -16, 42], [0, -24, 34], [-12, -14, 22], [12, -13, 24]].forEach(([x, z, hh], i) => building(r.scene, x, z, 4, hh, 4, cols[i % 4], 0.4));
  cloud(r.scene, -10, 60, -40, 5); cloud(r.scene, 14, 70, -50, 6);
  r.camera.position.set(0, 1.2, 9); r.camera.lookAt(0, 16, -18);
  return finish(r, { bloom: 0.45 });
};
// ---------- W6: mountains, aerial perspective
S.mountains = (w, h) => {
  const sky = 0xf5d3d8;
  const r = setup(w, h, { fog: [sky, 6, 110], sunI: 0.5 });
  makeSky(r.scene, 0x7d6cc8, 0xf8d6cf, sky, new THREE.Vector3(-0.15, 0.08, -1), 0xfff4e6, 0.07);
  for (let i = 0; i < 8; i++) {
    const z = -6 - i * 13, sh = new THREE.Shape(), W = 200; sh.moveTo(-W / 2, -8);
    for (let k = 0; k <= 200; k++) { const x = -W / 2 + k; sh.lineTo(x, 3 + i * 1.7 + Math.sin(x * 0.11 + i * 1.7) * (2 + i * 0.6) + Math.sin(x * 0.37 + i) * 0.9 + Math.sin(x * 0.05 + i * 3) * (1.5 + i * 0.5)); }
    sh.lineTo(W / 2, -8);
    const m = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshBasicMaterial({ color: 0x2f1f48 })); m.position.z = z; r.scene.add(m);
  }
  // birds
  for (let k = 0; k < 7; k++) {
    const b = new THREE.Mesh(new THREE.TorusGeometry(0.25, 0.03, 6, 12, Math.PI * 0.8), new THREE.MeshBasicMaterial({ color: 0x3a2752, fog: false }));
    b.position.set(-6 + k * 1.3 + Math.sin(k) * 0.6, 9 + Math.cos(k * 2) * 0.8, -20); b.rotation.z = Math.PI * 0.1; r.scene.add(b);
  }
  r.camera.position.set(0, 4, 10); r.camera.lookAt(0, 5.5, -50);
  return finish(r, { bloom: 0.5, vignette: 0.25 });
};
// ---------- W7: isometric floating island diorama
S.island = (w, h) => {
  const r = setup(w, h, { sunPos: new THREE.Vector3(-15, 25, 10), sunI: 3.0, hemi: 0.8 });
  makeSky(r.scene, 0xcbb6ee, 0xf6e2ee, 0xf6e2ee, new THREE.Vector3(0, 1, 0), 0xffffff, 0.0001);
  const s = 7.2; r.camera = new THREE.OrthographicCamera(-s * w / h, s * w / h, s, -s, 0.1, 500);
  r.camera.position.set(20, 20, 20); r.camera.lookAt(0, 0.8, 0);
  r.scene.children.filter(c => c.isMesh && c.material.isShaderMaterial).forEach(m => m.scale.setScalar(0.1));
  add(r.scene, rbox(9, 1.2, 9, 0.2), mat(0xb7d0a8), [0, -0.6, 0]);
  add(r.scene, rbox(8.6, 2.6, 8.6, 0.3), mat(0x9a7a8e), [0, -2.5, 0]);
  const cols = [C.lav, C.violet, C.rose, C.lilac];
  [[3, 2, 1, 1], [2, 2, 1, 0], [1, 1, 0, 0], [1, 0, 0, 0]].forEach((row, i) => row.forEach((hh, j) => { for (let k = 0; k < hh; k++) add(r.scene, rbox(1.7, 1.7, 1.7, 0.14), mat(cols[(i + j + k) % 4]), [(i - 1.5) * 1.8 - 0.5, 0.85 + k * 1.75, (j - 1.5) * 1.8 - 0.5]); }));
  [[3.4, 3.2], [3.6, -1.5], [-1.6, 3.6], [3.3, 1.0]].forEach(([x, z]) => tree(r.scene, x, z, 0.7, 0x7b9a7a));
  add(r.scene, new THREE.PlaneGeometry(1.4, 3.6), mat(0x8fb6e0, { roughness: 0.2 }), [-3.6, 0.02, -1.0], [-Math.PI / 2, 0, 0], false);
  return finish(r, { bloom: 0.3, vignette: 0.2 });
};
// ---------- W8: virtual camera and its view frustum
S.frustum = (w, h) => {
  const r = setup(w, h, { fog: [0xeedcea, 45, 200], sunPos: new THREE.Vector3(-10, 20, 10), sunI: 2.6 });
  makeSky(r.scene, 0x6d64c4, 0xf2d2d8, 0xeadff0, new THREE.Vector3(0.6, 0.1, -0.8));
  ground(r.scene, 0xcbb8dc);
  const gr = new THREE.GridHelper(200, 100, C.lav, C.lav); gr.material.transparent = true; gr.material.opacity = 0.5; gr.position.y = 0.01; r.scene.add(gr);
  const camPos = new THREE.Vector3(-5, 2, 3), target = new THREE.Vector3(3, 1.2, -6);
  const cam = new THREE.Group(); cam.position.copy(camPos); r.scene.add(cam); cam.lookAt(target);
  const b = new THREE.Mesh(rbox(0.9, 0.65, 1.1, 0.08), mat(C.aub)); b.position.z = 0.3; b.castShadow = true; cam.add(b);
  const l = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.28, 0.4, 32), mat(C.rose)); l.rotation.x = Math.PI / 2; l.position.z = -0.42; cam.add(l);
  const dir = target.clone().sub(camPos).normalize(), right = dir.clone().cross(new THREE.Vector3(0, 1, 0)).normalize(), up2 = right.clone().cross(dir).normalize();
  const rect = (d, hw, hh) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, bb]) => camPos.clone().add(dir.clone().multiplyScalar(d)).add(right.clone().multiplyScalar(a * hw)).add(up2.clone().multiplyScalar(bb * hh)));
  const near = rect(1.0, 0.45, 0.3), far = rect(14, 6.3, 4.2), pts = [];
  for (let i = 0; i < 4; i++) pts.push(camPos, far[i], near[i], near[(i + 1) % 4], far[i], far[(i + 1) % 4]);
  r.scene.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: C.rose })));
  const fg = new THREE.BufferGeometry().setFromPoints([camPos, far[0], far[1], camPos, far[1], far[2], camPos, far[2], far[3], camPos, far[3], far[0]]);
  r.scene.add(new THREE.Mesh(fg, new THREE.MeshBasicMaterial({ color: C.rose, transparent: true, opacity: 0.08, side: THREE.DoubleSide, depthWrite: false })));
  add(r.scene, rbox(1.4, 1.4, 1.4, 0.1), mat(C.violet), [0.5, 0.7, -3.5], [0, 0.5, 0]);
  add(r.scene, new THREE.SphereGeometry(0.8, 48, 32), mat(C.lav), [3.4, 0.8, -6.5]);
  add(r.scene, new THREE.ConeGeometry(0.7, 1.8, 48), mat(C.rose), [5.5, 0.9, -9]);
  tree(r.scene, 8, -12, 1.4); tree(r.scene, -9, -14, 1.6);
  r.camera.position.set(5, 8, 13); r.camera.lookAt(-0.5, 0.8, -3.5);
  return finish(r, { bloom: 0.35 });
};
// ---------- small scenes: horizon heights and lenses (with sky)
S.heights = (w, h, camY) => {
  const r = setup(w, h, { fog: [0xf3cfc4, 40, 200], fov: 60, sunPos: new THREE.Vector3(-20, 12, 10) });
  makeSky(r.scene, 0x7b7fd6, 0xf8cdb8, 0xe6d8ea, new THREE.Vector3(-0.4, 0.06, -1));
  ground(r.scene, 0xcbb8dc);
  const g = new THREE.GridHelper(300, 150, C.lav, C.lav); g.material.transparent = true; g.material.opacity = 0.5; g.position.y = 0.01; r.scene.add(g);
  add(r.scene, new THREE.CylinderGeometry(2.6, 2.6, 0.3, 64), mat(C.lilac), [0, 0.15, 0]);
  add(r.scene, rbox(1.3, 1.3, 1.3, 0.08), mat(C.violet), [-0.9, 0.95, 0.2], [0, 0.6, 0]);
  add(r.scene, new THREE.SphereGeometry(0.6, 48, 32), mat(C.rose), [0.9, 0.9, 0.5]);
  add(r.scene, new THREE.ConeGeometry(0.55, 1.4, 48), mat(C.lav), [0.2, 1.0, -1.2]);
  tree(r.scene, -6, -8, 1.3); tree(r.scene, 6, -10, 1.2, 0x9a7fc9);
  level(r.camera, 0, camY, 8.5);
  return finish(r, { bloom: 0.35 });
};
S.lens = (w, h, wide) => {
  const r = setup(w, h, { fog: [0xf3cfc4, 40, 200], fov: wide ? 80 : 15, sunPos: new THREE.Vector3(-20, 12, 10) });
  makeSky(r.scene, 0x7b7fd6, 0xf8cdb8, 0xe6d8ea, new THREE.Vector3(-0.4, 0.06, -1));
  ground(r.scene, 0xcbb8dc);
  const fig = new THREE.Group(); r.scene.add(fig);
  const bd = new THREE.Mesh(new THREE.CapsuleGeometry(0.45, 1.0, 8, 32), mat(C.rose)); bd.position.y = 0.95; bd.castShadow = true; fig.add(bd);
  const hd = new THREE.Mesh(new THREE.SphereGeometry(0.32, 48, 32), mat(C.rose)); hd.position.y = 2.1; hd.castShadow = true; fig.add(hd);
  const cols = [C.lav, C.violet, C.lilac];
  for (let i = 0; i < 7; i++) building(r.scene, -10.5 + i * 3.5, -24, 3, 5 + (i % 3) * 2.5, 3, cols[i % 3], 0.3);
  const d = wide ? 3.6 : 3.6 * Math.tan(THREE.MathUtils.degToRad(40)) / Math.tan(THREE.MathUtils.degToRad(7.5));
  level(r.camera, 0, 1.5, d);
  return finish(r, { bloom: 0.3 });
};

window.renderScene = (name, w, h, arg, shift) => { SHIFT = shift || 0; return S[name](w, h, arg); };
window.ready = true;
