import { createRequire } from 'node:module';
import { execFileSync, spawn } from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.ttf': 'font/ttf',
  '.otf': 'font/otf',
  '.woff2': 'font/woff2',
  '.png': 'image/png',
  '.svg': 'image/svg+xml',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
};

function hasNvenc() {
  try {
    const out = execFileSync('ffmpeg', ['-hide_banner', '-encoders'], { encoding: 'utf8' });
    return out.includes('h264_nvenc');
  } catch {
    return false;
  }
}

function loadPlaywright(studioDir) {
  const req = createRequire(import.meta.url);
  const candidates = [
    studioDir && path.join(studioDir, 'node_modules', 'playwright-core'),
    path.join(process.cwd(), 'shared', 'engine', 'node_modules', 'playwright-core'),
    path.join(process.cwd(), '_work', 'studio', 'node_modules', 'playwright-core'),
    'playwright-core',
    'playwright',
  ].filter(Boolean);
  for (const c of candidates) {
    try { return req(c); } catch {}
  }
  throw new Error('playwright-core not found. Run `npm install playwright-core three` in _work/studio.');
}

function findChrome(override) {
  if (override && fs.existsSync(override)) return override;
  const candidates = [
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
  ];
  return candidates.find((p) => fs.existsSync(p));
}

/**
 * Starts a local 127.0.0.1 HTTP server + headless Chrome WebGL session for rendering
 * lit Three.js 3D scenes, animated comic memes, and branded intro/outro cards directly to MP4/WebM.
 *
 * Routes served to HTML templates:
 *   /root/*  -> rootDir  (e.g. /root/logo.png)
 *   /work/*  -> workDir  (e.g. /work/fonts/Cairo-Bold.ttf)
 *   /*       -> studioDir (e.g. /node_modules/three/build/three.module.js)
 */
export async function withRenderSession(opts, fn) {
  if (typeof opts === 'function') { fn = opts; opts = {}; }
  const rootDir = opts.rootDir || process.cwd();
  const workDir = opts.workDir || path.join(rootDir, '_work');
  const studioDir = opts.studioDir || path.join(workDir, 'studio');
  fs.mkdirSync(studioDir, { recursive: true });

  const { chromium } = loadPlaywright(studioDir);
  const executablePath = findChrome(opts.chromePath);
  const useNvenc = hasNvenc();

  const server = http.createServer((req, res) => {
    const urlPath = decodeURIComponent((req.url || '/').split('?')[0]);
    const routes = [
      { prefix: '/root/', dir: rootDir },
      { prefix: '/work/', dir: workDir },
      { prefix: '/', dir: studioDir },
    ];
    for (const r of routes) {
      if (urlPath.startsWith(r.prefix)) {
        const rel = urlPath.slice(r.prefix.length).replace(/^\/+/, '');
        const fp = path.join(r.dir, rel);
        if (fs.existsSync(fp) && fs.statSync(fp).isFile()) {
          const ext = path.extname(fp).toLowerCase();
          res.writeHead(200, { 'content-type': MIME[ext] || 'application/octet-stream' });
          fs.createReadStream(fp).pipe(res);
          return;
        }
      }
    }
    res.writeHead(404);
    res.end('Not found');
  });

  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  const port = server.address().port;

  // Note: do NOT pass --use-angle=swiftshader on NVIDIA Windows (breaks page.screenshot)
  const browser = await chromium.launch({
    ...(executablePath ? { executablePath } : {}),
    headless: true,
    args: ['--no-sandbox', '--disable-gpu-sandbox'],
  });

  async function renderClip({ html, outPath, width = 1920, height = 1080, fps = 30, duration = 5, transparent = false, force = false }) {
    if (!force && fs.existsSync(outPath) && fs.statSync(outPath).size > 30000) {
      console.log(`Cached: ${path.basename(outPath)}`);
      return outPath;
    }
    const tmpName = `_tmp_render_${Date.now()}_${Math.random().toString(36).slice(2)}.html`;
    const tmpPath = path.join(studioDir, tmpName);
    fs.writeFileSync(tmpPath, html, 'utf8');

    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    page.on('pageerror', (e) => console.error('PAGE_ERR:', e.message));

    try {
      await page.goto(`http://127.0.0.1:${port}/${tmpName}`, { waitUntil: 'networkidle' });
      await page.evaluate(() => document.fonts.ready);
      await page.waitForFunction(() => typeof window.renderFrame === 'function', { timeout: 15000 });

      const totalFrames = Math.round(duration * fps);
      fs.mkdirSync(path.dirname(outPath), { recursive: true });

      const vEnc = transparent
        ? ['-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-b:v', '2M', '-auto-alt-ref', '0']
        : (useNvenc
            ? ['-c:v', 'h264_nvenc', '-preset', 'p4', '-cq', '18', '-pix_fmt', 'yuv420p']
            : ['-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p']);

      const ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-vcodec', 'png', '-r', String(fps), '-i', '-', ...vEnc, outPath], { stdio: ['pipe', 'ignore', 'pipe'] });
      let errTxt = '';
      ff.stderr.on('data', (d) => { errTxt += d.toString(); });

      for (let f = 0; f < totalFrames; f++) {
        const t = f / fps;
        await page.evaluate(([ct, d]) => window.renderFrame(ct, d), [t, duration]);
        const buf = await page.screenshot({ type: 'png', omitBackground: transparent });
        if (!ff.stdin.write(buf)) {
          await new Promise((r) => ff.stdin.once('drain', r));
        }
      }
      ff.stdin.end();
      const code = await new Promise((r) => ff.on('close', r));
      if (code !== 0) throw new Error(`ffmpeg exit ${code}: ${errTxt.slice(-500)}`);
      console.log(`Rendered: ${path.basename(outPath)} (${(fs.statSync(outPath).size / 1024 / 1024).toFixed(2)} MB)`);
      return outPath;
    } finally {
      await page.close();
      if (fs.existsSync(tmpPath)) fs.unlinkSync(tmpPath);
    }
  }

  try {
    await fn({ renderClip, port, useNvenc });
  } finally {
    await browser.close();
    server.close();
  }
}
