// =====================================================================
//  EXAMPLE 2 (land world, no river): "Why the Leaning Tower of Pisa Never Fell"  (~24 s)
//  Skill File Design by: AI WITH SHANE
//  Shows the same style language on a different subject:
//  hook -> normal -> colour flash on the cause -> danger (lean grows) -> fix grows in -> reveal orbit -> red arrow
//  To try it: copy this file over story.js in the template folder (imports expect ./engine.js next to it).
// =====================================================================
import {
  THREE, clamp, smooth, ease, lerp, popIn, popOut,
  scene, buildWorld, meadow, MAT, box, cyl, add, makeTree, makeHouse, flash, RED, ORANGE, YELLOW,
  splashes, cameraPath, pol, drawArrow, whiteFlash, start, rng,
} from './engine.js';

const DURATION = 24.0;
const T = { HOOK_END: 3.6, SOIL_FLASH: 7.2, LEAN_GROW: 9.0, DANGER: 12.0, WEIGHTS: 14.2, DIG: 16.8, STRAIGHTEN: 18.0, ARROW_IN: 20.5, ARROW_OUT: 23.2 };

buildWorld({ terrain: meadow({ flatRadius: 110 }), water: false });

// soft clay patch under the tower (flashes red = "the cause")
const soilMat = MAT.color('#a0784c', { roughness: 1 });
const G = 3; // meadow ground height
const soil = add(cyl(16, 16, 0.4, soilMat, 40), 0, G + 0.25, 0);
// piazza
add(box(70, 0.3, 50, MAT.color('#efe8da')), 0, G + 0.1, 0);
// the tower: 8 stacked white storeys, pivot at the base so the whole group can lean
const tower = new THREE.Group(); tower.position.y = G; scene.add(tower);
const marble = MAT.color('#f6f2ea', { roughness: 0.5 });
for (let i = 0; i < 8; i++) {
  const r = i === 7 ? 3.2 : 4.2, h = i === 0 ? 5 : 3.6, y = i === 0 ? 2.5 : 5 + (i - 1) * 3.6 + h / 2;
  const s = cyl(r, r, h, marble, 32); s.position.y = y + 0.5; tower.add(s);
  const ring = cyl(r + 0.45, r + 0.45, 0.35, MAT.color('#e3dccf'), 32); ring.position.y = y + h / 2 + 0.5; tower.add(ring);
}
// lead counterweights (the fix) appear on the north side
const lead = []; for (let i = 0; i < 6; i++) { const b = add(box(2.2, 1.4, 2.2, MAT.color('#5d636b')), -6.5 - (i % 3) * 2.4, G + 1.0 + Math.floor(i / 3) * 1.4, -2.4); lead.push(b); }
// surroundings: cathedral block, houses, trees
add(box(34, 12, 14, MAT.color('#f3efe6')), 20, G + 6, 125); // cathedral, far enough that the camera never flies into it
const r = rng(3); for (let i = 0; i < 14; i++) { const hz = makeHouse(6 + r() * 4, 4 + r() * 3, 5); const ha = i / 14 * Math.PI * 2, hd = 118 + r() * 20; hz.position.set(Math.cos(ha) * hd, G, Math.sin(ha) * hd); hz.rotation.y = r() * 0.4; }
for (let i = 0; i < 24; i++) { const tr = makeTree(1.2 + r() * 0.8); const a = r() * Math.PI * 2, d = 100 + r() * 60; tr.position.set(Math.cos(a) * d, G, Math.sin(a) * d); }
const dust = splashes([{ t: T.DIG, x0: -9, x1: -3, y: G + 0.4, n: 300, up: 0.5 }], { color: 0xd8c39a, size: 1.2 });

// lean angle over time (degrees): normal 4°, grows to 5.5° (danger), fix brings it back to ~4°
const lean = (t) => t < T.HOOK_END ? lerp(0, 8, ease(t / 2.5)) : t < T.HOOK_END + 0.6 ? lerp(8, 5, ease((t - T.HOOK_END) / 0.6)) : t < T.LEAN_GROW ? 5 : t < T.WEIGHTS ? lerp(5, 8, ease((t - T.LEAN_GROW) / 3)) : t < T.STRAIGHTEN ? 8 : lerp(8, 5, ease((t - T.STRAIGHTEN) / 2)); // exaggerated for clarity (real: 5.5° -> ~4°)

cameraPath([
  [0, pol(70, 30, 6), [0, 30, 0]],          // hook: look up the tower as it tips
  [3.6, pol(80, 40, 20), [0, 16, 0]],
  [7.0, pol(90, 70, 26), [0, 6, 0]],         // high angle onto the soil
  [11.0, pol(75, 100, 18), [0, 14, 0]],      // side view: lean is clearest
  [14.5, pol(70, 130, 14), [-4, 8, 0]],      // see the north side weights
  [18.0, pol(80, 170, 20), [0, 12, 0]],      // orbit round the back
  [21.0, pol(60, 220, 8), [0, 16, 0]],
  [24.0, pol(55, 240, 7), [0, 18, 0]],
]);

function update(t) {
  tower.rotation.z = -lean(t) * Math.PI / 180;   // leans toward +X (south)
  flash(soilMat, t, [[T.SOIL_FLASH, RED], [T.DANGER, RED]], '#a0784c');
  flash(marble, t, [[T.DANGER + 0.4, ORANGE]], '#f6f2ea');
  lead.forEach((b, i) => { const s = popIn(t, T.WEIGHTS + i * 0.12) * popOut(t, 22.5); b.scale.setScalar(Math.max(0.001, s)); });
  dust.update(t);
}
function overlay(t) {
  whiteFlash(t, T.HOOK_END);
  drawArrow(t, (k) => new THREE.Vector3(lerp(-14, -5, k), lerp(G + 4, G + 0.5, k), 6), T.ARROW_IN, T.ARROW_OUT); // soil removed under the north side
}
start({
  duration: DURATION, update, overlay,
  sfx: [{ type: 'rumble', at: 0.3, dur: 3 }, { type: 'whoosh', at: T.HOOK_END }, { type: 'ding', at: T.SOIL_FLASH }, { type: 'groan', from: 9, to: 13.5 },
        { type: 'ding', at: T.DANGER }, { type: 'clank', from: T.WEIGHTS, to: T.WEIGHTS + 0.8 }, { type: 'rumble', at: T.DIG, dur: 1.5 }, { type: 'whoosh', at: T.ARROW_IN }],
});
