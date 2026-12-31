#!/usr/bin/env node
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const PORT = Number(process.argv[2] || 4173);

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.svg': 'image/svg+xml',
  '.wav': 'audio/wav',
  '.mp3': 'audio/mpeg',
  '.mp4': 'video/mp4',
};

const server = http.createServer((req, res) => {
  const url = new URL(req.url || '/', `http://127.0.0.1:${PORT}`);
  let rel = decodeURIComponent(url.pathname);
  if (rel === '/') {
    const html = `<!doctype html><html><head><title>Viral Video Skills Preview</title>
      <style>body{font-family:system-ui;background:#111;color:#eee;padding:40px;max-width:760px;margin:auto}
      a{color:#ffd43b;text-decoration:none;display:block;padding:14px 18px;margin:10px 0;background:#1d1d22;border-radius:10px;border:1px solid #333}
      a:hover{background:#292930}</style></head><body>
      <h1>Viral Video Skills — Interactive Preview</h1>
      <a href="/examples/8bit-bike-engine/scene.html">1. 8-Bit Pixel 3D Explainer — 4-Stroke Bike Engine</a>
      <a href="/examples/2d-in-3d-doorway-effect/scene.html">2. 2D-in-3D Story — The Doorway Effect</a>
      <a href="/examples/vox-indian-conspiracy-reel/scene.html">3. Vox Documentary Reel — The 9 Unknown Men of Ashoka</a>
      </body></html>`;
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    res.end(html);
    return;
  }
  const fullPath = path.resolve(ROOT, '.' + rel);
  if (!fullPath.startsWith(ROOT) || !fs.existsSync(fullPath) || fs.statSync(fullPath).isDirectory()) {
    res.writeHead(404);
    res.end('Not found');
    return;
  }
  const ext = path.extname(fullPath).toLowerCase();
  res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
  fs.createReadStream(fullPath).pipe(res);
});

server.listen(PORT, '127.0.0.1', () => {
  console.log(`Preview server running at http://127.0.0.1:${PORT}/`);
});
