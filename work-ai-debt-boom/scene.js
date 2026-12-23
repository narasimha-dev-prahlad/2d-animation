// AI's $680B Debt Boom — 2-minute 9:16 3D Business Pro Short (Style 6, 3d-cutout-shorts kit).
// 20 shots, cuts on story words, multiple sets (studio, boardroom, city finance), multiple camera angles.
import {
  BIZ, ProFigure, buildStudio, buildBoardroom, buildCityFinance,
  makeCandleChart, makeBarChart, makeLineChart3D, makeGlobe, makeCoinStack, makeVault,
  makeChartPanel, makeLaptop, makeMic, makeLabel, film, keyedCamera, frameShot, onWords, wordAt, World,
} from 'cutout';
import WORDS from './words.js';

const CAST = {
  anchor: { id: 'anchor', suit: '#2b4777', shirt: '#e8eef8', tie: BIZ.accent, skin: '#d9a07f', hair: '#111827' },
  banker: { id: 'banker', suit: '#1f2a44', shirt: '#dbe4f3', tie: BIZ.blue, skin: '#e8b48f', hair: '#3b2a20' },
  builder: { id: 'builder', suit: '#123a5c', shirt: '#eaf3ff', tie: BIZ.green, skin: '#c98c66', hair: '#1f2937' },
  fed: { id: 'fed', suit: '#20242e', shirt: '#f1f5f9', tie: '#94a3b8', skin: '#e3b08c', hair: '#9ca3af' },
  fed2: { id: 'fed2', suit: '#2a2d3a', shirt: '#eef2ff', tie: BIZ.red, skin: '#d49a74', hair: '#4b5563' },
};

const at = (i) => (shot) => wordAt(WORDS, shot, i);

function fig(w, id, pos, { pose = 'stand', expr = 'neutral', name } = {}) {
  const p = w.addCard(new ProFigure(CAST[id], { pose, expr, name: name || id }).at(...pos));
  if (p.proxy) p.proxy.raycast = () => {};   // shadow proxy is invisible: keep the framing audit from treating it as an occluder
  return p;
}
function label(w, text, sub, ref, { y = 1.86, accent = BIZ.accent } = {}) {
  const l = makeLabel({ text, sub, w: 0.98, h: 0.38, bg: '#0b1426', color: BIZ.white, accent });
  const p = ref.group.position;
  l.position.set(p.x, y, p.z - 0.25);
  w.scene.add(l);
  return l;
}
function camera(w, A, B, { tm = 0.65, dur = 1.5, drift = [0.006, 0, -0.012], wobble = 0.08, seed = 0 } = {}) {
  const nudge = (k, s) => ({ ...k, pos: k.pos.map((v, i) => v + drift[i] * s), look: k.look.map((v, i) => v + drift[i] * s) });
  w.cameraFn = keyedCamera(B ? [{ t: 0, ...A }, { t: tm, ...nudge(A, tm), ease: 'linear' }, { t: tm + dur, ...B }] : [{ t: 0, ...A }], { drift, seed, wobble });
}
const PF_HEAD = 0.266, PF_UP = 0.141;   // ProFigure head diameter and height above frameShot's assumed head center
function pframe(targets, { head = 0.17, yaw = 0, x = 0.5, angle = 'eye', fov = 65 } = {}) {
  const frac = head * (0.665 / PF_HEAD);
  const frameH = PF_HEAD / head;
  const headAt = 0.40 + PF_UP / frameH;
  return frameShot(targets, { size: frac, yaw, x, angle, fov, headAt });
}
const studio = () => { const w = new World(); buildStudio(w); return w; };
const boardroom = () => { const w = new World(); buildBoardroom(w); return w; };
const city = () => { const w = new World(); buildCityFinance(w); return w; };

const SHOTS = onWords(WORDS, [
  { word: 0, build(s) {          // Wall Street loves AI. The Federal Reserve just called it the biggest risk to the financial system.
    const w = city();
    const a = fig(w, 'anchor', [0.2, 0, 0.6], { pose: 'present', expr: 'smile' });
    label(w, 'AI DEBT BOOM', 'FED FLAGS THE RISK', a, { y: 1.9 });
    a.swaps([{ t: at(4)(s), pose: 'point', expr: 'serious' }]);
    camera(w, pframe([a], { yaw: -0.28, x: 0.5 }), pframe([a], { yaw: 0.12, x: 0.51, fov: 60 }), { tm: 0.7, dur: 1.8, seed: 11 });
    return w;
  } },
  { word: 17, build(s) {         // Eighty-seven percent ... In May, that number was fifty percent.
    const w = studio();
    const a = fig(w, 'anchor', [0.45, 0, 0.2], { pose: 'present', expr: 'smile' });
    const panel = makeChartPanel({ w: 1.0, h: 0.92, accent: BIZ.accent }); panel.position.set(-0.25, 1.5, -1.6); panel.rotation.y = 0.28; w.scene.add(panel);
    const bars = makeBarChart([0.5, 0.87], { w: 0.8, h: 0.6 }); bars.position.set(-0.25, 1.08, -1.55); bars.rotation.y = 0.28; w.scene.add(bars);
    label(w, '87% FLAG AI AS TOP RISK', 'WAS 50% IN MAY', a);
    a.swaps([{ t: at(35)(s), pose: 'point', expr: 'serious' }]);
    w.onUpdate((t) => { bars.rotation.y = 0.28 + 0.06 * Math.sin(t * 0.8); });
    camera(w, pframe([a], { yaw: 0.22, x: 0.58 }), pframe([a], { yaw: -0.06, x: 0.55, fov: 60 }), { tm: 0.8, dur: 1.8, seed: 12 });
    return w;
  } },
  { word: 42, build(s) {         // Here is the number behind the worry ... $680 billion by October.
    const w = boardroom();
    const b = fig(w, 'banker', [0.3, 0, 1.6], { pose: 'point', expr: 'serious' });
    const panel = makeChartPanel({ w: 1.05, h: 0.95, accent: BIZ.red }); panel.position.set(-0.4, 1.4, -0.2); panel.rotation.y = 0.25; w.scene.add(panel);
    const chart = makeCandleChart([
      { o: 100, c: 105, h: 107, l: 99 }, { o: 105, c: 102, h: 106, l: 100 }, { o: 102, c: 108, h: 110, l: 101 },
      { o: 108, c: 111, h: 113, l: 106 }, { o: 111, c: 109, h: 113, l: 107 }, { o: 109, c: 116, h: 118, l: 108 },
    ], { w: 0.9, h: 0.62 }); chart.position.set(-0.4, 1.05, -0.15); chart.rotation.y = 0.25; w.scene.add(chart);
    label(w, '$680B BY OCT 2026', 'ADVANCED COMPUTING DEBT', b, { accent: BIZ.red });
    b.swaps([{ t: at(49)(s), pose: 'present', expr: 'serious' }]);
    w.onUpdate((t) => { chart.rotation.y = 0.25 + 0.06 * Math.sin(t * 0.7); });
    camera(w, pframe([b], { yaw: 0.24, x: 0.58 }), pframe([b], { yaw: -0.06, x: 0.55, fov: 60 }), { tm: 0.8, dur: 1.6, seed: 13 });
    return w;
  } },
  { word: 65, build(s) {         // That is five times all of 2023 ... nearly a third of all nonfinancial investment-grade corporate debt this year.
    const w = studio();
    const a = fig(w, 'anchor', [0.45, 0, 0.2], { pose: 'present', expr: 'neutral' });
    const panel = makeChartPanel({ w: 1.05, h: 0.95, accent: BIZ.blue }); panel.position.set(-0.25, 1.5, -1.6); panel.rotation.y = 0.25; w.scene.add(panel);
    const line = makeLineChart3D([0.2, 0.45, 0.75, 0.95], { w: 0.8, h: 0.6 }); line.position.set(-0.25, 1.05, -1.55); line.rotation.y = 0.25; w.scene.add(line);
    label(w, '5× ALL OF 2023', 'NEARLY 1/3 OF IG CORPORATE DEBT', a);
    a.swaps([{ t: at(73)(s), pose: 'point', expr: 'serious' }]);
    w.onUpdate((t) => { line.rotation.y = 0.25 + 0.06 * Math.sin(t * 0.8); });
    camera(w, pframe([a], { yaw: -0.2, x: 0.58 }), pframe([a], { yaw: 0.06, x: 0.55, fov: 60 }), { tm: 0.8, dur: 1.6, seed: 14 });
    return w;
  } },
  { word: 85, build(s) {         // The banks are all in.
    const w = city();
    const b = fig(w, 'banker', [0.15, 0, 0.6], { pose: 'stand', expr: 'serious' });
    label(w, 'THE BANKS ARE ALL IN', '', b, { y: 1.88 });
    camera(w, pframe([b], { yaw: -0.18, x: 0.5 }), pframe([b], { yaw: 0.0, x: 0.5, fov: 60 }), { tm: 0.5, dur: 0.9, seed: 15 });
    return w;
  } },
  { word: 90, build(s) {         // The largest US bank holding companies now hold nearly one trillion dollars of exposure to AI infrastructure firms.
    const w = city();
    const b = fig(w, 'banker', [0.24, 0, 0.62], { pose: 'present', expr: 'serious' });
    const bu = fig(w, 'builder', [-0.24, 0, 0.55], { pose: 'think', expr: 'neutral' });
    label(w, '$1 TRILLION EXPOSURE', 'LARGEST US BANK HOLDING COMPANIES', b, { y: 1.95 });
    bu.swaps([{ t: at(99)(s), pose: 'point', expr: 'serious' }]);
    camera(w, pframe([b, bu], { yaw: -0.18, x: 0.5 }), pframe([b, bu], { yaw: 0.06, x: 0.5, fov: 60 }), { tm: 0.8, dur: 1.6, seed: 16 });
    return w;
  } },
  { word: 108, build(s) {        // On balance sheets, AI debt is projected to top eight hundred billion dollars by year-end.
    const w = studio();
    const a = fig(w, 'anchor', [0.5, 0, 0.2], { pose: 'present', expr: 'neutral' });
    const vault = makeVault({ w: 1.05, h: 1.05, d: 0.55 }); vault.position.set(-0.25, 0.0, -1.5); vault.rotation.y = 0.3; w.scene.add(vault);
    const coins = makeCoinStack(5, { radius: 0.15 }); coins.position.set(-0.62, 0.0, -0.95); coins.scale.setScalar(0.8); w.scene.add(coins);
    label(w, '$800B ON BALANCE SHEET', 'PROJECTED BY YEAR-END 2026', a);
    a.swaps([{ t: at(114)(s), pose: 'point', expr: 'serious' }]);
    camera(w, pframe([a], { yaw: 0.18, x: 0.58 }), pframe([a], { yaw: -0.05, x: 0.55, fov: 60 }), { tm: 0.7, dur: 1.5, seed: 17 });
    return w;
  } },
  { word: 123, build(s) {        // Add leases and guarantees, and the Fed says the total could exceed three trillion dollars.
    const w = boardroom();
    const b = fig(w, 'banker', [0.3, 0, 1.6], { pose: 'point', expr: 'serious' });
    const globe = makeGlobe({ radius: 0.38 }); globe.position.set(-0.4, 1.25, -0.2); globe.rotation.y = 0.3; w.scene.add(globe);
    label(w, '$3 TRILLION+', 'WITH LEASES AND GUARANTEES', b);
    b.swaps([{ t: at(127)(s), pose: 'present', expr: 'neutral' }]);
    w.onUpdate((t) => { globe.rotation.y = 0.3 + t * 0.35; });
    camera(w, pframe([b], { yaw: -0.2, x: 0.58 }), pframe([b], { yaw: 0.06, x: 0.55, fov: 60 }), { tm: 0.7, dur: 1.5, seed: 18 });
    return w;
  } },
  { word: 138, build(s) {        // The Fed is not just worried about a bubble. It is worried about prices.
    const w = boardroom();
    const f = fig(w, 'fed', [0.25, 0, 1.6], { pose: 'stand', expr: 'serious' });
    label(w, 'NOT JUST A BUBBLE', 'THE FED IS WORRIED ABOUT PRICES', f, { accent: BIZ.blue });
    f.swaps([{ t: at(147)(s), pose: 'think', expr: 'serious' }]);
    camera(w, pframe([f], { yaw: 0.24, x: 0.52 }), pframe([f], { yaw: -0.04, x: 0.5, fov: 57 }), { tm: 0.7, dur: 1.5, seed: 19 });
    return w;
  } },
  { word: 152, build(s) {        // Vice Chair Phillip Jefferson says the AI build-out is pushing up demand and inflation right now.
    const w = studio();
    const f = fig(w, 'fed', [0.5, 0, 0.2], { pose: 'present', expr: 'serious' });
    const mic = makeMic(); mic.position.set(0.1, 0.72, 1.25); w.scene.add(mic);
    label(w, 'FED VICE CHAIR', 'AI BUILD-OUT PUSHING UP DEMAND + INFLATION', f, { accent: BIZ.blue });
    f.swaps([{ t: at(156)(s), pose: 'point', expr: 'serious' }]);
    camera(w, pframe([f], { yaw: -0.2, x: 0.5 }), pframe([f], { yaw: 0.1, x: 0.51, fov: 60 }), { tm: 0.7, dur: 1.5, seed: 20 });
    return w;
  } },
  { word: 168, build(s) {        // Chicago Fed President Austan Goolsbee compared it to a pig through a python. The economy cannot digest that much investment that fast.
    const w = boardroom();
    const f = fig(w, 'fed2', [0.3, 0, 1.6], { pose: 'think', expr: 'serious' });
    label(w, 'PIG THROUGH THE PYTHON', 'GOOLSBEE ON THE AI BOOM', f);
    f.swaps([{ t: at(177)(s), pose: 'point', expr: 'serious' }, { t: at(181)(s), pose: 'present', expr: 'neutral' }]);
    camera(w, pframe([f], { yaw: 0.26, x: 0.52 }), pframe([f], { yaw: -0.08, x: 0.5, fov: 58 }), { tm: 0.7, dur: 1.5, seed: 21 });
    return w;
  } },
  { word: 190, build(s) {        // Producer prices for electrical components jumped nearly thirty-two percent in a year.
    const w = studio();
    const a = fig(w, 'anchor', [0.45, 0, 0.2], { pose: 'point', expr: 'serious' });
    const panel = makeChartPanel({ w: 1.05, h: 0.95, accent: BIZ.red }); panel.position.set(-0.25, 1.5, -1.6); panel.rotation.y = 0.25; w.scene.add(panel);
    const bars = makeBarChart([0.2, 0.32], { w: 0.8, h: 0.6, color: BIZ.red, accent: BIZ.accent }); bars.position.set(-0.25, 1.08, -1.55); bars.rotation.y = 0.25; w.scene.add(bars);
    label(w, 'ELECTRICAL COMPONENTS +32%', 'PRODUCER PRICES, YEAR OVER YEAR', a, { accent: BIZ.red });
    a.swaps([{ t: at(195)(s), pose: 'present', expr: 'neutral' }]);
    w.onUpdate((t) => { bars.rotation.y = 0.25 + 0.06 * Math.sin(t * 0.8); });
    camera(w, pframe([a], { yaw: 0.18, x: 0.58 }), pframe([a], { yaw: -0.05, x: 0.55, fov: 60 }), { tm: 0.7, dur: 1.4, seed: 22 });
    return w;
  } },
  { word: 202, build(s) {        // October minutes called the AI buildout a material source of inflation risk.
    const w = boardroom();
    const f = fig(w, 'fed', [0.25, 0, 1.6], { pose: 'hold', expr: 'serious' });
    label(w, 'OCTOBER MINUTES', 'MATERIAL SOURCE OF INFLATION RISK', f);
    f.swaps([{ t: at(209)(s), pose: 'point', expr: 'serious' }]);
    camera(w, pframe([f], { yaw: 0.2, x: 0.5 }), pframe([f], { yaw: -0.05, x: 0.5, fov: 58 }), { tm: 0.6, dur: 1.3, seed: 23 });
    return w;
  } },
  { word: 214, build(s) {        // And officials warned about circular financing ... and concentration among a small number of companies.
    const w = studio();
    const a = fig(w, 'anchor', [0.45, 0, 0.2], { pose: 'present', expr: 'serious' });
    const globe = makeGlobe({ radius: 0.42 }); globe.position.set(-0.25, 1.25, -1.55); globe.rotation.y = 0.3; w.scene.add(globe);
    const l1 = label(w, 'CIRCULAR FINANCING', 'A FEW FIRMS FUND EACH OTHER', a);
    const l2 = label(w, 'CONCENTRATION', 'AMONG A SMALL NUMBER OF FIRMS', a, { accent: BIZ.red });
    l2.visible = false;
    a.swaps([{ t: at(218)(s), pose: 'point', expr: 'serious' }]);
    w.onUpdate((t) => { globe.rotation.y = 0.3 + t * 0.3; const sw = t >= at(229)(s); l1.visible = !sw; l2.visible = sw; });
    camera(w, pframe([a], { yaw: -0.2, x: 0.58 }), pframe([a], { yaw: 0.06, x: 0.55, fov: 60 }), { tm: 0.7, dur: 1.5, seed: 24 });
    return w;
  } },
  { word: 236, size: 'wide', build(s) {   // So what happens if AI returns disappoint?
    const w = city();
    const b = fig(w, 'banker', [0.3, 0, 0.6], { pose: 'stand', expr: 'serious' });
    const bu = fig(w, 'builder', [-0.3, 0, 0.55], { pose: 'stand', expr: 'neutral' });
    const f = fig(w, 'fed', [0.0, 0, 0.35], { pose: 'stand', expr: 'serious' });
    const l = makeLabel({ text: 'WHAT IF AI RETURNS DISAPPOINT?', sub: '', w: 1.1, h: 0.36, bg: '#0b1426', color: BIZ.white, accent: BIZ.red });
    l.position.set(0.02, 2.0, 0.05); w.scene.add(l);
    camera(w, pframe([b, bu, f], { head: 0.17, yaw: -0.15, x: 0.5, angle: 'high' }), pframe([b, bu, f], { head: 0.17, yaw: 0.02, x: 0.5, angle: 'high', fov: 58 }), { tm: 0.5, dur: 1.0, seed: 25 });
    return w;
  } },
  { word: 243, build(s) {        // A market correction, tighter credit, and slower growth.
    const w = studio();
    const a = fig(w, 'anchor', [0.45, 0, 0.2], { pose: 'point', expr: 'serious' });
    const panel = makeChartPanel({ w: 1.05, h: 0.95, accent: BIZ.red }); panel.position.set(-0.25, 1.5, -1.6); panel.rotation.y = 0.25; w.scene.add(panel);
    const chart = makeCandleChart([
      { o: 100, c: 104, h: 106, l: 99 }, { o: 104, c: 101, h: 105, l: 100 }, { o: 101, c: 105, h: 107, l: 100 },
      { o: 105, c: 103, h: 106, l: 101 }, { o: 103, c: 97, h: 104, l: 95 }, { o: 97, c: 92, h: 99, l: 90 },
    ], { w: 0.9, h: 0.62 }); chart.position.set(-0.25, 1.05, -1.55); chart.rotation.y = 0.25; w.scene.add(chart);
    label(w, 'THE RISK', 'CORRECTION, TIGHTER CREDIT, SLOWER GROWTH', a, { accent: BIZ.red });
    camera(w, pframe([a], { yaw: 0.18, x: 0.58 }), pframe([a], { yaw: -0.05, x: 0.55, fov: 58 }), { tm: 0.5, dur: 1.0, seed: 26 });
    return w;
  } },
  { word: 251, build(s) {        // Forty-eight percent ... higher long-term rates. Forty-three percent cite fiscal debt.
    const w = studio();
    const a = fig(w, 'anchor', [0.45, 0, 0.2], { pose: 'present', expr: 'serious' });
    const l1 = makeLabel({ text: '48%', sub: 'LONG-TERM RATES', w: 0.48, h: 0.42, bg: '#0b1426', color: BIZ.white, accent: BIZ.blue }); l1.position.set(0.2, 1.86, -0.05); w.scene.add(l1);
    const l2 = makeLabel({ text: '43%', sub: 'FISCAL DEBT', w: 0.48, h: 0.42, bg: '#0b1426', color: BIZ.white, accent: BIZ.red }); l2.position.set(0.7, 1.86, -0.05); w.scene.add(l2);
    a.swaps([{ t: at(261)(s), pose: 'point', expr: 'serious' }]);
    camera(w, pframe([a], { yaw: -0.2, x: 0.5 }), pframe([a], { yaw: 0.08, x: 0.5, fov: 60 }), { tm: 0.6, dur: 1.3, seed: 27 });
    return w;
  } },
  { word: 266, build(s) {        // For you, AI is no longer just a tech story. It is a credit story.
    const w = boardroom();
    const a = fig(w, 'anchor', [0.25, 0, 1.6], { pose: 'present', expr: 'smile' });
    const laptop = makeLaptop({ scale: 0.85 }); laptop.position.set(-0.7, 0.93, 1.1); laptop.rotation.y = 0.35; w.scene.add(laptop);
    label(w, 'NOT JUST TECH', "IT'S A CREDIT STORY", a, { accent: BIZ.gold });
    a.swaps([{ t: at(276)(s), pose: 'point', expr: 'serious' }]);
    camera(w, pframe([a], { yaw: 0.2, x: 0.52 }), pframe([a], { yaw: -0.06, x: 0.5, fov: 58 }), { tm: 0.6, dur: 1.3, seed: 28 });
    return w;
  } },
  { word: 281, build(s) {        // Your bank, your retirement account, and your borrowing costs are tied to it.
    const w = studio();
    const a = fig(w, 'anchor', [0.45, 0, 0.2], { pose: 'point', expr: 'serious' });
    label(w, 'YOUR MONEY IS TIED TO IT', 'BANK · RETIREMENT · BORROWING COSTS', a, { accent: BIZ.gold });
    a.swaps([{ t: at(287)(s), pose: 'present', expr: 'smile' }]);
    camera(w, pframe([a], { yaw: 0.22, x: 0.52 }), pframe([a], { yaw: -0.08, x: 0.49, fov: 60 }), { tm: 0.6, dur: 1.3, seed: 29 });
    return w;
  } },
  { word: 294, build(s) {        // Wall Street loves AI. The Fed just put a price tag on the risk.
    const w = city();
    const a = fig(w, 'anchor', [0.15, 0, 0.6], { pose: 'present', expr: 'smile' });
    label(w, 'AI DEBT BOOM', 'THE FED PUT A PRICE TAG ON THE RISK', a, { y: 1.9 });
    a.swaps([{ t: at(298)(s), pose: 'point', expr: 'serious' }]);
    camera(w, pframe([a], { yaw: 0.14, x: 0.5 }), pframe([a], { head: 0.14, yaw: 0.02, x: 0.5, fov: 62 }), { tm: 0.6, dur: 1.5, seed: 30 });
    return w;
  } },
]);

export default film({ words: WORDS, shots: SHOTS.map((s) => ({ from: s.from, to: s.to, size: s.size, build: () => s.build(s) })) });
