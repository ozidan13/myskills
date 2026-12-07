#!/usr/bin/env node
// Generates 6 crisp, clean, zero-copyright studio SFX WAV files offline.
// Usage: node generate_sfx.mjs <outputDir>
import fs from 'node:fs';
import path from 'node:path';

const outDir = process.argv[2] || path.join(process.cwd(), '_work', 'sfx');
fs.mkdirSync(outDir, { recursive: true });
const SR = 44100;

function writeWav(filename, samples) {
  const buf = Buffer.alloc(44 + samples.length * 2);
  buf.write('RIFF', 0);
  buf.writeUInt32LE(36 + samples.length * 2, 4);
  buf.write('WAVE', 8);
  buf.write('fmt ', 12);
  buf.writeUInt32LE(16, 16);
  buf.writeUInt16LE(1, 20);
  buf.writeUInt16LE(1, 22);
  buf.writeUInt32LE(SR, 24);
  buf.writeUInt32LE(SR * 2, 28);
  buf.writeUInt16LE(2, 32);
  buf.writeUInt16LE(16, 34);
  buf.write('data', 36);
  buf.writeUInt32LE(samples.length * 2, 40);
  for (let i = 0; i < samples.length; i++) {
    const v = Math.max(-1, Math.min(1, samples[i]));
    buf.writeInt16LE(Math.round(v * 32767), 44 + i * 2);
  }
  fs.writeFileSync(path.join(outDir, filename), buf);
}

function gen(dur, fn) {
  const n = Math.floor(dur * SR);
  const arr = new Float32Array(n);
  for (let i = 0; i < n; i++) arr[i] = fn(i / SR, i / n);
  return arr;
}

// 1) Whoosh (filtered pink-ish sweep)
let lp = 0;
writeWav('whoosh.wav', gen(0.45, (t, p) => {
  const env = Math.sin(p * Math.PI) ** 1.6;
  const noise = Math.random() * 2 - 1;
  const alpha = 0.04 + 0.35 * Math.sin(p * Math.PI);
  lp += alpha * (noise - lp);
  return lp * env * 0.85;
}));

// 2) Pop (crisp bubble UI pop)
writeWav('pop.wav', gen(0.16, (t, p) => {
  const f = 220 + 780 * (1 - p) ** 2;
  const env = Math.exp(-t * 28);
  return Math.sin(2 * Math.PI * f * t) * env * 0.9;
}));

// 3) Boom (cinematic low impact)
writeWav('boom.wav', gen(0.75, (t, p) => {
  const f = 120 * Math.exp(-t * 4.5) + 36;
  const sub = Math.sin(2 * Math.PI * f * t);
  const punch = (Math.random() * 2 - 1) * Math.exp(-t * 35) * 0.4;
  return (sub * Math.exp(-t * 4.2) + punch) * 0.9;
}));

// 4) Buzzer (playful comic "wrong!" double buzz)
writeWav('buzzer.wav', gen(0.38, (t) => {
  const env = Math.exp(-t * 5.5);
  const s1 = Math.sign(Math.sin(2 * Math.PI * 148 * t));
  const s2 = Math.sign(Math.sin(2 * Math.PI * 139 * t));
  return (s1 + s2) * 0.28 * env;
}));

// 5) Ding (warm bright bell chime)
writeWav('ding.wav', gen(0.75, (t) => {
  const env = Math.exp(-t * 5.2);
  return (0.65 * Math.sin(2 * Math.PI * 1046.5 * t) + 0.25 * Math.sin(2 * Math.PI * 2093 * t) + 0.12 * Math.sin(2 * Math.PI * 3136 * t)) * env * 0.85;
}));

// 6) Scratch (quick comic record-stop freeze)
writeWav('scratch.wav', gen(0.30, (t, p) => {
  const f = 920 - 760 * p + 180 * Math.sin(p * 30);
  const env = (1 - p) ** 0.7;
  return Math.tanh(Math.sin(2 * Math.PI * f * t) * 2.2) * env * 0.65;
}));

console.log('SFX_READY:', outDir);
