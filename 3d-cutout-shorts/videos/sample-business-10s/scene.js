// New 10 s Business & Finance pro sample (wordless): dark studio, boardroom, night city.
// 3D data props, adult-proportion ProFigure presenter, no cartoon cards.
import {
  BIZ, ProFigure, buildStudio, buildBoardroom, buildCityFinance,
  makeCandleChart, makeBarChart, makeTickerTape, makeGlobe, makeCoinStack, makeVault, makeLabel,
  film, keyedCamera, World,
} from 'cutout';

const PRESENTER = { id: 'biz-anchor', suit: '#2b4777', shirt: '#e8eef8', tie: BIZ.accent, skin: '#c99272', hair: '#111827' };
const CAM = (A, B, drift = [0.04, 0, -0.03]) => (w) => {
  const n = (k) => ({ ...k, pos: k.pos.map((v, i) => v + drift[i]), look: k.look.map((v, i) => v + drift[i]) });
  w.cameraFn = keyedCamera([
    { t: 0, ...A },
    { t: 0.6, ...n(A), ease: 'linear' },
    { t: 1.6, ...B },
  ], { drift, wobble: 0.06, seed: 11 });
};

function shot1() {
  const w = new World();
  const s = buildStudio(w);
  const fig = w.addCard(new ProFigure(PRESENTER, { pose: 'present', expr: 'smile', name: 'anchor' }).at(0.55, 0, 0.15));
  const bars = makeBarChart([0.42, 0.58, 0.51, 0.74, 0.9], { w: 1.15, h: 0.76 });
  bars.position.set(-0.48, 0.98, -0.1); bars.rotation.y = 0.32; w.scene.add(bars);
  const ticker = makeTickerTape('INFLATION 3.2%   |   RATES HOLD   |   JOBS UP   |   ', { w: 4.4, h: 0.32 });
  ticker.position.set(0, 3.25, -3.2); w.scene.add(ticker);
  const label = makeLabel({ text: 'RATES HOLD?', sub: 'FEDERAL RESERVE WATCH', w: 1.85, h: 0.5, bg: '#0b1426', accent: BIZ.accent });
  label.position.set(0, 2.12, -0.35); w.scene.add(label);
  w.onUpdate((t) => {
    bars.rotation.y = 0.32 + 0.12 * Math.sin(t * 0.8);
    bars.position.y = 0.98 + 0.025 * Math.sin(t * 1.4);
    ticker.userData.update(t);
  });
  CAM({ pos: [0.26, 1.25, 4.45], look: [0.02, 1.24, 0], fov: 60 }, { pos: [0.15, 1.2, 3.9], look: [0.02, 1.26, 0], fov: 58 })(w);
  return w;
}

function shot2() {
  const w = new World();
  const s = buildBoardroom(w);
  const fig = w.addCard(new ProFigure(PRESENTER, { pose: 'point', expr: 'serious', name: 'anchor' }).at(0.52, 0, 0.3));
  const chart = makeCandleChart([
    { o: 100, c: 105, h: 107, l: 99 }, { o: 105, c: 102, h: 106, l: 100 }, { o: 102, c: 108, h: 110, l: 101 },
    { o: 108, c: 111, h: 113, l: 106 }, { o: 111, c: 109, h: 113, l: 107 }, { o: 109, c: 116, h: 118, l: 108 },
  ], { w: 1.45, h: 0.9 });
  chart.position.set(-0.42, 0.98, -0.15); chart.rotation.y = 0.28; w.scene.add(chart);
  const label = makeLabel({ text: 'STILL RISING', sub: 'CORE INFLATION', w: 1.8, h: 0.48, bg: '#0b1426', accent: BIZ.red });
  label.position.set(0, 2.18, -0.4); w.scene.add(label);
  w.onUpdate((t) => {
    chart.rotation.y = 0.28 + 0.1 * Math.sin(t * 0.7 + 0.4);
    chart.position.y = 0.98 + 0.02 * Math.sin(t * 1.3);
  });
  CAM({ pos: [0.15, 1.32, 4.35], look: [0.02, 1.24, 0], fov: 58 }, { pos: [0.05, 1.22, 3.75], look: [0.02, 1.28, 0], fov: 56 })(w);
  return w;
}

function shot3() {
  const w = new World();
  const s = buildCityFinance(w);
  const fig = w.addCard(new ProFigure(PRESENTER, { pose: 'present', expr: 'smile', name: 'anchor' }).at(0.58, 0, 0.35));
  const globe = makeGlobe({ radius: 0.46 }); globe.position.set(-0.45, 1.12, -0.1); globe.rotation.y = 0.3; w.scene.add(globe);
  const coins = makeCoinStack(5); coins.position.set(-0.82, 0.02, 0.42); coins.scale.setScalar(0.9); w.scene.add(coins);
  const label = makeLabel({ text: 'NO CUT YET', sub: 'BORROWING COSTS', w: 1.75, h: 0.48, bg: '#0b1426', accent: BIZ.blue });
  label.position.set(0, 2.25, -0.5); w.scene.add(label);
  w.onUpdate((t) => {
    globe.rotation.y = 0.3 + t * 0.28;
    globe.position.y = 1.12 + 0.025 * Math.sin(t * 1.1);
  });
  CAM({ pos: [0.78, 0.78, 4.7], look: [0.02, 1.45, -0.4], fov: 60 }, { pos: [-0.32, 0.92, 4.25], look: [0.02, 1.6, -0.4], fov: 58 }, [0.05, 0.01, -0.03])(w);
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
