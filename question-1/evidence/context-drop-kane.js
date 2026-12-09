#!/usr/bin/env node
/**
 * Why did the human have to paste the Kane CLI skill into the chat on 2026-11-13,
 * nine days after `kane-cli install skill` put it on disk?
 *
 * Hypothesis: a context compaction dropped the skill out of the agent's context.
 * This script looks for compaction markers around that moment, and reports what
 * the `install skill` command actually returned.
 *
 * Prints AGGREGATES ONLY plus a truncated sample. Nothing raw is written to disk.
 *
 *   node context-drop-kane.js <transcript.jsonl>
 */
const fs = require('fs');
const readline = require('readline');

const path = process.argv[2];
const T = '2026-11-13T09:0';

(async () => {
  const rl = readline.createInterface({
    input: fs.createReadStream(path, { encoding: 'utf8' }), crlfDelay: Infinity,
  });

  const compactions = [];   // {ts, kind}
  const installOutputs = []; // {ts, text}
  let compactFields = 0;

  for await (const line of rl) {
    if (!line.trim()) continue;
    let o; try { o = JSON.parse(line); } catch { continue; }
    const ts = o.timestamp || (o.message && o.message.timestamp) || null;
    if (!ts) continue;

    // Compaction markers
    if (o.isCompactSummary || o.type === 'system' && /compact/i.test(o.subtype || '')) {
      compactions.push({ ts, kind: o.isCompactSummary ? 'isCompactSummary' : 'system:' + o.subtype });
    }
    if (o.type === 'summary' || o.type === 'compact_summary') {
      compactions.push({ ts, kind: 'summary:' + o.type });
    }
    // The API-level "compact" boundary marker that Claude Code writes
    if (/isCompactSummary|compact_boundary|compactMetadata/.test(line.slice(0, 2000))) {
      compactFields++;
      if (!compactions.some(c => c.ts === ts)) compactions.push({ ts, kind: 'compactMarker' });
    }

    // The result of `kane-cli install skill`
    const m = o.message;
    if (!m || !Array.isArray(m.content)) continue;
    for (const c of m.content) {
      if (!c || c.type !== 'tool_result') continue;
      const body = typeof c.content === 'string' ? c.content
        : Array.isArray(c.content) ? c.content.map(x => x && x.text || '').join('\n') : '';
      if (!body) continue;
      if (/install\s+skill/i.test(body) || /skills[\\/]kane-cli|kane-cli\s*skill|installed.*skill/i.test(body)) {
        installOutputs.push({ ts, text: body.replace(/\s+/g, ' ').slice(0, 400) });
      }
    }
  }

  compactions.sort((a, b) => (a.ts < b.ts ? -1 : 1));

  console.log('=== CONTEXT COMPACTION MARKERS IN THE 35-DAY BUILD ===\n');
  console.log('total compaction-ish records:', compactions.length);
  console.log('');
  console.log('=== EVERY ONE, WITH ITS TIMESTAMP ===');
  compactions.forEach((c, i) => console.log(`  ${String(i + 1).padStart(2)}. ${c.ts}  ${c.kind}`));

  const before = compactions.filter(c => c.ts < '2026-11-13T09:10:00');
  const lastBefore = before[before.length - 1];
  console.log('');
  console.log('--- THE ONE THAT MATTERS ---');
  console.log('last compaction before the human pasted the skill (2026-11-13T09:08:41Z):');
  if (lastBefore) {
    const gapH = (new Date('2026-11-13T09:08:41.263Z') - new Date(lastBefore.ts)) / 3600000;
    console.log(`   ${lastBefore.ts}  (${lastBefore.kind})`);
    console.log(`   ...which was ${gapH.toFixed(2)} hours before the paste.`);
  } else console.log('   none found');

  console.log('');
  console.log('=== `install skill` COMMAND OUTPUTS (truncated) ===');
  installOutputs.slice(0, 12).forEach((r, i) => console.log(`  ${String(i + 1).padStart(2)}. ${r.ts}  ${r.text.slice(0, 300)}`));
  console.log('  (total matching results: ' + installOutputs.length + ')');
})();
