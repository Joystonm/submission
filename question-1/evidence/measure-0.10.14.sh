#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# LIVE MEASUREMENT — Question 1 evidence, run against Kane CLI 0.10.14
# (the current release as of 8 Dec 2026).
#
# This is the protocol behind §5.2, §5.2b, §5.2c and §5.3. Every run is
# bracketed by a `kane-cli balance` read, because that is the only way to
# find out what a run ACTUALLY cost: `run_end.credits_consumed` is what the
# CLI says it cost, and on a passing run those two numbers are not the same.
#
# Usage: bash /f/Testmu/question-1/evidence/measure-0.10.14.sh
# ---------------------------------------------------------------------------
set -u

TARGET="https://books.toscrape.com/"
OBJECTIVE="Go to https://books.toscrape.com/ and report the title and price of the first three books listed on the page."
MAXSTEPS=12
HUMAN_DIR="F:/Testmu/question-1/journeys/human/first-run"
AGENT_DIR="F:/Testmu/question-1/journeys/agent/first-run"

# `kane-cli balance` prints the account balance. That single number, read
# before and after a run, is the ground truth for cost.
balance() { kane-cli balance 2>&1 | head -3 | tr '\n' ' '; }

banner() {
  echo
  echo "=============================================================="
  echo "== $*"
  echo "=============================================================="
}

banner "STEP 0  environment"
echo "date      : $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "kane-cli  : $(kane-cli --version 2>&1 | head -1)"
echo "whoami    : $(kane-cli whoami 2>&1 | head -3 | tr '\n' ' ')"
echo "balance   : $(balance)"
echo "target    : $(curl -s -o /dev/null -w '%{http_code} in %{time_total}s' "$TARGET")"

# ------------------------------------------------------------------ HUMAN
banner "STEP 1  HUMAN JOURNEY  (a person at a terminal, no --agent, no skill)"
echo "cwd       : $HUMAN_DIR   (clean: no .testmuai, no saved tests)"
cd "$HUMAN_DIR" || exit 1

BEFORE=$(balance)
echo "balance BEFORE : $BEFORE"
HUMAN_START=$(node -e "console.log(Date.now())")
echo "HUMAN START $(date -u +%Y-%m-%dT%H:%M:%SZ)"
# NOTE: the human journey must NOT set KANE_CLI_USER_AGENT — that variable
# switches the CLI into its agent/JSON output mode, which is the OTHER journey.
unset KANE_CLI_USER_AGENT
kane-cli run "$OBJECTIVE" --max-steps $MAXSTEPS
HUMAN_END=$(node -e "console.log(Date.now())")
echo "HUMAN END   $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "wall clock  : $(node -e "console.log((($HUMAN_END-$HUMAN_START)/1000).toFixed(1)+'s')")"
AFTER=$(balance)
echo "balance AFTER  : $AFTER"

# ------------------------------------------------------------------ AGENT
banner "STEP 2  AGENT JOURNEY  (ready check, then --agent)"
cd "$AGENT_DIR" || exit 1
echo "cwd       : $AGENT_DIR"

echo "--- 2a  ready check (the skill's own preflight) ---"
BEFORE=$(balance)
bash ~/.claude/skills/kane-cli/scripts/preflight.sh
echo "balance BEFORE ready check : $BEFORE"

echo "--- 2b  the run ---"
AGENT_START=$(node -e "console.log(Date.now())")
echo "AGENT START $(date -u +%Y-%m-%dT%H:%M:%SZ)"
kane-cli run "$OBJECTIVE" --max-steps $MAXSTEPS --agent --name first-verdict
AGENT_END=$(node -e "console.log(Date.now())")
echo "AGENT END   $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "wall clock  : $(node -e "console.log((($AGENT_END-$AGENT_START)/1000).toFixed(1)+'s')")"
AFTER=$(balance)
echo "balance AFTER agent run : $AFTER"

banner "DONE"
echo "Read the balance before/after pairs above and subtract them: that"
echo "difference is what each run cost. Compare it against the credits_consumed"
echo "field inside the run's run_end event. If they differ, the CLI is"
echo "under-reporting the charge."
