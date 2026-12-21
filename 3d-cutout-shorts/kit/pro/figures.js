// ProFigure: adult-proportion flat cutout figures for professional 3D looks (suits, clean faces, calm motion).
// Same public shape as Card (group, update, face, light, headCenter, headRadius) so World.addCard works unchanged.
import * as THREE from 'three';
import { contactShadow } from '../geom.js';
import { LIT, litCardMaterial, shadeCard } from '../light.js';

export const PRO_FIG_M = 1.75;
export const PRO_POSES = ['stand', 'point', 'present', 'think', 'hold', 'walk'];
export const PRO_EXPRESSIONS = ['neutral', 'serious', 'smile'];

const W = 512, H = 1024;
const HEAD_CY = 150, HEAD_R = 78;

function drawFace(ctx, expr) {
  ctx.fillStyle = '#111827';
  // simple adult eyes: short dark ovals, not chibi circles
  for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(256 + s * 30, HEAD_CY - 6, 5.5, 8, 0, 0, Math.PI * 2); ctx.fill(); }
  ctx.strokeStyle = '#1f2937'; ctx.lineWidth = 5; ctx.lineCap = 'round';
  // brows
  for (const s of [-1, 1]) {
    ctx.beginPath();
    if (expr === 'serious') { ctx.moveTo(256 + s * 18, HEAD_CY - 30); ctx.lineTo(256 + s * 44, HEAD_CY - 24); }
    else { ctx.moveTo(256 + s * 18, HEAD_CY - 26); ctx.lineTo(256 + s * 44, HEAD_CY - 28); }
    ctx.stroke();
  }
  // nose and mouth
  ctx.beginPath(); ctx.moveTo(256, HEAD_CY - 2); ctx.lineTo(254, HEAD_CY + 20); ctx.lineTo(262, HEAD_CY + 22); ctx.stroke();
  ctx.beginPath();
  if (expr === 'smile') { ctx.moveTo(238, HEAD_CY + 44); ctx.quadraticCurveTo(256, HEAD_CY + 58, 274, HEAD_CY + 44); }
  else if (expr === 'serious') { ctx.moveTo(240, HEAD_CY + 46); ctx.lineTo(272, HEAD_CY + 46); }
  else { ctx.moveTo(242, HEAD_CY + 46); ctx.lineTo(270, HEAD_CY + 46); }
  ctx.stroke();
}

function drawLimb(ctx, pts, width, color) {
  ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(...pts[0]); for (let i = 1; i < pts.length; i++) ctx.lineTo(...pts[i]); ctx.stroke();
}

/** Paint one figure on a 512x1024 canvas. cfg: { id, suit, shirt, tie, skin, hair }. */
export function drawProFigure(ctx, cfg, pose = 'stand', expr = 'neutral') {
  ctx.clearRect(0, 0, W, H);
  const suit = cfg.suit || '#16233d', suitDark = '#0b1222', shirt = cfg.shirt || '#e8eef8', tie = cfg.tie || '#f5a524';
  const skin = cfg.skin || '#c99272', hair = cfg.hair || '#111827';
  const p = PRO_POSES.includes(pose) ? pose : 'stand';
  const stride = p === 'walk';

  // legs (trousers)
  const hipL = [230, 610], hipR = [282, 610], footL = [stride ? 196 : 214, 992], footR = [stride ? 316 : 298, 992];
  drawLimb(ctx, [hipL, [stride ? 206 : 212, 800], footL], 54, suitDark);
  drawLimb(ctx, [hipR, [stride ? 306 : 300, 800], footR], 54, suitDark);
  // shoes
  ctx.fillStyle = '#05080f';
  for (const [x, s] of [[footL[0], -1], [footR[0], 1]]) { ctx.beginPath(); ctx.ellipse(x + s * 12, 998, 34, 14, 0, 0, Math.PI * 2); ctx.fill(); }

  // torso / suit jacket
  ctx.fillStyle = suit; ctx.beginPath();
  ctx.moveTo(196, 260); ctx.quadraticCurveTo(256, 236, 316, 260); ctx.lineTo(330, 450); ctx.lineTo(318, 636); ctx.lineTo(194, 636); ctx.lineTo(182, 450); ctx.closePath(); ctx.fill();
  // jacket shade side
  ctx.fillStyle = 'rgba(0,0,0,0.22)'; ctx.beginPath(); ctx.moveTo(256, 250); ctx.lineTo(316, 260); ctx.lineTo(330, 450); ctx.lineTo(318, 636); ctx.lineTo(262, 636); ctx.closePath(); ctx.fill();
  // shirt V and tie
  ctx.fillStyle = shirt; ctx.beginPath(); ctx.moveTo(224, 252); ctx.lineTo(288, 252); ctx.lineTo(256, 398); ctx.closePath(); ctx.fill();
  ctx.fillStyle = tie; ctx.beginPath(); ctx.moveTo(250, 264); ctx.lineTo(262, 264); ctx.lineTo(266, 296); ctx.lineTo(256, 320); ctx.lineTo(246, 296); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.moveTo(250, 322); ctx.lineTo(262, 322); ctx.lineTo(260, 388); ctx.lineTo(256, 398); ctx.lineTo(252, 388); ctx.closePath(); ctx.fill();
  // lapels
  ctx.strokeStyle = suitDark; ctx.lineWidth = 6; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(224, 252); ctx.lineTo(256, 398); ctx.lineTo(288, 252); ctx.stroke();

  // arms
  const armCol = suit, hand = skin;
  let armR, armL;
  if (p === 'point') { armR = [[310, 286], [392, 372], [470, 330]]; armL = [[202, 286], [172, 430], [166, 560]]; }
  else if (p === 'present') { armR = [[310, 286], [392, 390], [452, 440]]; armL = [[202, 286], [172, 430], [166, 560]]; }
  else if (p === 'think') { armR = [[310, 286], [360, 390], [296, 220]]; armL = [[202, 286], [172, 430], [166, 560]]; }
  else if (p === 'hold') { armR = [[310, 286], [376, 400], [310, 470]]; armL = [[202, 286], [136, 400], [202, 470]]; }
  else if (p === 'walk') { armR = [[310, 286], [372, 400], [400, 510]]; armL = [[202, 286], [140, 390], [110, 500]]; }
  else { armR = [[310, 286], [344, 430], [342, 570]]; armL = [[202, 286], [168, 430], [170, 570]]; }
  for (const a of [armL, armR]) {
    drawLimb(ctx, a, 44, armCol);
    ctx.fillStyle = hand; ctx.beginPath(); ctx.arc(a[2][0], a[2][1], 19, 0, Math.PI * 2); ctx.fill();
  }

  // neck + head
  ctx.fillStyle = skin; ctx.fillRect(236, 206, 40, 50);
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(256, HEAD_CY, HEAD_R * 0.86, HEAD_R, 0, 0, Math.PI * 2); ctx.fill();
  // hair cap
  ctx.fillStyle = hair; ctx.beginPath(); ctx.ellipse(256, HEAD_CY - 36, HEAD_R * 0.9, HEAD_R * 0.68, 0, Math.PI, Math.PI * 2); ctx.fill();
  drawFace(ctx, expr);

  // collar over neck
  ctx.strokeStyle = shirt; ctx.lineWidth = 14; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(222, 252); ctx.lineTo(256, 278); ctx.lineTo(290, 252); ctx.stroke();
}

const texCache = new Map();
let flatNormal = null;
function getFlatNormal() {
  if (!flatNormal) {
    const data = new Uint8Array([128, 128, 255, 255, 128, 128, 255, 255, 128, 128, 255, 255, 128, 128, 255, 255]);
    flatNormal = new THREE.DataTexture(data, 2, 2, THREE.RGBAFormat);
    flatNormal.colorSpace = THREE.NoColorSpace; flatNormal.needsUpdate = true;
  }
  return flatNormal;
}
export function proFigureTextures(cfg, pose, expr) {
  const key = `pro|${cfg.id}|${pose}|${expr}`;
  if (texCache.has(key)) return texCache.get(key);
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  drawProFigure(c.getContext('2d'), cfg, pose, expr);
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
  const v = { map, normalMap: getFlatNormal() };
  texCache.set(key, v);
  return v;
}

const _v = new THREE.Vector3();
const phaseOf = (name) => { let h = 2166136261; for (const ch of String(name)) h = Math.imul(h ^ ch.charCodeAt(0), 16777619) >>> 0; return (h / 4294967296) * 6; };

export class ProFigure {
  /** cfg: { id, suit, shirt, tie, skin, hair, turn } */
  constructor(cfg, { pose = 'stand', expr = 'neutral', name, contact = true } = {}) {
    this.cfg = cfg; this.name = name || cfg.id;
    this.group = new THREE.Group();
    this.pivot = new THREE.Group(); this.group.add(this.pivot);
    const geo = new THREE.PlaneGeometry(0.875, PRO_FIG_M).translate(0, PRO_FIG_M / 2, 0);
    this.mat = litCardMaterial();
    this.mesh = new THREE.Mesh(geo, this.mat);
    this.depthMat = new THREE.MeshDepthMaterial({ alphaTest: 0.5 });
    this.mesh.castShadow = false; this.mesh.receiveShadow = true;
    this.proxyMat = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, alphaTest: 0.5, side: THREE.DoubleSide });
    this.proxy = new THREE.Mesh(geo, this.proxyMat);
    this.proxy.castShadow = true; this.proxy.customDepthMaterial = this.depthMat; this.proxy.name = 'pro-shadow';
    this.pivot.add(this.proxy);
    if (contact) { this.contact = contactShadow(0.72, 0.42, { strength: 0.5 }); this.group.add(this.contact); }
    this.pivot.add(this.mesh);
    this.motion = { lean: 0, phase: phaseOf(this.name) };
    this.timeline = [];
    this.set(pose, expr);
  }
  set(pose, expr) {
    if (pose === this.pose && expr === this.expr) return this;
    this.pose = pose; this.expr = expr;
    const { map, normalMap } = proFigureTextures(this.cfg, pose, expr);
    this.mat.uniforms.map.value = map; this.mat.uniforms.normalMap.value = normalMap;
    this.depthMat.map = map; this.proxyMat.map = map; this.proxyMat.needsUpdate = true;
    this.mat.needsUpdate = true; this.depthMat.needsUpdate = true;
    return this;
  }
  at(x, y, z) { this.group.position.set(x, y, z); return this; }
  swaps(list) { this.timeline = list.slice().sort((a, b) => a.t - b.t); return this; }
  update(t) {
    let cur = null; for (const k of this.timeline) if (k.t <= t) cur = k;
    if (cur) this.set(cur.pose ?? this.pose, cur.expr ?? this.expr);
    const m = this.motion;
    this.pivot.rotation.z = m.lean + 0.006 * Math.sin((t * 0.8 + m.phase) * Math.PI * 2);
    this.pivot.position.y = 0.004 * (0.5 + 0.5 * Math.sin((t * 1.2 + m.phase) * Math.PI * 2));
  }
  face(camera) {
    camera.getWorldPosition(_v);
    const p = this.group.position;
    const hy = p.y + PRO_FIG_M * 0.85, el = Math.atan2(_v.y - hy, Math.hypot(_v.x - p.x, _v.z - p.z));
    const tilt = Math.max(0, el - 0.25);
    this.group.rotation.set(-tilt, Math.atan2(_v.x - p.x, _v.z - p.z), 0, 'YXZ');
  }
  light(sun, grade = 'exterior') { shadeCard(this, sun?.userData?.dir, sun?.color, grade, sun?.shadow?.camera); }
  headCenter(v = new THREE.Vector3()) { return v.copy(this.group.position).add(new THREE.Vector3(0, PRO_FIG_M * (1 - HEAD_CY / H) + this.pivot.position.y, 0)); }
  headRadius() { return PRO_FIG_M * (HEAD_R / H); }
}
