// Record real gameplay frames from game.html running in headless Chromium.
// Talks to Chrome DevTools over a plain WebSocket (Node 22 built-in) and
// grabs Page.captureScreenshot frames at a steady rate, plus the game's
// own state after every shot so the render step can pick a good window.
//
//   node capture.mjs <game.html> <frames-dir> <seconds>
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const CHROME = process.env.HOME + '/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome';
const gameFile = path.resolve(process.argv[2] || 'game.html');
const outDir = path.resolve(process.argv[3] || 'frames/gameplay');
const seconds = Number(process.argv[4] || 13);
const FPS = 30;
const PORT = 9333;

fs.mkdirSync(outDir, { recursive: true });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

async function fetchJson(url) {
  for (let i = 0; i < 80; i++) {
    try {
      const res = await fetch(url);
      if (res.ok) return await res.json();
    } catch { /* chrome not up yet */ }
    await wait(250);
  }
  throw new Error('devtools endpoint never came up at ' + url);
}

const profile = fs.mkdtempSync('/tmp/deepdive-chrome-');
const chrome = spawn(CHROME, [
  '--headless=new',
  '--no-sandbox',
  '--disable-gpu',
  '--hide-scrollbars',
  '--force-device-scale-factor=1',
  '--window-size=1080,1920',
  '--user-data-dir=' + profile,
  '--remote-debugging-port=' + PORT,
  'file://' + gameFile + '?autoplay=1',
], { stdio: 'ignore' });

const targets = await fetchJson('http://127.0.0.1:' + PORT + '/json');
const page = targets.find((t) => t.type === 'page');
if (!page) throw new Error('no page target');

const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((resolve, reject) => {
  ws.onopen = resolve;
  ws.onerror = reject;
});

let nextId = 0;
const waiting = new Map();
ws.onmessage = (ev) => {
  const msg = JSON.parse(ev.data);
  if (msg.id && waiting.has(msg.id)) {
    const { resolve, reject } = waiting.get(msg.id);
    waiting.delete(msg.id);
    if (msg.error) reject(new Error(msg.error.message));
    else resolve(msg.result);
  }
};
const call = (method, params = {}) => new Promise((resolve, reject) => {
  const id = ++nextId;
  waiting.set(id, { resolve, reject });
  ws.send(JSON.stringify({ id, method, params }));
});

await call('Page.enable');
await call('Runtime.enable');
await call('Emulation.setDeviceMetricsOverride', {
  width: 1080, height: 1920, deviceScaleFactor: 1, mobile: false,
});
await wait(1200); // let the start screen settle, then the dive begins

const states = [];
const total = Math.round(seconds * FPS);
for (let i = 0; i < total; i++) {
  const t0 = Date.now();
  const shot = await call('Page.captureScreenshot', { format: 'jpeg', quality: 85 });
  const file = path.join(outDir, 'f' + String(i).padStart(4, '0') + '.jpg');
  fs.writeFileSync(file, Buffer.from(shot.data, 'base64'));
  const st = await call('Runtime.evaluate', {
    expression: 'JSON.stringify(window.GAME_STATE || {})',
    returnByValue: true,
  });
  states.push({ frame: i, ...(JSON.parse(st.result.value || '{}')) });
  const spent = Date.now() - t0;
  if (spent < 1000 / FPS) await wait(1000 / FPS - spent);
}

fs.writeFileSync(path.join(outDir, 'states.json'), JSON.stringify(states, null, 2));
const last = states[states.length - 1];
console.log('captured ' + total + ' frames in ' + outDir);
console.log('last state: ' + JSON.stringify(last));
const scores = states.map((s) => s.score || 0);
console.log('score range: ' + Math.min(...scores) + ' -> ' + Math.max(...scores));
ws.close();
chrome.kill();
process.exit(0);
