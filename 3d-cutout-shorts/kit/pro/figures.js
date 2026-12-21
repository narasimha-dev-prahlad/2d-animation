// ProFigure: adult-proportion flat cutout figures for professional 3D looks (tailored suits, clean faces, calm motion).
// Same public shape as Card (group, update, face, light, headCenter, headRadius) so World.addCard works unchanged.
import * as THREE from 'three';
import { contactShadow } from '../geom.js';
import { litCardMaterial, shadeCard } from '../light.js';

export const PRO_FIG_M = 1.75;
export const PRO_POSES = ['stand', 'point', 'present', 'think', 'hold', 'walk'];
export const PRO_EXPRESSIONS = ['neutral', 'serious', 'smile'];

const W = 512, H = 1024;
const HEAD_CY = 150, HEAD_R = 78;

const poly = (ctx, pts, fill) => { ctx.fillStyle = fill; ctx.beginPath(); ctx.moveTo(...pts[0]); for (let i = 1; i < pts.length; i++) ctx.lineTo(...pts[i]); ctx.closePath(); ctx.fill(); };
const line = (ctx, pts, width, color) => { ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(...pts[0]); for (let i = 1; i < pts.length; i++) ctx.lineTo(...pts[i]); ctx.stroke(); };

/** Tapered limb as a solid sleeve/trouser: quad strip through pts with per-point half widths. */
function limb(ctx, pts, widths, color, shade) {
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy) || 1;
    const nx = -dy / len, ny = dx / len, wa = widths[i], wb = widths[i + 1];
    poly(ctx, [[a[0] + nx * wa, a[1] + ny * wa], [b[0] + nx * wb, b[1] + ny * wb], [b[0] - nx * wb, b[1] - ny * wb], [a[0] - nx * wa, a[1] - ny * wa]], color);
    if (shade) poly(ctx, [[a[0], a[1]], [b[0], b[1]], [b[0] - nx * wb, b[1] - ny * wb], [a[0] - nx * wa, a[1] - ny * wa]], shade);
  }
  for (let i = 0; i < pts.length; i++) { ctx.fillStyle = color; ctx.beginPath(); ctx.arc(pts[i][0], pts[i][1], widths[i], 0, Math.PI * 2); ctx.fill(); }
}

function hand(ctx, x, y, skin, flip = 1) {
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(x, y, 17, 21, flip * 0.25, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = 'rgba(70,40,25,0.45)'; ctx.lineWidth = 2.5; ctx.lineCap = 'round';
  for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.moveTo(x - 8 + i * 6, y - 8); ctx.lineTo(x - 8 + i * 6, y + 8); ctx.stroke(); }
  ctx.beginPath(); ctx.ellipse(x + flip * 15, y + 4, 6, 10, flip * 0.6, 0, Math.PI * 2); ctx.fillStyle = skin; ctx.fill();
}

function drawFace(ctx, expr, skin) {
  // soft cheek shadow on the right side
  const sh = ctx.createLinearGradient(210, 0, 310, 0);
  sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(70,35,20,0.22)');
  ctx.fillStyle = sh; ctx.beginPath(); ctx.ellipse(256, HEAD_CY, HEAD_R * 0.86, HEAD_R, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#1b2430';
  for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(256 + s * 29, HEAD_CY - 4, 5, 7.5, 0, 0, Math.PI * 2); ctx.fill(); }
  ctx.strokeStyle = '#2a3340'; ctx.lineWidth = 4.5; ctx.lineCap = 'round';
  for (const s of [-1, 1]) {
    ctx.beginPath();
    if (expr === 'serious') { ctx.moveTo(256 + s * 16, HEAD_CY - 28); ctx.lineTo(256 + s * 43, HEAD_CY - 22); }
    else { ctx.moveTo(256 + s * 16, HEAD_CY - 24); ctx.lineTo(256 + s * 43, HEAD_CY - 26); }
    ctx.stroke();
  }
  ctx.beginPath(); ctx.moveTo(256, HEAD_CY + 2); ctx.lineTo(253, HEAD_CY + 22); ctx.lineTo(261, HEAD_CY + 24); ctx.stroke();
  ctx.beginPath();
  if (expr === 'smile') { ctx.moveTo(238, HEAD_CY + 44); ctx.quadraticCurveTo(256, HEAD_CY + 56, 274, HEAD_CY + 44); }
  else { ctx.moveTo(242, HEAD_CY + 46); ctx.lineTo(270, HEAD_CY + 46); }
  ctx.stroke();
}

/** Paint one tailored figure on a 512x1024 canvas. cfg: { id, suit, shirt, tie, skin, hair }. */
export function drawProFigure(ctx, cfg, pose = 'stand', expr = 'neutral') {
  ctx.clearRect(0, 0, W, H);
  const suit = cfg.suit || '#2b4777', shirt = cfg.shirt || '#e8eef8', tie = cfg.tie || '#f5a524';
  const skin = cfg.skin || '#d9a07f', hair = cfg.hair || '#111827';
  const p = PRO_POSES.includes(pose) ? pose : 'stand';
  const stride = p === 'walk';
  const suitGrad = ctx.createLinearGradient(170, 0, 350, 0);
  suitGrad.addColorStop(0, suit); suitGrad.addColorStop(0.55, suit); suitGrad.addColorStop(1, '#101a30');
  const trouser = '#131f38', trouserShade = 'rgba(0,0,0,0.25)';

  // legs: tapered trousers
  const hipL = [222, 606], hipR = [290, 606];
  const kneeL = [stride ? 200 : 210, 792], kneeR = [stride ? 312 : 302, 792];
  const footL = [stride ? 176 : 196, 976], footR = [stride ? 336 : 316, 976];
  limb(ctx, [hipL, kneeL, footL], [34, 26, 18], trouser, trouserShade);
  limb(ctx, [hipR, kneeR, footR], [34, 26, 18], trouser, trouserShade);
  // shoes
  ctx.fillStyle = '#05080f';
  for (const [x, s] of [[footL[0], -1], [footR[0], 1]]) { ctx.beginPath(); ctx.ellipse(x + s * 10, 988, 36, 13, 0, 0, Math.PI * 2); ctx.fill(); }

  // torso: tailored jacket with shoulders, waist and hem
  poly(ctx, [[176, 268], [206, 246], [256, 238], [306, 246], [336, 268], [346, 380], [330, 470], [322, 640], [190, 640], [182, 470], [166, 380]], suitGrad);
  // jacket opening and lapels
  poly(ctx, [[224, 248], [256, 400], [288, 248], [276, 244], [256, 360], [236, 244]], shirt);
  poly(ctx, [[224, 248], [256, 400], [232, 396], [206, 262]], '#16233d');
  poly(ctx, [[288, 248], [256, 400], [280, 396], [306, 262]], '#101a30');
  // tie
  poly(ctx, [[250, 262], [262, 262], [266, 292], [256, 314], [246, 292]], tie);
  poly(ctx, [[250, 316], [262, 316], [260, 384], [256, 396], [252, 384]], tie);
  // pocket square + buttons
  poly(ctx, [[296, 330], [318, 330], [318, 342], [296, 342]], shirt);
  ctx.fillStyle = '#0b1222';
  for (const y of [452, 500, 548]) { ctx.beginPath(); ctx.arc(262, y, 4, 0, Math.PI * 2); ctx.fill(); }
  // hem shadow
  poly(ctx, [[190, 620], [322, 620], [322, 640], [190, 640]], 'rgba(0,0,0,0.22)');

  // arms: solid tapered sleeves with cuffs and hands
  const LS = [190, 280], RS = [322, 280];
  let armL, armR;
  if (p === 'point') { armR = [RS, [392, 360], [478, 322]]; armL = [LS, [166, 420], [158, 560]]; }
  else if (p === 'present') { armR = [RS, [396, 382], [462, 436]]; armL = [LS, [166, 420], [158, 560]]; }
  else if (p === 'think') { armR = [RS, [366, 392], [300, 232]]; armL = [LS, [166, 420], [158, 560]]; }
  else if (p === 'hold') { armR = [RS, [382, 396], [316, 468]]; armL = [LS, [130, 396], [196, 468]]; }
  else if (p === 'walk') { armR = [RS, [376, 398], [404, 512]]; armL = [LS, [136, 386], [108, 500]]; }
  else { armR = [RS, [350, 424], [346, 566]]; armL = [LS, [162, 424], [166, 566]]; }
  for (const [a, flip] of [[armL, -1], [armR, 1]]) {
    limb(ctx, a, [26, 20, 14], suitGrad, 'rgba(0,0,0,0.18)');
    const [hx, hy] = a[2];
    // shirt cuff
    ctx.fillStyle = shirt; ctx.beginPath(); ctx.ellipse(hx, hy - 8, 15, 9, 0, 0, Math.PI * 2); ctx.fill();
    hand(ctx, hx, hy + 8, skin, flip);
  }

  // neck and head
  ctx.fillStyle = skin; ctx.fillRect(238, 198, 36, 52);
  ctx.fillStyle = 'rgba(70,35,20,0.25)'; ctx.fillRect(238, 198, 36, 14);
  const skinGrad = ctx.createLinearGradient(190, 0, 320, 0);
  skinGrad.addColorStop(0, skin); skinGrad.addColorStop(1, '#b57f5f');
  ctx.fillStyle = skinGrad; ctx.beginPath(); ctx.ellipse(256, HEAD_CY, HEAD_R * 0.86, HEAD_R, 0, 0, Math.PI * 2); ctx.fill();
  // ears
  for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(256 + s * HEAD_R * 0.86, HEAD_CY + 4, 10, 16, 0, 0, Math.PI * 2); ctx.fill(); }
  // hair: side-part cap, never over the eyes
  ctx.fillStyle = hair; ctx.beginPath();
  ctx.moveTo(186, 128); ctx.quadraticCurveTo(184, 66, 250, 62); ctx.quadraticCurveTo(330, 58, 328, 122);
  ctx.quadraticCurveTo(300, 96, 262, 100); ctx.quadraticCurveTo(224, 104, 196, 132); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.moveTo(262, 100); ctx.quadraticCurveTo(300, 96, 328, 122); ctx.lineTo(326, 142); ctx.quadraticCurveTo(300, 118, 262, 100); ctx.fill();
  drawFace(ctx, expr, skin);

  // collar over neck
  line(ctx, [[222, 248], [256, 276], [290, 248]], 13, shirt);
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
