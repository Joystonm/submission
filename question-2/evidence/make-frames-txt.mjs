#!/usr/bin/env node
/**
 * Build an ffmpeg concat list from the captured frames, using each JPEG's
 * own mtime as its capture time.
 *
 * The point is the same as in replay-term.mjs: a run that paused for twenty
 * seconds should pause for twenty seconds in the video, not collapse into one
 * frame. The frames are written to disk the moment CDP delivers them, so the
 * mtimes are a faithful record of when the terminal actually changed.
 *
 * Usage: node make-frames-txt.mjs <frames-dir>
 */
import { readdirSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const dir = process.argv[2];
if (!dir) {
  console.error('usage: node make-frames-txt.mjs <frames-dir>');
  process.exit(1);
}

const files = readdirSync(dir).filter((f) => f.endsWith('.jpg')).sort();
if (!files.length) {
  console.error('no frames in', dir);
  process.exit(1);
}

const times = files.map((f) => statSync(join(dir, f)).mtimeMs);

const lines = [];
for (let i = 0; i < files.length; i++) {
  const dur = i + 1 < files.length ? Math.max(0.04, (times[i + 1] - times[i]) / 1000) : 1.0;
  lines.push(`file '${files[i]}'`);
  lines.push(`duration ${dur.toFixed(3)}`);
}
lines.push(`file '${files[files.length - 1]}'`);

const out = join(dir, 'frames.txt');
writeFileSync(out, lines.join('\n'));
console.log(`frames: ${files.length} | span: ${((times[times.length - 1] - times[0]) / 1000).toFixed(1)}s -> ${out}`);
