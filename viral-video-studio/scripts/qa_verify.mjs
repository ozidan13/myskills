#!/usr/bin/env node
// Automated QA verification for all final MP4 outputs: ffprobe, audio loudness, and visual QA contact sheets.
// Usage: node qa_verify.mjs <outputDir> <qaDir>
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';

const outDir = path.resolve(process.argv[2] || path.join(process.cwd(), 'output'));
const qaDir = path.resolve(process.argv[3] || path.join(process.cwd(), '_work', 'qa_final'));
fs.mkdirSync(qaDir, { recursive: true });

const mp4s = fs.readdirSync(outDir).filter((f) => f.endsWith('.mp4')).sort();
if (!mp4s.length) {
  console.error('No .mp4 files found in', outDir);
  process.exit(1);
}

function volDetect(fp, ss = null, t = null) {
  const args = [];
  if (ss !== null) args.push('-ss', String(ss));
  if (t !== null) args.push('-t', String(t));
  args.push('-i', fp, '-af', 'volumedetect', '-f', 'null', process.platform === 'win32' ? 'NUL' : '/dev/null');
  const res = spawnSync('ffmpeg', args, { encoding: 'utf8' });
  const txt = (res.stderr || '') + (res.stdout || '');
  const mean = (txt.match(/mean_volume:\s*([-\d.]+\s*dB)/) || [])[1] || 'N/A';
  const max = (txt.match(/max_volume:\s*([-\d.]+\s*dB)/) || [])[1] || 'N/A';
  const clip = (txt.match(/histogram_0db:\s*(\d+)/) || [])[1] || '0';
  return { mean, max, clip };
}

const shortThumbs = [];
let masterGrid = null;

for (const f of mp4s) {
  const fp = path.join(outDir, f);
  const raw = execFileSync('ffprobe', [
    '-v', 'error', '-select_streams', 'v:0',
    '-show_entries', 'stream=codec_name,width,height,r_frame_rate',
    '-show_entries', 'format=duration,size',
    '-of', 'json', fp,
  ], { encoding: 'utf8' });
  const j = JSON.parse(raw);
  const s = j.streams[0];
  const dur = parseFloat(j.format.duration);
  const mb = (parseInt(j.format.size, 10) / 1024 / 1024).toFixed(2);
  const isVertical = s.height > s.width;

  console.log(`\n=== ${f} ===`);
  console.log(`  Video: ${s.codec_name} ${s.width}x${s.height} @ ${s.r_frame_rate} fps | ${dur.toFixed(1)}s | ${mb} MB`);

  if (dur > 300) {
    // Long-form Master: check 3 audio spans + 12 evenly spaced visual frames
    const spans = [Math.min(60, dur * 0.05), dur * 0.5, Math.max(0, dur - 150)];
    spans.forEach((st, idx) => {
      const v = volDetect(fp, Math.floor(st), 90);
      console.log(`  Audio span ${idx + 1} (@${Math.floor(st)}s): mean=${v.mean}, max=${v.max}, 0dB_clips=${v.clip}`);
    });
    const mThumbs = [];
    for (let i = 0; i < 12; i++) {
      const ts = i === 0 ? 2.5 : (i === 11 ? Math.max(1, dur - 2.0) : (dur * i) / 11.5);
      const outJpg = path.join(qaDir, `master_${String(i).padStart(2, '0')}.jpg`);
      execFileSync('ffmpeg', ['-y', '-v', 'error', '-ss', ts.toFixed(2), '-i', fp, '-vf', 'scale=480:270,setsar=1', '-frames:v', '1', outJpg]);
      mThumbs.push(outJpg);
    }
    masterGrid = path.join(qaDir, 'master_qa_grid.jpg');
    const args = ['-y', '-v', 'error']; mThumbs.forEach((a) => args.push('-i', a));
    args.push('-filter_complex', `concat=n=${mThumbs.length}:v=1:a=0,tile=4x3`, masterGrid);
    execFileSync('ffmpeg', args);
  } else {
    // Short-form video: full audio check + 3 frames (hook, mid, end)
    const v = volDetect(fp);
    console.log(`  Audio (full): mean=${v.mean}, max=${v.max}, 0dB_clips=${v.clip}`);
    const pts = [2.0, dur * 0.52, Math.max(3, dur - 5.0)];
    pts.forEach((ts, idx) => {
      const outJpg = path.join(qaDir, `${path.basename(f, '.mp4')}_${idx}.jpg`);
      const scale = isVertical ? 'scale=270:480,setsar=1' : 'scale=480:270,setsar=1';
      execFileSync('ffmpeg', ['-y', '-v', 'error', '-ss', ts.toFixed(2), '-i', fp, '-vf', scale, '-frames:v', '1', outJpg]);
      if (isVertical) shortThumbs.push(outJpg);
    });
  }
}

let shortsGrid = null;
if (shortThumbs.length) {
  shortsGrid = path.join(qaDir, 'shorts_qa_grid.jpg');
  const cols = Math.min(6, shortThumbs.length);
  const rows = Math.ceil(shortThumbs.length / cols);
  const args = ['-y', '-v', 'error']; shortThumbs.forEach((a) => args.push('-i', a));
  args.push('-filter_complex', `concat=n=${shortThumbs.length}:v=1:a=0,tile=${cols}x${rows}`, shortsGrid);
  execFileSync('ffmpeg', args);
}

console.log('\nQA_VERIFY_DONE:');
if (masterGrid) console.log('  MASTER_GRID:', masterGrid);
if (shortsGrid) console.log('  SHORTS_GRID:', shortsGrid);
