// Professional 3D looks: Business & Finance and Astrology palettes, labels and light helpers.
import * as THREE from 'three';
import { paintedTexture } from '../textures.js';
import { lambert } from '../geom.js';

/** Business & Finance tokens: navy / slate base, amber accent, green / red data. */
export const BIZ = {
  navy: '#080f1e', slate: '#111b30', panel: '#1a2744', edge: '#2b3d61',
  white: '#f4f7fc', muted: '#9db0d0', accent: '#f5a524', green: '#34d399', red: '#f87171', blue: '#60a5fa',
  gold: '#f6c453',
};

/** Astrology tokens: cosmic (default), vedic_gold, midnight. */
export const ASTRO = {
  cosmic: { bg: '#06081c', deep: '#12153d', violet: '#6d4df2', cyan: '#5ad7ff', gold: '#f4c76b', cream: '#fff3d6', rose: '#ff8fb8' },
  vedic_gold: { bg: '#21060b', deep: '#4a0f18', violet: '#b8862f', cyan: '#ffd98a', gold: '#f2c14e', cream: '#fff0cf', rose: '#e8751a' },
  midnight: { bg: '#030617', deep: '#0c1638', violet: '#3c5fd8', cyan: '#a9c2ff', gold: '#d7deef', cream: '#eef2ff', rose: '#7c8fc9' },
};

/** Fit a single line of text into maxW by shrinking the font size. */
export function fitCanvasText(ctx, text, x, y, maxW, size, weight = 900) {
  let px = size;
  do { ctx.font = `${weight} ${px}px Montserrat, sans-serif`; if (ctx.measureText(text).width <= maxW) break; px -= 2; } while (px > 14);
  ctx.fillText(text, x, y);
  return px;
}

/**
 * Flat professional label plane: dark panel, accent rule, main line and optional sub line. Opaque, reads clearly.
 * Returns a THREE.Group (origin at centre) with userData.texture if animation needs it.
 */
export function makeLabel({ text, sub = '', w = 2.2, h = 0.62, bg = '#0b1426', color = '#f4f7fc', accent = BIZ.accent, key } = {}) {
  const cw = 768, ch = Math.max(128, Math.round(cw * (h / w)));
  const tex = paintedTexture(key || `pro-label-${text}|${sub}|${bg}|${color}|${accent}|${w}x${h}`, cw, ch, (ctx) => {
    ctx.fillStyle = bg; ctx.fillRect(0, 0, cw, ch);
    ctx.strokeStyle = accent; ctx.lineWidth = 6; ctx.strokeRect(5, 5, cw - 10, ch - 10);
    ctx.fillStyle = accent; ctx.fillRect(0, 0, 14, ch);
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.fillStyle = color;
    const hasSub = !!sub;
    const mainSize = hasSub ? Math.round(ch * 0.34) : Math.round(ch * 0.44);
    fitCanvasText(ctx, text, 44, hasSub ? ch * 0.38 : ch * 0.5, cw - 88, mainSize);
    if (hasSub) { ctx.fillStyle = accent; fitCanvasText(ctx, sub, 44, ch * 0.73, cw - 88, Math.round(ch * 0.2), 700); }
  }, { repeat: false });
  const g = new THREE.Group(); g.name = 'pro-label';
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide }));
  mesh.name = 'pro-label-face';
  g.add(mesh); g.userData.texture = tex;
  return g;
}

/** Soft glow point light (no shadow) for studio / cosmic accent. */
export function accentLight(color, intensity = 18, distance = 14, pos = [0, 2, 1]) {
  const p = new THREE.PointLight(color, intensity, distance, 2);
  p.position.set(...pos);
  return p;
}

/** Simple matte material helper for pro sets. */
export const matte = (color, opts = {}) => lambert(color, opts);
