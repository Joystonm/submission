#!/usr/bin/env bash
# Assemble the three journey recordings into mp4, using the per-frame
# durations so the real pauses inside a run survive into the video.
ROOT=F:/Testmu/question-1/evidence/recordings
cd "$ROOT" || exit 1
for NAME in human-first-run agent-ready-check agent-first-run; do
  D="$ROOT/frames/$NAME"
  [ -f "$D/frames.txt" ] || { echo "no frames.txt for $NAME"; continue; }
  echo "--- $NAME ---"
  ffmpeg -y -f concat -safe 0 -i "$D/frames.txt" -vf "fps=20" -c:v libx264 \
    -pix_fmt yuv420p -movflags +faststart "$ROOT/$NAME.mp4" 2>&1 | tail -2
  ls -la "$ROOT/$NAME.mp4"
done
echo "=== all artifacts ==="
ls -la "$ROOT"/*.mp4
