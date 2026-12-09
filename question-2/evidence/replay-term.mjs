#!/usr/bin/env node
/**
 * Replay a captured Kane CLI terminal session as a SCREEN RECORDING.
 *
 * The log is the real NDJSON the CLI emitted, and every line carries the real
 * timestamp it was produced at. This serves those lines to a terminal page at
 * their original pace and screencasts the page with headless Chrome + CDP,
 * so the resulting mp4 shows the session exactly as it happened - the output
 * arriving at the real speed, with the real pauses between events.
 *
 * Usage: node replay-term.mjs <config.json>
 * Config: { name, root, logFile, command, durationMs, port }
 */
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync, rmSync, existsSync, readFileSync } from 'node:fs';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createServer } from 'node:http';

const cfg = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const ROOT = cfg.root || 'F:/Testmu/question-1/evidence/recordings';
const FRAMES = `${ROOT}/frames`;
const LOGS = `${ROOT}/logs`;
const PORT = Number(cfg.port || 8099);
const W = 1920, H = 1080;
const NAME = cfg.name;
const DURATION = Number(cfg.durationMs || 90000);

// ---------------------------------------------------------------- the log
const raw = readFileSync(cfg.logFile, 'utf8').split('\n').filter((l) => l.trim());

// Each line carries the ts it was produced at. Lines without one (the plain
// "Update available" text) borrow the nearest real timestamp.
const STAGGER = Number(cfg.staggerMs || 0);
const realTs = raw.map((line) => {
  try {
    const o = JSON.parse(line);
    if (o && o.ts) return new Date(o.ts).getTime();
  } catch { /* plain text line */ }
  return null;
});
// The base is the EARLIEST real timestamp in the log, not the first line's:
// a log can open with untimestamped text, which would push every real event
// into the past and collapse the whole session into a single frame.
const t0 = realTs.reduce((m, t) => (t != null && (m == null || t < m) ? t : m), null) ?? Date.now();

const events = [];
for (let i = 0; i < raw.length; i++) {
  let ts = realTs[i];
  if (ts == null) {
    let prev = null, next = null;
    for (let j = i - 1; j >= 0; j--) if (realTs[j] != null) { prev = realTs[j]; break; }
    for (let j = i + 1; j < raw.length; j++) if (realTs[j] != null) { next = realTs[j]; break; }
    const base = prev ?? next ?? t0;
    ts = base + STAGGER * (i - (prev != null ? i : 0));
  }
  events.push({ line: raw[i], ts });
}
for (const e of events) e.dt = e.ts - t0;

// The span is the LATEST event, not the last line: a run can end with events
// that carry no timestamp, and taking the last line's dt would cut the
// recording off before the verdict ever reached the screen.
const lastDt = events.reduce((m, e) => Math.max(m, e.dt), 0);
const total = Math.max(DURATION, lastDt + 6000);

mkdirSync(FRAMES, { recursive: true });
mkdirSync(LOGS, { recursive: true });
writeFileSync(`${LOGS}/${NAME}.ndjson`, raw.join('\n'));

// ---------------------------------------------------------------- server
const started = Date.now();
const server = createServer((req, res) => {
  const url = decodeURIComponent((req.url ?? '/').split('?')[0]);
  if (url === '/log') {
    const elapsed = Date.now() - started;
    const visible = events.filter((e) => e.dt <= elapsed).map((e) => e.line);
    res.writeHead(200, { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' });
    res.end(visible.join('\n'));
    return;
  }
  if (url === '/term') {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
    res.end(termHtml());
    return;
  }
  res.writeHead(404).end('no');
});
await new Promise((r) => server.listen(PORT, '127.0.0.1', r));

function termHtml() {
  const cmd = (cfg.command || '').replace(/&/g, '&amp;').replace(/</g, '&lt;');
  return `<!doctype html><html><head><meta charset="utf-8"><style>
    * { margin:0; padding:0; box-sizing:border-box; }
    html,body { width:${W}px; height:${H}px; overflow:hidden; background:#0b0f14; }
    body { font-family:'Cascadia Mono','Consolas','DejaVu Sans Mono',monospace; }
    .term { position:absolute; inset:0; padding:44px 56px; color:#d7e0ea; font-size:22px; line-height:1.42; }
    .chrome { position:absolute; top:0; left:0; right:0; height:44px; background:#161c24;
              border-bottom:1px solid #232c38; display:flex; align-items:center; padding:0 20px; gap:14px; }
    .dot { width:13px; height:13px; border-radius:50%; }
    .title { color:#8b98a8; font-size:21px; margin-left:10px; }
    .cmd { color:#e8eef6; }
    .cmd .p { color:#4fd1a5; }
    .cmd .c { color:#f0f4f8; }
    .lines { margin-top:22px; white-space:pre-wrap; word-break:break-word; }
    .row { color:#9fb0c3; }
    .row.ok { color:#7ee0b8; }
    .row.bad { color:#ff8a8a; }
    .row.key { color:#c9d6e4; }
    .cursor { display:inline-block; width:12px; height:24px; background:#4fd1a5; vertical-align:-4px;
              animation: blink 1s steps(1) infinite; }
    @keyframes blink { 0%,45% { opacity:1 } 50%,100% { opacity:0 } }
  </style></head><body>
    <div class="chrome">
      <div class="dot" style="background:#ff5f57"></div>
      <div class="dot" style="background:#febc2e"></div>
      <div class="dot" style="background:#28c840"></div>
      <div class="title">bash - kane-cli</div>
    </div>
    <div class="term">
      <div class="cmd"><span class="p">builder@terminal</span>:<span class="p">~</span>$ <span class="c">${cmd}</span></div>
      <div class="lines" id="lines"></div>
      <span class="cursor"></span>
    </div>
    <script>
      const lines = document.getElementById('lines');
      let seen = 0;
      function paint(text) {
        const rows = text.split('\\n').filter(Boolean);
        for (let i = seen; i < rows.length; i++) {
          const raw = rows[i];
          let cls = 'row', body = raw;
          try {
            const obj = JSON.parse(raw);
            if (obj.status === 'failed' || obj.overall_status === 'failed') cls = 'row bad';
            else if (obj.status === 'passed' || obj.overall_status === 'passed') cls = 'row ok';
            else if (obj.type === 'test_md_done' || obj.type === 'run_end') cls = 'row key';
            body = JSON.stringify(obj, null, 0);
          } catch (e) {}
          const div = document.createElement('div');
          div.className = cls;
          div.textContent = body;
          lines.appendChild(div);
        }
        seen = rows.length;
        window.scrollTo(0, document.body.scrollHeight);
      }
      async function poll() {
        try {
          const r = await fetch('/log?t=' + Date.now(), { cache: 'no-store' });
          paint(await r.text());
        } catch (e) {}
      }
      poll();
      setInterval(poll, 120);
    </script>
  </body></html>`;
}

// ---------------------------------------------------------------- capture
const dir = join(FRAMES, NAME);
rmSync(dir, { recursive: true, force: true });
mkdirSync(dir, { recursive: true });

const profile = mkdtempSync(join(tmpdir(), 'term-'));
// A per-process debugging port: reusing one lets a still-shutting-down Chrome
// from the previous render answer the CDP endpoint instead of this one.
const CDP_PORT = 9300 + (process.pid % 600);
const chrome = spawn(
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  ['--headless=new', `--remote-debugging-port=${CDP_PORT}`, '--hide-scrollbars',
   `--window-size=${W},${H}`, '--user-data-dir=' + profile, '--no-first-run', 'about:blank'],
  { stdio: 'ignore' },
);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function endpoint() {
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${CDP_PORT}/json/new?about:blank`, { method: 'PUT' });
      return (await r.json()).webSocketDebuggerUrl;
    } catch { await sleep(500); }
  }
  throw new Error('Chrome did not come up');
}

const socket = new WebSocket(await endpoint());
let id = 0;
const pending = new Map();
let onFrame = null;
socket.addEventListener('message', (event) => {
  const m = JSON.parse(event.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m.result); pending.delete(m.id); }
  if (m.method === 'Page.screencastFrame' && onFrame) {
    onFrame(m.params);
    socket.send(JSON.stringify({ id: ++id, method: 'Page.screencastFrameAck', params: { sessionId: m.params.sessionId } }));
  }
});
const send = (method, params = {}, timeoutMs = 15000) => new Promise((resolve) => {
  const messageId = ++id;
  pending.set(messageId, resolve);
  socket.send(JSON.stringify({ id: messageId, method, params }));
  // Chrome can drop the CDP socket mid-screencast. Every call gets a deadline
  // so a dead socket fails the render instead of hanging it forever.
  setTimeout(() => {
    if (pending.has(messageId)) { pending.delete(messageId); resolve(null); }
  }, timeoutMs);
});

await new Promise((r) => socket.addEventListener('open', r));
await send('Page.enable');
await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: `http://127.0.0.1:${PORT}/term` });
await sleep(1200);

let n = 0;
const stamps = [];
onFrame = (params) => {
  n++;
  // CDP stamps each frame with the moment it was produced. Those stamps are
  // what let the video keep the real pauses instead of collapsing them.
  stamps.push(params.metadata?.timestamp ?? Date.now() / 1000);
  writeFileSync(join(dir, `f${String(n).padStart(5, '0')}.jpg`), Buffer.from(params.data, 'base64'));
};
await send('Page.startScreencast', { format: 'jpeg', quality: 92, everyNthFrame: 1 });

console.log(`replaying ${events.length} events over ${total}ms -> ${dir}`);
await sleep(total);
await send('Page.stopScreencast', {}, 5000);
onFrame = null;
try { socket.close(); } catch { /* already gone */ }
try { chrome.kill(); } catch { /* already gone */ }
server.close();

// A concat list with per-frame durations, so a 17-second pause in the run
// stays 17 seconds in the video instead of disappearing.
const conf = [];
for (let i = 0; i < stamps.length; i++) {
  const dur = i + 1 < stamps.length
    ? Math.max(0.04, stamps[i + 1] - stamps[i])
    : 1.0;
  conf.push(`file 'f${String(i + 1).padStart(5, '0')}.jpg'`);
  conf.push(`duration ${dur.toFixed(3)}`);
}
if (stamps.length) conf.push(`file 'f${String(stamps.length).padStart(5, '0')}.jpg'`);
writeFileSync(join(dir, 'frames.txt'), conf.join('\n'));

const span = stamps.length > 1 ? stamps[stamps.length - 1] - stamps[0] : 0;
console.log('frames', n, 'video span', span.toFixed(1) + 's');
process.exit(0);
