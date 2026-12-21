// Business & Finance pro pack: dark studio, boardroom, city finance sets and 3D data props.
// All geometry is procedural three.js; deterministic pure functions of time.
import * as THREE from 'three';
import { glow, blendKeepAlpha } from '../core.js';
import { lambert, merge, place, roundedBox, contactShadow } from '../geom.js';
import { paintedTexture, rng } from '../textures.js';
import { addDaylight, fitSun } from '../sets.js';
import { BIZ, makeLabel, accentLight, matte } from './themes.js';

const shadowed = (m, cast = true) => { m.castShadow = cast; m.receiveShadow = true; return m; };
const emissiveMat = (color, k = 1.0, base = color) => glow(lambert(base, { emissive: color, emissiveIntensity: k }), 1);

/** Paint a dark night skyline with lit windows. */
function skylineTexture(key = 'biz-skyline', tint = '#5aa2ff') {
  return paintedTexture(key, 1024, 512, (ctx, w, h) => {
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, '#060b18'); g.addColorStop(0.65, '#0f1c3a'); g.addColorStop(1, '#1a2c52');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    const r = rng(77);
    let x = 0;
    while (x < w) {
      const bw = 34 + Math.floor(r() * 60), bh = 130 + Math.floor(r() * 250), y0 = h - bh;
      ctx.fillStyle = `rgb(${10 + Math.floor(r() * 14)},${20 + Math.floor(r() * 22)},${44 + Math.floor(r() * 30)})`;
      ctx.fillRect(x, y0, bw, bh);
      ctx.fillStyle = tint; ctx.globalAlpha = 0.18; ctx.fillRect(x, y0, bw, 3); ctx.globalAlpha = 1;
      for (let wy = y0 + 12; wy < h - 8; wy += 14) for (let wx = x + 6; wx < x + bw - 6; wx += 12) {
        if (r() < 0.34) { ctx.fillStyle = r() < 0.7 ? '#ffd98a' : '#9fd2ff'; ctx.globalAlpha = 0.5 + r() * 0.5; ctx.fillRect(wx, wy, 5, 7); }
      }
      ctx.globalAlpha = 1; x += bw + 4 + Math.floor(r() * 10);
    }
  }, { repeat: false });
}

/** Dark anchor studio: slate floor, panel wall, glowing LED bars, low desk. */
export function buildStudio(w, { accent = BIZ.accent } = {}) {
  w.grade = 'interior'; w.scene.background = new THREE.Color(BIZ.navy);
  const g = new THREE.Group(); g.name = 'biz-studio';
  const floor = shadowed(new THREE.Mesh(new THREE.PlaneGeometry(30, 30).rotateX(-Math.PI / 2), matte(BIZ.slate))); floor.receiveShadow = true; g.add(floor);
  // back wall panels
  const wall = shadowed(new THREE.Mesh(new THREE.BoxGeometry(18, 8, 0.3), matte(BIZ.panel)), false); wall.position.set(0, 4, -6.2); g.add(wall);
  for (const x of [-5.2, -2.6, 0, 2.6, 5.2]) {
    const panel = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.14, 5.2, 0.16), matte(BIZ.edge)), false);
    panel.position.set(x, 3.1, -6.0); g.add(panel);
  }
  // glowing LED strips
  for (const [x, col] of [[-3.8, accent], [-1.3, BIZ.blue], [1.3, accent], [3.8, BIZ.blue]]) {
    const bar = new THREE.Mesh(new THREE.BoxGeometry(0.07, 4.2, 0.05), emissiveMat(col, 1.5));
    bar.position.set(x, 3.2, -5.95); g.add(bar);
  }
  // low desk at the bottom edge
  const desk = shadowed(new THREE.Mesh(roundedBox(6.4, 1.0, 0.16, 0.05), matte('#0d1629'))); desk.rotation.x = -Math.PI / 2; desk.position.set(0, 0.72, 1.75); g.add(desk);
  const edge = new THREE.Mesh(new THREE.BoxGeometry(6.2, 0.03, 0.03), emissiveMat(accent, 1.2)); edge.position.set(0, 0.72, 1.26); g.add(edge);
  w.scene.add(g);
  const { sun, hemi } = addDaylight(w.scene, { dir: [-0.35, 0.85, 0.55], sun: 1.9, hemi: 1.2, color: '#ffffff', sky: '#4966ff', ground: '#0a1020' });
  fitSun(sun, [0, 0], 11); w.sun = sun;
  w.scene.add(accentLight(accent, 14, 12, [2.4, 2.2, 1.4]), accentLight(BIZ.blue, 10, 12, [-2.4, 2.0, -1.2]));
  return { sun, hemi, group: g };
}

/** Boardroom: long table, chair silhouettes, glass window wall with a glowing city skyline. */
export function buildBoardroom(w, { accent = BIZ.accent } = {}) {
  w.grade = 'interior'; w.scene.background = new THREE.Color(BIZ.navy);
  const g = new THREE.Group(); g.name = 'biz-boardroom';
  const floor = shadowed(new THREE.Mesh(new THREE.PlaneGeometry(30, 30).rotateX(-Math.PI / 2), matte('#0c1426'))); g.add(floor);
  // window wall with skyline
  const sky = skylineTexture('biz-skyline-boardroom');
  const view = new THREE.Mesh(new THREE.PlaneGeometry(16, 7.4), glow(lambert('#ffffff', { map: sky, emissive: '#ffffff', emissiveMap: sky, emissiveIntensity: 0.65 }), 0.35));
  view.position.set(0, 4.1, -7.4); g.add(view);
  // window mullions
  for (const x of [-6, -2, 2, 6]) { const m = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.16, 7.4, 0.2), matte('#050a14')), false); m.position.set(x, 4.1, -7.25); g.add(m); }
  const sill = shadowed(new THREE.Mesh(new THREE.BoxGeometry(16.4, 0.2, 0.3), matte('#050a14')), false); sill.position.set(0, 0.45, -7.25); g.add(sill);
  // table
  const table = shadowed(new THREE.Mesh(roundedBox(6.2, 1.7, 0.18, 0.08), matte('#13203a'))); table.rotation.x = -Math.PI / 2; table.position.set(0, 0.82, 1.1); g.add(table);
  for (const x of [-2.4, 2.4]) { const leg = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.8, 1.2), matte('#0a1222'))); leg.position.set(x, 0.4, 1.1); g.add(leg); }
  const trim = new THREE.Mesh(new THREE.BoxGeometry(6.0, 0.03, 0.03), emissiveMat(accent, 1.1)); trim.position.set(0, 0.83, 0.26); g.add(trim);
  // chair silhouettes behind the table
  for (const x of [-2.0, -0.9, 1.0, 2.1]) {
    const back = shadowed(new THREE.Mesh(roundedBox(0.52, 0.85, 0.12, 0.06), matte('#070d1a'))); back.position.set(x, 1.15, -0.35); g.add(back);
    const post = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.75, 8), matte('#070d1a'))); post.position.set(x, 0.42, -0.35); g.add(post);
  }
  w.scene.add(g);
  const { sun, hemi } = addDaylight(w.scene, { dir: [-0.4, 0.82, 0.5], sun: 1.7, hemi: 1.0, color: '#eaf2ff', sky: '#3f5cff', ground: '#0a1020' });
  fitSun(sun, [0, 0], 11); w.sun = sun;
  w.scene.add(accentLight(accent, 15, 12, [2.2, 2.4, 0.2]), accentLight(BIZ.blue, 8, 12, [-2.6, 2.2, -3]));
  return { sun, hemi, group: g };
}

/** Night city finance set: bank facade with columns and glowing skyline. */
export function buildCityFinance(w, { accent = BIZ.accent } = {}) {
  w.grade = 'night'; w.scene.background = new THREE.Color('#040814');
  const g = new THREE.Group(); g.name = 'biz-city';
  const ground = shadowed(new THREE.Mesh(new THREE.PlaneGeometry(40, 40).rotateX(-Math.PI / 2), matte('#0a1120'))); g.add(ground);
  const sky = skylineTexture('biz-skyline-city');
  const far = new THREE.Mesh(new THREE.PlaneGeometry(34, 12), glow(lambert('#ffffff', { map: sky, emissive: '#ffffff', emissiveMap: sky, emissiveIntensity: 0.55 }), 0.3));
  far.position.set(0, 5.4, -16); g.add(far);
  // bank facade: steps, four columns, pediment
  const stone = matte('#1a2742');
  const steps = shadowed(new THREE.Mesh(new THREE.BoxGeometry(9.5, 0.45, 4.4), stone)); steps.position.set(0, 0.225, -4.4); g.add(steps);
  const base = shadowed(new THREE.Mesh(new THREE.BoxGeometry(8.6, 0.4, 3.6), stone)); base.position.set(0, 0.62, -4.5); g.add(base);
  for (const x of [-3.0, -1.0, 1.0, 3.0]) {
    const col = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.32, 5.2, 16), matte('#223254'))); col.position.set(x, 3.4, -5.2); g.add(col);
    const cap = shadowed(new THREE.Mesh(new THREE.BoxGeometry(0.78, 0.24, 0.78), stone)); cap.position.set(x, 6.1, -5.2); g.add(cap);
  }
  const ent = shadowed(new THREE.Mesh(new THREE.BoxGeometry(8.4, 0.55, 1.2), stone)); ent.position.set(0, 6.55, -5.0); g.add(ent);
  const ped = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.001, 5.6, 1.6, 4, 1), stone)); ped.rotation.y = Math.PI / 4; ped.scale.set(1.0, 1, 0.24); ped.position.set(0, 7.6, -5.0); g.add(ped);
  const line = new THREE.Mesh(new THREE.BoxGeometry(8.4, 0.06, 0.06), emissiveMat(accent, 1.3)); line.position.set(0, 6.2, -4.35); g.add(line);
  // plaza light strips
  for (const x of [-3.6, 0, 3.6]) { const s = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.02, 2.6), emissiveMat(BIZ.blue, 1.0)); s.position.set(x, 0.47, -1.8); g.add(s); }
  w.scene.add(g);
  const { sun, hemi } = addDaylight(w.scene, { dir: [-0.45, 0.8, 0.45], sun: 1.6, hemi: 1.1, color: '#bcd2ff', sky: '#3958ff', ground: '#050912' });
  fitSun(sun, [0, -2], 14); w.sun = sun;
  w.scene.add(accentLight(accent, 16, 16, [3.2, 2.4, -1.5]), accentLight(BIZ.blue, 10, 16, [-3.2, 2.0, -2.0]));
  return { sun, hemi, group: g };
}

/** 3D candlestick chart from [{o,c,h,l}] or [{v,up}]. Origin at base centre. */
export function makeCandleChart(data = [{ o: 100, c: 106, h: 108, l: 99 }, { o: 106, c: 103, h: 107, l: 101 }, { o: 103, c: 109, h: 111, l: 102 }, { o: 109, c: 112, h: 114, l: 107 }], { w = 1.7, h = 1.05, up = BIZ.green, down = BIZ.red, accent = BIZ.accent } = {}) {
  const g = new THREE.Group(); g.name = 'candle-chart';
  const rows = data.map((d) => d.c !== undefined ? d : { o: d.v * 0.94, c: d.v, h: d.v * 1.04, l: d.v * 0.9 });
  const lo = Math.min(...rows.map((d) => d.l)), hi = Math.max(...rows.map((d) => d.h)), range = Math.max(1e-6, hi - lo);
  const n = rows.length, step = w / n, bw = step * 0.52;
  const matUp = emissiveMat(up, 0.75, up), matDown = emissiveMat(down, 0.75, down);
  const axis = new THREE.Mesh(new THREE.BoxGeometry(w + 0.1, 0.025, 0.06), matte(BIZ.edge)); axis.position.y = -0.02; g.add(axis);
  rows.forEach((d, i) => {
    const x = -w / 2 + step * (i + 0.5), y0 = ((d.o - lo) / range) * h, y1 = ((d.c - lo) / range) * h;
    const bodyH = Math.max(0.035, Math.abs(y1 - y0)), bodyY = (y0 + y1) / 2;
    const col = d.c >= d.o ? matUp : matDown;
    const body = new THREE.Mesh(new THREE.BoxGeometry(bw, bodyH, 0.12), col); body.position.set(x, bodyY, 0); body.castShadow = true; g.add(body);
    const wy0 = ((d.l - lo) / range) * h, wy1 = ((d.h - lo) / range) * h;
    const wick = new THREE.Mesh(new THREE.BoxGeometry(0.035, Math.max(0.02, wy1 - wy0), 0.035), col); wick.position.set(x, (wy0 + wy1) / 2, 0); g.add(wick);
  });
  // accent trend line above the candles
  const pts = rows.map((d, i) => [-w / 2 + step * (i + 0.5), ((d.c - lo) / range) * h + 0.14, 0.1]);
  for (let i = 0; i < pts.length - 1; i++) {
    const a = new THREE.Vector3(...pts[i]), b = new THREE.Vector3(...pts[i + 1]), len = a.distanceTo(b);
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, len, 6), emissiveMat(accent, 1.4));
    m.position.copy(a.clone().add(b).multiplyScalar(0.5));
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
    g.add(m);
  }
  return g;
}

/** 3D bar chart from numeric values. Origin at base centre. */
export function makeBarChart(values = [0.45, 0.7, 0.55, 0.9], { w = 1.7, h = 1.0, color = BIZ.blue, accent = BIZ.accent } = {}) {
  const g = new THREE.Group(); g.name = 'bar-chart';
  const max = Math.max(...values, 1e-6), n = values.length, step = w / n, bw = step * 0.58;
  const base = matte(color), top = emissiveMat(accent, 1.2);
  const axis = new THREE.Mesh(new THREE.BoxGeometry(w + 0.1, 0.025, 0.08), matte(BIZ.edge)); axis.position.y = -0.02; g.add(axis);
  values.forEach((v, i) => {
    const bh = Math.max(0.06, (v / max) * h), x = -w / 2 + step * (i + 0.5);
    const bar = new THREE.Mesh(new THREE.BoxGeometry(bw, bh, 0.22), base); bar.position.set(x, bh / 2, 0); bar.castShadow = true; g.add(bar);
    const cap = new THREE.Mesh(new THREE.BoxGeometry(bw * 1.04, 0.035, 0.24), top); cap.position.set(x, bh + 0.02, 0); g.add(cap);
  });
  return g;
}

/** 3D glowing line chart from numeric values. Origin at base centre. */
export function makeLineChart3D(values = [0.25, 0.42, 0.36, 0.66, 0.86], { w = 1.8, h = 1.0, color = BIZ.accent } = {}) {
  const g = new THREE.Group(); g.name = 'line-chart';
  const max = Math.max(...values, 1e-6), n = values.length, step = w / Math.max(1, n - 1);
  const mat = emissiveMat(color, 1.5);
  const pts = values.map((v, i) => new THREE.Vector3(-w / 2 + step * i, (v / max) * h, 0));
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1], len = a.distanceTo(b);
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, len, 8), mat);
    m.position.copy(a.clone().add(b).multiplyScalar(0.5));
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
    g.add(m);
  }
  for (const p of pts) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.065, 16, 12), mat); s.position.copy(p); g.add(s); }
  const axis = new THREE.Mesh(new THREE.BoxGeometry(w + 0.1, 0.025, 0.08), matte(BIZ.edge)); axis.position.y = -0.02; g.add(axis);
  return g;
}

/** Scrolling ticker tape plane. Returns a group with userData.update(t). */
export function makeTickerTape(text = 'INFLATION 3.2%   |   RATES HOLD   |   JOBS UP   |   ', { w = 4.6, h = 0.34, color = BIZ.accent, bg = BIZ.slate } = {}) {
  const tex = paintedTexture(`biz-ticker-${text}|${color}|${bg}`, 2048, 128, (ctx, cw, ch) => {
    ctx.fillStyle = bg; ctx.fillRect(0, 0, cw, ch);
    ctx.fillStyle = color; ctx.font = '800 62px Montserrat, sans-serif'; ctx.textBaseline = 'middle';
    const tw = ctx.measureText(text).width || 1;
    for (let x = 10; x < cw; x += tw) ctx.fillText(text, x, ch / 2 + 4);
  });
  tex.wrapS = THREE.RepeatWrapping; tex.repeat.set(1, 1);
  const g = new THREE.Group(); g.name = 'ticker-tape';
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide }));
  g.add(mesh);
  g.userData.update = (t) => { tex.offset.x = (t * 0.08) % 1; };
  return g;
}

/** Emissive 3D globe on a stand with orbit rings. */
export function makeGlobe({ radius = 0.55, color = BIZ.blue, accent = BIZ.accent } = {}) {
  const g = new THREE.Group(); g.name = 'pro-globe';
  const sphere = new THREE.Mesh(new THREE.SphereGeometry(radius, 32, 24), glow(lambert('#16305e', { emissive: color, emissiveIntensity: 0.45 }), 0.5)); sphere.castShadow = true; g.add(sphere);
  for (const [rx, rz, c] of [[Math.PI / 2, 0, accent], [0, Math.PI / 2.6, BIZ.cyan || '#5ad7ff']]) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(radius * 1.18, 0.018, 8, 64), emissiveMat(c, 1.4)); ring.rotation.set(rx, 0, rz); g.add(ring);
  }
  const stand = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 0.08, 16), matte(BIZ.edge))); stand.position.y = -radius - 0.16; g.add(stand);
  const stem = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.16, 8), matte(BIZ.edge))); stem.position.y = -radius - 0.08; g.add(stem);
  return g;
}

/** Gold coin stack. */
export function makeCoinStack(n = 5, { color = BIZ.gold, radius = 0.2 } = {}) {
  const g = new THREE.Group(); g.name = 'coin-stack';
  const mat = glow(lambert(color, { emissive: color, emissiveIntensity: 0.35 }), 0.5);
  for (let i = 0; i < n; i++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(radius, radius, 0.065, 24), mat); c.position.set((i % 2 ? 0.02 : -0.01), 0.035 + i * 0.07, 0); c.castShadow = true; g.add(c); }
  return g;
}

/** Bank vault door: rounded slab, dial, handle, glowing ring. */
export function makeVault({ w = 1.4, h = 1.4, d = 0.65, accent = BIZ.accent } = {}) {
  const g = new THREE.Group(); g.name = 'vault';
  const body = shadowed(new THREE.Mesh(roundedBox(w, h, d, 0.08), matte('#1a2742'))); body.position.y = h / 2; g.add(body);
  const door = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(w * 0.34, w * 0.34, 0.12, 32), matte('#223356'))); door.rotation.x = Math.PI / 2; door.position.set(0, h * 0.52, d / 2 + 0.04); g.add(door);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(w * 0.36, 0.035, 10, 48), emissiveMat(accent, 1.4)); ring.position.set(0, h * 0.52, d / 2 + 0.11); g.add(ring);
  const dial = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.12, 20), matte(BIZ.gold))); dial.rotation.x = Math.PI / 2; dial.position.set(0, h * 0.52, d / 2 + 0.16); g.add(dial);
  for (const [x, y] of [[-w * 0.36, 0.22], [w * 0.36, 0.22], [-w * 0.36, h - 0.22], [w * 0.36, h - 0.22]]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.045, 10, 8), matte(BIZ.muted)); b.position.set(x, y, d / 2 + 0.02); g.add(b); }
  return g;
}

/** Label plate for percentages, rate numbers or short callouts. */
export function makeBadge(text, { w = 1.25, h = 0.62, color = BIZ.accent, sub = '' } = {}) {
  return makeLabel({ text, sub, w, h, bg: BIZ.slate, color: BIZ.white, accent: color });
}