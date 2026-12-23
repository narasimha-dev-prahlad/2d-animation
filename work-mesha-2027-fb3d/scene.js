// Mesha 2027 Rashifal — Facebook 3D edition (Style 6, Astrology pro pack).
// Same Hindi voiceover and 24 slide boundaries as work-mesha-2027-vertical; all visuals rebuilt in 3D.
// Roman Hinglish labels only, zero Devanagari, no deity figures.
import * as THREE from 'three';
import {
  ASTRO, buildCosmos, buildTempleNight, buildJyotishDesk,
  makeZodiacWheel3D, makeKundli3D, makePlanet, makeOrbitSystem, makeYantra,
  makeDiya, makeScroll, makeConstellation, makeLabel,
  paintedTexture, blendKeepAlpha, fitCanvasText, lambert, roundedBox, glow,
  World, keyedCamera, film,
} from 'cutout';
import WORDS from './words.js';

// 24 shot boundaries in seconds (identical to the 2D vertical film, from timing.json).
const B = [0.0, 1.95, 4.86, 7.24, 10.83, 14.42, 17.27, 20.12, 22.758, 25.319, 27.88, 30.613, 33.345, 35.868,
  38.39, 40.935, 43.198, 45.46, 47.62, 49.78, 52.69, 55.6, 57.762, 59.861, 62.46];

const eo = (u) => 1 - Math.pow(1 - Math.min(1, Math.max(0, u)), 3);

function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath(); ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
}

function textPlane(text, { w = 1.2, h = 0.2, color = '#fff3d6', weight = 800, size = 54, key = text } = {}) {
  const tex = paintedTexture(`fb-text-${key}`, 512, Math.max(64, Math.round(512 * h / w)), (ctx, cw, ch) => {
    ctx.clearRect(0, 0, cw, ch);
    ctx.fillStyle = color; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    fitCanvasText(ctx, text, cw / 2, ch / 2 + 2, cw - 16, size, weight);
  }, { repeat: false });
  const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, side: THREE.DoubleSide });
  blendKeepAlpha(mat, false);
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
}

function notePlane(lines, { w = 2.2, h = 0.3, color = '#fff3d6', key = 'note' } = {}) {
  const TW = 1024, TH = Math.round(TW * h / w);
  const tex = paintedTexture(`fb-note-${key}`, TW, TH, (ctx, cw, ch) => {
    ctx.clearRect(0, 0, cw, ch);
    ctx.fillStyle = color; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    lines.forEach((ln, i) => fitCanvasText(ctx, ln, cw / 2, ch * (i + 1) / (lines.length + 1), cw - 40, Math.round(ch * 0.36), 800));
  }, { repeat: false });
  const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, side: THREE.DoubleSide });
  blendKeepAlpha(mat, false);
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
}

function banner(text, sub, pal, accent) {
  const l = makeLabel({ text, sub, w: 2.36, h: 0.58, bg: pal.bg, color: pal.cream, accent: accent || pal.gold });
  l.position.set(0, 2.78, 0.15);
  return l;
}

function pop(obj, t) {
  const k = eo(t / 0.35);
  obj.scale.setScalar(0.92 + 0.08 * k);
}

// 3D horizontal meter: dark panel + label + score + animated glowing fill bar.
function makeMeter(key, { label, score, color, pal, w = 2.32, h = 0.46 }) {
  const g = new THREE.Group();
  const TW = 768, TH = Math.round(TW * h / w);
  const tex = paintedTexture(`fb-meter-${key}`, TW, TH, (ctx) => {
    ctx.fillStyle = '#080b1e'; ctx.fillRect(0, 0, TW, TH);
    roundRect(ctx, 4, 4, TW - 8, TH - 8, 24); ctx.strokeStyle = color; ctx.lineWidth = 5; ctx.stroke();
    ctx.fillStyle = color; ctx.fillRect(6, 20, 12, TH - 40);
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.fillStyle = pal.cream; fitCanvasText(ctx, label, 42, TH * 0.34, TW - 240, 44, 800);
    ctx.textAlign = 'right'; ctx.fillStyle = color; fitCanvasText(ctx, `${score}%`, TW - 34, TH * 0.34, 150, 46, 900);
    roundRect(ctx, 42, TH * 0.62, TW - 84, 26, 13); ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.lineWidth = 2; ctx.stroke();
  }, { repeat: false });
  const face = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex }));
  g.add(face);
  const trackW = (TW - 84) / TW * w, barH = 0.062;
  const barY = -(TH * 0.62 + 13 - TH / 2) / TH * h;
  const fill = new THREE.Mesh(new THREE.PlaneGeometry(trackW, barH), new THREE.MeshBasicMaterial({ color }));
  fill.position.set(0, barY, 0.02); g.add(fill);
  g.userData.set = (u) => {
    const fw = trackW * (score / 100) * Math.max(0.015, Math.min(1, u));
    fill.scale.x = fw / trackW; fill.position.x = -trackW / 2 + fw / 2;
  };
  g.userData.set(0);
  return g;
}

// 3D benefit tile: rounded panel + glowing border + title/sub text.
function makeTile(key, { title, sub, color, pal, w = 1.02, h = 0.56 }) {
  const g = new THREE.Group();
  const box = new THREE.Mesh(roundedBox(w, h, 0.09, 0.06), lambert(pal.deep, { emissive: color, emissiveIntensity: 0.2 }));
  box.position.z = -0.05; g.add(box);
  const tex = paintedTexture(`fb-tile-${key}`, 512, Math.round(512 * h / w), (ctx, cw, ch) => {
    ctx.fillStyle = '#080b1e'; ctx.fillRect(0, 0, cw, ch);
    roundRect(ctx, 5, 5, cw - 10, ch - 10, 26); ctx.strokeStyle = color; ctx.lineWidth = 6; ctx.stroke();
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = color; fitCanvasText(ctx, title, cw / 2, ch * 0.38, cw - 56, Math.round(ch * 0.3), 900);
    ctx.fillStyle = pal.cream; fitCanvasText(ctx, sub, cw / 2, ch * 0.7, cw - 56, Math.round(ch * 0.13), 700);
  }, { repeat: false });
  const face = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex }));
  face.position.z = 0.03; g.add(face);
  return g;
}

// 3D month grid: 2 rows x 6, JUL-NOV highlighted gold.
function makeMonthGrid(key, { pal, w = 2.42, h = 0.68 }) {
  const g = new THREE.Group();
  const TW = 1024, TH = Math.round(TW * h / w);
  const months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
  const tex = paintedTexture(`fb-months-${key}`, TW, TH, (ctx, cw, ch) => {
    ctx.fillStyle = '#080b1e'; ctx.fillRect(0, 0, cw, ch);
    const cwCell = (cw - 7 * 14) / 6, chCell = (ch - 3 * 12) / 2;
    months.forEach((m, i) => {
      const x = 14 + (i % 6) * (cwCell + 14), y = 12 + Math.floor(i / 6) * (chCell + 12);
      const best = i >= 6 && i <= 10;
      roundRect(ctx, x, y, cwCell, chCell, 20); ctx.fillStyle = best ? pal.gold : 'rgba(14,18,46,0.95)'; ctx.fill();
      ctx.strokeStyle = best ? pal.cream : pal.violet; ctx.lineWidth = 5; ctx.stroke();
      ctx.fillStyle = best ? '#1a0e00' : pal.cream; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      fitCanvasText(ctx, m, x + cwCell / 2, y + chCell / 2 + 2, cwCell - 18, Math.round(chCell * 0.52), 900);
    });
  }, { repeat: false });
  const face = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex }));
  face.position.z = 0.03; g.add(face);
  const back = new THREE.Mesh(roundedBox(w + 0.05, h + 0.05, 0.06, 0.04), lambert(pal.deep));
  back.position.z = -0.04; g.add(back);
  return g;
}

// 3D open book for the Hanuman Chalisa beat.
function makeBook(key, pal) {
  const g = new THREE.Group();
  for (const s of [-1, 1]) {
    const tex = paintedTexture(`fb-book-${key}-${s}`, 384, 512, (ctx, cw, ch) => {
      const grad = ctx.createLinearGradient(0, 0, 0, ch); grad.addColorStop(0, '#fff8e6'); grad.addColorStop(1, '#f0dcb0');
      ctx.fillStyle = grad; ctx.fillRect(0, 0, cw, ch);
      ctx.strokeStyle = '#b07a2a'; ctx.lineWidth = 10; ctx.strokeRect(5, 5, cw - 10, ch - 10);
      ctx.strokeStyle = '#7a4a1a'; ctx.lineWidth = 8;
      for (let i = 0; i < 6; i++) { const y = 120 + i * 58; ctx.beginPath(); ctx.moveTo(48, y); ctx.lineTo(cw - 48, y); ctx.stroke(); }
    }, { repeat: false });
    const page = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 0.78), new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide }));
    page.position.set(s * 0.31, 0, 0.02); page.rotation.y = -s * 0.16; g.add(page);
    const edge = new THREE.Mesh(roundedBox(0.6, 0.84, 0.09, 0.03), lambert('#f6e6c4'));
    edge.position.set(s * 0.31, 0, -0.04); edge.rotation.y = -s * 0.16; g.add(edge);
  }
  const spine = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.86, 12), lambert('#8a3b1a'));
  spine.position.set(0, 0, -0.02); g.add(spine);
  return g;
}

const CAM = (A, Bk, drift = [0.03, 0, -0.02], seed = 1, moveT = 1.35) => (w) => {
  const clampZ = (k, minZ) => ({ ...k, pos: [k.pos[0], k.pos[1], Math.max(minZ, k.pos[2])] });
  const A2 = clampZ(A, 4.95), B2 = clampZ(Bk, 4.45);
  const n = (k) => ({ ...k, pos: k.pos.map((v, i) => v + drift[i]), look: k.look.map((v, i) => v + drift[i]) });
  w.cameraFn = keyedCamera([
    { t: 0, ...A2 },
    { t: 0.4, ...n(A2), ease: 'linear' },
    { t: moveT, ...B2 },
  ], { drift, wobble: 0.05, seed });
};

// 1. Wheel intro
function s01() {
  const w = new World(); buildCosmos(w, { palette: 'cosmic' }); const P = ASTRO.cosmic;
  const yantra = makeYantra({ palette: 'cosmic', radius: 1.55 }); yantra.position.set(0, 1.32, -1.4); yantra.scale.setScalar(0.85); w.scene.add(yantra);
  const wheel = makeZodiacWheel3D({ palette: 'cosmic', radius: 1.05 }); wheel.position.set(0, 1.32, 0); w.scene.add(wheel);
  const label = banner('MESHA 2027 RASHIFAL', '12 RASHIYON KA BHAGYA CHAKRA', P); w.scene.add(label);
  w.onUpdate((t) => { wheel.rotation.z = t * 0.16; yantra.rotation.z = -t * 0.1; wheel.position.y = 1.32 + 0.025 * Math.sin(t * 1.1); pop(label, t); });
  CAM({ pos: [0.12, 1.4, 5.0], look: [0, 1.36, 0], fov: 60 }, { pos: [-0.1, 1.32, 4.35], look: [0, 1.36, 0], fov: 58 }, [0.03, 0, -0.02], 1)(w);
  return w;
}

// 2. Date scroll in temple night
function s02() {
  const w = new World(); buildTempleNight(w, { palette: 'vedic_gold' }); const P = ASTRO.vedic_gold;
  const constel = makeConstellation([[-0.9, 0.3], [-0.35, 0.65], [0.15, 0.35], [0.65, 0.72], [1.0, 0.2]], { palette: 'vedic_gold' });
  constel.position.set(0, 1.35, -1.2); constel.scale.setScalar(1.35); w.scene.add(constel);
  const scroll = makeScroll({ text: '3 JUNE 2027\nBADA TURN', palette: 'vedic_gold', w: 1.55, h: 0.8 }); scroll.position.set(0, 1.5, 0.25); w.scene.add(scroll);
  const d1 = makeDiya({ palette: 'vedic_gold', scale: 0.9 }); d1.position.set(-0.95, 0.03, 0.55); w.scene.add(d1);
  const d2 = makeDiya({ palette: 'vedic_gold', scale: 0.9 }); d2.position.set(0.95, 0.03, 0.55); w.scene.add(d2);
  const mangal = makePlanet('Mangal', { radius: 0.22 }); mangal.position.set(0.95, 0.75, 0.55); w.scene.add(mangal);
  const label = banner('3 JUNE 2027', 'AAPKI ZINDAGI KA BADA TURN', P); w.scene.add(label);
  w.onUpdate((t) => {
    scroll.rotation.y = 0.12 * Math.sin(t * 0.9); scroll.position.y = 1.5 + 0.02 * Math.sin(t * 1.2);
    d1.userData.update(t); d2.userData.update(t + 0.7); mangal.userData.update(t);
    pop(label, t);
  });
  CAM({ pos: [0.22, 1.36, 4.85], look: [0, 1.35, 0], fov: 60 }, { pos: [-0.16, 1.28, 4.2], look: [0, 1.38, 0], fov: 58 }, [0.03, 0, -0.02], 2)(w);
  return w;
}

// 3. Four fortune meters
function s03() {
  const w = new World(); buildCosmos(w, { palette: 'cosmic' }); const P = ASTRO.cosmic;
  const yantra = makeYantra({ palette: 'cosmic', radius: 1.55 }); yantra.position.set(0, 1.35, -1.6); yantra.scale.setScalar(0.9); w.scene.add(yantra);
  const items = [['CAREER & VYAPAR', 88, P.gold], ['DHAN & PAISA', 82, P.cyan], ['PREM & SAMBANDH', 76, P.rose], ['SEHAT & URJA', 80, P.gold]];
  items.forEach(([lbl, sc, col], i) => {
    const m = makeMeter(`s03-${i}`, { label: lbl, score: sc, color: col, pal: P }); m.position.set(0, 2.02 - i * 0.52, 0.15); w.scene.add(m);
    w.onUpdate((t) => m.userData.set(eo((t - 0.12 - i * 0.1) / 0.9)));
  });
  const label = banner('POORE SAAL KA BHAGYA', 'MESHA RASHI | ARIES', P); w.scene.add(label);
  w.onUpdate((t) => { yantra.rotation.z = -t * 0.1; pop(label, t); });
  CAM({ pos: [-0.15, 1.38, 5.05], look: [0, 1.35, 0], fov: 60 }, { pos: [0.12, 1.3, 4.45], look: [0, 1.38, 0], fov: 58 }, [0.025, 0, -0.02], 3)(w);
  return w;
}

// 4. Shani orbit system
function s04() {
  const w = new World(); buildCosmos(w, { palette: 'midnight' }); const P = ASTRO.midnight;
  const yantra = makeYantra({ palette: 'midnight', radius: 1.55 }); yantra.position.set(0, 1.3, -1.5); yantra.scale.setScalar(0.85); w.scene.add(yantra);
  const orbit = makeOrbitSystem({ palette: 'midnight', radius: 1.3 }); orbit.position.set(0, 1.22, 0); w.scene.add(orbit);
  const shani = makePlanet('Shani', { radius: 0.3 }); shani.position.set(0.7, 0.7, 0.35); w.scene.add(shani);
  const label = banner('SHANI DEV: MESHA MEIN ENTRY', 'GRAHA: SHANI | PEAK PHASE SHURU', P, P.cyan); w.scene.add(label);
  w.onUpdate((t) => {
    orbit.userData.update(t); orbit.rotation.z = 0.1 * Math.sin(t * 0.5); yantra.rotation.z = -t * 0.1;
    shani.userData.update(t); shani.position.y = 0.7 + 0.04 * Math.sin(t * 1.4); shani.rotation.y = t * 0.4;
    pop(label, t);
  });
  CAM({ pos: [0.45, 1.42, 4.95], look: [0, 1.3, 0], fov: 60 }, { pos: [-0.3, 1.25, 4.3], look: [0, 1.35, 0], fov: 58 }, [0.04, 0.01, -0.02], 4)(w);
  return w;
}

// 5. Kundli in temple + Shani
function s05() {
  const w = new World(); buildTempleNight(w, { palette: 'vedic_gold' }); const P = ASTRO.vedic_gold;
  const kundli = makeKundli3D({ palette: 'vedic_gold', size: 1.42 }); kundli.position.set(0, 1.35, -0.1); kundli.rotation.x = -0.12; w.scene.add(kundli);
  const d1 = makeDiya({ palette: 'vedic_gold', scale: 0.85 }); d1.position.set(-0.95, 0.02, 0.55); w.scene.add(d1);
  const d2 = makeDiya({ palette: 'vedic_gold', scale: 0.85 }); d2.position.set(0.95, 0.02, 0.55); w.scene.add(d2);
  const scroll = makeScroll({ text: 'SADHESATI\nPEAK PHASE', palette: 'vedic_gold', w: 1.2, h: 0.5 }); scroll.position.set(0, 0.34, 0.55); scroll.rotation.x = -0.55; w.scene.add(scroll);
  const shani = makePlanet('Shani', { radius: 0.24 }); shani.position.set(0.95, 1.95, 0.45); w.scene.add(shani);
  const label = banner('SHANI LAGNA MEIN', '1ST HOUSE | SADHESATI PEAK', P); w.scene.add(label);
  w.onUpdate((t) => {
    kundli.rotation.y = 0.16 * Math.sin(t * 0.6); kundli.position.y = 1.35 + 0.02 * Math.sin(t * 1.0);
    d1.userData.update(t); d2.userData.update(t + 0.7); shani.userData.update(t); shani.rotation.y = t * 0.5;
    scroll.position.y = 0.34 + 0.015 * Math.sin(t * 1.2); pop(label, t);
  });
  CAM({ pos: [0.22, 1.32, 4.85], look: [0, 1.25, 0], fov: 60 }, { pos: [-0.16, 1.22, 4.1], look: [0, 1.3, 0], fov: 58 }, [0.03, 0, -0.02], 5)(w);
  return w;
}

// 6. Sadesati pressure meters
function s06() {
  const w = new World(); buildCosmos(w, { palette: 'midnight' }); const P = ASTRO.midnight;
  const yantra = makeYantra({ palette: 'midnight', radius: 1.5 }); yantra.position.set(0, 1.4, -1.6); yantra.scale.setScalar(0.9); w.scene.add(yantra);
  const items = [['SADHESATI PRESSURE', 90, P.rose], ['DHAIRYA / SABR', 78, P.cyan], ['MEHNAT KA FAL', 72, P.gold]];
  items.forEach(([lbl, sc, col], i) => {
    const m = makeMeter(`s06-${i}`, { label: lbl, score: sc, color: col, pal: P }); m.position.set(0, 2.0 - i * 0.55, 0.15); w.scene.add(m);
    w.onUpdate((t) => m.userData.set(eo((t - 0.12 - i * 0.12) / 0.9)));
  });
  const label = banner('SADHESATI PRESSURE', 'GHABRAO MAT — RAASTA KHULEGA', P, P.cyan); w.scene.add(label);
  w.onUpdate((t) => { yantra.rotation.z = t * 0.1; pop(label, t); });
  CAM({ pos: [0.18, 1.38, 5.05], look: [0, 1.32, 0], fov: 60 }, { pos: [-0.14, 1.28, 4.45], look: [0, 1.36, 0], fov: 58 }, [0.03, 0, -0.02], 6)(w);
  return w;
}

// 7. 3 JUN -> 20 OCT timeline scrolls
function s07() {
  const w = new World(); buildTempleNight(w, { palette: 'vedic_gold' }); const P = ASTRO.vedic_gold;
  const sa = makeScroll({ text: '3 JUN', palette: 'vedic_gold', w: 0.95, h: 0.4 }); sa.position.set(-0.64, 1.55, 0.35); w.scene.add(sa);
  const sb = makeScroll({ text: '20 OCT', palette: 'vedic_gold', w: 0.95, h: 0.4 }); sb.position.set(0.64, 1.55, 0.35); w.scene.add(sb);
  const bar = new THREE.Mesh(roundedBox(0.9, 0.045, 0.045, 0.02), glow(lambert(P.gold, { emissive: P.cyan, emissiveIntensity: 1.2 }), 1));
  bar.position.set(0, 1.33, 0.38); w.scene.add(bar);
  const d1 = makeDiya({ palette: 'vedic_gold', scale: 0.85 }); d1.position.set(-0.8, 0.04, 0.55); w.scene.add(d1);
  const d2 = makeDiya({ palette: 'vedic_gold', scale: 0.85 }); d2.position.set(0.8, 0.04, 0.55); w.scene.add(d2);
  const shani = makePlanet('Shani', { radius: 0.24 }); shani.position.set(0, 0.85, 0.5); w.scene.add(shani);
  const label = banner('20 OCTOBER: SHANI VAPAS', 'PEAK KE BAAD RELIEF', P); w.scene.add(label);
  w.onUpdate((t) => {
    sa.rotation.y = 0.1 * Math.sin(t * 1.0); sb.rotation.y = -0.1 * Math.sin(t * 1.0);
    bar.scale.x = 0.2 + 0.8 * eo(t / 0.8);
    d1.userData.update(t); d2.userData.update(t + 0.7); shani.userData.update(t); shani.position.y = 0.85 + 0.03 * Math.sin(t * 1.5);
    pop(label, t);
  });
  CAM({ pos: [-0.2, 1.36, 4.85], look: [0, 1.35, 0], fov: 60 }, { pos: [0.16, 1.28, 4.25], look: [0, 1.38, 0], fov: 58 }, [0.03, 0, -0.02], 7)(w);
  return w;
}

// 8. Rahu orbit
function s08() {
  const w = new World(); buildCosmos(w, { palette: 'cosmic' }); const P = ASTRO.cosmic;
  const yantra = makeYantra({ palette: 'cosmic', radius: 1.55 }); yantra.position.set(0, 1.3, -1.5); yantra.scale.setScalar(0.85); w.scene.add(yantra);
  const orbit = makeOrbitSystem({ palette: 'cosmic', radius: 1.3 }); orbit.position.set(0, 1.25, 0); w.scene.add(orbit);
  const rahu = makePlanet('Rahu', { radius: 0.3 }); rahu.position.set(-0.68, 0.72, 0.35); w.scene.add(rahu);
  const label = banner('RAHU IN CAREER HOUSE', 'GRAHA: RAHU | POORE SAAL', P, P.rose); w.scene.add(label);
  w.onUpdate((t) => {
    orbit.userData.update(t); orbit.rotation.z = 0.1 * Math.sin(t * 0.5 + 1); yantra.rotation.z = t * 0.1;
    rahu.userData.update(t); rahu.position.y = 0.72 + 0.04 * Math.sin(t * 1.3); rahu.rotation.y = t * 0.4;
    pop(label, t);
  });
  CAM({ pos: [-0.45, 1.42, 4.95], look: [0, 1.3, 0], fov: 60 }, { pos: [0.3, 1.25, 4.3], look: [0, 1.35, 0], fov: 58 }, [-0.04, 0.01, -0.02], 8)(w);
  return w;
}

// 9. Kundli + Rahu
function s09() {
  const w = new World(); buildTempleNight(w, { palette: 'vedic_gold' }); const P = ASTRO.vedic_gold;
  const kundli = makeKundli3D({ palette: 'vedic_gold', size: 1.42 }); kundli.position.set(0, 1.35, -0.1); kundli.rotation.x = -0.12; w.scene.add(kundli);
  const d1 = makeDiya({ palette: 'vedic_gold', scale: 0.85 }); d1.position.set(-0.95, 0.02, 0.55); w.scene.add(d1);
  const d2 = makeDiya({ palette: 'vedic_gold', scale: 0.85 }); d2.position.set(0.95, 0.02, 0.55); w.scene.add(d2);
  const scroll = makeScroll({ text: 'CAREER\nGROWTH', palette: 'vedic_gold', w: 1.2, h: 0.5 }); scroll.position.set(0, 0.34, 0.55); scroll.rotation.x = -0.55; w.scene.add(scroll);
  const rahu = makePlanet('Rahu', { radius: 0.24 }); rahu.position.set(0.95, 1.95, 0.45); w.scene.add(rahu);
  const label = banner('RAHU: 10TH HOUSE', 'CAREER HOUSE | MAUKE AUR GROWTH', P); w.scene.add(label);
  w.onUpdate((t) => {
    kundli.rotation.y = 0.16 * Math.sin(t * 0.6 + 0.6); kundli.position.y = 1.35 + 0.02 * Math.sin(t * 1.0);
    d1.userData.update(t); d2.userData.update(t + 0.7); rahu.userData.update(t); rahu.rotation.y = t * 0.5;
    scroll.position.y = 0.34 + 0.015 * Math.sin(t * 1.2); pop(label, t);
  });
  CAM({ pos: [-0.22, 1.32, 4.85], look: [0, 1.25, 0], fov: 60 }, { pos: [0.16, 1.22, 4.1], look: [0, 1.3, 0], fov: 58 }, [-0.03, 0, -0.02], 9)(w);
  return w;
}

// 10. Growth meters
function s10() {
  const w = new World(); buildCosmos(w, { palette: 'midnight' }); const P = ASTRO.midnight;
  const yantra = makeYantra({ palette: 'midnight', radius: 1.5 }); yantra.position.set(0, 1.4, -1.6); yantra.scale.setScalar(0.9); w.scene.add(yantra);
  const items = [['CAREER MAUKE', 88, P.cyan], ['GROWTH', 84, P.gold], ['SHORTCUT RISK', 30, P.rose]];
  items.forEach(([lbl, sc, col], i) => {
    const m = makeMeter(`s10-${i}`, { label: lbl, score: sc, color: col, pal: P }); m.position.set(0, 2.0 - i * 0.55, 0.15); w.scene.add(m);
    w.onUpdate((t) => m.userData.set(eo((t - 0.12 - i * 0.12) / 0.9)));
  });
  const label = banner('MAUKE + GROWTH', 'SHORTCUT MAT LO', P, P.rose); w.scene.add(label);
  w.onUpdate((t) => { yantra.rotation.z = -t * 0.1; pop(label, t); });
  CAM({ pos: [-0.18, 1.38, 5.05], look: [0, 1.32, 0], fov: 60 }, { pos: [0.14, 1.28, 4.45], look: [0, 1.36, 0], fov: 58 }, [-0.03, 0, -0.02], 10)(w);
  return w;
}

// 11. Kundli + Guru
function s11() {
  const w = new World(); buildTempleNight(w, { palette: 'vedic_gold' }); const P = ASTRO.vedic_gold;
  const kundli = makeKundli3D({ palette: 'vedic_gold', size: 1.42 }); kundli.position.set(0, 1.35, -0.1); kundli.rotation.x = -0.12; w.scene.add(kundli);
  const d1 = makeDiya({ palette: 'vedic_gold', scale: 0.85 }); d1.position.set(-0.95, 0.02, 0.55); w.scene.add(d1);
  const d2 = makeDiya({ palette: 'vedic_gold', scale: 0.85 }); d2.position.set(0.95, 0.02, 0.55); w.scene.add(d2);
  const scroll = makeScroll({ text: 'GOLDEN\nTIME', palette: 'vedic_gold', w: 1.2, h: 0.5 }); scroll.position.set(0, 0.34, 0.55); scroll.rotation.x = -0.55; w.scene.add(scroll);
  const guru = makePlanet('Guru', { radius: 0.24 }); guru.position.set(0.95, 1.95, 0.45); w.scene.add(guru);
  const label = banner('GURU IN 5TH HOUSE', 'PAANCHVEIN BHAAT | GOLDEN TIME', P); w.scene.add(label);
  w.onUpdate((t) => {
    kundli.rotation.y = 0.16 * Math.sin(t * 0.6 + 1.2); kundli.position.y = 1.35 + 0.02 * Math.sin(t * 1.0);
    d1.userData.update(t); d2.userData.update(t + 0.7); guru.userData.update(t); guru.rotation.y = t * 0.5;
    scroll.position.y = 0.34 + 0.015 * Math.sin(t * 1.2); pop(label, t);
  });
  CAM({ pos: [0.2, 1.32, 4.85], look: [0, 1.25, 0], fov: 60 }, { pos: [-0.15, 1.22, 4.1], look: [0, 1.3, 0], fov: 58 }, [0.03, 0, -0.02], 11)(w);
  return w;
}

// 12. Golden period dates on jyotish desk
function s12() {
  const w = new World(); buildJyotishDesk(w, { palette: 'vedic_gold' }); const P = ASTRO.vedic_gold;
  const scroll = makeScroll({ text: '26 JUN – 26 NOV\n2027', palette: 'vedic_gold', w: 1.65, h: 0.78 }); scroll.position.set(0, 1.42, 0.2); scroll.rotation.x = -0.22; w.scene.add(scroll);
  const guru = makePlanet('Guru', { radius: 0.22 }); guru.position.set(-0.88, 1.12, 0.42); w.scene.add(guru);
  const diya = makeDiya({ palette: 'vedic_gold', scale: 0.8 }); diya.position.set(0.86, 0.99, 0.55); w.scene.add(diya);
  const label = banner('26 JUN – 26 NOV 2027', 'GURU KA GOLDEN PERIOD', P); w.scene.add(label);
  w.onUpdate((t) => {
    scroll.rotation.y = 0.1 * Math.sin(t * 0.9); scroll.position.y = 1.42 + 0.02 * Math.sin(t * 1.2);
    guru.userData.update(t); guru.position.y = 1.12 + 0.03 * Math.sin(t * 1.4); diya.userData.update(t); pop(label, t);
  });
  CAM({ pos: [-0.18, 1.38, 4.9], look: [0, 1.32, 0], fov: 60 }, { pos: [0.14, 1.3, 4.25], look: [0, 1.36, 0], fov: 58 }, [-0.03, 0, -0.02], 12)(w);
  return w;
}

// 13. Four golden-time tiles
function s13() {
  const w = new World(); buildCosmos(w, { palette: 'cosmic' }); const P = ASTRO.cosmic;
  const yantra = makeYantra({ palette: 'cosmic', radius: 1.55 }); yantra.position.set(0, 1.45, -1.6); yantra.scale.setScalar(0.9); w.scene.add(yantra);
  const tiles = [['PAISA', 'DHAN LABH', P.gold], ['LOVE LIFE', 'PREM MEIN TEZI', P.rose], ['SHADI', 'SHADI YOG', '#ff9a4d'], ['INVESTMENT', 'SAMJHDARI SE LABH', '#3ee59d']];
  tiles.forEach(([title, sub, col], i) => {
    const t = makeTile(`s13-${i}`, { title, sub, color: col, pal: P });
    t.position.set(i % 2 ? 0.55 : -0.55, i < 2 ? 1.85 : 1.2, 0.15); w.scene.add(t);
    w.onUpdate((tt) => { const k = eo((tt - 0.1 - i * 0.12) / 0.5); t.scale.setScalar(0.82 + 0.18 * k); t.position.y = (i < 2 ? 1.85 : 1.2) + 0.015 * Math.sin(tt * 1.4 + i); });
  });
  const label = banner('GOLDEN TIME KHULEGA', 'PAISA · LOVE · SHADI · INVESTMENT', P); w.scene.add(label);
  w.onUpdate((t) => { yantra.rotation.z = t * 0.1; pop(label, t); });
  CAM({ pos: [0.16, 1.38, 4.95], look: [0, 1.38, 0], fov: 60 }, { pos: [-0.12, 1.3, 4.35], look: [0, 1.4, 0], fov: 58 }, [0.03, 0, -0.02], 13)(w);
  return w;
}

// 14. Golden time meters
function s14() {
  const w = new World(); buildCosmos(w, { palette: 'midnight' }); const P = ASTRO.midnight;
  const yantra = makeYantra({ palette: 'midnight', radius: 1.55 }); yantra.position.set(0, 1.4, -1.6); yantra.scale.setScalar(0.9); w.scene.add(yantra);
  const items = [['PAISA & DHAN', 92, P.gold], ['LOVE LIFE', 88, P.rose], ['SHADI YOG', 90, '#ffb347'], ['INVESTMENT', 86, '#3ee59d']];
  items.forEach(([lbl, sc, col], i) => {
    const m = makeMeter(`s14-${i}`, { label: lbl, score: sc, color: col, pal: P }); m.position.set(0, 2.15 - i * 0.53, 0.15); w.scene.add(m);
    w.onUpdate((t) => m.userData.set(eo((t - 0.12 - i * 0.1) / 0.9)));
  });
  const label = banner('GOLDEN TIME METERS', 'JUN – NOV: SABSE BADHIYA', P, P.gold); w.scene.add(label);
  w.onUpdate((t) => { yantra.rotation.z = -t * 0.1; pop(label, t); });
  CAM({ pos: [-0.16, 1.38, 5.05], look: [0, 1.32, 0], fov: 60 }, { pos: [0.12, 1.28, 4.45], look: [0, 1.36, 0], fov: 58 }, [-0.03, 0, -0.02], 14)(w);
  return w;
}

// 15. Surya Grahan eclipse
function s15() {
  const w = new World(); buildCosmos(w, { palette: 'midnight' }); const P = ASTRO.midnight;
  const surya = makePlanet('Surya', { radius: 0.62 }); surya.position.set(0, 1.5, 0); w.scene.add(surya);
  const corona = new THREE.Mesh(new THREE.TorusGeometry(0.78, 0.03, 10, 72), glow(lambert(P.gold, { emissive: P.cyan, emissiveIntensity: 1.8 }), 1.2));
  corona.position.set(0, 1.5, 0); w.scene.add(corona);
  const moon = new THREE.Mesh(new THREE.SphereGeometry(0.56, 32, 24), new THREE.MeshBasicMaterial({ color: '#05050f' }));
  moon.position.set(1.1, 1.5, 0.55); w.scene.add(moon);
  const label = banner('SURYA GRAHAN: 2 AUG 2027', 'GRAHAN KE AASPAAS SAVDHAAN', P, P.cyan); w.scene.add(label);
  w.onUpdate((t) => {
    surya.userData.update(t);
    moon.position.x = 1.1 - 0.85 * Math.min(1, t / 1.6);
    corona.rotation.z = t * 0.3; corona.scale.setScalar(1 + 0.02 * Math.sin(t * 3));
    pop(label, t);
  });
  CAM({ pos: [0.25, 1.42, 4.9], look: [0, 1.42, 0], fov: 60 }, { pos: [-0.2, 1.35, 4.2], look: [0, 1.48, 0], fov: 58 }, [0.03, 0, -0.02], 15)(w);
  return w;
}

// 16. Property warning sign
function s16() {
  const w = new World(); buildTempleNight(w, { palette: 'vedic_gold' }); const P = ASTRO.vedic_gold;
  const signTex = paintedTexture('fb-warning-sign', 512, 512, (ctx, cw, ch) => {
    ctx.fillStyle = '#12060c'; ctx.fillRect(0, 0, cw, ch);
    ctx.strokeStyle = P.gold; ctx.lineWidth = 10; ctx.strokeRect(8, 8, cw - 16, ch - 16);
    ctx.beginPath(); ctx.moveTo(cw / 2, 56); ctx.lineTo(cw - 66, ch - 84); ctx.lineTo(66, ch - 84); ctx.closePath();
    ctx.fillStyle = P.rose; ctx.fill(); ctx.strokeStyle = P.gold; ctx.lineWidth = 14; ctx.stroke();
    ctx.fillStyle = '#fff3d6'; ctx.font = '900 190px Montserrat, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('!', cw / 2, ch * 0.6);
  }, { repeat: false });
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.5), new THREE.MeshBasicMaterial({ map: signTex })); sign.position.set(0, 1.55, 0.2); w.scene.add(sign);
  const scroll = makeScroll({ text: 'PROPERTY\nDEAL', palette: 'vedic_gold', w: 1.15, h: 0.5 }); scroll.position.set(0, 0.46, 0.55); scroll.rotation.x = -0.55; w.scene.add(scroll);
  const d1 = makeDiya({ palette: 'vedic_gold', scale: 0.85 }); d1.position.set(-0.9, 0.03, 0.55); w.scene.add(d1);
  const d2 = makeDiya({ palette: 'vedic_gold', scale: 0.85 }); d2.position.set(0.9, 0.03, 0.55); w.scene.add(d2);
  const label = banner('PROPERTY DEAL SE BACHO', '2 AUG KE AASPAAS RUKO', P, P.rose); w.scene.add(label);
  w.onUpdate((t) => {
    sign.position.y = 1.55 + 0.03 * Math.sin(t * 1.6); sign.rotation.y = 0.14 * Math.sin(t * 0.8);
    d1.userData.update(t); d2.userData.update(t + 0.7); scroll.position.y = 0.46 + 0.015 * Math.sin(t * 1.2); pop(label, t);
  });
  CAM({ pos: [0.2, 1.36, 4.9], look: [0, 1.35, 0], fov: 60 }, { pos: [-0.15, 1.28, 4.3], look: [0, 1.38, 0], fov: 58 }, [0.03, 0, -0.02], 16)(w);
  return w;
}

// 17. Moon row + sleep meters
function s17() {
  const w = new World(); buildCosmos(w, { palette: 'midnight' }); const P = ASTRO.midnight;
  const radii = [0.15, 0.18, 0.21, 0.18, 0.15];
  radii.forEach((r, i) => {
    const m = makePlanet('Chandra', { radius: r }); m.position.set(-1.0 + i * 0.5, 1.95, 0); w.scene.add(m);
    w.onUpdate((t) => { m.userData.update(t); m.position.y = 1.95 + 0.025 * Math.sin(t * 1.3 + i * 0.6); });
  });
  const items = [['NEEND ROUTINE', 80, P.cyan], ['REST & TAAKAT', 76, P.gold]];
  items.forEach(([lbl, sc, col], i) => {
    const m = makeMeter(`s17-${i}`, { label: lbl, score: sc, color: col, pal: P }); m.position.set(0, 1.25 - i * 0.52, 0.15); w.scene.add(m);
    w.onUpdate((t) => m.userData.set(eo((t - 0.12 - i * 0.12) / 0.9)));
  });
  const label = banner('NEEND KA ROUTINE THEEK', 'REST = TAAKAT', P, P.cyan); w.scene.add(label);
  w.onUpdate((t) => pop(label, t));
  CAM({ pos: [0.18, 1.42, 5.0], look: [0, 1.38, 0], fov: 60 }, { pos: [-0.14, 1.34, 4.4], look: [0, 1.42, 0], fov: 58 }, [0.03, 0, -0.02], 17)(w);
  return w;
}

// 18. Month grid
function s18() {
  const w = new World(); buildCosmos(w, { palette: 'cosmic' }); const P = ASTRO.cosmic;
  const yantra = makeYantra({ palette: 'cosmic', radius: 1.5 }); yantra.position.set(0, 1.45, -1.5); yantra.scale.setScalar(0.95); w.scene.add(yantra);
  const grid = makeMonthGrid('s18', { pal: P, w: 2.42, h: 0.68 }); grid.position.set(0, 1.72, 0.15); w.scene.add(grid);
  const label = banner('JUL – NOV: BEST MAHINE', '2027 KE SABSE SHUBH MAHINE', P); w.scene.add(label);
  w.onUpdate((t) => { yantra.rotation.z = -t * 0.1; const k = eo(t / 0.5); grid.scale.setScalar(0.86 + 0.14 * k); grid.position.y = 1.72 + 0.02 * Math.sin(t * 1.2); pop(label, t); });
  CAM({ pos: [-0.18, 1.4, 4.95], look: [0, 1.38, 0], fov: 60 }, { pos: [0.14, 1.32, 4.35], look: [0, 1.42, 0], fov: 58 }, [-0.03, 0, -0.02], 18)(w);
  return w;
}

// 19. Month grid + 3 meters
function s19() {
  const w = new World(); buildTempleNight(w, { palette: 'vedic_gold' }); const P = ASTRO.vedic_gold;
  const grid = makeMonthGrid('s19', { pal: P, w: 2.42, h: 0.68 }); grid.position.set(0, 2.0, 0.15); w.scene.add(grid);
  const items = [['BHAGYA SAATH', 94, P.gold], ['KAAM MEIN TEZI', 89, '#3ee59d'], ['LABH', 91, P.cyan]];
  items.forEach(([lbl, sc, col], i) => {
    const m = makeMeter(`s19-${i}`, { label: lbl, score: sc, color: col, pal: P, h: 0.42 }); m.position.set(0, 1.32 - i * 0.44, 0.15); w.scene.add(m);
    w.onUpdate((t) => m.userData.set(eo((t - 0.12 - i * 0.1) / 0.9)));
  });
  const label = banner('JULY SE NOVEMBER', 'HAR KAAM MEIN TEZI', P); w.scene.add(label);
  w.onUpdate((t) => { const k = eo(t / 0.45); grid.scale.setScalar(0.88 + 0.12 * k); pop(label, t); });
  CAM({ pos: [0.16, 1.42, 5.05], look: [0, 1.36, 0], fov: 60 }, { pos: [-0.12, 1.34, 4.45], look: [0, 1.4, 0], fov: 58 }, [0.03, 0, -0.02], 19)(w);
  return w;
}

// 20. Diya trio
function s20() {
  const w = new World(); buildTempleNight(w, { palette: 'vedic_gold' }); const P = ASTRO.vedic_gold;
  const yantra = makeYantra({ palette: 'vedic_gold', radius: 1.5 }); yantra.position.set(0, 1.35, -1.5); yantra.scale.setScalar(0.9); w.scene.add(yantra);
  const d = [-1.0, 0, 1.0].map((x, i) => { const m = makeDiya({ palette: 'vedic_gold', scale: i === 1 ? 1.35 : 1.15 }); m.position.set(x, 0.04, 0.5); w.scene.add(m); return m; });
  const scroll = makeScroll({ text: 'TIL TEL\nKA DEEPAK', palette: 'vedic_gold', w: 1.3, h: 0.5 }); scroll.position.set(0, 0.72, 0.55); scroll.rotation.x = -0.5; w.scene.add(scroll);
  const label = banner('HAR SHANIVAR DIYA JALAO', 'TIL KE TEL KA DEEPAK', P); w.scene.add(label);
  w.onUpdate((t) => { d.forEach((m, i) => m.userData.update(t + i * 0.6)); yantra.rotation.z = t * 0.08; scroll.position.y = 0.72 + 0.015 * Math.sin(t * 1.2); pop(label, t); });
  CAM({ pos: [0.16, 1.38, 4.85], look: [0, 1.32, 0], fov: 60 }, { pos: [-0.14, 1.3, 4.25], look: [0, 1.36, 0], fov: 58 }, [0.03, 0, -0.02], 20)(w);
  return w;
}

// 21. Hanuman Chalisa book + scroll
function s21() {
  const w = new World(); buildCosmos(w, { palette: 'cosmic' }); const P = ASTRO.cosmic;
  const yantra = makeYantra({ palette: 'cosmic', radius: 1.5 }); yantra.position.set(0, 1.5, -1.5); yantra.scale.setScalar(0.9); w.scene.add(yantra);
  const book = makeBook('s21', P); book.position.set(0, 1.62, 0.1); w.scene.add(book);
  const scroll = makeScroll({ text: 'HANUMAN\nCHALISA', palette: 'cosmic', w: 1.25, h: 0.58 }); scroll.position.set(0, 0.6, 0.45); scroll.rotation.x = -0.45; w.scene.add(scroll);
  const mangal = makePlanet('Mangal', { radius: 0.2 }); mangal.position.set(0.95, 2.05, 0.35); w.scene.add(mangal);
  const label = banner('MANGALVAR: HANUMAN CHALISA', 'PADHO — MAN KO SHAKTI MILEGI', P, '#ff9a4d'); w.scene.add(label);
  w.onUpdate((t) => {
    book.rotation.y = 0.16 * Math.sin(t * 0.8); book.position.y = 1.62 + 0.02 * Math.sin(t * 1.2);
    scroll.position.y = 0.6 + 0.015 * Math.sin(t * 1.2 + 0.5); mangal.userData.update(t); mangal.rotation.y = t * 0.4;
    yantra.rotation.z = -t * 0.1; pop(label, t);
  });
  CAM({ pos: [-0.18, 1.38, 4.9], look: [0, 1.35, 0], fov: 60 }, { pos: [0.14, 1.3, 4.3], look: [0, 1.4, 0], fov: 58 }, [-0.03, 0, -0.02], 21)(w);
  return w;
}

// 22. Wheel "tootega nahi"
function s22() {
  const w = new World(); buildCosmos(w, { palette: 'cosmic' }); const P = ASTRO.cosmic;
  const yantra = makeYantra({ palette: 'cosmic', radius: 1.55 }); yantra.position.set(0, 1.32, -1.4); yantra.scale.setScalar(0.85); w.scene.add(yantra);
  const wheel = makeZodiacWheel3D({ palette: 'cosmic', radius: 1.05 }); wheel.position.set(0, 1.32, 0); w.scene.add(wheel);
  const label = banner('2027: TOOTEGA NAHI', 'PEHLE SE ZYADA MAZBOOT', P); w.scene.add(label);
  w.onUpdate((t) => { wheel.rotation.z = -t * 0.16; yantra.rotation.z = t * 0.1; wheel.position.y = 1.32 + 0.025 * Math.sin(t * 1.1); pop(label, t); });
  CAM({ pos: [-0.12, 1.4, 4.95], look: [0, 1.36, 0], fov: 60 }, { pos: [0.1, 1.32, 4.3], look: [0, 1.36, 0], fov: 58 }, [-0.03, 0, -0.02], 22)(w);
  return w;
}

// 23. Rising bars
function s23() {
  const w = new World(); buildTempleNight(w, { palette: 'vedic_gold' }); const P = ASTRO.vedic_gold;
  const heights = [0.42, 0.66, 0.95, 1.3, 1.7];
  const bars = heights.map((h, i) => {
    const col = i < 4 ? P.rose : P.gold;
    const m = new THREE.Mesh(roundedBox(0.3, 1, 0.22, 0.05), glow(lambert(col, { emissive: col, emissiveIntensity: 0.9 }), 0.8));
    m.position.set(-1.0 + i * 0.5, 0.35 + h * 0.025, 0.1); m.scale.y = h * 0.05; w.scene.add(m);
    return { m, h };
  });
  const arrow = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.32, 4), glow(lambert('#3ee59d', { emissive: '#3ee59d', emissiveIntensity: 1.2 }), 1));
  arrow.position.set(1.0, 2.2, 0.1); arrow.rotation.y = Math.PI / 4; w.scene.add(arrow);
  const label = banner('MAZBOOT BANO', 'PEHLE SE ZYADA MAZBOOT', P); w.scene.add(label);
  w.onUpdate((t) => {
    bars.forEach((b, i) => { const sc = Math.max(0.05, eo((t - 0.1 - i * 0.12) / 0.7)); b.m.scale.y = b.h * sc; b.m.position.y = 0.35 + b.h * sc / 2; });
    arrow.position.y = 2.2 + 0.04 * Math.sin(t * 2.2); arrow.rotation.y = Math.PI / 4 + 0.15 * Math.sin(t * 1.5);
    pop(label, t);
  });
  CAM({ pos: [0.16, 1.36, 4.9], look: [0, 1.32, 0], fov: 60 }, { pos: [-0.12, 1.28, 4.3], look: [0, 1.36, 0], fov: 58 }, [0.03, 0, -0.02], 23)(w);
  return w;
}

// 24. Finale wheel + subscribe
function s24() {
  const w = new World(); buildCosmos(w, { palette: 'cosmic' }); const P = ASTRO.cosmic;
  const yantra = makeYantra({ palette: 'cosmic', radius: 1.42 }); yantra.position.set(0, 1.46, -1.4); yantra.scale.setScalar(0.85); w.scene.add(yantra);
  const wheel = makeZodiacWheel3D({ palette: 'cosmic', radius: 0.96 }); wheel.position.set(0, 1.46, 0); w.scene.add(wheel);
  const mangal = makePlanet('Mangal', { radius: 0.2 }); mangal.position.set(-0.86, 2.05, 0.4); w.scene.add(mangal);
  const note = notePlane(['PARAMPARIK MARGDARSHAN', 'MANORANJAN KE LIYE'], { w: 2.2, h: 0.3, color: P.cream, key: 'fb-note' });
  note.position.set(0, 0.26, 0.3); w.scene.add(note);
  const label = banner('MESHA 2027', 'ROZ RASHIFAL KE LIYE SUBSCRIBE KAREIN', P); w.scene.add(label);
  w.onUpdate((t) => {
    wheel.rotation.z = -t * 0.15; yantra.rotation.z = t * 0.1; wheel.position.y = 1.46 + 0.025 * Math.sin(t * 1.1);
    mangal.userData.update(t); mangal.position.y = 2.05 + 0.03 * Math.sin(t * 1.4); pop(label, t);
  });
  CAM({ pos: [0.12, 1.4, 5.0], look: [0, 1.36, 0], fov: 60 }, { pos: [-0.1, 1.32, 4.35], look: [0, 1.36, 0], fov: 58 }, [0.03, 0, -0.02], 24)(w);
  return w;
}

const BUILDS = [s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s24];

export default film({
  words: WORDS,
  caption: false,
  shots: BUILDS.map((build, i) => ({ from: B[i], to: B[i + 1], build })),
});
