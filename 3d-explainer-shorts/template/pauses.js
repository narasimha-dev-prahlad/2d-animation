// Prints the voice-over length and every pause, so the story timeline can be synced exactly.
// Usage: node pauses.js            (reads audio/voiceover.mp3)
const { spawnSync } = require('child_process'), path = require('path');
let FFMPEG = 'ffmpeg'; try { FFMPEG = require('ffmpeg-static') || 'ffmpeg'; } catch (e) {}
const file = process.argv[2] || path.join(__dirname, 'audio', 'voiceover.mp3');
const r = spawnSync(FFMPEG, ['-i', file, '-af', 'silencedetect=noise=-35dB:d=0.18', '-f', 'null', '-'], { encoding: 'utf8' });
const txt = r.stderr || '';
const dur = /Duration: (\d+):(\d+):([\d.]+)/.exec(txt); const D = dur ? (+dur[1]) * 3600 + (+dur[2]) * 60 + (+dur[3]) : 0;
const starts = [...txt.matchAll(/silence_start: ([\d.]+)/g)].map(m => +m[1]);
const ends = [...txt.matchAll(/silence_end: ([\d.]+)/g)].map(m => +m[1]);
console.log(`VOICE-OVER LENGTH: ${D.toFixed(2)} s   ->  use DURATION = ${(D + 0.5).toFixed(1)}`);
console.log('SPEECH CHUNKS (copy this whole block back to the AI):');
let s = 0, k = 1;
starts.forEach((st, i) => { if (st - s > 0.15) console.log(`  chunk ${k++}: ${s.toFixed(2)} - ${st.toFixed(2)}`); s = ends[i] ?? st; });
if (D - s > 0.15) console.log(`  chunk ${k++}: ${s.toFixed(2)} - ${D.toFixed(2)}`);
