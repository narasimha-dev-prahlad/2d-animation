// AI WITH SHANE 3D Explainer — renderer (Skill File Design by: AI WITH SHANE)
// 1) mixes sound effects (from story.js sfx cues) under audio/voiceover.mp3 -> audio/final_audio.m4a
// 2) captures every frame from the browser and encodes the MP4 with ffmpeg
// Usage: node render.js                     full 1080x1920 30fps
//        node render.js --w 720 --h 1280    faster test
//        node render.js --from 10 --to 15   render only part
//        node render.js --remix             rebuild the sound-effects mix
const http = require('http'), fs = require('fs'), path = require('path'), { spawn, spawnSync } = require('child_process');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > -1 ? process.argv[i + 1] : d; };
const flag = (k) => process.argv.includes('--' + k);
const W = +arg('w', 1080), H = +arg('h', 1920), FPS = +arg('fps', 30);
const ROOT = __dirname;
let FFMPEG = 'ffmpeg'; try { FFMPEG = require('ffmpeg-static') || 'ffmpeg'; } catch (e) {}
const VO = path.join(ROOT, 'audio', 'voiceover.mp3'), MIX = path.join(ROOT, 'audio', 'final_audio.m4a');

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mp3': 'audio/mpeg', '.m4a': 'audio/mp4', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});

function audioDuration(file) {
  const r = spawnSync(FFMPEG, ['-i', file], { encoding: 'utf8' });
  const m = /Duration: (\d+):(\d+):([\d.]+)/.exec(r.stderr || ''); return m ? (+m[1]) * 3600 + (+m[2]) * 60 + (+m[3]) : 0;
}

// ---------- sound-effects mixer (all sounds are synthesized, royalty-free) ----------
function buildMix(cues, D) {
  const inputs = ['-i', VO], chains = [], labels = [];
  let n = 1;
  const src = (s) => { inputs.push('-f', 'lavfi', '-i', s); return n++; };
  const ms = (s) => Math.max(0, Math.round(s * 1000));
  cues.forEach((c, k) => {
    const L = `s${k}`, lvl = c.level ?? 1;
    if (c.type === 'wind') { const i = src(`anoisesrc=color=pink:duration=${D}:seed=${3 + k}`); chains.push(`[${i}]bandpass=f=520:width_type=h:w=900,volume='${0.85 * lvl}*clip((t-${c.from})/0.5,0,1)*clip((${c.to}-t)/0.6,0,1)':eval=frame[${L}]`); }
    else if (c.type === 'groan') { const i = src(`aevalsrc='(0.5*sin(2*PI*68*t+3*sin(2*PI*0.55*t))+0.25*sin(2*PI*103*t+2*sin(2*PI*0.8*t))+0.12*sin(2*PI*231*t+4*sin(2*PI*0.55*t)))*clip((t-${c.from})/2,0,1)*clip((${c.to}-t)/0.1,0,1)':d=${D}`); chains.push(`[${i}]lowpass=f=600,volume=${0.7 * lvl}[${L}]`); }
    else if (c.type === 'rumble') { const d = c.dur ?? 2; const i = src(`anoisesrc=color=brown:duration=${d}:seed=${11 + k}`); chains.push(`[${i}]lowpass=f=300,afade=t=in:d=0.2,afade=t=out:st=${Math.max(0, d - 0.8)}:d=0.8,volume=${2.2 * lvl},adelay=${ms(c.at)}:all=1[${L}]`); }
    else if (c.type === 'crack') { const i = src(`anoisesrc=color=white:duration=0.25:seed=${5 + k}`); chains.push(`[${i}]highpass=f=1500,afade=t=out:st=0.03:d=0.2,volume=${2.8 * lvl},adelay=${ms(c.at)}:all=1[${L}]`); }
    else if (c.type === 'thump') { const i = src(`aevalsrc='sin(2*PI*52*t)*exp(-7*t)':d=0.8`); chains.push(`[${i}]volume=${2.0 * lvl},adelay=${ms(c.at)}:all=1[${L}]`); }
    else if (c.type === 'splash') { const i = src(`anoisesrc=color=brown:duration=2.2:seed=${8 + k}`); chains.push(`[${i}]lowpass=f=1800,afade=t=in:d=0.08,afade=t=out:st=0.4:d=1.8,volume=${3.2 * lvl},adelay=${ms(c.at)}:all=1[${L}]`); }
    else if (c.type === 'whoosh') { const i = src(`anoisesrc=color=pink:duration=0.7:seed=${9 + k}`); chains.push(`[${i}]bandpass=f=1800:width_type=h:w=2500,afade=t=in:d=0.3,afade=t=out:st=0.3:d=0.4,volume=${1.4 * lvl},adelay=${ms(c.at)}:all=1[${L}]`); }
    else if (c.type === 'ding') { const i = src(`aevalsrc='(sin(2*PI*880*t)+0.5*sin(2*PI*1320*t))*exp(-14*t)':d=0.4`); chains.push(`[${i}]volume=${0.36 * lvl},adelay=${ms(c.at)}:all=1[${L}]`); }
    else if (c.type === 'clank') { const i = src(`aevalsrc='sin(2*PI*1350*t)*exp(-38*mod(t,0.14))*between(t,${c.from},${c.to})+0.6*sin(2*PI*2100*t)*exp(-50*mod(t+0.07,0.14))*between(t,${c.from},${c.to})':d=${D}`); chains.push(`[${i}]volume=${0.18 * lvl}[${L}]`); }
    else return;
    labels.push(`[${L}]`);
  });
  let fc = `[0]apad=whole_dur=${D}[vo];`;
  if (labels.length) fc += chains.join(';') + ';' + labels.join('') + `amix=inputs=${labels.length}:normalize=0,volume=0.45,atrim=0:${D}[sfx];[vo][sfx]amix=inputs=2:normalize=0,alimiter=limit=0.95,atrim=0:${D}[out]`;
  else fc += `[vo]atrim=0:${D}[out]`;
  const r = spawnSync(FFMPEG, ['-y', '-v', 'error', ...inputs, '-filter_complex', fc, '-map', '[out]', '-c:a', 'aac', '-b:a', '192k', MIX], { stdio: 'inherit' });
  if (r.status !== 0) throw new Error('audio mix failed');
}

async function launch() {
  const base = ['--no-sandbox', '--ignore-gpu-blocklist', '--enable-webgl'];
  const attempts = process.platform === 'linux'
    ? [[...base, '--use-gl=angle', '--use-angle=vulkan', '--enable-gpu'], [...base, '--enable-gpu'], [...base, '--enable-unsafe-swiftshader']]
    : [[...base, '--enable-gpu-rasterization', '--enable-unsafe-swiftshader']];
  const executablePath = process.env.CHROME || (fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined);
  for (const args of attempts) {
    let b;
    try {
      try { const pp = require('puppeteer'); b = await pp.launch({ headless: 'new', executablePath, args }); }
      catch (e) { const pw = require('playwright'); b = await pw.chromium.launch({ executablePath, args }); }
      const pg = await b.newPage();
      if (pg.setViewport) await pg.setViewport({ width: 1080, height: 1080 });
      const info = await pg.evaluate(() => {
        const c = document.createElement('canvas'), gl = c.getContext('webgl2');
        if (!gl) return null;
        const ext = gl.getExtension('WEBGL_debug_renderer_info');
        return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
      });
      if (info) { console.log('[gpu]', info); return { b, pg }; }
      await b.close();
    } catch (e) { if (b) await b.close().catch(() => {}); }
  }
  throw new Error('Could not create a WebGL2 context');
}

(async () => {
  if (!fs.existsSync(VO)) { console.log('Put your voice-over at audio/voiceover.mp3 first.'); process.exit(1); }
  await new Promise(r => server.listen(0, r));
  const { b, pg } = await launch();
  pg.on('pageerror', e => console.log('[story error]', e.message));
  pg.on('console', m => { if (m.type() === 'error') console.log('[page]', m.text()); });
  await pg.goto(`http://localhost:${server.address().port}/index.html?capture=1&w=${W}&h=${H}`);
  await pg.waitForFunction('window.sceneReady === true', { timeout: 180000 });
  const DUR = await pg.evaluate('window.DURATION'), SFX = await pg.evaluate('window.SFX || []');
  const voD = audioDuration(VO);
  if (voD && DUR < voD) console.log(`WARNING: story DURATION ${DUR}s is shorter than the voice-over (${voD.toFixed(2)}s). Set DURATION to ${(voD + 0.5).toFixed(1)} in story.js.`);
  if (!fs.existsSync(MIX) || flag('remix') || fs.statSync(MIX).mtimeMs < fs.statSync(VO).mtimeMs || fs.statSync(MIX).mtimeMs < fs.statSync(path.join(ROOT, 'story.js')).mtimeMs) {
    console.log(`Mixing ${SFX.length} sound effects under the voice-over...`); buildMix(SFX, DUR);
  }
  const from = +arg('from', 0), to = Math.min(+arg('to', DUR), DUR), frames = Math.round((to - from) * FPS);
  const OUT = path.resolve(arg('out', 'AI_with_Shane_3D_Explainer.mp4'));
  const ff = spawn(FFMPEG, ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-ss', String(from), '-t', String(to - from), '-i', MIX,
    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], { stdio: ['pipe', 'ignore', 'inherit'] });
  const t0 = Date.now();
  for (let f = 0; f < frames; f++) {
    const url = await pg.evaluate((tt) => window.renderAt(tt), from + f / FPS);
    if (!ff.stdin.write(Buffer.from(url.slice(url.indexOf(',') + 1), 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 15 === 0) process.stdout.write(`\rframe ${f + 1}/${frames}  ~${((Date.now() - t0) / 1000 / (f + 1) * (frames - f - 1)).toFixed(0)}s left   `);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  await b.close(); server.close();
  console.log(`\n\n=====================================\n   Thanks to AI WITH SHANE (YouTube Creator)\n=====================================\nDone -> ${OUT}`);
})().catch(e => { console.error(e); process.exit(1); });
