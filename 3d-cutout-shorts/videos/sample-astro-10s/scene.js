// New 10 s Astrology pro sample (wordless): cosmic wheel, vedic-gold kundli, midnight orbit system.
// Palettes rotate per beat; Roman Hinglish labels only; no deity figures.
import {
  ASTRO, buildCosmos, buildTempleNight, makeZodiacWheel3D, makeKundli3D, makeOrbitSystem,
  makeDiya, makeScroll, makeLabel, makeYantra,
  film, keyedCamera, World,
} from 'cutout';

const CAM = (A, B, drift = [0.03, 0, -0.025]) => (w) => {
  const n = (k) => ({ ...k, pos: k.pos.map((v, i) => v + drift[i]), look: k.look.map((v, i) => v + drift[i]) });
  w.cameraFn = keyedCamera([
    { t: 0, ...A },
    { t: 0.6, ...n(A), ease: 'linear' },
    { t: 1.6, ...B },
  ], { drift, wobble: 0.05, seed: 23 });
};

function shot1() {
  const w = new World();
  const s = buildCosmos(w, { palette: 'cosmic' });
  const wheel = makeZodiacWheel3D({ palette: 'cosmic', radius: 1.08 });
  wheel.position.set(0, 1.32, 0); w.scene.add(wheel);
  const yantra = makeYantra({ palette: 'cosmic', radius: 1.55 });
  yantra.position.set(0, 1.32, -1.4); yantra.scale.setScalar(0.85); w.scene.add(yantra);
  const label = makeLabel({ text: 'AAJ KA RASHIFAL', sub: 'MESH SE MEEN TAK', w: 2.1, h: 0.52, bg: '#070a20', accent: ASTRO.cosmic.gold });
  label.position.set(0, 2.48, 0.15); w.scene.add(label);
  w.onUpdate((t) => {
    wheel.rotation.z = t * 0.16;
    yantra.rotation.z = -t * 0.1;
    wheel.position.y = 1.32 + 0.025 * Math.sin(t * 1.1);
  });
  CAM({ pos: [0.1, 1.36, 4.95], look: [0, 1.33, 0], fov: 60 }, { pos: [-0.08, 1.3, 4.2], look: [0, 1.35, 0], fov: 58 })(w);
  return w;
}

function shot2() {
  const w = new World();
  const s = buildTempleNight(w, { palette: 'vedic_gold' });
  const kundli = makeKundli3D({ palette: 'vedic_gold', size: 1.42 });
  kundli.position.set(0, 1.3, -0.1); kundli.rotation.x = -0.12; w.scene.add(kundli);
  const d1 = makeDiya({ palette: 'vedic_gold', scale: 0.85 }); d1.position.set(-0.95, 0.02, 0.55); w.scene.add(d1);
  const d2 = makeDiya({ palette: 'vedic_gold', scale: 0.85 }); d2.position.set(0.95, 0.02, 0.55); w.scene.add(d2);
  const scroll = makeScroll({ text: 'SHUBH ANK\n1, 8, 9', palette: 'vedic_gold', w: 1.15, h: 0.5 });
  scroll.position.set(0, 0.36, 0.55); scroll.rotation.x = -0.55; w.scene.add(scroll);
  const label = makeLabel({ text: 'SHUBH ANK: 1, 8, 9', sub: 'AAJ KA SHUBH SAMAY', w: 2.15, h: 0.52, bg: '#2a080e', accent: ASTRO.vedic_gold.gold });
  label.position.set(0, 2.42, -0.3); w.scene.add(label);
  w.onUpdate((t) => {
    kundli.rotation.y = 0.16 * Math.sin(t * 0.6);
    kundli.position.y = 1.3 + 0.02 * Math.sin(t * 1.0);
    d1.userData.update(t); d2.userData.update(t + 0.7);
    scroll.position.y = 0.36 + 0.015 * Math.sin(t * 1.2);
  });
  CAM({ pos: [0.22, 1.32, 4.75], look: [0, 1.25, 0], fov: 60 }, { pos: [-0.16, 1.22, 4.0], look: [0, 1.3, 0], fov: 58 })(w);
  return w;
}

function shot3() {
  const w = new World();
  const s = buildCosmos(w, { palette: 'midnight' });
  const orbit = makeOrbitSystem({ palette: 'midnight', radius: 1.32 });
  orbit.position.set(0, 1.3, 0); w.scene.add(orbit);
  const wheel = makeZodiacWheel3D({ palette: 'midnight', radius: 1.62 });
  wheel.position.set(0, 1.3, -1.6); wheel.rotation.z = 0.26; w.scene.add(wheel);
  const label = makeLabel({ text: 'SHANI KA ASAR', sub: 'DHERE CHALO, SAVDHANI SE', w: 2.1, h: 0.52, bg: '#050a20', accent: ASTRO.midnight.cyan });
  label.position.set(0, 2.52, 0.1); w.scene.add(label);
  const note = makeLabel({ text: 'PARAMPARIK MARGDARSHAN', sub: 'MANORANJAN KE LIYE', w: 2.2, h: 0.44, bg: '#050a20', accent: ASTRO.midnight.gold });
  note.position.set(0, 0.34, 0.3); note.scale.setScalar(0.9); w.scene.add(note);
  w.onUpdate((t) => {
    orbit.userData.update(t);
    orbit.rotation.z = 0.1 * Math.sin(t * 0.5);
    wheel.rotation.z = 0.26 - t * 0.12;
  });
  CAM({ pos: [0.45, 1.42, 4.7], look: [0, 1.32, 0], fov: 60 }, { pos: [-0.35, 1.2, 4.15], look: [0, 1.35, 0], fov: 58 }, [0.04, 0.01, -0.025])(w);
  return w;
}

export default film({
  words: [],
  caption: false,
  shots: [
    { from: 0, to: 3.4, build: shot1 },
    { from: 3.4, to: 6.8, build: shot2 },
    { from: 6.8, to: 10.0, build: shot3 },
  ],
});
