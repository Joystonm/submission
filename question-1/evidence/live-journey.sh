#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# LIVE JOURNEY CAPTURE — Question 1 evidence
#
# Runs the two journeys the brief asks for, back to back, on the same target:
#
#   1. HUMAN JOURNEY  — a person at a terminal. No --agent. This is the CLI's
#      own human view, exactly what a person sees.
#   2. AGENT JOURNEY  — an agent with the skill. Preflight ready check, then
#      the run with --agent, then the verdict card.
#
# Both are recorded with capture-term.mjs (headless Chrome + CDP screencast),
# then assembled to mp4 with ffmpeg.
#
# Usage: bash /f/Testmu/question-1/evidence/live-journey.sh
# ---------------------------------------------------------------------------
set -u

ROOT="F:/Testmu/question-1/evidence/recordings"
HUMAN_DIR="F:/Testmu/question-1/journeys/human/first-run"
AGENT_DIR="F:/Testmu/question-1/journeys/agent/first-run"
TARGET="https://books.toscrape.com/"
OBJECTIVE="Search for the word 'light' using the search box on the homepage, then report the title and price of each of the first three search results."
MAXSTEPS=12

mkdir -p "$ROOT" "$HUMAN_DIR" "$AGENT_DIR"

banner() { echo; echo "=============================================================="; echo "== $*"; echo "=============================================================="; echo; }

# ---------------------------------------------------------------- 0. preflight
banner "STEP 0  environment"
echo "date        : $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "node        : $(node -v 2>&1)"
echo "kane-cli    : $(kane-cli --version 2>&1 | head -1)"
echo "whoami      : $(kane-cli whoami 2>&1 | head -3 | tr '\n' ' ')"
echo "balance     : $(kane-cli balance 2>&1 | head -3 | tr '\n' ' ')"
echo "target check: $(curl -s -o /dev/null -w '%{http_code} in %{time_total}s' "$TARGET")"

# ------------------------------------------------------- 1. HUMAN JOURNEY
banner "STEP 1  HUMAN JOURNEY  (a person at a terminal, no --agent)"
echo "cwd: $HUMAN_DIR"
echo "clean? (no .testmuai / .context) -> $(ls -a "$HUMAN_DIR" | tr '\n' ' ')"
cd "$HUMAN_DIR" || exit 1

HUMAN_START=$(date -u +%Y-%m-%dT%H:%M:%SZ)
echo "HUMAN JOURNEY START $HUMAN_START"
ROOT="$ROOT" RUN_CWD="$HUMAN_DIR" RUN_TIMEOUT=300 PORT=8099 \
  node /f/Testmu/question-1/evidence/capture-term.mjs human-first-run -- \
  kane-cli run "$OBJECTIVE" --url "$TARGET" --max-steps $MAXSTEPS 2>&1 | tail -8
HUMAN_END=$(date -u +%Y-%m-%dT%H:%M:%SZ)
echo "HUMAN JOURNEY END $HUMAN_END"
echo "--- human run log (last 60 lines) ---"
tail -60 "$ROOT/logs/human-first-run.ndjson"

# ------------------------------------------------------- 2. AGENT JOURNEY
banner "STEP 2  AGENT JOURNEY  (agent with the skill: preflight -> run -> verdict)"
cd "$AGENT_DIR" || exit 1
echo "cwd: $AGENT_DIR"

AGENT_START=$(date -u +%Y-%m-%dT%H:%M:%SZ)
echo "AGENT JOURNEY START $AGENT_START"

# 2a. the ready check an agent runs first -- the skill's own preflight script
echo "--- 2a. ready check (preflight) ---"
SKILL="C:/Users/User/.claude/skills/kane-cli/scripts/preflight.sh"
if [ -f "$SKILL" ]; then
  ROOT="$ROOT" RUN_CWD="$AGENT_DIR" RUN_TIMEOUT=120 PORT=8099 \
    node /f/Testmu/question-1/evidence/capture-term.mjs agent-ready-check -- \
    bash "$SKILL" 2>&1 | tail -5
else
  echo "preflight script not found at $SKILL"
fi
echo "--- preflight output ---"
tail -40 "$ROOT/logs/agent-ready-check.ndjson" 2>/dev/null

# 2b. the run itself, agent mode
echo "--- 2b. agent run ---"
ROOT="$ROOT" RUN_CWD="$AGENT_DIR" RUN_TIMEOUT=300 PORT=8099 \
  node /f/Testmu/question-1/evidence/capture-term.mjs agent-first-run -- \
  kane-cli run "$OBJECTIVE" --url "$TARGET" --max-steps $MAXSTEPS --agent --name first-verdict 2>&1 | tail -8

AGENT_END=$(date -u +%Y-%m-%dT%H:%M:%SZ)
echo "AGENT JOURNEY END $AGENT_END"
echo "--- agent run log ---"
cat "$ROOT/logs/agent-first-run.ndjson"

# ------------------------------------------------------- 3. assemble video
banner "STEP 3  assemble mp4"
FFMPEG=$(command -v ffmpeg || echo "")
if [ -n "$FFMPEG" ]; then
  for NAME in human-first-run agent-ready-check agent-first-run; do
    DIR="$ROOT/frames/$NAME"
    [ -d "$DIR" ] || continue
    echo "--- $NAME: $(ls "$DIR" | wc -l) frames ---"
    "$FFMPEG" -y -framerate 4 -i "$DIR/f%05d.jpg" \
      -vf "scale=1920:-2,fps=20" -c:v libx264 -pix_fmt yuv420p -movflags +faststart \
      "$ROOT/$NAME.mp4" 2>&1 | tail -3
    ls -la "$ROOT/$NAME.mp4" 2>/dev/null
  done
else
  echo "ffmpeg not found -- frames are still in $ROOT/frames"
fi

banner "DONE"
echo "recordings: $ROOT"
ls -la "$ROOT"/*.mp4 2>/dev/null
echo "logs     : $ROOT/logs"
echo "frames   : $ROOT/frames"
