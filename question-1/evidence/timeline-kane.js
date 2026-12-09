#!/usr/bin/env node
// Chronological timeline of Kane CLI activity in a Claude Code transcript,
// plus a focused view of the FIRST session that touched kane-cli.
const fs = require('fs');
const readline = require('readline');

const path = process.argv[2];
const events = [];   // {ts, kind, detail}

(async () => {
  const rl = readline.createInterface({
    input: fs.createReadStream(path, { encoding: 'utf8' }), crlfDelay: Infinity,
  });
  for await (const line of rl) {
    if (!line.trim()) continue;
    let o; try { o = JSON.parse(line); } catch { continue; }
    const ts = o.timestamp || (o.message && o.message.timestamp) || null;
    const m = o.message;
    if (!m || !Array.isArray(m.content)) continue;
    for (const c of m.content) {
      if (!c) continue;
      if (c.type === 'tool_use' && c.input && typeof c.input.command === 'string') {
        const cmd = c.input.command;
        if (/kane-cli|preflight\.sh/i.test(cmd)) {
          events.push({ ts, kind: 'cmd', detail: cmd.replace(/\s+/g, ' ').slice(0, 300) });
        }
      }
      if (c.type === 'tool_result') {
        const body = typeof c.content === 'string' ? c.content
          : Array.isArray(c.content) ? c.content.map(x => x && x.text || '').join('\n') : '';
        if (!body) continue;
        if (/run_end|insufficient credits|Credits exhausted|login|not authenticated|skill/i.test(body) && /kane/i.test(body + cmdGuess(c))) {
          // extract the useful signal lines only
          for (const ln of body.split('\n')) {
            if (/run_end|insufficient credits|Credits exhausted|not authenticated|not logged in|unauthenticated|skill installed|balanced|balance/i.test(ln)) {
              events.push({ ts, kind: 'out', detail: ln.trim().slice(0, 260) });
            }
          }
        }
      }
    }
  }
  function cmdGuess() { return ''; }
  const uniq = [];
  let lastKey = '';
  for (const e of events) {
    const key = e.kind + '|' + e.detail.slice(0, 80);
    if (key === lastKey) continue;
    lastKey = key;
    uniq.push(e);
  }
  console.log('=== CHRONOLOGICAL KANE CLI TIMELINE (' + uniq.length + ' events) ===');
  let prev = null;
  for (const e of uniq) {
    let delta = '';
    if (prev && e.ts && prev.ts) {
      const d = (new Date(e.ts) - new Date(prev.ts)) / 1000;
      if (d > 0 && d < 86400) delta = `(+${Math.round(d)}s)`;
    }
    console.log(`${e.ts} ${delta} ${e.kind.toUpperCase()} ${e.detail}`);
    prev = e;
  }
})();
