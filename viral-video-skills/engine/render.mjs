#!/usr/bin/env node
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');

function parseArgs(argv) {
  const args = {};
  for (let i = 2; i < argv.length; i++) {
    const k = argv[i];
    if (k.startsWith('--')) {
      const key = k.slice(2);
      const val = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true;
      args[key] = val;
    }
  }
  return args;
}

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.svg': 'image/svg+xml',
  '.wav': 'audio/wav',
  '.mp3': 'audio/mpeg',
  '.woff2': 'font/woff2',
  '.woff': 'font/woff',
  '.wasm': 'application/wasm',
};

function findBrowserExecutable() {
  const localAppData = process.env.LOCALAPPDATA || '';
  const candidates = [
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    path.join(localAppData, 'ms-playwright', 'chromium-1243', 'chrome-win64', 'chrome.exe'),
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  ];
  // Also scan any chromium-* folder in ms-playwright
  const msPwDir = path.join(localAppData, 'ms-playwright');
  if (fs.existsSync(msPwDir)) {
    for (const entry of fs.readdirSync(msPwDir)) {
      if (entry.startsWith('chromium-') && !entry.includes('headless')) {
        candidates.splice(1, 0, path.join(msPwDir, entry, 'chrome-win64', 'chrome.exe'));
      }
    }
  }
  for (const p of candidates) {
    if (p && fs.existsSync(p)) return p;
  }
  throw new Error(`No local Chromium/Chrome/Edge executable found. Checked: ${candidates.join(', ')}`);
}

function probeAudioDuration(audioPath) {
  const out = execFileSync(
    'ffprobe',
    ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', audioPath],
    { encoding: 'utf8' }
  ).trim();
  const dur = parseFloat(out);
  if (!Number.isFinite(dur) || dur <= 0) {
    throw new Error(`Could not determine audio duration for ${audioPath}: "${out}"`);
  }
  return dur;
}

function startStaticServer(rootDir) {
  return new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      try {
        const reqUrl = new URL(req.url || '/', 'http://127.0.0.1');
        let filePath = decodeURIComponent(reqUrl.pathname);
        if (filePath === '/') filePath = '/index.html';
        const fullPath = path.resolve(rootDir, '.' + filePath);
        if (!fullPath.startsWith(rootDir)) {
          res.writeHead(403);
          res.end('Forbidden');
          return;
        }
        if (!fs.existsSync(fullPath) || fs.statSync(fullPath).isDirectory()) {
          res.writeHead(404);
          res.end('Not found: ' + filePath);
          return;
        }
        const ext = path.extname(fullPath).toLowerCase();
        res.writeHead(200, {
          'Content-Type': MIME[ext] || 'application/octet-stream',
          'Cache-Control': 'no-cache',
        });
        fs.createReadStream(fullPath).pipe(res);
      } catch (err) {
        res.writeHead(500);
        res.end(String(err));
      }
    });
    server.on('error', reject);
    server.listen(0, '127.0.0.1', () => {
      const addr = server.address();
      resolve({ server, port: addr.port });
    });
  });
}

function computeKeyframeSet(totalFrames, count = 12) {
  const set = new Set();
  if (totalFrames <= 0) return set;
  const start = Math.min(15, Math.floor(totalFrames * 0.03));
  const end = Math.max(start, totalFrames - Math.min(15, Math.floor(totalFrames * 0.03)) - 1);
  for (let i = 0; i < count; i++) {
    const t = count === 1 ? 0 : i / (count - 1);
    const f = Math.round(start + t * (end - start));
    set.add(Math.max(0, Math.min(totalFrames - 1, f)));
  }
  return set;
}

async function main() {
  const args = parseArgs(process.argv);
  if (!args.scene || !args.out) {
    console.error('Usage: node engine/render.mjs --scene <scene.html> --out <out.mp4> [--audio <audio.wav>] [--timeline <timeline.json>] [--duration <sec>] [--fps 30] [--width 1080] [--height 1920] [--stills <dir>] [--stills-only]');
    process.exit(1);
  }

  const scenePath = path.resolve(ROOT, args.scene);
  const outPath = path.resolve(ROOT, args.out);
  const audioPath = args.audio ? path.resolve(ROOT, args.audio) : null;
  const timelinePath = args.timeline ? path.resolve(ROOT, args.timeline) : null;
  const stillsDir = args.stills ? path.resolve(ROOT, args.stills) : path.join(path.dirname(outPath), 'stills');
  const fps = Number(args.fps || 30);
  const width = Number(args.width || 1080);
  const height = Number(args.height || 1920);
  const stillsOnly = Boolean(args['stills-only']);

  if (!fs.existsSync(scenePath)) throw new Error(`Scene not found: ${scenePath}`);
  if (audioPath && !fs.existsSync(audioPath)) throw new Error(`Audio not found: ${audioPath}`);

  let duration = args.duration ? Number(args.duration) : null;
  if (!duration && audioPath) {
    duration = probeAudioDuration(audioPath);
  }
  if (!duration || duration <= 0) {
    throw new Error('Provide --duration <seconds> or a valid --audio <file>.');
  }

  let timelineData = null;
  if (timelinePath && fs.existsSync(timelinePath)) {
    timelineData = JSON.parse(fs.readFileSync(timelinePath, 'utf8'));
  }

  const totalFrames = Math.ceil(duration * fps);
  const relScene = path.relative(ROOT, scenePath).replace(/\\/g, '/');
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  fs.mkdirSync(stillsDir, { recursive: true });
  // Clear previous stills to avoid stale tiles on contact sheets
  for (const f of fs.readdirSync(stillsDir)) {
    if (f.endsWith('.jpg') || f.endsWith('.png')) {
      fs.unlinkSync(path.join(stillsDir, f));
    }
  }

  const executablePath = findBrowserExecutable();
  const { server, port } = await startStaticServer(ROOT);
  const url = `http://127.0.0.1:${port}/${relScene}`;
  console.log(`[render] Scene: ${relScene}`);
  console.log(`[render] Output: ${outPath}`);
  console.log(`[render] Resolution: ${width}x${height} @ ${fps}fps | Duration: ${duration.toFixed(2)}s (${totalFrames} frames)`);
  console.log(`[render] Browser: ${executablePath}`);

  let browser;
  let ffmpeg;
  const pageErrors = [];
  const consoleErrors = [];

  try {
    browser = await chromium.launch({
      executablePath,
      headless: true,
      args: [
        '--use-gl=angle',
        '--use-angle=swiftshader',
        '--enable-unsafe-swiftshader',
        '--enable-webgl',
        '--ignore-gpu-blocklist',
        '--no-sandbox',
        '--disable-dev-shm-usage',
        '--disable-gpu-sandbox',
        '--font-render-hinting=none',
      ],
    });

    const context = await browser.newContext({
      viewport: { width, height },
      deviceScaleFactor: 1,
    });
    const page = await context.newPage();

    page.on('pageerror', (err) => {
      pageErrors.push(err.message || String(err));
      console.error(`[pageerror] ${err.message || err}`);
    });
    page.on('console', (msg) => {
      if (msg.type() === 'error') {
        const text = msg.text();
        consoleErrors.push(text);
        console.error(`[console.error] ${text}`);
      }
    });

    // Inject timeline before scene scripts run
    if (timelineData) {
      await page.addInitScript((tl) => {
        window.__TIMELINE__ = tl;
        window.__HEADLESS_RENDER__ = true;
      }, timelineData);
    } else {
      await page.addInitScript(() => {
        window.__HEADLESS_RENDER__ = true;
      });
    }

    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
    await page.waitForFunction(() => window.__SCENE_READY__ === true, { timeout: 30000 });

    // Re-inject timeline in case scene init expects it post-ready
    if (timelineData) {
      await page.evaluate((tl) => {
        window.__TIMELINE__ = tl;
        if (typeof window.setTimeline === 'function') window.setTimeline(tl);
      }, timelineData);
    }

    await page.evaluate(async () => {
      if (document.fonts && document.fonts.ready) await document.fonts.ready;
    });

    const keyframes = computeKeyframeSet(totalFrames, 12);
    const frameList = stillsOnly ? Array.from(keyframes).sort((a, b) => a - b) : null;

    if (!stillsOnly) {
      const ffArgs = [
        '-y',
        '-f', 'image2pipe',
        '-vcodec', 'mjpeg',
        '-r', String(fps),
        '-i', 'pipe:0',
      ];
      if (audioPath) {
        ffArgs.push('-i', audioPath);
      }
      ffArgs.push(
        '-c:v', 'libx264',
        '-preset', 'medium',
        '-crf', '18',
        '-pix_fmt', 'yuv420p',
      );
      if (audioPath) {
        ffArgs.push('-c:a', 'aac', '-b:a', '192k', '-shortest');
      }
      ffArgs.push('-movflags', '+faststart', outPath);

      ffmpeg = spawn('ffmpeg', ffArgs, { stdio: ['pipe', 'ignore', 'pipe'] });
      let ffErr = '';
      ffmpeg.stderr.on('data', (chunk) => {
        ffErr += chunk.toString();
        if (ffErr.length > 8000) ffErr = ffErr.slice(-8000);
      });
      const ffExitPromise = new Promise((resolve, reject) => {
        ffmpeg.on('error', reject);
        ffmpeg.on('close', (code) => {
          if (code === 0) resolve();
          else reject(new Error(`FFmpeg exited with code ${code}\n${ffErr}`));
        });
      });

      const started = Date.now();
      for (let frame = 0; frame < totalFrames; frame++) {
        await page.evaluate(
          ([f, n, r]) => window.renderFrame(f, n, r),
          [frame, totalFrames, fps]
        );
        const buf = await page.screenshot({ type: 'jpeg', quality: 92 });

        if (keyframes.has(frame)) {
          const name = `frame_${String(frame).padStart(4, '0')}.jpg`;
          fs.writeFileSync(path.join(stillsDir, name), buf);
        }

        if (!ffmpeg.stdin.write(buf)) {
          await new Promise((res) => ffmpeg.stdin.once('drain', res));
        }

        if ((frame + 1) % 60 === 0 || frame === totalFrames - 1) {
          const elapsed = ((Date.now() - started) / 1000).toFixed(1);
          const rate = ((frame + 1) / Math.max(0.01, (Date.now() - started) / 1000)).toFixed(1);
          console.log(`[render] Frame ${frame + 1}/${totalFrames} (${(((frame + 1) / totalFrames) * 100).toFixed(0)}%) - ${rate} fps (${elapsed}s elapsed)`);
        }
      }

      ffmpeg.stdin.end();
      await ffExitPromise;
    } else {
      console.log(`[render] Stills-only mode: capturing ${frameList.length} keyframes`);
      for (const frame of frameList) {
        await page.evaluate(
          ([f, n, r]) => window.renderFrame(f, n, r),
          [frame, totalFrames, fps]
        );
        const buf = await page.screenshot({ type: 'jpeg', quality: 94 });
        const name = `frame_${String(frame).padStart(4, '0')}.jpg`;
        fs.writeFileSync(path.join(stillsDir, name), buf);
      }
    }

    if (pageErrors.length > 0) {
      throw new Error(`Scene encountered ${pageErrors.length} page error(s):\n${pageErrors.join('\n')}`);
    }
    const criticalConsole = consoleErrors.filter((e) => !e.includes('favicon.ico'));
    if (criticalConsole.length > 0) {
      console.warn(`[render] Warning: ${criticalConsole.length} console error(s) logged.`);
    }

    console.log(`[render] Done! Stills saved to ${stillsDir}`);
  } finally {
    if (browser) await browser.close().catch(() => {});
    server.close();
  }
}

main().catch((err) => {
  console.error('[render] FATAL:', err);
  process.exit(1);
});
