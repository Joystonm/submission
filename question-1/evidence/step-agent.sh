#!/usr/bin/env bash
# STEP 2 of 3 — AGENT JOURNEY (ready check -> run --agent -> verdict)
ROOT=F:/Testmu/question-1/evidence/recordings
DIR=F:/Testmu/question-1/journeys/agent/first-run
OBJ="Go to https://books.toscrape.com/ and report the title and price of the first three books listed on the page."
mkdir -p "$ROOT"
cd "$DIR" || exit 1
echo "AGENT START $(date -u +%Y-%m-%dT%H:%M:%SZ)"

export ROOT RUN_CWD="$DIR" RUN_TIMEOUT=120 PORT=8099
node /f/Testmu/question-1/evidence/capture-term.mjs agent-ready-check -- \
  bash C:/Users/User/.claude/skills/kane-cli/scripts/preflight.sh 2>&1 | tail -5
echo "--- ready check output ---"
tail -45 "$ROOT/logs/agent-ready-check.ndjson"

export RUN_TIMEOUT=300
# The agent journey tags its runtime, exactly as the shipped skill instructs.
export UA=claude-code
node /f/Testmu/question-1/evidence/capture-term.mjs agent-first-run -- \
  kane-cli run "$OBJ" --url https://books.toscrape.com/ --max-steps 12 --agent --name first-verdict 2>&1 | tail -6
echo "AGENT END $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "--- agent run log ---"
cat "$ROOT/logs/agent-first-run.ndjson"
