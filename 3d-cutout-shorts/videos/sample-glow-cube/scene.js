// New 10 s wordless sample: a card hero crosses a sunset desert, spots a glowing cube, and cheers as it rises.
import * as THREE from 'three';
import { aimSun, buildDesert, Card, film, fitSun, keyedCamera, PALETTE, World } from 'cutout';

const HERO = { id: 'hero', body: '#e8751a', pattern: ['stripes', 'collar'], hair: 'tuft', turn: 0.35 };

function makeCube() {
  const g = new THREE.Group();
  const mat = new THREE.MeshLambertMaterial({ color: '#ffd34d', emissive: '#ff9b2f', emissiveIntensity: 1.1 });
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.36, 0.36), mat);
  box.castShadow = true;
  const light = new THREE.PointLight('#ffb347', 3, 9, 2);
  g.add(box, light);
  return { group: g, box, light };
}

function cam(w, A, B, drift = [0.04, 0, -0.03]) {
  const nudge = (k) => ({ ...k, pos: k.pos.map((v, i) => v + drift[i]), look: k.look.map((v, i) => v + drift[i]) });
  w.cameraFn = keyedCamera([
    { t: 0, ...A },
    { t: 0.55, ...nudge(A), ease: 'linear' },
    { t: 1.5, ...B },
  ], { drift, wobble: 0.1, seed: 3 });
}

function shot1() {
  const w = new World();
  const d = buildDesert(w, { sunset: true, clear: [[0, 0, 2.8]] });
  fitSun(d.sun, [0, -3], 18);
  aimSun(d.sun, [0.4, 1.15, 5.2], [0.1, 1.15, 0], { az: 0.7, el: 0.5 });
  const hero = w.addCard(new Card(HERO, { pose: 'walk', expr: 'neutral', name: 'hero' }).at(-0.75, 0, 0.1));
  hero.swaps([{ t: 1.5, pose: 'stand', expr: 'surprised' }, { t: 2.5, pose: 'point', expr: 'happy' }]);
  hero.motion.hop = { t0: 2.35, every: 4, dur: 0.55, h: 0.3 };
  const cube = makeCube(); cube.group.position.set(0.85, 0.45, -0.2); w.scene.add(cube.group);
  w.onUpdate((t) => { cube.box.rotation.y = t * 1.4; cube.box.rotation.x = t * 0.5; cube.group.position.y = 0.45 + 0.08 * Math.sin(t * 2.2); });
  cam(w, { pos: [0.45, 1.15, 5.2], look: [0.1, 1.15, 0], fov: 62 }, { pos: [0.25, 1.1, 4.2], look: [0.1, 1.2, 0], fov: 60 });
  return w;
}

function shot2() {
  const w = new World();
  const d = buildDesert(w, { sunset: true, clear: [[0, 0, 2.8]] });
  fitSun(d.sun, [0, -3], 18);
  aimSun(d.sun, [0.3, 1.35, 3.2], [0.2, 1.25, 0], { az: 0.7, el: 0.5 });
  const hero = w.addCard(new Card(HERO, { pose: 'point', expr: 'surprised', name: 'hero' }).at(0, 0, 0.1));
  hero.swaps([{ t: 1.1, pose: 'lift', expr: 'happy' }]);
  const cube = makeCube(); cube.group.position.set(0.72, 1.0, -0.15); w.scene.add(cube.group);
  w.onUpdate((t) => {
    cube.box.rotation.y = t * 2.4; cube.box.rotation.x = t * 0.8;
    cube.group.position.y = 1.0 + 0.12 * Math.sin(t * 3.0);
    cube.light.intensity = 4 + 2.5 * Math.min(1, t / 1.2);
  });
  cam(w, { pos: [0.35, 1.35, 3.2], look: [0.2, 1.25, 0], fov: 58 }, { pos: [0.15, 1.25, 2.7], look: [0.2, 1.3, 0], fov: 56 });
  return w;
}

function shot3() {
  const w = new World();
  const d = buildDesert(w, { sunset: true, clear: [[0, 0, 2.8]] });
  fitSun(d.sun, [0, -3], 18);
  aimSun(d.sun, [0.9, 0.55, 3.4], [0.1, 1.5, 0], { az: 0.7, el: 0.5 });
  const hero = w.addCard(new Card(HERO, { pose: 'cheer', expr: 'happy', name: 'hero' }).at(0, 0, 0));
  hero.motion.hop = { t0: 0.7, every: 1.6, dur: 0.5, h: 0.35 };
  const cube = makeCube(); cube.group.position.set(0.45, 2.05, -0.1); w.scene.add(cube.group);
  w.onUpdate((t) => {
    cube.box.rotation.y = t * 3.2; cube.box.rotation.x = t * 1.1;
    cube.group.position.y = 2.05 + 0.14 * Math.sin(t * 3.4);
    cube.light.intensity = 7 + 2 * Math.sin(t * 4);
  });
  cam(w, { pos: [0.9, 0.55, 3.4], look: [0.1, 1.55, 0], fov: 64 }, { pos: [-0.35, 0.75, 3.0], look: [0.1, 1.75, 0], fov: 62 }, [0.05, 0.01, -0.03]);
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
