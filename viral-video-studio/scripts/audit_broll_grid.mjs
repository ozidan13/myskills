#!/usr/bin/env node
// Builds labeled 2-frame-per-clip (25% & 65%) visual audit contact sheets for B-roll directories.
// Usage: node audit_broll_grid.mjs <commaSeparatedBrollDirs> <outDir> [fontFilePath]
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const dirsArg = process.argv[2];
const outDir = process.argv[3];
const fontArg = process.argv[4] || '';

if (!dirsArg || !outDir) {
  console.error('Usage: node audit_broll_grid.mjs <dir1[,dir2]> <outDir> [fontFilePath]');
  process.exit(1);
}

fs.mkdirSync(outDir, { recursive: true });
const dirs = dirsArg.split(',').map((d) => path.resolve(d.trim())).filter((d) => fs.existsSync(d));
const files = dirs.flatMap((d) =>
  fs.readdirSync(d).filter((f) => /\.(mp4|mov|mkv|webm)$/i.test(f)).sort().map((f) => path.join(d, f))
);

if (!files.length) {
  console.error('No video files found in:', dirs.join(', '));
  process.exit(1);
}

// Resolve a local font if available to avoid Windows Fontconfig crashes
let fontRel = '';
let cwd = outDir;
if (fontArg && fs.existsSync(fontArg)) {
  const destFont = path.join(outDir, '_audit_font.ttf');
  fs.copyFileSync(fontArg, destFont);
  fontRel = ':fontfile=_audit_font.ttf';
} else {
  const winArial = 'C:\\Windows\\Fonts\\arialbd.ttf';
  if (fs.existsSync(winArial)) {
    const destFont = path.join(outDir, '_audit_font.ttf');
    fs.copyFileSync(winArial, destFont);
    fontRel = ':fontfile=_audit_font.ttf';
  }
}

const thumbs = [];
files.forEach((fp, idx) => {
  const name = path.basename(fp, path.extname(fp)).replace(/[^a-zA-Z0-9_-]/g, '_');
  let dur = 5;
  try {
    dur = parseFloat(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', fp], { encoding: 'utf8' }).trim()) || 5;
  } catch {}
  const t1 = (dur * 0.25).toFixed(2);
  const t2 = (dur * 0.65).toFixed(2);
  const th = path.join(outDir, `${String(idx + 1).padStart(2, '0')}_${name}.jpg`);
  const dtA = fontRel ? `,drawtext=text=${idx + 1}_${name}_A${fontRel}:x=6:y=6:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.75` : '';
  const dtB = fontRel ? `,drawtext=text=${idx + 1}_${name}_B${fontRel}:x=6:y=6:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.75` : '';
  const fc = `[0:v]scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2,setsar=1${dtA}[a];[1:v]scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2,setsar=1${dtB}[b];[a][b]hstack=inputs=2,setsar=1`;
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-ss', t1, '-i', fp, '-ss', t2, '-i', fp, '-filter_complex', fc, '-frames:v', '1', th], { cwd });
  thumbs.push(th);
});

const perGrid = 15;
const grids = [];
for (let g = 0; g < thumbs.length; g += perGrid) {
  const chunk = thumbs.slice(g, g + perGrid);
  const rows = Math.ceil(chunk.length / 3);
  const gridFile = path.join(outDir, `grid${grids.length + 1}.jpg`);
  const args = ['-y', '-v', 'error'];
  chunk.forEach((a) => args.push('-i', a));
  const prep = chunk.map((_, i) => `[${i}:v]setsar=1[v${i}]`).join(';');
  const refs = chunk.map((_, i) => `[v${i}]`).join('');
  args.push('-filter_complex', `${prep};${refs}concat=n=${chunk.length}:v=1:a=0,tile=3x${rows}`, gridFile);
  execFileSync('ffmpeg', args, { cwd });
  grids.push(gridFile);
}

console.log(`AUDIT_GRIDS_READY (${files.length} clips):`);
grids.forEach((g) => console.log('  GRID:', g));
