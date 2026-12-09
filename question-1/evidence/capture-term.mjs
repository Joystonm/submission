#!/usr/bin/env node
/**
 * Capture a real terminal running a real command, live.
 *
 * The command's stdout/stderr is written to a file as it is produced, a page in
 * Chrome shows that file as it fills up, and Chrome's own screencast records
 * the page. So what ends up in the video is the actual output of the actual
 * process, arriving at the actual speed - not a screenshot of a terminal.
 *
 * Adapted from /f/demo-build/capture-term.mjs for the Q1 activation walk.
 *
 * Usage: node capture-term.mjs <name> -- <command> [args...]
 * Env:   ROOT (default F:/Testmu/question-1/evidence/recordings)
 *        RUN_CWD, RUN_TIMEOUT
 */
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync, rmSync, existsSync, readFileSync, createWriteStream } from 'node:fs';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createServer } from 'node:http';

let ROOT = process.env.ROOT || 'F:/Testmu/question-1/evidence/recordings';
let PORT = Number(process.env.PORT || 8099);
const W = 1920;
const H = 1080;

const name = process.argv[2];
const dash = process.argv.indexOf('--');
let command = process.argv.slice(dash + 1);
let cfg = {};

// A JSON config keeps the invoking command short. Format:
//   { "name": "...", "cwd": "...", "timeout": 300000, "port": 8099,
//     "userAgent": "", "command": ["kane-cli", "run", "..."] }
if (name && name.endsWith('.json')) {
  cfg = JSON.parse(readFileSync(name, 'utf8'));
  if (cfg.root) ROOT = cfg.root;
  if (cfg.port) PORT = cfg.port;
  if (cfg.timeout) process.env.RUN_TIMEOUT = String(cfg.timeout);
  if (cfg.cwd) process.env.RUN_CWD = cfg.cwd;
  if (cfg.userAgent) process.env.UA = cfg.userAgent;
  command = cfg.command || [];
  global.__cfg = cfg;
}
const RUN_NAME = (global.__cfg && global.__cfg.name) || name;

if (!command.length) {
  console.error('usage: node capture-term.mjs <name|config.json> -- <command> [args...]');
  process.exit(1);
}

const FRAMES = `${ROOT}/frames`;
const LOGS = `${ROOT}/logs`;

mkdirSync(FRAMES, { recursive: true });
mkdirSync(LOGS, { recursive: true });
const logPath = `${LOGS}/${RUN_NAME}.ndjson`;
rmSync(logPath, { force: true });
const logStream = createWriteStream(logPath, { flags: 'a' });

const prompt = command.join(' ');

const server = createServer((req, res) => {
  const url = decodeURIComponent((req.url ?? '/').split('?')[0]);
  if (url === '/log') {
    const body = existsSync(logPath) ? readFileSync(logPath, 'utf8') : '';
    res.writeHead(200, { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' });
    res.end(body);
    return;
  }
  if (url === '/term') {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
    res.end(termHtml(prompt));
    return;
  }
  res.writeHead(404).end('no');
});
await new Promise((resolve) => server.listen(PORT, '127.0.0.1', resolve));

function termHtml(promptText) {
  const escaped = promptText.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  return `<!doctype html><html><head><meta charset="utf-8"><style>
    * { margin:0; padding:0; box-sizing:border-box; }
    html,body { width:${W}px; height:${H}px; overflow:hidden; background:#0b0f14; }
    body { font-family:'Cascadia Mono','Consolas','DejaVu Sans Mono',monospace; }
    .term { position:absolute; inset:0; padding:44px 56px; color:#d7e0ea; font-size:25px; line-height:1.45; }
    .chrome { position:absolute; top:0; left:0; right:0; height:44px; background:#161c24;
              border-bottom:1px solid #232c38; display:flex; align-items:center; padding:0 20px; gap:14px; }
    .dot { width:13px; height:13px; border-radius:50%; }
    .title { color:#8b98a8; font-size:21px; margin-left:10px; }
    .cmd { color:#e8eef6; }
    .cmd .p { color:#4fd1a5; }
    .cmd .c { color:#f0f4f8; }
    .lines { margin-top:26px; white-space:pre-wrap; word-break:break-word; }
    .row { color:#9fb0c3; }
    .row.ok { color:#7ee0b8; }
    .row.bad { color:#ff8a8a; }
    .row.key { color:#c9d6e4; }
    .row .k { color:#7f95ad; }
    .row .s { color:#e6eef7; }
    .cursor { display:inline-block; width:13px; height:26px; background:#4fd1a5; vertical-align:-5px; }
    @keyframes blink { 0%,45% { opacity:1 } 50%,100% { opacity:0 } }
    .cursor { animation: blink 1s steps(1) infinite; }
  </style></head><body>
    <div class="chrome">
      <div class="dot" style="background:#ff5f57"></div>
      <div class="dot" style="background:#febc2e"></div>
      <div class="dot" style="background:#28c840"></div>
      <div class="title">bash - kane-cli</div>
    </div>
    <div class="term">
      <div class="cmd"><span class="p">builder@terminal</span>:<span class="p">~</span>$ <span class="c">${escaped}</span></div>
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
          let cls = 'row';
          let body = raw;
          try {
            const obj = JSON.parse(raw);
            if (obj.status === 'failed' || obj.overall_status === 'failed') cls = 'row bad';
            else if (obj.status === 'passed' || obj.overall_status === 'passed') cls = 'row ok';
            else if (obj.type === 'test_md_done' || obj.type === 'run_end') cls = 'row key';
            body = JSON.stringify(obj);
          } catch (e) { /* not json - show it as it is */ }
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
      setInterval(poll, 150);
    </script>
  </body></html>`;
}

// ---------------------------------------------------------------- capture
const dir = join(FRAMES, RUN_NAME);
rmSync(dir, { recursive: true, force: true });
mkdirSync(dir, { recursive: true });

const profile = mkdtempSync(join(tmpdir(), 'term-'));
const chrome = spawn(
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  ['--headless=new', '--remote-debugging-port=9367', '--hide-scrollbars',
   `--window-size=${W},${H}`, '--user-data-dir=' + profile, '--no-first-run', 'about:blank'],
  { stdio: 'ignore' },
);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function endpoint() {
  for (let i = 0; i < 60; i++) {
    try {
      const r = await fetch('http://127.0.0.1:9367/json/new?about:blank', { method: 'PUT' });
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
const send = (method, params = {}) => new Promise((resolve) => {
  const messageId = ++id;
  pending.set(messageId, resolve);
  socket.send(JSON.stringify({ id: messageId, method, params }));
});

await new Promise((r) => socket.addEventListener('open', r));
await send('Page.enable');
await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: `http://127.0.0.1:${PORT}/term` });
await sleep(1200);

let n = 0;
onFrame = (params) => {
  n++;
  writeFileSync(join(dir, `f${String(n).padStart(5, '0')}.jpg`), Buffer.from(params.data, 'base64'));
};
await send('Page.startScreencast', { format: 'jpeg', quality: 92, everyNthFrame: 1 });

console.log('running:', prompt);
// cmd.exe needs each argument quoted when it contains whitespace, and the
// objectives here are full sentences with spaces and punctuation.
const quote = (a) => (/[\s"^&|<>]/.test(a) ? '"' + a.replace(/"/g, '\\"') + '"' : a);
const line = command.map(quote).join(' ');

// KANE_CLI_USER_AGENT switches the CLI into its agent/JSON output mode. The
// human journey must NOT set it, or the "human" run is not a human run.
const env = { ...process.env };
if (process.env.UA) env.KANE_CLI_USER_AGENT = process.env.UA;
else delete env.KANE_CLI_USER_AGENT;

const child = spawn(line, {
  cwd: process.env.RUN_CWD ?? process.cwd(),
  env,
  shell: true,
});
child.stdout.on('data', (chunk) => logStream.write(chunk));
child.stderr.on('data', (chunk) => logStream.write(chunk));
const started = Date.now();
const code = await new Promise((resolve) => {
  child.on('exit', (c) => resolve(c));
  setTimeout(() => { child.kill(); resolve('timeout'); }, Number(process.env.RUN_TIMEOUT ?? 600000));
});
logStream.write(`\n[process exited with ${code} after ${Math.round((Date.now() - started) / 1000)}s]\n`);
await sleep(1500);
await send('Page.stopScreencast');
onFrame = null;
socket.close();
chrome.kill();
server.close();
logStream.end();
console.log('frames', n, 'exit', code, 'seconds', Math.round((Date.now() - started) / 1000));
process.exit(0);
