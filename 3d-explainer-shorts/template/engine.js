// =====================================================================
//  AI WITH SHANE 3D EXPLAINER ENGINE  (Skill File Design by: AI WITH SHANE)
//  Bright "toy-realistic" 3D world + one continuous drone camera.
//  Your story file (story.js) imports this and only describes WHAT happens.
//  Everything is a pure function of time t (seconds) so frames render exactly.
// =====================================================================
import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
export { THREE };

const params = new URLSearchParams(location.search);
export const W = +(params.get('w') || 1080), H = +(params.get('h') || 1920);
export const CAPTURE = params.has('capture');

// ---------------- math helpers ----------------
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const smooth = (a, b, v) => { const x = clamp((v - a) / (b - a)); return x * x * (3 - 2 * x); };
export const ease = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
export const easeOutBack = (x) => { x = clamp(x); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
export const lerp = (a, b, k) => a + (b - a) * k;
export function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function hash2(i, j) { let h = Math.imul(i, 374761393) + Math.imul(j, 668265263) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16; return (h >>> 0) / 4294967295; }
export function vnoise(x, y) { const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j; const ux = fx * fx * (3 - 2 * fx), uy = fy * fy * (3 - 2 * fy); const a = hash2(i, j), b = hash2(i + 1, j), c = hash2(i, j + 1), d = hash2(i + 1, j + 1); return a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy; }
export function fbm(x, y, o = 5) { let v = 0, a = 0.5, f = 1; for (let i = 0; i < o; i++) { v += a * vnoise(x * f, y * f); f *= 2.03; a *= 0.5; } return v; }
export function ridged(x, y, o = 4) { let v = 0, a = 0.5, f = 1; for (let i = 0; i < o; i++) { v += a * (1 - Math.abs(2 * vnoise(x * f, y * f) - 1)); f *= 2.1; a *= 0.5; } return v; }
export const C = (hex) => new THREE.Color(hex);
/** 0 before t0, pops to 1 with a small overshoot over `dur` seconds (the style's "grow in"). */
export const popIn = (t, t0, dur = 0.4) => t < t0 ? 0 : easeOutBack((t - t0) / dur);
/** 1 before t0, shrinks to 0 over `dur` (the style's "shrink away"). */
export const popOut = (t, t0, dur = 0.35) => 1 - ease((t - t0) / dur);

// ---------------- renderer / scene / camera / light ----------------
export const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

export const out = document.getElementById('out');
out.width = W; out.height = H;
export const ctx = out.getContext('2d');

export const scene = new THREE.Scene();
const HORIZON = C('#a8d8fa'), ZENITH = C('#1462d6');
scene.fog = new THREE.Fog(HORIZON, 420, 1500);
export const camera = new THREE.PerspectiveCamera(62, W / H, 0.5, 4000);

export const sun = new THREE.DirectionalLight(C('#fff6e6'), 2.7);
sun.position.set(-120, 170, 95);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -170, right: 170, top: 170, bottom: -170, near: 1, far: 700 });
sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.06;
scene.add(sun, sun.target);
export const hemi = new THREE.HemisphereLight(C('#bfe0ff'), C('#6f8a3c'), 1.15);
scene.add(hemi);
export const SUN_DIR = sun.position.clone().normalize();

// ---------------- sky ----------------
const sky = new THREE.Mesh(new THREE.SphereGeometry(2500, 32, 16), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: { uH: { value: HORIZON }, uZ: { value: ZENITH }, uSun: { value: SUN_DIR } },
  vertexShader: `varying vec3 vD; void main(){ vD = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
  fragmentShader: `uniform vec3 uH; uniform vec3 uZ; uniform vec3 uSun; varying vec3 vD;
    void main(){ float h = clamp(vD.y,0.0,1.0); vec3 c = mix(uH, uZ, pow(h,0.5));
      c += vec3(1.0,0.95,0.85)*pow(max(dot(normalize(vD),uSun),0.0),64.0)*0.35;
      gl_FragColor = vec4(c,1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
}));
scene.add(sky);

/** Optional night/sunset mood. mood: 'day' (default) | 'sunset' | 'night'. Keep everything clearly visible. */
export function setMood(mood) {
  if (mood === 'sunset') { HORIZON.set('#ffc890'); ZENITH.set('#3b5fb8'); sun.color.set('#ffd2a0'); sun.intensity = 2.2; hemi.intensity = 1.0; }
  if (mood === 'night') { HORIZON.set('#2b3f73'); ZENITH.set('#0b1433'); sun.color.set('#c9d8ff'); sun.intensity = 1.5; hemi.color.set('#8fa8e8'); hemi.intensity = 1.1; }
  scene.fog.color.copy(HORIZON);
}

// ---------------- terrain ----------------
/**
 * Default world: a river/strait running along Z, land + hills on both sides (|x| > shoreX),
 * a big green mountain behind, distant hills with a gap of open water on the horizon.
 * opts: { shoreX: 86, road: true (flat corridor along x at z≈0 for a road/bridge), roadY: 8.6,
 *         mountains: [[x, z, height, radiusX, radiusZ], ...] }
 */
export function riverValley(opts = {}) {
  const shore = opts.shoreX ?? 86, road = opts.road ?? true, roadY = opts.roadY ?? 8.6;
  const mountains = opts.mountains ?? [[-235, -170, 135, 95, 115], [270, -270, 90, 115, 125], [190, 60, 60, 70, 90]];
  return (x, z) => {
    const ax = Math.abs(x);
    const shoreX = shore + 22 * (fbm(z * 0.006 + 3.1, 1.7 + Math.sign(x), 3) - 0.5);
    const land = smooth(shoreX - 10, shoreX + 8, ax);
    let h = -8 + land * 9.8;
    h += land * smooth(shore + 19, shore + 124, ax) * fbm(x * 0.010, z * 0.010, 5) * 75;
    const detail = 0.78 + 0.45 * ridged(x * 0.035, z * 0.035);
    h += land * smooth(shore + 14, shore + 104, ax) * ridged(x * 0.02 + 4, z * 0.02) * 22;
    for (const [mx, mz, mh, rx, rz] of mountains) h += land * mh * detail * Math.exp(-(((x - mx) / rx) ** 2 + ((z - mz) / rz) ** 2));
    if (road) { const corr = 1 - smooth(12, 34, Math.abs(z)); if (ax > shore - 6) h = lerp(h, Math.min(h, roadY), corr); }
    const far = smooth(-420, -560, z) * smooth(50, 190, Math.abs(x - 30));
    h = Math.max(h, -8 + far * (14 + 70 * fbm(x * 0.006 + 9, z * 0.006, 4)));
    return h;
  };
}
/** A world that is all land (no river): gentle meadow with hills around the edges. */
export function meadow(opts = {}) {
  const base = opts.baseY ?? 3, flatR = opts.flatRadius ?? 120;
  const mountains = opts.mountains ?? [[-235, -220, 140, 100, 120], [260, -300, 100, 120, 130]];
  return (x, z) => {
    const r = Math.hypot(x, z);
    let h = base + smooth(flatR, flatR + 180, r) * (fbm(x * 0.01, z * 0.01) * 70 + ridged(x * 0.02, z * 0.02) * 20);
    const detail = 0.78 + 0.45 * ridged(x * 0.035, z * 0.035);
    for (const [mx, mz, mh, rx, rz] of mountains) h += mh * detail * Math.exp(-(((x - mx) / rx) ** 2 + ((z - mz) / rz) ** 2));
    return h;
  };
}
/** Open sea with islands: land only where islands are. islands: [[x, z, radius, height]] */
export function seaIslands(opts = {}) {
  const islands = opts.islands ?? [[-200, -250, 120, 120], [240, -330, 140, 90]];
  return (x, z) => {
    let h = -10;
    for (const [ix, iz, rad, ih] of islands) { const d = Math.hypot(x - ix, z - iz) / rad; const k = smooth(1.1, 0.6, d); h = Math.max(h, -10 + k * (11 + ih * smooth(0.95, 0.0, d) * (0.75 + 0.5 * ridged(x * 0.03, z * 0.03)))); }
    return h;
  };
}

let terrainFn = null;
export const terrainHeight = (x, z) => terrainFn ? terrainFn(x, z) : 0;
function buildTerrain(fn) {
  terrainFn = fn;
  const SX = 1600, SZ = 1500, NX = 300, NZ = 280;
  const g = new THREE.PlaneGeometry(SX, SZ, NX, NZ); g.rotateX(-Math.PI / 2); g.translate(0, 0, -300);
  const pos = g.attributes.position, col = new Float32Array(pos.count * 3);
  const g1 = C('#4f9a1f'), g2 = C('#82c234'), bare = C('#bdb58c'), sand = C('#d9cc9c'), tmp = new THREE.Color();
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i), h = fn(x, z);
    pos.setY(i, h);
    tmp.copy(g1).lerp(g2, fbm(x * 0.03 + 7, z * 0.03, 3));
    tmp.lerp(bare, smooth(0.56, 0.74, fbm(x * 0.045, z * 0.045 + 4, 4)) * smooth(4, 25, h) * 0.85);
    tmp.lerp(sand, 1 - smooth(0.5, 2.2, h));
    col.set([tmp.r, tmp.g, tmp.b], i * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.computeVertexNormals();
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const c2 = cv.getContext('2d');
  c2.fillStyle = '#e8e8e8'; c2.fillRect(0, 0, 256, 256); const r = rng(7);
  for (let i = 0; i < 9000; i++) { const v = 170 + r() * 85 | 0; c2.fillStyle = `rgb(${v},${v + 8},${v - 10})`; c2.fillRect(r() * 256, r() * 256, 1 + r() * 2, 1 + r() * 2); }
  const tex = new THREE.CanvasTexture(cv); tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(220, 210); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, map: tex, roughness: 0.95, metalness: 0 }));
  m.receiveShadow = true;
  scene.add(m);
  return m;
}

// ---------------- water (reflective, white foam streaks) ----------------
const WaterShader = {
  uniforms: {
    color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null },
    uTime: { value: 0 }, uSun: { value: SUN_DIR }, uHorizon: { value: HORIZON },
    uShal: { value: C('#1a9bf0') }, uDeep: { value: C('#0656c6') },
    uFoam: { value: 0 }, uFoamC: { value: new THREE.Vector2(0, 0) },
  },
  vertexShader: `uniform mat4 textureMatrix; varying vec4 vUv; varying vec3 vW;
    void main(){ vUv = textureMatrix*vec4(position,1.0); vec4 wp = modelMatrix*vec4(position,1.0); vW = wp.xyz; gl_Position = projectionMatrix*viewMatrix*wp; }`,
  fragmentShader: `uniform vec3 color; uniform sampler2D tDiffuse; uniform float uTime; uniform vec3 uSun; uniform vec3 uHorizon;
    uniform vec3 uShal; uniform vec3 uDeep; uniform float uFoam; uniform vec2 uFoamC; varying vec4 vUv; varying vec3 vW;
    float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
    float noise(vec2 p){ vec2 i=floor(p), f=fract(p); vec2 u=f*f*(3.0-2.0*f);
      return mix(mix(hash(i),hash(i+vec2(1,0)),u.x), mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),u.x),u.y); }
    float fbm(vec2 p){ float v=0.0, a=0.5; for(int i=0;i<5;i++){ v+=a*noise(p); p*=2.03; a*=0.5; } return v; }
    void main(){
      vec2 p = vW.xz; float t = uTime;
      float n1 = fbm(p*0.055 + vec2(0.0, t*0.07));
      float n2 = fbm(p*0.12 + vec2(5.0, t*0.11));
      vec2 d = vec2(n1-0.5, n2-0.5);
      vec3 V = normalize(cameraPosition - vW);
      float fres = pow(1.0 - clamp(V.y,0.0,1.0), 4.0);
      vec4 uv = vUv; uv.xy += d*0.05*uv.w;
      vec3 refl = texture2DProj(tDiffuse, uv).rgb;
      vec3 base = mix(uShal, uDeep, 0.25 + 0.5*smoothstep(0.30,0.75,n1));
      vec3 col = mix(base, refl, 0.16 + 0.55*fres);
      // wispy white streaks stretched along the current
      vec2 q = vec2(p.x*0.075 + p.y*0.028, p.y*0.020) + vec2(n2*0.9, t*0.09);
      float r = abs(fbm(q*3.0) - 0.5);
      float streak = smoothstep(0.026, 0.0, r) * smoothstep(0.55, 0.72, fbm(p*0.018 + vec2(3.0, t*0.02)));
      float fine = smoothstep(0.78, 0.92, noise(p*vec2(0.9,0.28) + vec2(0.0, t*0.9)));
      float cd = length(cameraPosition.xz - p);
      float foam = clamp(streak*0.9 + fine*0.06, 0.0, 1.0) * (1.0 - smoothstep(160.0, 520.0, cd)) * smoothstep(12.0, 45.0, cd);
      vec2 fc = p - uFoamC; fc.y *= 2.2;
      foam = max(foam, uFoam * exp(-dot(fc,fc)/1100.0) * smoothstep(0.30, 0.58, fbm(p*0.22 + vec2(t*0.6))));
      col = mix(col, vec3(0.93,0.96,1.0), foam);
      vec3 N = normalize(vec3(d.x*0.7, 1.0, d.y*0.7));
      col += vec3(1.0,0.95,0.85) * pow(max(dot(N, normalize(uSun + V)),0.0), 140.0) * 1.6;
      col = mix(col, uHorizon, smoothstep(300.0, 1400.0, cd));
      gl_FragColor = vec4(col,1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
};

export let water = null;
/**
 * Build the world. Call once at the top of story.js.
 * opts: { terrain: riverValley({...}) | meadow() | seaIslands() | (x,z)=>height, water: true, waterLevel: 0, mood: 'day' }
 */
export function buildWorld(opts = {}) {
  if (opts.mood) setMood(opts.mood);
  const terrain = buildTerrain(opts.terrain || riverValley());
  if (opts.water !== false) {
    water = new Reflector(new THREE.PlaneGeometry(4000, 4000), {
      textureWidth: Math.round(W * 0.5), textureHeight: Math.round(H * 0.5), clipBias: 0.003, shader: WaterShader, color: 0xffffff,
    });
    water.rotation.x = -Math.PI / 2;
    water.position.y = opts.waterLevel ?? 0;
    scene.add(water);
  }
  return { terrain, water };
}
/** White churning foam patch on the water (splashes, sinking objects). amount 0..1 */
export function setFoam(x, z, amount) { if (!water) return; water.material.uniforms.uFoam.value = amount; water.material.uniforms.uFoamC.value.set(x, z); }

// ---------------- materials ----------------
export const MAT = {
  concrete: new THREE.MeshStandardMaterial({ color: C('#eef0f1'), roughness: 0.55, metalness: 0.02 }),
  steel: new THREE.MeshStandardMaterial({ color: C('#dfe3e7'), roughness: 0.45, metalness: 0.25 }),
  glass: new THREE.MeshStandardMaterial({ color: C('#25313d'), roughness: 0.2, metalness: 0.4 }),
  wood: new THREE.MeshStandardMaterial({ color: C('#9a6a3e'), roughness: 0.8 }),
  stone: new THREE.MeshStandardMaterial({ color: C('#cfc7b8'), roughness: 0.9 }),
  roof: new THREE.MeshStandardMaterial({ color: C('#b5483a'), roughness: 0.7 }),
  /** any flat colour, e.g. MAT.color('#ffcc00') — use one material per object you want to flash */
  color: (hex, o = {}) => new THREE.MeshStandardMaterial({ color: C(hex), roughness: o.roughness ?? 0.6, metalness: o.metalness ?? 0.05, side: o.side ?? THREE.FrontSide }),
  /** vertex-coloured material for strip geometry */
  vertex: () => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.6, metalness: 0.1, side: THREE.DoubleSide }),
};
export function shadowed(m) { m.castShadow = true; m.receiveShadow = true; m.traverse?.(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return m; }
/** quick box/cylinder helpers: add(box(w,h,d,mat), x,y,z) — y is the CENTER height */
export const box = (w, h, d, mat = MAT.concrete) => shadowed(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat));
export const cyl = (rTop, rBot, h, mat = MAT.concrete, seg = 20) => shadowed(new THREE.Mesh(new THREE.CylinderGeometry(rTop, rBot, h, seg), mat));
export function add(obj, x = 0, y = 0, z = 0) { obj.position.set(x, y, z); scene.add(obj); return obj; }

// ---------------- geometry helpers ----------------
export const unitBox = new THREE.BoxGeometry(1, 1, 1);
export const HIDE = new THREE.Matrix4().makeScale(0, 0, 0);
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _v = new THREE.Vector3(), _s = new THREE.Vector3(), X1 = new THREE.Vector3(1, 0, 0);
/** Matrix for a thin beam from p0 to p1 (for InstancedMesh). grow 0..1 extends it from p0. Returns a NEW Matrix4. */
export function beam(p0, p1, thick, grow = 1) {
  if (grow <= 0) return HIDE.clone();
  _v.subVectors(p1, p0); const len = _v.length(); _v.normalize();
  _q.setFromUnitVectors(X1, _v);
  const mid = p0.clone().addScaledVector(_v, len * grow * 0.5);
  return _m.compose(mid, _q, _s.set(Math.max(1e-4, len * grow), thick, thick)).clone();
}
/** Many beams in one draw call. list: [[p0, p1, thickness, appearTime?], ...]. update(t, growFn(item,i)->0..1) */
export function beams(list, mat = MAT.steel) {
  const mesh = shadowed(new THREE.InstancedMesh(unitBox, mat, list.length)); scene.add(mesh);
  return { mesh, list, update(growFn) { list.forEach((b, i) => mesh.setMatrixAt(i, beam(b[0], b[1], b[2], growFn(b, i)))); mesh.instanceMatrix.needsUpdate = true; } };
}
/**
 * Extrude a cross-section along X (roads, decks, walls, canals...). strips: [{a:[y,z], b:[y,z], c:'#hex'}].
 * Stores the undeformed position in attribute 'base' so you can bend/twist it every frame with deformStrip().
 */
export function makeStripGeo(x0, x1, segs, strips, baseY = 0) {
  const P = [], B = [], Cc = [], I = [];
  for (const st of strips) {
    const base = P.length / 3, col = C(st.c);
    for (let i = 0; i <= segs; i++) {
      const x = lerp(x0, x1, i / segs);
      for (const [y, z] of [st.a, st.b]) { P.push(x, y + baseY, z); B.push(x, y, z); Cc.push(col.r, col.g, col.b); }
      if (i < segs) { const a = base + i * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('base', new THREE.Float32BufferAttribute(B, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(Cc, 3));
  g.setIndex(I); g.computeVertexNormals();
  return g;
}
/** fn(x, localY, localZ, outVec3) must write the world position into outVec3. */
export function deformStrip(mesh, fn) {
  const g = mesh.geometry, P = g.attributes.position, B = g.attributes.base, v = new THREE.Vector3();
  for (let i = 0; i < P.count; i++) { fn(B.getX(i), B.getY(i), B.getZ(i), v); P.setXYZ(i, v.x, v.y, v.z); }
  P.needsUpdate = true; g.computeVertexNormals();
}
/** Clip a material so only the part within `uniform.value` units of any centre X is drawn (grow-from-points effect). */
export function growClipX(mat, centers) {
  const u = { value: -1 };
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uGrow = u;
    const cond = centers.map(c => `abs(vWX-(${c.toFixed(2)}))`).reduce((a, b) => `min(${a},${b})`);
    sh.vertexShader = 'varying float vWX;\n' + sh.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n vWX = (modelMatrix*vec4(transformed,1.0)).x;');
    sh.fragmentShader = 'varying float vWX;\nuniform float uGrow;\n' + sh.fragmentShader.replace('void main() {', `void main() {\n if (${cond} > uGrow) discard;`);
  };
  return u;
}

// ---------------- the style's colour flash ----------------
export const RED = C('#ff2a1a'), ORANGE = C('#ff8a00'), YELLOW = C('#ffd400'), PINK = C('#ff3fa4'), GREEN = C('#2ee05a'), BLUE = C('#2a7bff');
const BLACK = new THREE.Color(0, 0, 0);
/**
 * Solid colour flash (~0.28 s) that says "look at this". Call every frame.
 * flashes: [[t0, colour, dur?], ...]; baseHex = the material's normal colour.
 */
export function flash(mat, t, flashes, baseHex = '#ffffff') {
  mat.emissive.copy(BLACK); mat.color.set(baseHex);
  for (const [t0, col, dur = 0.28] of flashes) if (t >= t0 && t < t0 + dur) { mat.emissive.copy(col); mat.emissiveIntensity = 0.9; mat.color.copy(col); return true; }
  return false;
}

// ---------------- props ----------------
const CAR_COLS = ['#d93a2b', '#2f6fd6', '#f4f4f4', '#222428', '#f2b821', '#3aa25a', '#e8e8e8', '#8a1f1f'];
/**
 * Little cars driving along X on a road/deck. opts: { count, lanes:[z...], xMin, xMax, y:(x,t)=>roadTopY, seed }
 * update(t, scale 0..1) — scale 0 hides them (use popIn/popOut).
 */
export function cars(opts = {}) {
  const r = rng(opts.seed ?? 42), list = [];
  const body = new THREE.BoxGeometry(3.2, 0.95, 1.65), cab = new THREE.BoxGeometry(1.7, 0.7, 1.45);
  const lanes = opts.lanes ?? [2.7, -2.7], xMin = opts.xMin ?? -170, xMax = opts.xMax ?? 170, span = xMax - xMin;
  for (let i = 0; i < (opts.count ?? 24); i++) {
    const g = new THREE.Group(); const col = MAT.color(CAR_COLS[i % CAR_COLS.length], { roughness: 0.35, metalness: 0.3 });
    const b = shadowed(new THREE.Mesh(body, col)); b.position.y = 0.55; const c = shadowed(new THREE.Mesh(cab, MAT.glass)); c.position.set(-0.2, 1.35, 0);
    g.add(b, c); scene.add(g);
    const lane = lanes[i % lanes.length];
    list.push({ g, dir: lane > 0 ? 1 : -1, z: lane, x0: r() * span, sp: 9 + r() * 4 });
  }
  const yFn = opts.y ?? (() => 10);
  return {
    list, update(t, scale = 1) {
      for (const c of list) {
        c.g.visible = scale > 0.01; if (!c.g.visible) continue;
        const x = ((c.x0 + c.dir * c.sp * t) % span + span) % span + xMin;
        c.g.position.set(x, yFn(x, t), c.z); c.g.rotation.y = c.dir > 0 ? 0 : Math.PI; c.g.scale.setScalar(Math.max(0.001, scale));
      }
    },
  };
}
/** Small steamboat (brown hull, white cabin, yellow funnel). Length ≈ 14 along +X. */
export function makeBoat(opts = {}) {
  const g = new THREE.Group();
  const hullMat = MAT.color(opts.hull ?? '#8b5a2b'), white = MAT.color('#f4f4f2'), funnel = MAT.color(opts.funnel ?? '#f2b821');
  const hullShape = new THREE.Shape(); hullShape.moveTo(-7, 0); hullShape.lineTo(5, 0); hullShape.quadraticCurveTo(8, 0, 9, 1.6); hullShape.lineTo(-7.5, 1.6); hullShape.closePath();
  const hull = new THREE.Mesh(new THREE.ExtrudeGeometry(hullShape, { depth: 4, bevelEnabled: false }), hullMat); hull.position.set(0, -0.6, -2); g.add(hull);
  const deck = new THREE.Mesh(new THREE.BoxGeometry(15, 0.3, 4), white); deck.position.set(0.5, 1.1, 0); g.add(deck);
  const cabin = new THREE.Mesh(new THREE.BoxGeometry(6, 2, 3), white); cabin.position.set(-1, 2.2, 0); g.add(cabin);
  const fun = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.6, 3, 14), funnel); fun.position.set(0.5, 4.5, 0); g.add(fun);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.5, 14), MAT.color('#222')); band.position.set(0.5, 5.8, 0); g.add(band);
  shadowed(g); scene.add(g);
  return g;
}
/** Simple tree (trunk + 2 cone layers). */
export function makeTree(scale = 1, leaf = '#3f8f2a') {
  const g = new THREE.Group(); const t = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.35, 2, 8), MAT.wood); t.position.y = 1; g.add(t);
  const lm = MAT.color(leaf, { roughness: 0.9 });
  for (const [y, r, h] of [[2.6, 1.6, 2.6], [3.8, 1.1, 2.0]]) { const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 10), lm); c.position.y = y; g.add(c); }
  g.scale.setScalar(scale); shadowed(g); scene.add(g); return g;
}
/** Simple house (box + pitched roof). */
export function makeHouse(w = 6, h = 4, d = 5, wall = '#f3ead8', roof = '#b5483a') {
  const g = new THREE.Group(); const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), MAT.color(wall)); b.position.y = h / 2; g.add(b);
  const sh = new THREE.Shape(); sh.moveTo(-d / 2 - 0.3, 0); sh.lineTo(d / 2 + 0.3, 0); sh.lineTo(0, d * 0.45); sh.closePath();
  const r = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: w + 0.4, bevelEnabled: false }), MAT.color(roof)); r.rotation.y = Math.PI / 2; r.position.set(-(w + 0.4) / 2, h, 0); g.add(r);
  shadowed(g); scene.add(g); return g;
}

// ---------------- wind streaks ----------------
const gradCv = document.createElement('canvas'); gradCv.width = 128; gradCv.height = 4;
{ const c2 = gradCv.getContext('2d'); const gr = c2.createLinearGradient(0, 0, 128, 0); gr.addColorStop(0, '#000'); gr.addColorStop(0.3, '#fff'); gr.addColorStop(0.75, '#fff'); gr.addColorStop(1, '#000'); c2.fillStyle = gr; c2.fillRect(0, 0, 128, 4); }
const gradTex = new THREE.CanvasTexture(gradCv);
/**
 * White wind/flow streaks travelling along +Z. opts: { count, xMin, xMax, yMin, yMax, zMin, zMax, speed }
 * update(t, level 0..1, bendFn?(x, y, z, t) -> new y)  — bendFn lets streaks flow over/under an obstacle.
 */
export function windStreaks(opts = {}) {
  const r = rng(opts.seed ?? 9), SEG = 28, list = [];
  const zMin = opts.zMin ?? -70, zMax = opts.zMax ?? 50, spd = opts.speed ?? 36, span = zMax - zMin;
  for (let i = 0; i < (opts.count ?? 48); i++) {
    const g = new THREE.BufferGeometry(); const P = new Float32Array((SEG + 1) * 6), U = [], I = [];
    for (let k = 0; k <= SEG; k++) { U.push(k / SEG, 0, k / SEG, 1); if (k < SEG) { const a = k * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
    const mat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, alphaMap: gradTex, depthWrite: false, side: THREE.DoubleSide, fog: false });
    const m = new THREE.Mesh(g, mat); m.frustumCulled = false; scene.add(m);
    list.push({ m, x: lerp(opts.xMin ?? -70, opts.xMax ?? 70, r()), y: lerp(opts.yMin ?? 3, opts.yMax ?? 20, r()), o: r(), len: 18 + r() * 12, w: 0.38 + r() * 0.3 });
  }
  return {
    update(t, level, bendFn) {
      for (const s of list) {
        s.m.visible = level > 0.001; if (!s.m.visible) continue;
        const zc = zMin + (((t * spd) / span + s.o) % 1) * span, P = s.m.geometry.attributes.position;
        for (let k = 0; k <= SEG; k++) {
          const z = zc - s.len / 2 + (k / SEG) * s.len; let y = bendFn ? bendFn(s.x, s.y, z, t) : s.y;
          y += Math.sin(z * 0.35 + s.o * 20 + t * 2) * 0.25;
          P.setXYZ(k * 2, s.x, y - s.w / 2, z); P.setXYZ(k * 2 + 1, s.x, y + s.w / 2, z);
        }
        P.needsUpdate = true;
        const mid = (zMin + zMax) / 2, half = span / 2;
        s.m.material.opacity = 0.62 * level * (1 - smooth(half * 0.65, half * 0.9, Math.abs(zc - mid)));
      }
    },
  };
}

// ---------------- splash particles ----------------
const dotCv = document.createElement('canvas'); dotCv.width = dotCv.height = 64;
{ const c2 = dotCv.getContext('2d'); const gr = c2.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.8)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); c2.fillStyle = gr; c2.fillRect(0, 0, 64, 64); }
const dotTex = new THREE.CanvasTexture(dotCv);
/**
 * White water splash / dust bursts. bursts: [{ t, x0, x1, z0?, z1?, y?, n, up?, color? }]
 * call update(t) every frame.
 */
export function splashes(bursts, opts = {}) {
  const r = rng(opts.seed ?? 5), parts = [];
  for (const b of bursts) for (let i = 0; i < b.n; i++) parts.push({ t0: b.t + r() * 0.15, x: lerp(b.x0, b.x1, r()), y0: b.y ?? 0, z: lerp(b.z0 ?? -6, b.z1 ?? 6, r()), vx: -3 + r() * 6, vy: (b.up ?? 1) * (7 + r() * 13), vz: -5 + r() * 10, life: 1.2 + r() * 0.8 });
  const N = parts.length, pos = new Float32Array(N * 3), g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(g, new THREE.PointsMaterial({ size: opts.size ?? 1.6, map: dotTex, transparent: true, depthWrite: false, color: opts.color ?? 0xffffff }));
  pts.frustumCulled = false; scene.add(pts);
  return {
    update(t) {
      for (let i = 0; i < N; i++) {
        const p = parts[i], dt = t - p.t0; let x = 0, y = -200, z = 0;
        if (dt > 0 && dt < p.life) { x = p.x + p.vx * dt; z = p.z + p.vz * dt; y = p.y0 + p.vy * dt - 12.5 * dt * dt; if (y < p.y0 - 0.5) y = -200; }
        pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z;
      }
      g.attributes.position.needsUpdate = true;
    },
  };
}

// ---------------- the continuous drone camera ----------------
/** position on a circle around the origin: distance D, angle deg (0 = +Z front, +90 = -X side), height y */
export const pol = (D, deg, y, cx = 0, cz = 0) => [cx - D * Math.sin(deg * Math.PI / 180), y, cz + D * Math.cos(deg * Math.PI / 180)];
let KF = [[0, [0, 30, 120], [0, 10, 0]]], tang = [];
/** keyframes: [[time, [camX,camY,camZ], [lookX,lookY,lookZ]], ...] — smooth Hermite path, never stops, never cuts. */
export function cameraPath(kf) {
  KF = kf;
  tang = KF.map((k, i) => [1, 2].map(j => {
    if (i === 0 || i === KF.length - 1) return [0, 0, 0];
    const a = KF[i - 1], b = KF[i + 1];
    return [0, 1, 2].map(c => (b[j][c] - a[j][c]) / (b[0] - a[0]));
  }));
}
export function camAt(t) {
  if (KF.length < 2) return [KF[0][1], KF[0][2]];
  t = clamp(t, KF[0][0], KF[KF.length - 1][0]);
  let i = 0; while (i < KF.length - 2 && t > KF[i + 1][0]) i++;
  const a = KF[i], b = KF[i + 1], h = b[0] - a[0], s = (t - a[0]) / h;
  const h00 = 2 * s ** 3 - 3 * s ** 2 + 1, h10 = s ** 3 - 2 * s ** 2 + s, h01 = -2 * s ** 3 + 3 * s ** 2, h11 = s ** 3 - s ** 2;
  return [1, 2].map((j, jj) => [0, 1, 2].map(c => h00 * a[j][c] + h10 * h * tang[i][jj][c] + h01 * b[j][c] + h11 * h * tang[i + 1][jj][c]));
}

// ---------------- 2D overlay: red arrow + white flash ----------------
/** Red pointer arrow sliding along a 3D path. pathFn(k 0..1) -> THREE.Vector3. Visible from tIn to tOut. */
export function drawArrow(t, pathFn, tIn, tOut, size = 1.5, color = '#ff1e1e') {
  if (t < tIn || t > tOut) return;
  const k = (t - tIn) / (tOut - tIn);
  const a = pathFn(ease(k)).project(camera), b = pathFn(Math.min(1, ease(Math.min(1, k + 0.02)) + 0.001)).project(camera);
  const pa = [(a.x + 1) / 2 * W, (1 - a.y) / 2 * H], pb = [(b.x + 1) / 2 * W, (1 - b.y) / 2 * H];
  const ang = Math.atan2(pb[1] - pa[1], pb[0] - pa[0]);
  const S = size * W / 1080;
  ctx.save(); ctx.globalAlpha = smooth(0, 0.08, k) * (1 - smooth(0.85, 1, k)); ctx.translate(pa[0], pa[1]); ctx.rotate(ang); ctx.scale(S, S);
  ctx.shadowColor = 'rgba(0,0,0,0.35)'; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4; ctx.fillStyle = color;
  ctx.beginPath(); ctx.moveTo(-46, -9); ctx.lineTo(8, -9); ctx.lineTo(8, -24); ctx.lineTo(46, 0); ctx.lineTo(8, 24); ctx.lineTo(8, 9); ctx.lineTo(-46, 9); ctx.closePath(); ctx.fill();
  ctx.restore();
}
/** Quick white flash over the frame (rewind / impact). */
export function whiteFlash(t, t0, dur = 0.35, peak = 0.6) {
  if (t <= t0 || t >= t0 + dur) return;
  ctx.fillStyle = `rgba(255,255,255,${Math.sin(((t - t0) / dur) * Math.PI) * peak})`; ctx.fillRect(0, 0, W, H);
}

// ---------------- start: capture API + live preview ----------------
/**
 * start({ duration, update(t), overlay(t)?, sfx: [...] })
 * sfx cues are mixed under audio/voiceover.mp3 by render.js. Cue types:
 *  {type:'wind', from, to, level}  {type:'groan', from, to}  {type:'rumble', at, dur}  {type:'crack', at}
 *  {type:'thump', at}  {type:'splash', at}  {type:'whoosh', at}  {type:'ding', at}  {type:'clank', from, to}
 */
export function start({ duration, update, overlay, sfx = [] }) {
  const frame = (t) => {
    update(t);
    const [cp, ct] = camAt(t); camera.position.set(...cp); camera.lookAt(...ct);
    sky.position.copy(camera.position);
    if (water) water.material.uniforms.uTime.value = t;
    renderer.render(scene, camera);
    ctx.drawImage(renderer.domElement, 0, 0, W, H);
    if (overlay) overlay(t);
  };
  window.renderAt = (t, q = 0.93) => { frame(t); return out.toDataURL('image/jpeg', q); };
  window.DURATION = duration; window.SFX = sfx; window.sceneReady = true;
  if (!CAPTURE) {
    const audio = new Audio('./audio/final_audio.m4a'); const vo = new Audio('./audio/voiceover.mp3');
    let st = null, a = null; frame(0);
    out.addEventListener('click', () => { a = audio; a.currentTime = 0; a.play().catch(() => { a = vo; a.currentTime = 0; a.play().catch(() => {}); }); st = performance.now(); });
    const loop = () => { if (st !== null) { const t = a && !a.paused ? a.currentTime : (performance.now() - st) / 1000; frame(Math.min(t, duration)); } requestAnimationFrame(loop); };
    loop();
  }
}
