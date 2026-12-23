// =====================================================================
//  STORY FILE — EXAMPLE: "Why the Tacoma Narrows Bridge Tore Itself Apart"  (31.4 s)
//  Skill File Design by: AI WITH SHANE
//  Replace this file for every new story. Keep the same structure:
//    1) DURATION + T timeline (seconds from the voice-over)   2) buildWorld()
//    3) build the objects                                     4) cameraPath()
//    5) update(t) — what every object does at time t          6) overlay + sfx, then start()
// =====================================================================
import {
  THREE, C, clamp, smooth, ease, easeOutBack, lerp, popIn, rng,
  scene, buildWorld, riverValley, setFoam, MAT, shadowed, box, cyl, add, beam, HIDE, unitBox,
  makeStripGeo, deformStrip, growClipX, flash, RED, ORANGE,
  cars, windStreaks, splashes, cameraPath, pol, drawArrow, whiteFlash, start,
} from './engine.js';

// 1) TIMELINE — every number comes from the pauses in audio/voiceover.mp3
const DURATION = 31.4;
const T = {
  HOOK_END: 5.1, REWIND_END: 5.8,          // "In 1940, this bridge tore itself apart… and the wind wasn't even strong."
  DECK_FLASH: 9.0, WALL_FLASH: 10.75,       // "...had a solid steel deck." / "That solid deck blocked the wind like a wall."
  RIPPLE: 13.8, TWIST: 16.4,               // "made it ripple…" / "then twist."
  SNAP: 20.1,                              // "the middle snapped and fell into the water."
  OLD_SINK: 22.0, DECK_GROW: 22.6, TRUSS_GROW: 23.3, TRUSS_FLASH: 24.95, // "So engineers rebuilt it with a deep, open steel truss..."
  CARS_BACK: 25.8, ARROW_IN: 27.3, ARROW_OUT: 30.4, // "Now the wind passes straight through… and the bridge stands still."
};

// 2) WORLD — river along Z, land and hills on both sides, road corridor at z≈0
buildWorld({ terrain: riverValley({ shoreX: 86 }) });

// 3) OBJECTS ----------------------------------------------------------
const DECK_Y = 10, TOWER_X = 48, SIDE_END = 96, CABLE_Z = 6.5, TOP_Y = 43.5;
function cableY(x) {
  const ax = Math.abs(x);
  if (ax <= TOWER_X) return 11.8 + (TOP_Y - 11.8) * (x / TOWER_X) ** 2;
  const s = clamp((ax - TOWER_X) / 52);
  return TOP_Y + (9.5 - TOP_Y) * s - 7 * s * (1 - s);
}
// 1940 deck motion: travelling ripple + twist (node at mid-span)
const ampV = (t) => t < T.HOOK_END ? 1.0 : t < T.REWIND_END ? 1 - ease((t - T.HOOK_END) / 0.7) : t < T.RIPPLE ? 0 : t < T.TWIST ? 2.2 * ease((t - T.RIPPLE) / 2.6) : t < T.TWIST + 1 ? 2.2 - 1.4 * ease(t - T.TWIST) : 0.8;
const ampT = (t) => t < T.HOOK_END ? 0.30 : t < T.REWIND_END ? 0.30 * (1 - ease((t - T.HOOK_END) / 0.7)) : t < T.TWIST ? 0 : t < T.TWIST + 1.2 ? 0.42 * ease((t - T.TWIST) / 1.2) : 0.42 + 0.12 * clamp((t - T.TWIST - 1.2) / 2.5);
const phase = (t) => t < T.HOOK_END ? t : t < T.REWIND_END ? T.HOOK_END - (t - T.HOOK_END) * 3 : t; // runs backwards = "rewind"
function deform(x, t) {
  if (Math.abs(x) >= TOWER_X) return [0, 0];
  const k = t > T.SNAP ? Math.exp(-(t - T.SNAP) * 2.5) : 1;
  const s = (x + TOWER_X) / (2 * TOWER_X), ph = phase(t);
  return [ampV(t) * k * Math.sin(Math.PI * s) * Math.sin(4 * Math.PI * s - 2 * Math.PI * 0.8 * ph),
          ampT(t) * k * Math.sin(2 * Math.PI * s) * Math.sin(2 * Math.PI * 0.55 * ph)];
}
function deckPoint(x, ly, lz, t, o = new THREE.Vector3()) {
  const [v, th] = deform(x, t), c = Math.cos(th), s = Math.sin(th);
  return o.set(x, DECK_Y + v + ly * c - lz * s, ly * s + lz * c);
}
const ASPH = '#3a3d42', LINE = '#f2e7b5', GIRDER = '#d4d8dc', UNDER = '#9aa1a8';
const OLD = [{ a: [0, -5.45], b: [0, 5.45], c: ASPH }, { a: [0.02, -0.12], b: [0.02, 0.12], c: LINE }, { a: [-0.6, -5.45], b: [-0.6, 5.45], c: UNDER }];
for (const s of [-1, 1]) OLD.push({ a: [1.3, s * 5.85], b: [-2.6, s * 5.85], c: GIRDER }, { a: [1.3, s * 5.45], b: [-2.6, s * 5.45], c: GIRDER },
  { a: [1.3, s * 5.45], b: [1.3, s * 5.85], c: '#eef0f2' }, { a: [-2.6, s * 5.45], b: [-2.6, s * 5.85], c: UNDER });
const NEW = [{ a: [0, -5.6], b: [0, 5.6], c: ASPH }, { a: [0.02, -0.12], b: [0.02, 0.12], c: LINE }, { a: [-0.5, -5.6], b: [-0.5, 5.6], c: UNDER }];
for (const s of [-1, 1]) NEW.push({ a: [0, s * 5.6], b: [-0.5, s * 5.6], c: '#eef0f2' }, { a: [0.8, s * 5.6], b: [0, s * 5.6], c: '#f4f6f8' });

const oldMat = MAT.vertex();
const pieces = [
  { name: 'L', x0: -48, x1: -24, hinge: -48 }, { name: 'C1', x0: -24, x1: 0, hinge: -24 },
  { name: 'C2', x0: 0, x1: 24, hinge: 24 }, { name: 'R', x0: 24, x1: 48, hinge: 48 },
];
for (const p of pieces) { p.mesh = shadowed(new THREE.Mesh(makeStripGeo(p.x0, p.x1, 48, OLD, DECK_Y), oldMat)); scene.add(p.mesh); }
const oldSides = [-1, 1].map(s => { const m = shadowed(new THREE.Mesh(makeStripGeo(s * TOWER_X, s * SIDE_END, 24, OLD, DECK_Y), oldMat)); scene.add(m); return m; });
for (const s of [-1, 1]) {
  scene.add(shadowed(new THREE.Mesh(makeStripGeo(s * SIDE_END, s * 170, 8, NEW, DECK_Y), MAT.vertex())));
  for (const x of [108, 120, 132, 144, 156]) for (const z of [-3.8, 3.8]) add(cyl(0.8, 0.9, 12, MAT.concrete, 14), s * x, DECK_Y - 6.5, z);
  add(box(12, 10, 17), s * 100, 4.4, 0);
}
function pieceMatrix(p, t) {
  const m = new THREE.Matrix4(); if (t <= T.SNAP) return m;
  const dt = t - T.SNAP; let a = 0, drop = 0, roll = 0;
  if (p.name === 'L') a = -0.13 * ease(dt / 0.6);
  if (p.name === 'R') a = 0.13 * ease(dt / 0.6);
  if (p.name === 'C1') { a = -Math.min(1.15, 3.0 * dt * dt); roll = 0.32 * dt; }
  if (p.name === 'C2') { a = Math.min(1.15, 3.0 * dt * dt); roll = -0.28 * dt; }
  if (p.name[0] === 'C' && dt > 0.32) drop = 0.5 * 22 * (dt - 0.32) ** 2;
  const R = new THREE.Matrix4().makeRotationZ(a).multiply(new THREE.Matrix4().makeRotationX(roll));
  return m.makeTranslation(0, -drop, 0).multiply(new THREE.Matrix4().makeTranslation(p.hinge, DECK_Y, 0)).multiply(R).multiply(new THREE.Matrix4().makeTranslation(-p.hinge, -DECK_Y, 0));
}
// towers + cables
for (const s of [-1, 1]) {
  const x = s * TOWER_X;
  for (const z of [-CABLE_Z, CABLE_Z]) { add(box(2.6, 47, 2.3), x, 21.5, z); add(box(3.4, 1.4, 3.0), x, 45.2, z); }
  for (const y of [6.6, 27, 41.8]) add(box(2.0, 2.2, CABLE_Z * 2), x, y, 0);
  add(box(9, 6, 20), x, -1.6, 0);
}
for (const z of [-CABLE_Z, CABLE_Z]) {
  const pts = []; for (let x = -100; x <= 100; x += 1) pts.push(new THREE.Vector3(x, cableY(x), z));
  scene.add(shadowed(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 500, 0.42, 8), MAT.steel)));
}
const HX = []; for (let x = -44; x <= 44; x += 4) HX.push(x); for (let x = 52; x <= 92; x += 4) HX.push(x, -x);
const oldHangers = shadowed(new THREE.InstancedMesh(unitBox, MAT.steel, HX.length * 2));
const newHangers = shadowed(new THREE.InstancedMesh(unitBox, MAT.steel, HX.length * 2));
scene.add(oldHangers, newHangers);
// 1950 deck (grows out from both towers) + deep open truss
const newDeckMat = MAT.vertex();
const grow = growClipX(newDeckMat, [-48, 48]);
const newDeck = shadowed(new THREE.Mesh(makeStripGeo(-SIDE_END, SIDE_END, 96, NEW, DECK_Y), newDeckMat)); scene.add(newDeck);
const trussMat = MAT.color('#d9dee3', { roughness: 0.45, metalness: 0.3 });
const TR = []; const YT = DECK_Y - 0.6, YB = DECK_Y - 7.6, ZS = 5.6; const V = (x, y, z) => new THREE.Vector3(x, y, z);
for (let x = -SIDE_END, k = 0; x < SIDE_END; x += 4, k++) {
  for (const s of [-1, 1]) { const z = s * ZS; TR.push([V(x, YT, z), V(x + 4, YT, z), 0.45], [V(x, YB, z), V(x + 4, YB, z), 0.55], [V(x, YT, z), V(x, YB, z), 0.35], k % 2 ? [V(x, YB, z), V(x + 4, YT, z), 0.32] : [V(x, YT, z), V(x + 4, YB, z), 0.32]); }
  TR.push([V(x, YB, -ZS), V(x, YB, ZS), 0.3], k % 2 ? [V(x, YB, -ZS), V(x + 4, YB, ZS), 0.22] : [V(x, YB, ZS), V(x + 4, YB, -ZS), 0.22]);
}
const dT = (x) => Math.min(Math.abs(x - 48), Math.abs(x + 48));
for (const m of TR) { if (dT(m[1].x) < dT(m[0].x)) [m[0], m[1]] = [m[1], m[0]]; m.push(Math.min(dT(m[0].x), dT(m[1].x))); }
const truss = shadowed(new THREE.InstancedMesh(unitBox, trussMat, TR.length)); scene.add(truss);

const traffic = cars({ count: 26, y: (x, t) => DECK_Y + deform(x, t)[0] });
const wind = windStreaks({ count: 48, xMin: -70, xMax: 70, yMin: 3, yMax: 20 });
const splash = splashes([{ t: T.SNAP + 0.40, x0: -4, x1: 4, n: 300 }, { t: T.SNAP + 0.82, x0: -24, x1: 24, n: 800 }]);

// 4) CAMERA — one continuous drone move, no cuts
cameraPath([
  [0.0, pol(150, 42, 18), [-20, 44, 0]],   // hook: towers against the sky…
  [1.8, pol(150, 44, 32), [0, 12, 0]],     // …tilt down onto the twisting deck
  [4.8, pol(145, 46, 30), [0, 11, 0]],
  [5.8, pol(140, 48, 28), [0, 11, 0]],
  [8.2, pol(135, 52, 25), [0, 11, 0]],
  [10.4, pol(128, 60, 20), [0, 11, 0]],
  [12.9, pol(120, 70, 16), [0, 12, 0]],    // near end-on: wind hits the deck side
  [15.2, pol(150, 50, 40), [0, 9, 0]],     // high: see the ripple run along the span
  [17.4, pol(130, 58, 26), [0, 10, 0]],
  [19.6, pol(125, 52, 26), [0, 9, 0]],
  [21.7, pol(125, 45, 22), [0, 4, 0]],     // follow the fall into the water
  [23.3, pol(165, 34, 36), [0, 9, 0]],     // wide: both towers for the rebuild
  [25.1, pol(140, 5, 36), [0, 8, 0]],      // orbit across the front
  [26.9, pol(130, -35, 24), [0, 7, 0]],
  [28.7, [52, 5, 48], [-14, 8, 0]],        // low side close-up on the truss
  [31.4, [46, 5.5, 44], [-20, 9, 0]],
]);

// 5) UPDATE --------------------------------------------------------------
const v0 = new THREE.Vector3(), v1 = new THREE.Vector3();
function update(t) {
  const oldGone = t > T.OLD_SINK + 0.7, sinkK = ease((t - T.OLD_SINK) / 0.6);
  for (const p of pieces) {
    p.mesh.visible = !oldGone && !(p.name[0] === 'C' && t - T.SNAP > 2.4);
    if (!p.mesh.visible) continue;
    deformStrip(p.mesh, (x, y, z, o) => deckPoint(x, y, z, t, o));
    const m = pieceMatrix(p, t);
    if (t > T.OLD_SINK && p.name[0] !== 'C') m.premultiply(new THREE.Matrix4().makeTranslation(0, -16 * sinkK, 0));
    p.mesh.matrixAutoUpdate = false; p.mesh.matrix.copy(m); p.mesh.matrixWorldNeedsUpdate = true;
  }
  for (const m of oldSides) { m.visible = !oldGone; m.position.y = t > T.OLD_SINK ? -16 * sinkK : 0; }
  flash(oldMat, t, [[T.DECK_FLASH, RED], [T.WALL_FLASH, RED]]);

  HX.forEach((x, i) => [-1, 1].forEach((s, j) => {
    const piece = Math.abs(x) < TOWER_X ? pieces.find(p => x >= p.x0 && x <= p.x1) : null;
    const cut = piece && piece.name[0] === 'C' && t > T.SNAP + 0.12;
    let mat = HIDE;
    if (t < T.OLD_SINK && !cut) {
      deckPoint(x, 1.3, s * 5.65, t, v1); if (piece) v1.applyMatrix4(pieceMatrix(piece, t));
      mat = beam(v0.set(x, cableY(x) - 0.3, s * CABLE_Z), v1, 0.16);
    }
    oldHangers.setMatrixAt(i * 2 + j, mat);
  }));
  oldHangers.instanceMatrix.needsUpdate = true;

  const gr = 50 * ease((t - T.DECK_GROW) / 1.4);
  grow.value = t < T.DECK_GROW ? -1 : gr; newDeck.visible = t >= T.DECK_GROW; newDeck.castShadow = t > T.DECK_GROW + 1.4;
  HX.forEach((x, i) => [-1, 1].forEach((s, j) => {
    const g = t < T.DECK_GROW ? 0 : clamp((gr - dT(x)) / 4);
    newHangers.setMatrixAt(i * 2 + j, beam(v0.set(x, cableY(x) - 0.3, s * CABLE_Z), v1.set(x, DECK_Y + 0.8, s * 5.6), 0.16, g));
  }));
  newHangers.instanceMatrix.needsUpdate = true;
  TR.forEach((m, i) => truss.setMatrixAt(i, beam(m[0], m[1], m[2], t < T.TRUSS_GROW ? 0 : Math.max(0, easeOutBack((t - T.TRUSS_GROW - (m[3] / 48) * 1.3) / 0.35)))));
  truss.instanceMatrix.needsUpdate = true;
  flash(trussMat, t, [[T.TRUSS_FLASH, ORANGE, 0.3]], '#d9dee3');

  const carScale = t > T.REWIND_END && t < 10.5 ? popIn(t, T.REWIND_END) * (1 - smooth(10.15, 10.45, t)) : popIn(t, T.CARS_BACK);
  traffic.update(t, carScale);

  const level = Math.max(0.55 * smooth(3.3, 3.8, t) * (1 - smooth(5.0, 5.3, t)), smooth(10.4, 11.0, t) * (1 - smooth(20.3, 21.2, t)), 0.85 * smooth(26.9, 27.5, t));
  wind.update(t, level, (x, y, z, tt) => {
    if (tt < 21 && Math.abs(x) < 52) { const b = Math.exp(-((z / 7.5) ** 2)); if (y > 8.3 && y < 17) return lerp(y, Math.max(y, 13.2 + (y - 8.3) * 0.35), b); if (y >= 5 && y <= 8.3) return lerp(y, 5.2, b); return y; } // blocked by the solid deck
    if (tt > 26) return 3.0 + ((y - 3) / 17) * 5.6;  // straight through the open truss
    return y;
  });
  splash.update(t);
  setFoam(0, 0, t < T.SNAP + 0.4 ? 0 : smooth(T.SNAP + 0.4, T.SNAP + 1.1, t) * (1 - smooth(T.SNAP + 1.6, T.SNAP + 4.5, t)));
}

// 6) OVERLAY + SOUND EFFECTS, then go
function overlay(t) {
  whiteFlash(t, T.HOOK_END);
  drawArrow(t, (k) => new THREE.Vector3(-12, 6.2, lerp(-30, 28, k)), T.ARROW_IN, T.ARROW_OUT);
}
const sfx = [
  { type: 'wind', from: 3.3, to: 5.3, level: 0.3 }, { type: 'whoosh', at: 5.1 },
  { type: 'ding', at: T.DECK_FLASH }, { type: 'ding', at: T.WALL_FLASH },
  { type: 'wind', from: 10.4, to: 21.2, level: 0.7 }, { type: 'groan', from: 14.5, to: 20.2 },
  { type: 'crack', at: T.SNAP }, { type: 'thump', at: T.SNAP }, { type: 'splash', at: T.SNAP + 0.4 }, { type: 'splash', at: T.SNAP + 0.8 },
  { type: 'clank', from: T.TRUSS_GROW, to: T.TRUSS_GROW + 1.6 }, { type: 'ding', at: T.TRUSS_FLASH },
  { type: 'wind', from: 26.9, to: DURATION, level: 0.4 }, { type: 'whoosh', at: T.ARROW_IN },
];
start({ duration: DURATION, update, overlay, sfx });
