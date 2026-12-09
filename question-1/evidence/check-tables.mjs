import fs from 'node:fs';

const lines = fs.readFileSync('F:/Testmu/question-1/submission/q1-activation-plan.md', 'utf8').split(/\r?\n/);
let i = 0, bad = 0;

while (i < lines.length) {
  if (/^\s*\|/.test(lines[i])) {
    const start = i;
    const cols = [];
    while (i < lines.length && /^\s*\|/.test(lines[i])) {
      // drop escaped pipes so they don't count as cell separators
      const cleaned = lines[i].replace(/\\\|/g, 'x');
      cols.push(cleaned.split('|').length - 2);
      i++;
    }
    const uniq = [...new Set(cols)];
    if (uniq.length > 1) {
      bad++;
      console.log(`TABLE MISMATCH starting line ${start + 1} -> ${JSON.stringify(cols)}`);
    }
  } else {
    i++;
  }
}

console.log(bad === 0 ? 'ALL TABLES CONSISTENT' : `bad tables: ${bad}`);
console.log('total lines: ' + lines.length);
