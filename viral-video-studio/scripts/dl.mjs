import fs from 'node:fs';

const url = process.argv[2];
const out = process.argv[3];
if (!url || !out) { console.error('Usage: node dl.mjs <url> <out>'); process.exit(1); }

const MAX_RETRIES = 40;
let total = 0;

for (let attempt = 1; attempt <= MAX_RETRIES; attempt++) {
  let existing = fs.existsSync(out) ? fs.statSync(out).size : 0;
  if (total > 0 && existing >= total) break;

  const headers = { 'User-Agent': 'Antigravity-Studio/1.0' };
  if (existing > 0) headers['Range'] = `bytes=${existing}-`;

  try {
    const res = await fetch(url, { redirect: 'follow', headers });
    if (res.status === 416) {
      console.log(`Already complete (${(existing / 1048576).toFixed(2)} MB)`);
      break;
    }
    if (!res.ok && res.status !== 206) {
      throw new Error(`HTTP ${res.status} ${res.statusText}`);
    }
    if (res.status === 200) {
      existing = 0;
      total = Number(res.headers.get('content-length') || 0);
    } else {
      const cr = res.headers.get('content-range') || '';
      const m = cr.match(/\/(\d+)$/);
      if (m) total = Number(m[1]);
      else total = existing + Number(res.headers.get('content-length') || 0);
    }

    let downloaded = existing;
    let lastPct = total > 0 ? Math.floor((downloaded / total) * 100) : 0;
    console.log(`Attempt ${attempt}: resuming from ${(existing / 1048576).toFixed(1)} MB / ${(total / 1048576).toFixed(1)} MB`);

    const ws = fs.createWriteStream(out, { flags: existing > 0 ? 'a' : 'w' });
    const reader = res.body.getReader();
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      if (!ws.write(Buffer.from(value))) {
        await new Promise((r) => ws.once('drain', r));
      }
      downloaded += value.byteLength;
      if (total > 0) {
        const pct = Math.floor((downloaded / total) * 100);
        if (pct >= lastPct + 10) {
          lastPct = pct;
          console.log(`${pct}% (${(downloaded / 1048576).toFixed(1)} / ${(total / 1048576).toFixed(1)} MB)`);
        }
      }
    }
    await new Promise((resolve, reject) => ws.end((err) => (err ? reject(err) : resolve())));
    if (total === 0 || downloaded >= total) {
      console.log(`DONE: ${(downloaded / 1048576).toFixed(2)} MB -> ${out}`);
      process.exit(0);
    }
  } catch (err) {
    console.error(`Attempt ${attempt} interrupted: ${err?.message || err}`);
    await new Promise((r) => setTimeout(r, 3000));
  }
}

const finalSize = fs.existsSync(out) ? fs.statSync(out).size : 0;
if (total > 0 && finalSize >= total) {
  console.log(`DONE: ${(finalSize / 1048576).toFixed(2)} MB -> ${out}`);
  process.exit(0);
}
console.error(`FAILED after ${MAX_RETRIES} attempts (got ${(finalSize / 1048576).toFixed(2)} / ${(total / 1048576).toFixed(2)} MB)`);
process.exit(1);
