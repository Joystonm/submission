#!/usr/bin/env node
// Stream-mine a Claude Code transcript (jsonl) for Kane CLI usage evidence.
// Extracts: every kane-cli invocation, every run_end verdict (status/duration/credits),
// every error/failure, and the timeline of the first run.
const fs = require('fs');
const readline = require('readline');

const path = process.argv[2];
if (!path) { console.error('usage: node mine-kane.js <transcript.jsonl>'); process.exit(1); }

const cmds = [];        // {ts, cmd}
const verdicts = [];    // {ts, status, duration, credits, one_liner, summary}
const errors = [];      // {ts, text}
const steps = [];       // {ts, status, remark}
const timelines = [];   // {ts, text} first ~40 user prompts, for narrative

const tsOf = (o) => o.timestamp || (o.message && o.message.timestamp) || null;

function collectText(content, out) {
  if (typeof content === 'string') { out.push(content); return; }
  if (!Array.isArray(content)) return;
  for (const c of content) {
    if (!c) continue;
    if (c.type === 'text' && c.text) out.push(c.text);
    if (c.type === 'tool_use' && c.input) {
      if (c.input.command && /kane-cli/i.test(c.input.command)) {
        cmds.push({ ts: tsOf(c), cmd: c.input.command });
      }
      if (c.input.file_path && /kane/i.test(c.input.file_path || '')) {
        cmds.push({ ts: tsOf(c), cmd: '[file] ' + c.input.file_path });
      }
    }
    if (c.type === 'tool_result') {
      const body = typeof c.content === 'string' ? c.content
        : Array.isArray(c.content) ? c.content.map(x => x && x.text || '').join('\n') : '';
      if (body && /kane-cli|run_end|test_md_done|stream_start/i.test(body)) {
        scanOutput(body);
      }
    }
  }
}

function scanOutput(body) {
  // NDJSON lines from kane-cli stdout
  for (const line of body.split('\n')) {
    const t = line.trim();
    if (!t.startsWith('{')) continue;
    let ev; try { ev = JSON.parse(t); } catch { continue; }
    if (!ev || typeof ev !== 'object') continue;
    if (ev.type === 'run_end') {
      verdicts.push({
        status: ev.status, duration: ev.duration, credits: ev.credits_consumed,
        one_liner: ev.one_liner, summary: (ev.summary || '').slice(0, 300),
        test_url: ev.test_url, session_dir: ev.session_dir, run_dir: ev.run_dir,
      });
    }
    if (ev.type === 'test_md_done') {
      verdicts.push({ status: ev.status, duration: ev.duration, credits: ev.credits_consumed, summary: 'test_md_done', one_liner: ev.name || ev.test || '' });
    }
    if (ev.type === 'error') errors.push({ text: String(ev.message || ev.error || JSON.stringify(ev)).slice(0, 400) });
    if (ev.status && (ev.status === 'failed' || ev.status === 'error') && ev.remark) {
      steps.push({ status: ev.status, remark: String(ev.remark).slice(0, 300) });
    }
    if (ev.type === 'warning' && ev.code) errors.push({ text: `warning/${ev.code}: ${String(ev.message || ev.remark || '').slice(0, 250)}` });
  }
  // plain-text error signatures in tool output
  const m = body.match(/\b([A-Z][A-Z0-9_]{4,})\b/g);
  if (m) for (const code of new Set(m)) errors.push({ text: 'code:' + code });
}

(async () => {
  const rl = readline.createInterface({
    input: fs.createReadStream(path, { encoding: 'utf8' }),
    crlfDelay: Infinity,
  });
  let firstTs = null, lastTs = null, userTurns = 0;
  for await (const line of rl) {
    if (!line.trim()) continue;
    let o; try { o = JSON.parse(line); } catch { continue; }
    const ts = tsOf(o);
    if (ts) { if (!firstTs) firstTs = ts; lastTs = ts; }
    const m = o.message;
    if (m && m.role === 'user' && typeof m.content === 'string' && m.content.length > 20 && !m.content.startsWith('<')) {
      userTurns++;
      if (timelines.length < 60) timelines.push({ ts, text: m.content.slice(0, 260).replace(/\s+/g, ' ') });
    }
    if (!m) continue;
    const out = [];
    collectText(m.content, out);
    for (const o2 of out) scanOutput(o2);
  }

  // NOTE: raw transcript content is never written to disk. Only aggregate
  // statistics are printed. Pass --dump to emit the redacted summary.
  if (process.argv.includes('--dump')) {
    const out = { firstTs, lastTs, userTurns, cmds, verdicts, errors, steps, timelines };
    fs.writeFileSync(process.argv[3] || 'kane-evidence.json', JSON.stringify(out, null, 2));
  }

  console.log('=== TRANSCRIPT ===');
  console.log('span:', firstTs, '->', lastTs, '| user turns:', userTurns);
  console.log('\n=== KANE CLI INVOCATIONS:', cmds.length, '===');
  const sub = {};
  for (const c of cmds) {
    const m = c.cmd.match(/kane-cli\s+([a-z-]+)/i);
    if (m) sub[m[1]] = (sub[m[1]] || 0) + 1;
  }
  console.log(Object.entries(sub).sort((a,b)=>b[1]-a[1]).map(([k,v])=>`  ${k}: ${v}`).join('\n'));
  console.log('\n=== VERDICTS (run_end / test_md_done):', verdicts.length, '===');
  const byStatus = {};
  for (const v of verdicts) byStatus[v.status || 'null'] = (byStatus[v.status || 'null'] || 0) + 1;
  console.log('statuses:', JSON.stringify(byStatus));
  const durs = verdicts.map(v => v.duration).filter(d => typeof d === 'number');
  if (durs.length) {
    durs.sort((a,b)=>a-b);
    const sum = durs.reduce((a,b)=>a+b,0);
    console.log('durations n=', durs.length, 'min=', durs[0], 'median=', durs[Math.floor(durs.length/2)], 'max=', durs[durs.length-1], 'mean=', Math.round(sum/durs.length));
  }
  const cr = verdicts.map(v => v.credits).filter(c => typeof c === 'number');
  if (cr.length) console.log('credits total=', cr.reduce((a,b)=>a+b,0), 'max=', Math.max(...cr));
  console.log('\nfirst 12 verdicts:');
  verdicts.slice(0, 12).forEach((v,i)=>console.log(` ${i+1}. [${v.status}] ${v.duration}s cr=${v.credits} :: ${(v.one_liner||v.summary||'').slice(0,110)}`));
  console.log('\n=== FAILED STEPS:', steps.length, '===');
  steps.slice(0,15).forEach(s=>console.log('  -', s.status, '::', s.remark));
  console.log('\n=== ERROR/WARN SIGNATURES:', errors.length, '===');
  const freq = {};
  for (const e of errors) { const k = e.text.slice(0,60); freq[k]=(freq[k]||0)+1; }
  console.log(Object.entries(freq).sort((a,b)=>b[1]-a[1]).slice(0,25).map(([k,v])=>`  ${v}x ${k}`).join('\n'));
  console.log('\n=== FIRST 25 USER PROMPTS (narrative) ===');
  timelines.slice(0,25).forEach((t,i)=>console.log(` ${i+1}. [${t.ts}] ${t.text.slice(0,180)}`));
})();
