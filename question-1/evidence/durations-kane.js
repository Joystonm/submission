#!/usr/bin/env node
// Extract REAL tool-call durations for Kane CLI commands from the transcript.
// Claude Code records tool_result.durationMs, which gives true wall-clock
// install time, run time and everything else — measured, not estimated.
const fs = require('fs');
const readline = require('readline');

const path = process.argv[2];

(async () => {
  const rl = readline.createInterface({
    input: fs.createReadStream(path, { encoding: 'utf8' }), crlfDelay: Infinity,
  });
  // map tool_use_id -> {command, ts}
  const pending = new Map();
  const rows = [];

  for await (const line of rl) {
    if (!line.trim()) continue;
    let o; try { o = JSON.parse(line); } catch { continue; }
    const m = o.message;
    if (!m || !Array.isArray(m.content)) continue;
    for (const c of m.content) {
      if (!c) continue;
      if (c.type === 'tool_use' && c.input && typeof c.input.command === 'string' && /kane-cli|preflight/i.test(c.input.command)) {
        pending.set(c.id, { cmd: c.input.command.replace(/\s+/g,' ').slice(0,150), ts: o.timestamp });
      }
      if (c.type === 'tool_result') {
        const hit = pending.get(c.tool_use_id);
        if (!hit) continue;
        pending.delete(c.tool_use_id);
        // Bash results carry no duration field, so measure wall clock from the
        // tool_use timestamp to the tool_result timestamp.
        let durMs = c.tool_result_duration_ms ?? c.durationMs ?? null;
        if (typeof durMs !== 'number' && hit.ts && o.timestamp) {
          durMs = new Date(o.timestamp).getTime() - new Date(hit.ts).getTime();
        }
        const isErr = c.is_error === true;
        rows.push({ ts: hit.ts, durMs: typeof durMs === 'number' ? durMs : null, isErr, cmd: hit.cmd });
      }
    }
  }

  const measured = rows.filter(r => typeof r.durMs === 'number');
  const s = ms => (ms/1000).toFixed(1) + 's';

  console.log('=== REAL WALL-CLOCK DURATIONS of Kane CLI commands (' + measured.length + ' measured of ' + rows.length + ') ===\n');

  const groups = [
    ['npm install -g @testmuai/kane-cli', /npm install -g @testmuai/],
    ['kane-cli install skill', /install\s+skill/],
    ['preflight (ready check)', /preflight\.sh/],
    ['kane-cli login / whoami', /whoami|login/],
    ['kane-cli balance', /balance/],
    ['kane-cli run  (browser run)', /kane-cli\s+run\b/],
    ['kane-cli testmd run', /kane-cli\s+testmd\s+run/],
    ['kane-cli context (ingest/extract)', /kane-cli\s+context\b/],
    ['kane-cli design', /kane-cli\s+design\b/],
    ['kane-cli evidence', /kane-cli\s+evidence\b/],
    ['kane-cli --help / --version', /--help|--version/],
  ];

  console.log('GROUP'.padEnd(38), 'n'.padStart(3), 'min'.padStart(8), 'med'.padStart(8), 'max'.padStart(8), 'sum'.padStart(9));
  console.log('-'.repeat(80));
  for (const [label, re] of groups) {
    const g = measured.filter(r => re.test(r.cmd));
    if (!g.length) { console.log(label.padEnd(38), '0'); continue; }
    const d = g.map(r => r.durMs).sort((a,b)=>a-b);
    const sum = d.reduce((a,b)=>a+b,0);
    console.log(label.padEnd(38), String(d.length).padStart(3),
      s(d[0]).padStart(8), s(d[Math.floor(d.length/2)]).padStart(8), s(d[d.length-1]).padStart(8), s(sum).padStart(9));
  }

  console.log('\n=== EVERY MEASURED CALL (chronological) ===');
  rows.filter(r => typeof r.durMs === 'number').forEach((r,i) => {
    const tag = r.isErr ? ' ERR' : '    ';
    console.log(`${String(i+1).padStart(3)}. ${r.ts} ${s(r.durMs).padStart(9)}${tag} ${r.cmd.slice(0,110)}`);
  });
})();
