#!/usr/bin/env node
/**
 * Check every markdown table in the answer files is rectangular.
 *
 * The HEADER row defines the column count; every data row must match it.
 * Counting naively on "|" is wrong: a pipe inside a code span (for example
 * `--target android|ios`) silently splits the cell and the row renders with
 * an extra column. This counts the way a markdown renderer does -- splitting
 * only on pipes that are not escaped -- so a stray pipe is caught, and an
 * escaped one is not.
 *
 * Usage: node check-tables.mjs [file ...]
 */
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

// The answer files sit next to this script's parent -- question-2/submission/.
const BASE = join(dirname(fileURLToPath(import.meta.url)), '..');

const DEFAULT = [
  'q2-audience.md',
  'q2-plug-in.md',
  'q2-action-plan.md',
  'q2-samples.md',
  'README.md',
].map((f) => join(BASE, f));

const files = process.argv.slice(2).length ? process.argv.slice(2) : DEFAULT;

/** Number of cells in a markdown table row, splitting on unescaped pipes. */
function cellCount(line) {
  let s = line.trim();
  if (s.startsWith('|')) s = s.slice(1);
  if (s.endsWith('|')) s = s.slice(0, -1);
  let n = 1;
  for (let i = 0; i < s.length; i++) {
    if (s[i] === '\\' && s[i + 1] === '|') { i++; continue; }
    if (s[i] === '|') n++;
  }
  return n;
}

let failures = 0;

for (const f of files) {
  const lines = readFileSync(f, 'utf8').split('\n');
  let i = 0;
  let tables = 0;
  let bad = 0;
  while (i < lines.length) {
    if (/^\s*\|/.test(lines[i])) {
      const block = [];
      const start = i + 1;
      while (i < lines.length && /^\s*\|/.test(lines[i])) { block.push(lines[i]); i++; }
      const counts = block.map(cellCount);
      const header = counts[0];
      tables++;
      const offenders = counts
        .map((c, n) => [n + 1, c])
        .filter(([, c]) => c !== header)
        .map(([n, c]) => `row ${n} has ${c}`);
      if (offenders.length) {
        bad++;
        failures++;
        console.log(`  RAGGED ${f} (table at line ${start}): header has ${header} cols; ${offenders.join('; ')}`);
      }
    } else i++;
  }
  console.log(`${bad ? 'FAIL ' : 'ok   '} ${f.padEnd(20)} tables: ${tables}  ragged: ${bad}`);
}

console.log(failures ? `\nFAILED: ${failures} ragged table(s)` : '\nALL TABLES RECTANGULAR');
process.exit(failures ? 1 : 0);
