// Business & Finance pro sample v2 (wordless): premium dark studio, boardroom, night city.
// ProFigure presenter, glass chart panels, desk props, slow dolly cameras.
import {
  BIZ, ProFigure, buildStudio, buildBoardroom, buildCityFinance,
  makeCandleChart, makeBarChart, makeGlobe, makeCoinStack, makeChartPanel, makeLaptop, makeMic, makeLabel,
  film, keyedCamera, World,
} from 'cutout';

const PRESENTER = { id: 'biz-anchor', suit: '#2b4777', shirt: '#e8eef8', tie: BIZ.accent, skin: '#d9a07f', hair: '#111827' };
const CAM = (A, B, drift = [0.035, 0, -0.025]) => (w) => {
  const n = (k) => ({ ...k, pos: k.pos.map((v, i) => v + drift[i]), look: k.look.map((v, i) => v + drift[i]) });
  w.cameraFn = keyedCamera([
    { t: 0, ...A },
    { t: 0.6, ...n(A), ease: 'linear' },
    { t: 1.6, ...B },
  ], { drift, wobble: 0.05, seed: 11 });
};

function shot1() {
  const w = new World();
  const s = buildStudio(w);
  const fig = w.addCard(new ProFigure(PRESENTER, { pose: 'present', expr: 'smile', name: 'anchor' }).at(0.5, 0, 0.1));
  const panel = makeChartPanel({ w: 1.05, h: 0.95, accent: BIZ.accent });
  panel.position.set(-0.42, 1.28, -0.25); panel.rotation.y = 0.3; w.scene.add(panel);
  const bars = makeBarChart([0.42, 0.58, 0.51, 0.74, 0.9], { w: 0.82, h: 0.6 });
  bars.position.set(-0.42, 0.94, -0.2); bars.rotation.y = 0.3; w.scene.add(bars);
  const label = makeLabel({ text: 'RATES HOLD?', sub: 'FEDERAL RESERVE WATCH', w: 1.65, h: 0.44, bg: '#0b1426', accent: BIZ.accent });
  label.position.set(0, 2.12, -0.35); w.scene.add(label);
  const laptop = makeLaptop({ scale: 0.9 }); laptop.position.set(-0.4, 0.83, 1.15); laptop.rotation.y = 0.3; w.scene.add(laptop);
  const mic = makeMic(); mic.position.set(0.3, 0.83, 1.1); w.scene.add(mic);
  w.onUpdate((t) => {
    bars.rotation.y = 0.3 + 0.08 * Math.sin(t * 0.8);
    bars.position.y = 0.92 + 0.02 * Math.sin(t * 1.4);
    panel.rotation.y = 0.3 + 0.05 * Math.sin(t * 0.8);
  });
  CAM({ pos: [0.18, 1.32, 3.75], look: [0.03, 1.28, 0], fov: 56 }, { pos: [0.1, 1.24, 3.25], look: [0.03, 1.28, 0], fov: 55 })(w);
  return w;
}

function shot2() {
  const w = new World();
  const s = buildBoardroom(w);
  const fig = w.addCard(new ProFigure(PRESENTER, { pose: 'point', expr: 'serious', name: 'anchor' }).at(0.5, 0, 0.3));
  const panel = makeChartPanel({ w: 1.12, h: 1.0, accent: BIZ.red });
  panel.position.set(-0.4, 1.24, -0.2); panel.rotation.y = 0.28; w.scene.add(panel);
  const chart = makeCandleChart([
    { o: 100, c: 105, h: 107, l: 99 }, { o: 105, c: 102, h: 106, l: 100 }, { o: 102, c: 108, h: 110, l: 101 },
    { o: 108, c: 111, h: 113, l: 106 }, { o: 111, c: 109, h: 113, l: 107 }, { o: 109, c: 116, h: 118, l: 108 },
  ], { w: 0.98, h: 0.66 });
  chart.position.set(-0.4, 0.9, -0.15); chart.rotation.y = 0.28; w.scene.add(chart);
  const label = makeLabel({ text: 'STILL RISING', sub: 'CORE INFLATION', w: 1.65, h: 0.44, bg: '#0b1426', accent: BIZ.red });
  label.position.set(0, 2.12, -0.4); w.scene.add(label);
  w.onUpdate((t) => {
    chart.rotation.y = 0.28 + 0.08 * Math.sin(t * 0.7 + 0.4);
    chart.position.y = 0.9 + 0.02 * Math.sin(t * 1.3);
    panel.rotation.y = 0.28 + 0.04 * Math.sin(t * 0.7);
  });
  CAM({ pos: [0.12, 1.3, 3.85], look: [0.02, 1.25, 0], fov: 56 }, { pos: [0.05, 1.22, 3.35], look: [0.02, 1.28, 0], fov: 55 })(w);
  return w;
}

function shot3() {
  const w = new World();
  const s = buildCityFinance(w);
  const fig = w.addCard(new ProFigure(PRESENTER, { pose: 'present', expr: 'smile', name: 'anchor' }).at(0.55, 0, 0.35));
  const globe = makeGlobe({ radius: 0.42 }); globe.position.set(-0.45, 1.22, -0.1); globe.rotation.y = 0.3; w.scene.add(globe);
  const coins = makeCoinStack(5, { radius: 0.16 }); coins.position.set(-0.78, 0.02, 0.42); coins.scale.setScalar(0.75); w.scene.add(coins);
  const label = makeLabel({ text: 'NO CUT YET', sub: 'BORROWING COSTS', w: 1.65, h: 0.44, bg: '#0b1426', accent: BIZ.blue });
  label.position.set(0, 2.15, -0.5); w.scene.add(label);
  w.onUpdate((t) => {
    globe.rotation.y = 0.3 + t * 0.28;
    globe.position.y = 1.22 + 0.02 * Math.sin(t * 1.1);
  });
  CAM({ pos: [0.5, 1.05, 4.4], look: [0.0, 1.5, -0.5], fov: 58 }, { pos: [-0.25, 1.15, 3.95], look: [0.0, 1.6, -0.5], fov: 56 }, [0.045, 0.01, -0.025])(w);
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
