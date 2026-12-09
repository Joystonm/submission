#!/usr/bin/env bash
# STEP 1 of 3 — HUMAN JOURNEY (a person at a terminal, no --agent)
ROOT=F:/Testmu/question-1/evidence/recordings
DIR=F:/Testmu/question-1/journeys/human/first-run
OBJ="Go to https://books.toscrape.com/ and report the title and price of the first three books listed on the page."
mkdir -p "$ROOT"
cd "$DIR" || exit 1
echo "HUMAN START $(date -u +%Y-%m-%dT%H:%M:%SZ)"
export ROOT RUN_CWD="$DIR" RUN_TIMEOUT=300 PORT=8099
# The human journey must NOT set KANE_CLI_USER_AGENT: that variable switches
# the CLI into its agent/JSON output mode, which is the other journey.
unset KANE_CLI_USER_AGENT
export UA=
node /f/Testmu/question-1/evidence/capture-term.mjs human-first-run -- \
  kane-cli run "$OBJ" --url https://books.toscrape.com/ --max-steps 12 2>&1 | tail -6
echo "HUMAN END $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "--- log ---"
tail -50 "$ROOT/logs/human-first-run.ndjson"
