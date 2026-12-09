#!/usr/bin/env node
/**
 * How many of the Kane CLI run-class invocations in the 35-day build used --agent,
 * and how many used the human path (no --agent)? Plus the update-nag frequency.
 *
 * Prints AGGREGATES ONLY. Nothing raw is written to disk.
 *
 *   node agent-flag-kane.js <transcript.jsonl>
 */
const fs = require('fs');
const readline = require('readline');

const path = process.argv[2];

(async () => {
  const rl = readline.createInterface({
    input: fs.createReadStream(path, { encoding: 'utf8' }), crlfDelay: Infinity,
  });

  const cmds = [];        // {ts, cmd}
  const outputs = [];     // {ts, body}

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
        if (/kane-cli/i.test(cmd)) cmds.push({ ts, cmd });
      }
      if (c.type === 'tool_result') {
        const body = typeof c.content === 'string' ? c.content
          : Array.isArray(c.content) ? c.content.map(x => x && x.text || '').join('\n') : '';
        if (body) outputs.push({ ts, body });
      }
    }
  }

  // Strip heredoc bodies before matching: a `cat >> file << 'EOF' ... EOF` block
  // mentions kane-cli in its *content* without the shell ever running it.
  const stripHeredocs = s => s.replace(/<<-?\s*['"]?(\w+)['"]?[\s\S]*?^\s*\1\s*$/gm, ' <<HEREDOC ');
  // A "run-class" invocation actually EXECUTED by the shell.
  const RUNRE = /\bkane-cli\s+(run|testmd|testrun|cover|explore|design|context)\b/;
  const runClass = cmds.filter(c => RUNRE.test(stripHeredocs(c.cmd)));
  const withAgent = runClass.filter(c => /--agent\b/.test(c.cmd));
  const withoutAgent = runClass.filter(c => !/--agent\b/.test(c.cmd));

  console.log('=== RUN-CLASS INVOCATIONS IN THE 35-DAY BUILD ===\n');
  console.log('all kane-cli invocations (any subcommand):', cmds.length);
  console.log('run-class invocations (run/testmd/context/design/...):', runClass.length);
  console.log('   with --agent     :', withAgent.length);
  console.log('   WITHOUT --agent  :', withoutAgent.length);
  console.log('');

  // Classify the 22 that lack --agent: are they probes, agent-mode, or a real human run?
  const HELP = /--help\b|\bhelp\b|--version\b|changelog|\bdoctor\b|balance\b|whoami\b|\bconfig\b/;
  const AGENTMODE = /--mode\s+agent\b|KANE_CLI_USER_AGENT=/;
  const buckets = { probe: [], agentmode: [], human: [] };
  for (const c of withoutAgent) {
    const exec = stripHeredocs(c.cmd);
    if (AGENTMODE.test(exec)) buckets.agentmode.push(c);
    else if (HELP.test(exec)) buckets.probe.push(c);
    else buckets.human.push(c);
  }
  console.log('--- the 22 invocations that do NOT carry --agent, classified ---');
  console.log('  agent-mode anyway (--mode agent / KANE_CLI_USER_AGENT):', buckets.agentmode.length);
  console.log('  read-only probes (--help / --version / changelog / balance):', buckets.probe.length);
  console.log('  GENUINELY HUMAN-TERMINAL runs                            :', buckets.human.length);
  console.log('');
  if (buckets.human.length) {
    console.log('--- the genuinely human-terminal invocations (truncated) ---');
    buckets.human.forEach((c, i) =>
      console.log(`  ${String(i + 1).padStart(2)}. ${c.ts}  ${c.cmd.replace(/\s+/g, ' ').slice(0, 140)}`));
  } else {
    console.log('--- there were NO genuinely human-terminal invocations at all ---');
  }
  console.log('');
  console.log('--- the agent-mode ones that lack --agent (sample) ---');
  buckets.agentmode.slice(0, 6).forEach((c, i) =>
    console.log(`  ${String(i + 1).padStart(2)}. ${c.ts}  ${c.cmd.replace(/\s+/g, ' ').slice(0, 110)}`));

  console.log('');
  console.log('=== THE UPDATE NAG ===');
  const nagCli = outputs.filter(o => /Update available: .* run `npm install -g @testmuai\/kane-cli/.test(o.body));
  const nagSkill = outputs.filter(o => /Skill update available: .* run `kane-cli install skill/.test(o.body));
  const anyOutput = outputs.filter(o => /kane-cli/i.test(o.body) || /Update available|Skill update available/.test(o.body));
  console.log('outputs mentioning a version nag (CLI):          ', nagCli.length);
  console.log('outputs mentioning a version nag (skill):        ', nagSkill.length);
  console.log('outputs mentioning either nag:                  ', anyOutput.length);

  const days = {};
  for (const o of [...nagCli, ...nagSkill]) {
    const d = (o.ts || '').slice(0, 10);
    days[d] = (days[d] || 0) + 1;
  }
  console.log('');
  console.log('nagged outputs by day:');
  Object.entries(days).sort().forEach(([d, n]) => console.log(`   ${d}  ${n}`));

  console.log('');
  console.log('=== COMPACTIONS vs NAGS ===');
  let compact = 0;
  const rl2 = readline.createInterface({
    input: fs.createReadStream(path, { encoding: 'utf8' }), crlfDelay: Infinity,
  });
  for await (const line of rl2) {
    if (!line.trim()) continue;
    let o; try { o = JSON.parse(line); } catch { continue; }
    if (o.isCompactSummary) compact++;
  }
  console.log('context compactions in the build:', compact);
})();
