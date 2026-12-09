#!/usr/bin/env node
/**
 * Count the HUMAN step-ins in the agent journey.
 *
 * The brief asks: "For the agent journeys, report the same numbers for the agent,
 * plus how many times you had to step in."
 *
 * A "step-in" is a message the human wrote that unblocked or redirected the agent.
 * Excluded from the count:
 *   - pure acknowledgements ("continue", "ok", "yes") -- turn-taking noise
 *   - harness injections: <task-notification> blocks, compaction summaries,
 *     <system-reminder> blocks -- these are not human turns at all
 *
 * Prints AGGREGATES ONLY plus a truncated sample of the interventions themselves.
 * No raw transcript content is written to disk.
 *
 *   node stepin-kane.js <transcript.jsonl>
 */
const fs = require('fs');
const readline = require('readline');

const path = process.argv[2];

const ACK = /^(ok|okay|k|yes|y|yep|yup|sure|go|go on|continue|carry on|proceed|next|thanks|thank you|ty|great|perfect|nice|cool|lol|hmm|hm|done|good|yes please|keep going|alright|aight|sounds good|agreed|go ahead|\.|\.\.\.|:)\.?[!.]*$/i;

// Harness injections, not human turns.
// Includes Claude Code's own skill injection ("Base directory for this skill: ..."),
// which enters the transcript as a user-role message but was not written by a human.
const INJECT = /^\s*<task-notification>|^\s*<system-reminder>|^\s*<command-name|This session is being continued from a previous conversation|^\s*<local-command|^\s*<user-prompt-submit-hook|Base directory for this skill:/i;

(async () => {
  const rl = readline.createInterface({
    input: fs.createReadStream(path, { encoding: 'utf8' }), crlfDelay: Infinity,
  });

  const turns = [];   // {ts, text, injected}
  let toolResults = 0;
  let injections = 0;

  for await (const line of rl) {
    if (!line.trim()) continue;
    let o; try { o = JSON.parse(line); } catch { continue; }
    const m = o.message;
    if (!m) continue;
    const ts = o.timestamp || m.timestamp || null;

    if (m.role === 'user') {
      if (typeof m.content === 'string') {
        const t = m.content.trim();
        if (!t) continue;
        const inj = INJECT.test(t);
        if (inj) injections++; else turns.push({ ts, text: t });
        continue;
      }
      if (Array.isArray(m.content)) {
        if (m.content.some(c => c && c.type === 'tool_result')) { toolResults++; continue; }
        const txt = m.content.filter(c => c && c.type === 'text').map(c => c.text || '').join('\n').trim();
        if (!txt) continue;
        if (INJECT.test(txt)) injections++; else turns.push({ ts, text: txt });
      }
    }
  }

  const ack = turns.filter(t => ACK.test(t.text.replace(/\s+/g, ' ').trim()));
  const real = turns.filter(t => !ACK.test(t.text.replace(/\s+/g, ' ').trim()));

  // Landmarks already established by journey-kane.js
  const T0 = '2026-11-04T06:14:43.794Z';   // first kane-cli command
  const T1 = '2026-11-13T09:10:31.112Z';   // first preflight ready check
  const T2 = '2026-11-13T09:54:23.143Z';   // first verdict of any kind
  const T3 = '2026-11-13T17:44:26.388Z';   // first PASS
  const T4 = '2026-11-19T12:54:21.999Z';   // last event

  const win = (a, b) => real.filter(t => t.ts && t.ts >= a && t.ts <= b);
  const beforeVerdict = win(T0, T2);
  const toPass        = win(T0, T3);
  const whole         = win(T0, T4);

  // Of those, the ones that are specifically about Kane CLI
  const KANE = /kane[-_ ]?cli|kaneai|testmu|preflight\.sh|kane skill/i;
  const kaneOf = arr => arr.filter(t => KANE.test(t.text));

  console.log('=== HUMAN STEP-INS (agent journey, 35-day build) ===\n');
  console.log('human turns written (excluding harness injections):', turns.length);
  console.log('  pure acknowledgements (continue/ok/yes)         :', ack.length, '— not counted as step-ins');
  console.log('  REAL step-ins                                    :', real.length);
  console.log('harness injections skipped (task-notifications, compaction summaries):', injections);
  console.log('tool-result messages skipped:', toolResults);
  console.log('');
  console.log('--- THE NUMBER THE BRIEF ASKS FOR ---');
  console.log('step-ins before the FIRST VERDICT (t0 -> t2)  :', beforeVerdict.length);
  console.log('step-ins before the FIRST PASS    (t0 -> t3)  :', toPass.length);
  console.log('step-ins across the whole build    (t0 -> t4)  :', whole.length);
  console.log('');
  console.log('of those, turns that name Kane CLI / the skill  :');
  console.log('  before first verdict :', kaneOf(beforeVerdict).length);
  console.log('  before first pass    :', kaneOf(toPass).length);
  console.log('  whole build          :', kaneOf(whole).length);
  console.log('');

  // Buckets over the t0->t4 window (overlapping categories, evidence not partition)
  const B = {
    'interrupt':  /\[Request interrupted by user/i,
    'install':    /npm install -g|install(ing)? (the )?(kane|skill)|pip install/i,
    'auth':       /login|sign ?in|whoami|auth|token|api ?key|credential/i,
    'credits':    /credit|balance|billing|quota|top ?up|recharge/i,
    'chrome':     /chrome|browser|playwright|selenium|cdp|headless/i,
    'objective':  /objective|prompt|instruct|what (should|to) (i|we) (write|test|ask)/i,
    'environment':/docker|android|emulator|simulator|ios|device|proxy|network/i,
    'fix':        /fix|repair|broken|error|fail|crash|timeout|not working|stuck/i,
    'review':     /check|look at|review|read the|see the|open the|inspect|show me/i,
  };
  const counts = {}, samples = {};
  for (const t of whole) {
    for (const [k, re] of Object.entries(B)) {
      if (re.test(t.text)) {
        counts[k] = (counts[k] || 0) + 1;
        if (!samples[k]) samples[k] = { ts: t.ts, text: t.text.replace(/\s+/g, ' ').slice(0, 160) };
      }
    }
  }
  console.log('=== WHAT THE STEP-INS WERE ABOUT (t0 -> t4, categories overlap) ===');
  for (const [k, v] of Object.entries(counts).sort((a, b) => b[1] - a[1])) {
    console.log(`  ${k.padEnd(12)} ${String(v).padStart(4)}  ${Math.round(v / whole.length * 100)}% of ${whole.length}`);
  }
  console.log('');
  console.log('=== ONE SAMPLE OF EACH (truncated) ===');
  for (const [k, s] of Object.entries(samples)) console.log(`  [${k}] ${s.ts}  ${s.text}`);
  console.log('');
  console.log('=== EVERY STEP-IN BEFORE THE FIRST VERDICT (chronological) ===');
  beforeVerdict.forEach((t, i) => {
    console.log(`  ${String(i + 1).padStart(3)}. ${t.ts}  ${t.text.replace(/\s+/g, ' ').slice(0, 150)}`);
  });
  console.log('');
  console.log('=== EVERY STEP-IN BEFORE THE FIRST PASS (chronological) ===');
  toPass.forEach((t, i) => {
    console.log(`  ${String(i + 1).padStart(3)}. ${t.ts}  ${t.text.replace(/\s+/g, ' ').slice(0, 150)}`);
  });
})();
