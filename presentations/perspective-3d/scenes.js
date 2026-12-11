import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";

const P = {
  aub: 0x2a1b3d, aub2: 0x3a2752, violet: 0x7b5ea7, lav: 0xb9a3d6, lilac: 0xdccfea,
  pale: 0xf6f1f8, rose: 0xe0607e, blush: 0xf3c6d0, white: 0xffffff, deep: 0x5a3e85,
};

function setup(w, h, bg, { fog, fov = 50, shadows = true, env = true } = {}) {
  const canvas = document.createElement("canvas");
  canvas.width = w; canvas.height = h;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(w, h, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = shadows;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(bg);
  if (fog) scene.fog = new THREE.Fog(fog[0], fog[1], fog[2]);
  if (env) {
    const pm = new THREE.PMREMGenerator(renderer);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.35;
  }
  const hemi = new THREE.HemisphereLight(0xffffff, 0xc9b6dc, 0.55);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff6f2, 3.0);
  sun.position.set(-8, 14, 10);
  sun.castShadow = shadows;
  sun.shadow.mapSize.set(2048, 2048);
  const sc = sun.shadow.camera; sc.left = -30; sc.right = 30; sc.top = 30; sc.bottom = -30; sc.near = 1; sc.far = 120;
  sun.shadow.radius = 4; sun.shadow.bias = -0.0005;
  scene.add(sun);
  const camera = new THREE.PerspectiveCamera(fov, w / h, 0.1, 500);
  return { renderer, scene, camera, sun };
}
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.55, metalness: 0.0, ...o });
function add(scene, geo, m, pos, rot) {
  const mesh = new THREE.Mesh(geo, m);
  mesh.position.set(...pos);
  if (rot) mesh.rotation.set(...rot);
  mesh.castShadow = true; mesh.receiveShadow = true;
  scene.add(mesh); return mesh;
}
const rbox = (w, h, d, r = 0.08) => new RoundedBoxGeometry(w, h, d, 4, r);
function floor(scene, color, size = 400) {
  const m = add(scene, new THREE.PlaneGeometry(size, size), mat(color, { roughness: 0.9 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
  m.castShadow = false; return m;
}
function grid(scene, color, size = 200, div = 100, opacity = 0.5) {
  const g = new THREE.GridHelper(size, div, color, color);
  g.material.transparent = true; g.material.opacity = opacity; g.position.y = 0.005;
  scene.add(g); return g;
}
function done(r) { r.renderer.render(r.scene, r.camera); return r.renderer.domElement.toDataURL("image/png"); }
function level(cam, x, y, z) { cam.position.set(x, y, z); cam.lookAt(x, y, z - 100); }

const S = {};

S.cover = (w, h, variant = 0) => {
  const r = setup(w, h, P.aub, { fog: [P.aub, 8, 55], fov: 55 });
  r.scene.environmentIntensity = 0.35;
  floor(r.scene, P.aub2);
  grid(r.scene, P.lav, 200, 100, 0.35);
  const cols = [P.lav, P.violet, P.rose, P.lilac];
  for (let i = 0; i < 14; i++) {
    const z = 2 - i * 3.2;
    [-1, 1].forEach((side, k) => {
      const c = cols[(i + k) % 4];
      if ((i + k) % 3 === 0) add(r.scene, new THREE.SphereGeometry(0.6, 48, 32), mat(c), [side * 2.6, 0.6, z]);
      else { const hh = 0.8 + ((i * 7 + k * 3) % 5) * 0.35; add(r.scene, rbox(1.1, hh, 1.1), mat(c), [side * 2.6, hh / 2, z], [0, 0.3 * side, 0]); }
    });
  }
  add(r.scene, new THREE.SphereGeometry(0.35, 48, 32), mat(P.rose, { emissive: P.rose, emissiveIntensity: 0.6 }), [0, 1.4, -60]);
  if (variant === 0) { r.camera.position.set(0, 1.4, 7); r.camera.lookAt(0, 1.4, -100); }
  else { r.camera.position.set(1.5, 3.2, 8); r.camera.lookAt(-0.3, 0.6, -20); }
  return done(r);
};

S.spheres = (w, h) => {
  const r = setup(w, h, P.pale, { fog: [P.pale, 6, 48] });
  floor(r.scene, 0xefe7f5);
  for (let i = 0; i < 9; i++) add(r.scene, new THREE.SphereGeometry(1, 64, 48), mat(P.violet), [2.2 - i * 0.6, 1, 1 - i * 5]);
  r.camera.position.set(-1.2, 2.2, 7); r.camera.lookAt(-1.5, 1.2, -10);
  return done(r);
};

S.baptistery = (w, h) => {
  const r = setup(w, h, P.pale, { fog: [P.pale, 20, 90] });
  floor(r.scene, 0xeee6f4);
  // checker piazza
  for (let x = -8; x < 8; x++) for (let z = -14; z < 6; z++) if ((x + z) % 2 === 0) {
    const t = add(r.scene, new THREE.PlaneGeometry(1.5, 1.5), mat(P.lilac, { roughness: 0.9 }), [x * 1.5 + 0.75, 0.01, z * 1.5 + 0.75], [-Math.PI / 2, 0, 0]); t.castShadow = false;
  }
  const base = add(r.scene, new THREE.CylinderGeometry(4, 4, 5, 8), mat(0xf4eef8), [0, 2.5, -12], [0, Math.PI / 8, 0]);
  add(r.scene, new THREE.CylinderGeometry(3.6, 4.05, 2.2, 8), mat(P.lav), [0, 6.1, -12], [0, Math.PI / 8, 0]);
  add(r.scene, new THREE.ConeGeometry(3.7, 2.4, 8), mat(P.violet), [0, 8.4, -12], [0, Math.PI / 8, 0]);
  add(r.scene, new THREE.CylinderGeometry(0.45, 0.45, 1.2, 8), mat(0xf4eef8), [0, 10.0, -12]);
  add(r.scene, new THREE.ConeGeometry(0.55, 0.9, 8), mat(P.rose), [0, 11.0, -12]);
  // door + pilasters
  add(r.scene, rbox(1.4, 2.6, 0.3, 0.05), mat(P.deep), [0, 1.3, -8.35]);
  [-1, 1].forEach(s => add(r.scene, rbox(0.25, 5, 0.3, 0.04), mat(P.lilac), [s * 1.53, 2.5, -8.45]));
  r.camera.position.set(0, 1.6, 6); r.camera.lookAt(0, 4.2, -12);
  return done(r);
};

S.window = (w, h) => {
  const r = setup(w, h, P.pale, { fog: [P.pale, 10, 60] });
  floor(r.scene, 0xefe7f5); grid(r.scene, P.lav, 200, 100, 0.6);
  const cols = [P.lav, P.violet, P.rose];
  [[-2.5, -6], [1.8, -9], [-0.6, -14], [3.5, -18], [-4, -22]].forEach(([x, z], i) =>
    add(r.scene, rbox(1.6, 1.6, 1.6, 0.1), mat(cols[i % 3]), [x, 0.8, z], [0, 0.5 * i, 0]));
  const fm = mat(P.aub, { roughness: 0.4 });
  const W2 = 2.2, H2 = 1.6, t = 0.18, z = 2.2, cy = 1.6;
  add(r.scene, rbox(2 * W2 + 2 * t, t, 0.3, 0.04), fm, [0, cy + H2 + t / 2, z]);
  add(r.scene, rbox(2 * W2 + 2 * t, t, 0.3, 0.04), fm, [0, cy - H2 - t / 2, z]);
  add(r.scene, rbox(t, 2 * H2, 0.3, 0.04), fm, [W2 + t / 2, cy, z]);
  add(r.scene, rbox(t, 2 * H2, 0.3, 0.04), fm, [-W2 - t / 2, cy, z]);
  add(r.scene, rbox(0.06, 2 * H2, 0.12, 0.02), fm, [0, cy, z]);
  add(r.scene, rbox(2 * W2, 0.06, 0.12, 0.02), fm, [0, cy, z]);
  r.camera.position.set(0.8, 1.9, 7.2); r.camera.lookAt(0, 1.4, -6);
  return done(r);
};

S.elements = (w, h) => {
  const r = setup(w, h, P.pale, { fog: [P.pale, 15, 90] });
  floor(r.scene, 0xf1eaf6); grid(r.scene, P.lav, 300, 150, 0.7);
  add(r.scene, rbox(2, 2, 2, 0.1), mat(P.violet), [-2.6, 1, -4]);
  add(r.scene, new THREE.SphereGeometry(0.8, 64, 48), mat(P.rose), [2.4, 0.8, -7]);
  level(r.camera, 0, 1.6, 6);
  return done(r);
};

S.corridor = (w, h) => {
  const r = setup(w, h, P.pale, { fog: [P.pale, 12, 70], fov: 55 });
  floor(r.scene, 0xf1eaf6);
  for (let z = 4; z > -60; z -= 2) for (let x = -2; x < 2; x++) if (((z / 2) + x) % 2 === 0) {
    const t = add(r.scene, new THREE.PlaneGeometry(1, 2), mat(P.lilac, { roughness: 0.9 }), [x + 0.5, 0.01, z - 1], [-Math.PI / 2, 0, 0]); t.castShadow = false;
  }
  for (let i = 0; i < 18; i++) {
    const z = 2 - i * 3.5;
    [-1, 1].forEach(s => {
      add(r.scene, new THREE.CylinderGeometry(0.28, 0.32, 4, 32), mat(0xf7f2fa), [s * 2.4, 2, z]);
      add(r.scene, rbox(0.8, 0.25, 0.8, 0.04), mat(P.lav), [s * 2.4, 4.1, z]);
    });
    add(r.scene, rbox(5.6, 0.3, 0.5, 0.05), mat(i % 2 ? P.violet : P.rose), [0, 4.4, z]);
  }
  level(r.camera, 0, 1.7, 7);
  return done(r);
};

S.twopoint = (w, h) => {
  const r = setup(w, h, P.pale, { fog: [P.pale, 20, 90], fov: 50 });
  floor(r.scene, 0xf1eaf6);
  const g = new THREE.Group(); g.rotation.y = Math.PI / 4.6; g.position.set(0, 0, -6); r.scene.add(g);
  const b = new THREE.Mesh(rbox(5, 6, 5, 0.12), mat(P.lav)); b.position.y = 3; b.castShadow = b.receiveShadow = true; g.add(b);
  const wm = mat(P.deep, { roughness: 0.25, metalness: 0.2 });
  for (let row = 0; row < 4; row++) for (let c = 0; c < 3; c++) {
    const y = 1.1 + row * 1.35, o = -1.5 + c * 1.5;
    const w1 = new THREE.Mesh(rbox(0.8, 0.9, 0.08, 0.03), wm); w1.position.set(o, y, 2.52); g.add(w1);
    const w2 = new THREE.Mesh(rbox(0.08, 0.9, 0.8, 0.03), wm); w2.position.set(2.52, y, o); g.add(w2);
  }
  const roof = new THREE.Mesh(rbox(5.3, 0.3, 5.3, 0.08), mat(P.rose)); roof.position.y = 6.1; g.add(roof);
  add(r.scene, rbox(1.2, 1.2, 1.2, 0.1), mat(P.violet), [-4.2, 0.6, -2], [0, 0.6, 0]);
  add(r.scene, new THREE.SphereGeometry(0.6, 48, 32), mat(P.rose), [3.6, 0.6, -1.5]);
  level(r.camera, 0.2, 1.7, 8.5);
  r.camera.lookAt(0.2, 1.7, -100);
  return done(r);
};

S.threepoint = (w, h) => {
  const r = setup(w, h, 0xf1e6f3, { fog: [0xf1e6f3, 40, 160], fov: 75 });
  r.sun.position.set(-10, 40, 15);
  floor(r.scene, 0xe9dff0);
  const cols = [P.lav, P.lilac, P.violet, 0xf4eef8];
  [[-7, -6, 26], [7, -5, 22], [-4, -15, 32], [5, -16, 36], [0, -24, 30], [-12, -14, 18], [12, -13, 20]].forEach(([x, z, hh], i) => {
    add(r.scene, rbox(4, hh, 4, 0.15), mat(cols[i % 4]), [x, hh / 2, z]);
    for (let k = 1; k < hh / 4; k++) add(r.scene, rbox(4.1, 0.15, 4.1, 0.04), mat(i % 2 ? P.rose : P.deep), [x, k * 4, z]);
  });
  r.camera.position.set(0, 1.2, 9); r.camera.lookAt(0, 16, -18);
  return done(r);
};

S.heights = (w, h, camY) => {
  const r = setup(w, h, P.pale, { fog: [P.pale, 20, 90], fov: 60 });
  floor(r.scene, 0xf1eaf6); grid(r.scene, P.lav, 200, 100, 0.55);
  add(r.scene, new THREE.CylinderGeometry(2.6, 2.6, 0.3, 64), mat(P.lilac), [0, 0.15, 0]);
  add(r.scene, rbox(1.3, 1.3, 1.3, 0.08), mat(P.violet), [-0.9, 0.95, 0.2], [0, 0.6, 0]);
  add(r.scene, new THREE.SphereGeometry(0.6, 48, 32), mat(P.rose), [0.9, 0.9, 0.5]);
  add(r.scene, new THREE.ConeGeometry(0.55, 1.4, 48), mat(P.lav), [0.2, 1.0, -1.2]);
  level(r.camera, 0, camY, 8.5);
  return done(r);
};

S.mountains = (w, h) => {
  const sky = 0xf7dfe6;
  const r = setup(w, h, sky, { fog: [sky, 6, 95], shadows: false, env: false });
  const sunDisc = new THREE.Mesh(new THREE.CircleGeometry(9, 64), new THREE.MeshBasicMaterial({ color: 0xffffff, fog: false, transparent: true, opacity: 0.85 }));
  sunDisc.position.set(-14, 16, -120); r.scene.add(sunDisc);
  for (let i = 0; i < 7; i++) {
    const z = -6 - i * 13, sh = new THREE.Shape();
    const W = 160; sh.moveTo(-W / 2, -5);
    for (let k = 0; k <= 160; k++) {
      const x = -W / 2 + k * W / 160;
      const y = 3 + i * 1.6 + Math.sin(x * 0.11 + i * 1.7) * (2 + i * 0.6) + Math.sin(x * 0.37 + i) * 0.9 + Math.sin(x * 0.05 + i * 3) * (1.5 + i * 0.5);
      sh.lineTo(x, y);
    }
    sh.lineTo(W / 2, -5);
    const m = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshBasicMaterial({ color: 0x3a2752 }));
    m.position.z = z; r.scene.add(m);
  }
  r.camera.position.set(0, 4, 10); r.camera.lookAt(0, 5.5, -50);
  return done(r);
};

S.iso = (w, h) => {
  const r = setup(w, h, P.pale, {});
  const s = 7.2;
  r.camera = new THREE.OrthographicCamera(-s * w / h, s * w / h, s, -s, 0.1, 200);
  r.camera.position.set(20, 20, 20); r.camera.lookAt(0, 1.2, 0);
  const cols = [P.lav, P.violet, P.rose, P.lilac];
  const heights = [[3, 2, 1, 1], [2, 2, 1, 0], [1, 1, 0, 0], [1, 0, 0, 0]];
  heights.forEach((row, i) => row.forEach((hh, j) => {
    for (let k = 0; k < hh; k++) add(r.scene, rbox(1.9, 1.9, 1.9, 0.12), mat(cols[(i + j + k) % 4]), [(i - 1.5) * 2, 1 + k * 2, (j - 1.5) * 2]);
  }));
  return done(r);
};

S.lens = (w, h, wide) => {
  const r = setup(w, h, P.pale, { fog: [P.pale, 30, 140], fov: wide ? 80 : 15 });
  floor(r.scene, 0xf1eaf6); grid(r.scene, P.lav, 300, 150, 0.45);
  const fig = new THREE.Group(); r.scene.add(fig);
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.45, 1.0, 8, 32), mat(P.rose)); body.position.y = 0.95; body.castShadow = true; fig.add(body);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.32, 48, 32), mat(P.rose)); head.position.y = 2.1; head.castShadow = true; fig.add(head);
  const cols = [P.lav, P.violet, P.lilac];
  for (let i = 0; i < 7; i++) {
    const hh = 5 + (i % 3) * 2.5;
    add(r.scene, rbox(3, hh, 3, 0.1), mat(cols[i % 3]), [-10.5 + i * 3.5, hh / 2, -24]);
  }
  const d = wide ? 3.6 : 3.6 * Math.tan(THREE.MathUtils.degToRad(40)) / Math.tan(THREE.MathUtils.degToRad(7.5));
  r.camera.position.set(0, 1.5, d); r.camera.lookAt(0, 1.5, -100);
  return done(r);
};

S.frustum = (w, h) => {
  const r = setup(w, h, P.pale, { fog: [P.pale, 25, 90] });
  floor(r.scene, 0xf1eaf6); grid(r.scene, P.lav, 200, 100, 0.5);
  const camPos = new THREE.Vector3(-5, 2, 3);
  const cam = new THREE.Group(); cam.position.copy(camPos); r.scene.add(cam);
  const target = new THREE.Vector3(3, 1.2, -6);
  cam.lookAt(target);
  const bodyM = new THREE.Mesh(rbox(0.9, 0.65, 1.1, 0.08), mat(P.aub)); bodyM.position.z = 0.3; bodyM.castShadow = true; cam.add(bodyM);
  const lensM = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.28, 0.4, 32), mat(P.rose)); lensM.rotation.x = Math.PI / 2; lensM.position.z = -0.42; cam.add(lensM);
  // frustum
  const dir = target.clone().sub(camPos).normalize();
  const up = new THREE.Vector3(0, 1, 0); const right = dir.clone().cross(up).normalize(); const up2 = right.clone().cross(dir).normalize();
  const rect = (dist, hw, hh) => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => camPos.clone().add(dir.clone().multiplyScalar(dist)).add(right.clone().multiplyScalar(a * hw)).add(up2.clone().multiplyScalar(b * hh)));
  const near = rect(1.0, 0.45, 0.3), far = rect(14, 6.3, 4.2);
  const pts = [];
  for (let i = 0; i < 4; i++) { pts.push(camPos, far[i], near[i], near[(i + 1) % 4], far[i], far[(i + 1) % 4]); }
  const lg = new THREE.BufferGeometry().setFromPoints(pts);
  r.scene.add(new THREE.LineSegments(lg, new THREE.LineBasicMaterial({ color: P.rose })));
  const ng = new THREE.BufferGeometry().setFromPoints([near[0], near[1], near[2], near[0], near[2], near[3]]);
  r.scene.add(new THREE.Mesh(ng, new THREE.MeshBasicMaterial({ color: P.rose, transparent: true, opacity: 0.35, side: THREE.DoubleSide })));
  add(r.scene, rbox(1.4, 1.4, 1.4, 0.1), mat(P.violet), [0.5, 0.7, -3.5], [0, 0.5, 0]);
  add(r.scene, new THREE.SphereGeometry(0.8, 48, 32), mat(P.lav), [3.4, 0.8, -6.5]);
  add(r.scene, new THREE.ConeGeometry(0.7, 1.8, 48), mat(P.lilac), [5.5, 0.9, -9]);
  r.camera.position.set(5, 8, 13); r.camera.lookAt(-0.5, 0.8, -3.5);
  return done(r);
};

window.renderScene = (name, w, h, arg) => S[name](w, h, arg);
window.ready = true;
