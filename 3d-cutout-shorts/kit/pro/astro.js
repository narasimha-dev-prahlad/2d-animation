// Astrology pro pack: cosmic starfield, temple-night and jyotish desk sets,
// 3D zodiac wheel, kundli, Navagraha planets, orbit system, yantra, diya, scroll.
import * as THREE from 'three';
import { glow, blendKeepAlpha } from '../core.js';
import { lambert, roundedBox } from '../geom.js';
import { paintedTexture, rng } from '../textures.js';
import { addDaylight, fitSun } from '../sets.js';
import { ASTRO, fitCanvasText, accentLight, matte } from './themes.js';

const shadowed = (m, cast = true) => { m.castShadow = cast; m.receiveShadow = true; return m; };
const emis = (color, k = 1.2, base = color) => glow(lambert(base, { emissive: color, emissiveIntensity: k }), 1);
const palOf = (p) => (typeof p === 'string' ? ASTRO[p] : p) || ASTRO.cosmic;

/** Starfield points on a shell around the scene. */
function starfield(seed = 7, count = 700, pal = ASTRO.cosmic) {
  const r = rng(seed), pos = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    const th = r() * Math.PI * 2, ph = Math.acos(2 * r() - 1), rad = 16 + r() * 34;
    pos[i * 3] = Math.sin(ph) * Math.cos(th) * rad;
    pos[i * 3 + 1] = Math.cos(ph) * rad;
    pos[i * 3 + 2] = Math.sin(ph) * Math.sin(th) * rad - 6;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const mat = new THREE.PointsMaterial({ color: pal.cream, size: 0.11, sizeAttenuation: true, transparent: true, opacity: 0.9, depthWrite: false });
  const pts = new THREE.Points(geo, mat); pts.name = 'starfield';
  return pts;
}

/** Soft nebula card: radial gradient in palette colours, additive. */
function nebulaCard(key, pal, c1, c2, w, h, x, y, z) {
  const tex = paintedTexture(`astro-nebula-${key}`, 512, 512, (ctx, cw, ch) => {
    ctx.clearRect(0, 0, cw, ch);
    const g = ctx.createRadialGradient(cw / 2, ch / 2, 10, cw / 2, ch / 2, cw / 2);
    g.addColorStop(0, c1); g.addColorStop(0.45, c2); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, cw, ch);
  }, { repeat: false });
  const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: 0.55, depthWrite: false, side: THREE.DoubleSide });
  blendKeepAlpha(mat, true);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
  m.position.set(x, y, z); m.name = 'nebula';
  return m;
}

/** Deep cosmic set: starfield, nebula cards, subtle floor ring. */
export function buildCosmos(w, { palette = 'cosmic' } = {}) {
  const pal = palOf(palette);
  w.grade = 'night'; w.scene.background = new THREE.Color(pal.bg);
  const g = new THREE.Group(); g.name = 'astro-cosmos';
  g.add(starfield(7, 700, pal));
  g.add(nebulaCard('a', pal, pal.violet, pal.deep, 16, 16, -4, 3, -20));
  g.add(nebulaCard('b', pal, pal.cyan, pal.deep, 14, 14, 4.5, -1, -22));
  g.add(nebulaCard('c', pal, pal.rose, pal.deep, 12, 12, 0, 4, -26));
  w.scene.add(g);
  const { sun, hemi } = addDaylight(w.scene, { dir: [-0.3, 0.8, 0.5], sun: 1.2, hemi: 0.8, color: pal.cream, sky: pal.violet, ground: pal.bg });
  fitSun(sun, [0, 0], 12); w.sun = sun;
  w.scene.add(accentLight(pal.violet, 16, 18, [-2.5, 2.2, 1.5]), accentLight(pal.cyan, 12, 18, [2.5, 1.6, 1.2]));
  return { sun, hemi, palette: pal, group: g };
}

/** Temple-night set: pillars, marble floor, warm lamp pools, diya line. No deity figures. */
export function buildTempleNight(w, { palette = 'vedic_gold' } = {}) {
  const pal = palOf(palette);
  w.grade = 'night'; w.scene.background = new THREE.Color(pal.bg);
  const g = new THREE.Group(); g.name = 'astro-temple';
  const floor = shadowed(new THREE.Mesh(new THREE.PlaneGeometry(30, 30).rotateX(-Math.PI / 2), matte(pal.deep))); g.add(floor);
  const stone = matte(pal.violet);
  for (const x of [-3.0, 3.0]) {
    const col = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.4, 6.4, 18), stone)); col.position.set(x, 3.2, -3.2); g.add(col);
    const cap = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.28, 0.95), matte(pal.gold))); cap.position.set(x, 6.35, -3.2); g.add(cap);
    const base = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.48, 0.52, 0.3, 18), matte(pal.gold))); base.position.set(x, 0.15, -3.2); g.add(base);
  }
  // back arch wall
  const wall = shadowed(new THREE.Mesh(new THREE.BoxGeometry(9.4, 7.2, 0.35), matte(pal.deep)), false); wall.position.set(0, 3.6, -4.4); g.add(wall);
  const arch = new THREE.Mesh(new THREE.TorusGeometry(1.7, 0.12, 12, 40, Math.PI), emis(pal.gold, 1.0)); arch.position.set(0, 3.0, -4.15); g.add(arch);
  const glowBar = new THREE.Mesh(new THREE.BoxGeometry(0.07, 5.2, 0.06), emis(pal.rose, 1.3)); glowBar.position.set(0, 3.2, -4.15); g.add(glowBar);
  // lamp bowls at the pillars
  for (const x of [-3.0, 3.0]) {
    const bowl = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.12, 0.12, 16), matte('#6b3b1e'))); bowl.position.set(x, 0.52, -2.35); g.add(bowl);
    const flame = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.2, 10), emis(pal.cyan, 1.6, pal.gold)); flame.position.set(x, 0.7, -2.35); g.add(flame);
    const p = new THREE.PointLight(pal.cyan, 9, 7, 2); p.position.set(x, 0.9, -2.1); g.add(p);
  }
  w.scene.add(g);
  const { sun, hemi } = addDaylight(w.scene, { dir: [-0.35, 0.8, 0.45], sun: 1.3, hemi: 0.9, color: pal.cream, sky: pal.violet, ground: pal.bg });
  fitSun(sun, [0, 0], 11); w.sun = sun;
  w.scene.add(accentLight(pal.gold, 12, 14, [0, 2.4, 1.2]));
  return { sun, hemi, palette: pal, group: g };
}

/** Jyotish desk set: dark wood table, parchment, brass globe, warm lamp. */
export function buildJyotishDesk(w, { palette = 'vedic_gold' } = {}) {
  const pal = palOf(palette);
  w.grade = 'night'; w.scene.background = new THREE.Color(pal.bg);
  const g = new THREE.Group(); g.name = 'astro-jyotish-desk';
  const wall = shadowed(new THREE.Mesh(new THREE.BoxGeometry(16, 8, 0.3), matte(pal.deep)), false); wall.position.set(0, 4, -5.2); g.add(wall);
  const table = shadowed(new THREE.Mesh(roundedBox(6.2, 2.2, 0.2, 0.08), matte('#3a1a12'))); table.rotation.x = -Math.PI / 2; table.position.set(0, 0.85, 0.6); g.add(table);
  for (const x of [-2.4, 2.4]) { const leg = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.85, 1.4), matte('#26100b'))); leg.position.set(x, 0.42, 0.6); g.add(leg); }
  const trim = new THREE.Mesh(new THREE.BoxGeometry(6.0, 0.03, 0.03), emis(pal.gold, 1.1)); trim.position.set(0, 0.87, -0.45); g.add(trim);
  // hanging lamp
  const lamp = new THREE.Mesh(new THREE.ConeGeometry(0.5, 0.35, 20, 1, true), matte(pal.gold)); lamp.position.set(0, 3.6, 0.2); g.add(lamp);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.14, 16, 12), emis(pal.cyan, 1.8, pal.gold)); bulb.position.set(0, 3.38, 0.2); g.add(bulb);
  const pt = new THREE.PointLight(pal.cyan, 18, 12, 2); pt.position.set(0, 3.2, 0.4); g.add(pt);
  w.scene.add(g);
  const { sun, hemi } = addDaylight(w.scene, { dir: [-0.4, 0.82, 0.45], sun: 1.3, hemi: 0.9, color: pal.cream, sky: pal.violet, ground: pal.bg });
  fitSun(sun, [0, 0], 11); w.sun = sun;
  w.scene.add(accentLight(pal.violet, 10, 14, [-2.2, 2.2, -1.5]));
  return { sun, hemi, palette: pal, group: g };
}

/** Short Roman rashi names around the 3D wheel. */
const RASHI = ['Mesh', 'Vrish', 'Mith', 'Kark', 'Simh', 'Kanya', 'Tula', 'Vrisc', 'Dhan', 'Makar', 'Kumbh', 'Meen'];

function textPlane(text, { w = 0.42, h = 0.16, color = '#fff3d6', bg = null, key, weight = 800, size = 46 } = {}) {
  const tex = paintedTexture(key || `astro-text-${text}|${color}|${bg || 'none'}|${w}x${h}`, 256, Math.max(64, Math.round(256 * (h / w))), (ctx, cw, ch) => {
    if (bg) { ctx.fillStyle = bg; ctx.fillRect(0, 0, cw, ch); } else ctx.clearRect(0, 0, cw, ch);
    ctx.fillStyle = color; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    fitCanvasText(ctx, text, cw / 2, ch / 2 + 2, cw - 14, size, weight);
  }, { repeat: false });
  const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: !bg, depthWrite: false, side: THREE.DoubleSide });
  if (!bg) blendKeepAlpha(mat, false);
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
}

/** Glowing bar between two 2D points in the XY plane (z = 0). */
function bar2D(a, b, thick, mat, z = 0) {
  const va = new THREE.Vector3(a[0], a[1], z), vb = new THREE.Vector3(b[0], b[1], z);
  const len = va.distanceTo(vb);
  const m = new THREE.Mesh(new THREE.BoxGeometry(thick, len, thick), mat);
  m.position.copy(va.clone().add(vb).multiplyScalar(0.5));
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), vb.clone().sub(va).normalize());
  return m;
}

/** 3D zodiac wheel in the XY plane facing the camera: rings, 12 sectors, rashi labels. */
export function makeZodiacWheel3D({ palette = 'cosmic', radius = 1.15 } = {}) {
  const pal = palOf(palette);
  const g = new THREE.Group(); g.name = 'zodiac-wheel';
  const gold = emis(pal.gold, 1.25), soft = emis(pal.violet, 0.8, pal.violet);
  for (const [r, tube, mat] of [[radius, 0.045, gold], [radius * 0.76, 0.028, soft], [radius * 0.24, 0.03, gold]]) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(r, tube, 10, 72), mat); g.add(ring);
  }
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const p0 = [Math.cos(a) * radius * 0.26, Math.sin(a) * radius * 0.26];
    const p1 = [Math.cos(a) * radius * 0.75, Math.sin(a) * radius * 0.75];
    g.add(bar2D(p0, p1, 0.022, gold));
    const lab = textPlane(RASHI[i], { w: radius * 0.3, h: radius * 0.12, color: pal.cream, key: `rashi-${RASHI[i]}|${pal.cream}` });
    lab.position.set(Math.cos(a) * radius * 0.88, Math.sin(a) * radius * 0.88, 0.02);
    g.add(lab);
    const dot = new THREE.Mesh(new THREE.SphereGeometry(0.032, 10, 8), emis(pal.cyan, 1.4)); dot.position.set(Math.cos(a) * radius, Math.sin(a) * radius, 0); g.add(dot);
  }
  const hub = new THREE.Mesh(new THREE.SphereGeometry(radius * 0.09, 18, 14), emis(pal.cyan, 1.3)); hub.position.z = 0.04; g.add(hub);
  return g;
}

/** 3D North Indian kundli chart: square frame, diamond, house lines, house numbers. */
export function makeKundli3D({ palette = 'vedic_gold', size = 1.55 } = {}) {
  const pal = palOf(palette);
  const g = new THREE.Group(); g.name = 'kundli-3d';
  const gold = emis(pal.gold, 1.2), soft = emis(pal.violet, 0.8);
  const s = size / 2, pts = [[-s, -s], [s, -s], [s, s], [-s, s]], mids = [[0, -s], [s, 0], [0, s], [-s, 0]];
  for (let i = 0; i < 4; i++) {
    g.add(bar2D(pts[i], pts[(i + 1) % 4], 0.045, gold));
    g.add(bar2D(mids[i], pts[(i + 1) % 4], 0.03, soft));
    g.add(bar2D(mids[i], pts[(i + 3) % 4], 0.03, soft));
  }
  const d = s * 0.72, dia = [[0, -d], [d, 0], [0, d], [-d, 0]];
  for (let i = 0; i < 4; i++) g.add(bar2D(dia[i], dia[(i + 1) % 4], 0.035, gold));
  // house numbers around the chart
  const labels = [[0, -s * 0.62, '1'], [s * 0.62, 0, '2'], [s * 0.3, -s * 0.3, '3'], [0, -s * 0.28, '4'], [-s * 0.3, -s * 0.3, '5'], [-s * 0.62, 0, '6'], [-s * 0.3, s * 0.3, '7'], [0, s * 0.28, '8'], [s * 0.3, s * 0.3, '9'], [s * 0.62, 0, '10'], [0, s * 0.62, '11'], [-s * 0.3, s * 0.3, '12']];
  for (const [x, y, n] of labels) {
    const lab = textPlane(n, { w: 0.22, h: 0.18, color: pal.cream, key: `kundli-n-${n}|${pal.cream}` });
    lab.position.set(x, y, 0.05); g.add(lab);
  }
  const core = new THREE.Mesh(new THREE.SphereGeometry(0.07, 16, 12), emis(pal.cyan, 1.4)); core.position.z = 0.05; g.add(core);
  return g;
}

const PLANET_COLORS = {
  Surya: ['#ffb347', '#ff8a1e'], Chandra: ['#dfe7ff', '#9fb4e8'], Mangal: ['#ef6a5a', '#b83224'], Budh: ['#6fd9a4', '#2e9e72'],
  Guru: ['#f4c76b', '#c98a2e'], Shukra: ['#ffd7e6', '#e78fb3'], Shani: ['#8fa6d8', '#4c63a8'], Rahu: ['#8b5cf6', '#4c1d95'], Ketu: ['#c08457', '#7c4a2d'],
};

/** Navagraha planet sphere with glow and optional ring (Shani). */
export function makePlanet(name = 'Guru', { radius = 0.28, ring = name === 'Shani' } = {}) {
  const [col, em] = PLANET_COLORS[name] || PLANET_COLORS.Guru;
  const g = new THREE.Group(); g.name = `planet-${name}`;
  const mat = glow(lambert(col, { emissive: em, emissiveIntensity: 0.6 }), 0.6);
  const ball = new THREE.Mesh(new THREE.SphereGeometry(radius, 28, 20), mat); ball.castShadow = true; g.add(ball);
  if (ring) { const r = new THREE.Mesh(new THREE.TorusGeometry(radius * 1.7, radius * 0.09, 8, 48), emis(col, 1.0)); r.rotation.x = Math.PI / 2.4; g.add(r); }
  g.userData.ball = ball;
  g.userData.update = (t) => { ball.rotation.y = t * 0.5; };
  return g;
}

/** 3D orbit system: concentric tilted rings with planets moving around a glowing Sun. */
export function makeOrbitSystem({ palette = 'cosmic', radius = 1.35, names = ['Chandra', 'Budh', 'Shukra', 'Surya', 'Mangal', 'Guru', 'Shani'] } = {}) {
  const pal = palOf(palette);
  const g = new THREE.Group(); g.name = 'orbit-system';
  g.rotation.x = 0.62;
  const sun = new THREE.Mesh(new THREE.SphereGeometry(0.26, 28, 20), emis(pal.gold, 1.6, pal.cream)); g.add(sun);
  const light = new THREE.PointLight(pal.gold, 12, 10, 2); g.add(light);
  const bodies = [];
  names.forEach((name, i) => {
    const r = radius * (0.34 + i * 0.11);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(r, 0.012, 6, 72), emis(pal.cyan, 0.55, pal.violet));
    ring.rotation.x = Math.PI / 2; g.add(ring);
    const planet = makePlanet(name, { radius: 0.13 + (i % 3) * 0.035 });
    planet.userData.orbit = { r, speed: 0.35 + i * 0.09, phase: i * 1.7 };
    g.add(planet); bodies.push(planet);
  });
  g.userData.update = (t) => {
    sun.rotation.y = t * 0.3;
    for (const p of bodies) {
      const o = p.userData.orbit, a = o.phase + t * o.speed;
      p.position.set(Math.cos(a) * o.r, 0, Math.sin(a) * o.r);
      p.userData.update?.(t);
    }
  };
  return g;
}

/** Glowing 3D yantra: concentric rings and rotated squares. */
export function makeYantra({ palette = 'cosmic', radius = 1.1 } = {}) {
  const pal = palOf(palette);
  const g = new THREE.Group(); g.name = 'yantra';
  const gold = emis(pal.gold, 1.2), soft = emis(pal.violet, 0.85), cyan = emis(pal.cyan, 1.2);
  for (const [r, t, m] of [[radius, 0.04, gold], [radius * 0.74, 0.028, soft], [radius * 0.46, 0.028, gold], [radius * 0.2, 0.03, cyan]]) g.add(new THREE.Mesh(new THREE.TorusGeometry(r, t, 10, 64), m));
  for (const [r, rot, m] of [[radius * 0.62, 0, gold], [radius * 0.62, Math.PI / 4, soft]]) {
    const pts = [0, 1, 2, 3].map((i) => { const a = rot + (i * Math.PI) / 2 + Math.PI / 4; return [Math.cos(a) * r, Math.sin(a) * r]; });
    for (let i = 0; i < 4; i++) g.add(bar2D(pts[i], pts[(i + 1) % 4], 0.025, m));
  }
  for (const [rot, m] of [[0, cyan], [Math.PI, cyan]]) {
    const pts = [0, 1, 2].map((i) => { const a = rot + (i * Math.PI * 2) / 3 - Math.PI / 2; return [Math.cos(a) * radius * 0.66, Math.sin(a) * radius * 0.66]; });
    for (let i = 0; i < 3; i++) g.add(bar2D(pts[i], pts[(i + 1) % 3], 0.022, m));
  }
  const core = new THREE.Mesh(new THREE.SphereGeometry(0.09, 16, 12), cyan); core.position.z = 0.03; g.add(core);
  return g;
}

/** Clay diya with flickering flame and warm point light. */
export function makeDiya({ palette = 'vedic_gold', scale = 1 } = {}) {
  const pal = palOf(palette);
  const g = new THREE.Group(); g.name = 'diya'; g.scale.setScalar(scale);
  const bowl = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.14, 0.11, 22), matte('#7a4424')); bowl.position.y = 0.055; g.add(bowl);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.23, 0.022, 8, 28), matte(pal.gold)); rim.rotation.x = Math.PI / 2; rim.position.y = 0.115; g.add(rim);
  const flameMat = glow(lambert(pal.gold, { emissive: pal.cyan, emissiveIntensity: 1.6 }), 1);
  const flame = new THREE.Mesh(new THREE.ConeGeometry(0.065, 0.22, 12), flameMat); flame.position.y = 0.25; g.add(flame);
  const light = new THREE.PointLight(pal.cyan, 7, 4.5, 2); light.position.y = 0.3; g.add(light);
  g.userData.update = (t) => { const f = 0.82 + 0.18 * Math.sin(t * 9) + 0.08 * Math.sin(t * 17); flame.scale.set(1, f, 1); light.intensity = 6 + 1.8 * Math.sin(t * 11); };
  return g;
}

/** Parchment scroll with optional Roman text lines. */
export function makeScroll({ text = '', palette = 'vedic_gold', w = 1.2, h = 0.62 } = {}) {
  const pal = palOf(palette);
  const g = new THREE.Group(); g.name = 'scroll';
  const tex = paintedTexture(`astro-scroll-${text}|${w}x${h}`, 512, Math.round(512 * (h / w)), (ctx, cw, ch) => {
    const grad = ctx.createLinearGradient(0, 0, 0, ch); grad.addColorStop(0, '#f7e3b8'); grad.addColorStop(1, '#e6c98f');
    ctx.fillStyle = grad; ctx.fillRect(0, 0, cw, ch);
    ctx.strokeStyle = '#9a6a2a'; ctx.lineWidth = 6; ctx.strokeRect(5, 5, cw - 10, ch - 10);
    ctx.fillStyle = '#3b1a10'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    const lines = text.split('\n').slice(0, 3);
    lines.forEach((ln, i) => fitCanvasText(ctx, ln, cw / 2, ch * (i + 1) / (lines.length + 1), cw - 50, Math.round(ch * 0.2), 800));
  }, { repeat: false });
  const paper = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshLambertMaterial({ map: tex, emissive: '#3a2410', emissiveIntensity: 0.25, side: THREE.DoubleSide }));
  g.add(paper);
  for (const s of [-1, 1]) { const roll = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, h + 0.08, 12), matte('#7a4c22')); roll.position.x = s * (w / 2 + 0.03); g.add(roll); }
  return g;
}

/** Constellation: glowing star nodes joined by thin gold lines in the XY plane. */
export function makeConstellation(points = [[-0.9, 0.3], [-0.35, 0.65], [0.15, 0.35], [0.65, 0.72], [1.0, 0.2]], { palette = 'cosmic' } = {}) {
  const pal = palOf(palette);
  const g = new THREE.Group(); g.name = 'constellation';
  const gold = emis(pal.gold, 1.1), star = emis(pal.cyan, 1.5, pal.cream);
  for (let i = 0; i < points.length - 1; i++) g.add(bar2D(points[i], points[i + 1], 0.018, gold));
  for (const [x, y] of points) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 10), star); s.position.set(x, y, 0); g.add(s); }
  return g;
}
