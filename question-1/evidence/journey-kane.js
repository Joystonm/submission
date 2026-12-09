#!/usr/bin/env node
// Measure the AGENT JOURNEY from the transcript: from the first Kane CLI command
// to the first verdict, to the first pass. Reports the funnel stages with real
// timestamps and the number of times the human had to step in.
const fs = require('fs');
const readline = require('readline');

const path = process.argv[2];
const events = []; // {ts, kind, detail}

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
        if (/kane-cli/i.test(cmd)) events.push({ ts, kind: 'cmd', detail: cmd.replace(/\s+/g, ' ').slice(0, 240) });
        // user-authored shell (not inside Claude) is not visible here; skip
      }
      if (c.type === 'tool_result') {
        const body = typeof c.content === 'string' ? c.content
          : Array.isArray(c.content) ? c.content.map(x => x && x.text || '').join('\n') : '';
        if (!body) continue;
        for (const ln of body.split('\n')) {
          const t = ln.trim();
          if (!t.startsWith('{')) continue;
          let ev; try { ev = JSON.parse(t); } catch { continue; }
          if (ev && ev.type === 'run_end') {
            events.push({ ts, kind: 'verdict', detail: JSON.stringify({
              status: ev.status, duration: ev.duration, credits: ev.credits_consumed,
              one_liner: (ev.one_liner || '').slice(0, 90), reason: (ev.reason || '').slice(0, 120) }) });
          }
          if (ev && ev.type === 'test_md_done') {
            events.push({ ts, kind: 'verdict', detail: JSON.stringify({ status: ev.status, kind: 'test_md_done', duration: ev.duration, credits: ev.credits_consumed }) });
          }
        }
      }
    }
  }

  const T = s => s ? new Date(s).getTime() : null;
  const fmt = ms => ms == null ? 'n/a' : (ms/3600000).toFixed(2) + 'h (' + Math.round(ms/60000) + 'm)';

  const cmds = events.filter(e => e.kind === 'cmd');
  const verdicts = events.filter(e => e.kind === 'verdict');

  // Stage landmarks
  const firstCmd  = cmds[0];
  const firstVerdict = verdicts[0];
  const firstPass = verdicts.find(v => /"status":"passed"/.test(v.detail));
  const firstFail = verdicts.find(v => /"status":"failed"/.test(v.detail));
  const installSkill = cmds.find(c => /install\s+skill/.test(c.detail));
  const whoami = cmds.find(c => /whoami/.test(c.detail));
  const loginCall = cmds.find(c => /\blogin\b/.test(c.detail));
  const npmInstall = cmds.find(c => /npm install -g @testmuai/.test(c.detail));
  const npmInstalls = cmds.filter(c => /npm install -g @testmuai/.test(c.detail));
  const creditFail = verdicts.find(v => /insufficient credits|Credits exhausted/i.test(v.detail));
  const screenshotFail = verdicts.find(v => /screenshot process remained unfinished/i.test(v.detail));
  const preflight = cmds.filter(c => /preflight\.sh/.test(c.detail));

  console.log('=== AGENT JOURNEY LANDMARKS (real, from this machine) ===\n');
  const row = (label, ev) => console.log(`${label.padEnd(34)} ${ev ? ev.ts : 'NOT FOUND'}`);
  row('t0  first kane-cli command', firstCmd);
  row('    npm install -g', npmInstall);
  row('    whoami (auth probe)', whoami);
  row('    explicit login', loginCall);
  row('    install skill', installSkill);
  row('t1  first preflight ready check', preflight[0]);
  row('t2  FIRST VERDICT (any)', firstVerdict);
  row('    first failure', firstFail);
  row('    first PASS', firstPass);
  row('    first credits-exhausted run', creditFail);
  row('    first screenshot-timeout run', screenshotFail);
  row('t3  last event', events[events.length-1]);

  console.log('\n=== DELTAS ===');
  console.log('t0 -> t2 (first verdict)      ', fmt(T(firstVerdict?.ts) - T(firstCmd?.ts)));
  console.log('t0 -> t3 (first PASS)          ', fmt(T(firstPass?.ts) - T(firstCmd?.ts)));
  console.log('t0 -> t1 (first ready check)   ', fmt(T(preflight[0]?.ts) - T(firstCmd?.ts)));
  console.log('t1 -> t3 (ready check to pass) ', fmt(T(firstPass?.ts) - T(preflight[0]?.ts)));

  console.log('\n=== HOW MANY TIMES THE HUMAN HAD TO STEP IN ===');
  console.log('total kane-cli invocations:', cmds.length);
  console.log('invocations before first verdict:', cmds.filter(c => T(c.ts) < T(firstVerdict?.ts)).length);
  console.log('invocations before first PASS:', cmds.filter(c => T(c.ts) < T(firstPass?.ts)).length);
  console.log('npm install -g calls total:', npmInstalls.length);
  npmInstalls.forEach((c,i)=>console.log(`   install #${i+1}: ${c.ts}  ${c.detail.slice(0,90)}`));
  console.log('preflight invocations:', preflight.length);
  console.log('failed verdicts total:', verdicts.filter(v=>/"status":"failed"/.test(v.detail)).length);
  console.log('passed verdicts total:', verdicts.filter(v=>/"status":"passed"/.test(v.detail)).length);
  console.log('other verdicts:', verdicts.filter(v=>!/"status":"(failed|passed)"/.test(v.detail)).length);

  // Credit burn before the first pass
  const burns = verdicts.filter(v => T(v.ts) <= T(firstPass?.ts)).map(v => {
    try { return JSON.parse(v.detail).credits; } catch { return null; }
  }).filter(c => typeof c === 'number');
  console.log('credits burned before first PASS:', burns.reduce((a,b)=>a+b,0).toFixed(2), 'across', burns.length, 'measured runs');

  console.log('\n=== ALL VERDICTS (chronological) ===');
  verdicts.forEach((v,i)=>{
    const d = JSON.parse(v.detail);
    console.log(` ${String(i+1).padStart(2)}. ${v.ts}  ${String(d.status||'-').padEnd(8)} dur=${String(d.duration??'-').padStart(7)}s cr=${String(d.credits??'-').padStart(9)}  ${(d.one_liner||d.reason||d.kind||'').slice(0,80)}`);
  });
})();
