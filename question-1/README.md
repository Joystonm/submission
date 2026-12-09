# Question 1 — Activation and Learning

**Kane CLI Activation and Adoption assignment (TestMu AI, GTM Engineer role). This folder is the submission: the answer, the recording, and the data behind the recording.**

---

## Start here

| | |
|---|---|
| **The answer** | [`q1-activation-plan.md`](q1-activation-plan.md) — 804 lines, ~17,400 words. Read this. |
| **The brief it answers** | [`reference/GTM Engineer Assignment.pdf`](reference/GTM%20Engineer%20Assignment.pdf) |
| **The screen recordings** | [`evidence/recordings/`](evidence/recordings/) — three videos: the human journey, the agent journey, and the skill's ready check |
| **The raw event streams** | [`evidence/`](evidence/) — the unmodified NDJSON the videos were rendered from, one JSON object per line |
| **The runs themselves** | [`journeys/`](journeys/) — the clean working folders each journey ran in, exactly as Kane CLI left them |
| **The one number** | **FRSR — first-run success rate, per journey.** The share of first runs that end in a real verdict instead of an error. Computable this week from `run_end.one_liner`, with no product change. |

---

## Where each of the brief's five "submit" bullets lives

| The brief asks for | Here |
|---|---|
| A journey map covering every journey: the steps, where users drop off or get stuck, what you would improve, how common and how broken | [`q1-activation-plan.md`](q1-activation-plan.md) **§2** — twelve journeys, J1 to J12, each with the steps, the drop-off point, the fix, and 🟢/🟡/🔴 on how common and how broken it is |
| A funnel with a definition for each stage, the event you would log for it, and where you expect the biggest drop | [`q1-activation-plan.md`](q1-activation-plan.md) **§1** — ten stages, the `run_end` event for each one, and §1.1 for the biggest drop; §1.2 for the six errors that masquerade as product bugs |
| Your own timed numbers for one human journey and one agent journey, with the screen recording | [`q1-activation-plan.md`](q1-activation-plan.md) **§5** — §5.2 the human journey (75.9 s), §5.3 the agent journey (66.7 s), §5.1 the 35-day agent journey. The recordings are in [`evidence/recordings/`](evidence/recordings/) |
| Your ranking of the journeys, and your top five changes across all of them — at least one about learning — each with the stage it fixes, the metric it moves and how you would test it | [`q1-activation-plan.md`](q1-activation-plan.md) **§3** (the ranking) and **§6** (Changes 1–5; each states the funnel stage it fixes, the metric it moves, and how I would test it). **Change 4 is the learning change** |
| Your definition of an activated user and of a proficient user, and the one number you would have the team watch | [`q1-activation-plan.md`](q1-activation-plan.md) **§7** — §7.1 activated, §7.2 proficient, §7.3 the one number |

---

## The three screen recordings

Each video is rendered from the exact NDJSON the CLI emitted, replayed at the exact pace it emitted it — so a 23-second planning pause stays 23 seconds instead of collapsing.

| File | Length | What it shows |
|---|---|---|
| `human-first-run.mp4` | 75.2 s | A person at a terminal. No `--agent`, no skill, no ready check. A passing run — and what the user does and does not see. |
| `agent-first-run.mp4` | 82.6 s | The agent journey: the same objective, `--agent --name first-verdict`, the saved test synced. |
| `agent-ready-check.mp4` | 8.1 s | The skill's own preflight: ten sections, 4.833 s of real work. It ships inside the agent skill, where no human ever runs it. |

The raw `.ndjson` files sit in [`evidence/`](evidence/) so every claim can be checked line by line, and the live capture logs in [`evidence/recordings/logs/`](evidence/recordings/logs/).

---

## The three findings the answer rests on

1. **The entire onboarding story is agent-only.** `kane-cli doctor` exists but is absent from `--help`, and it is a *mobile* doctor that exits 2 on Windows. The good readiness check (`scripts/preflight.sh`, ten sections, 4.8 s) ships inside the agent skill.
2. **The price on screen is not the price on the invoice.** Reading `kane-cli balance` before and after each run: on a **passing** run the CLI under-reports by **14–43%** (9.41 shown / 16.41 charged). On a *failed* run it reconciles exactly. The error is always in the same direction.
3. **The saved test cannot fail.** 198 bytes, ten lines, `expected_value: ''`. Verified byte-for-byte across 0.10.0 and two 0.10.14 runs — same md5. One field away from being a tripwire.

And the number the brief asks for by name: **how many times the human had to step in.** Measured, not estimated — **6 before the first verdict, 7 before the first pass, 82 across the 35-day build** (18 of them presses of "stop"). Behind those six: the context was compacted **95 times** in 35 days, and the skill was installed on day one but not loaded into the agent's context until day nine — and only because a human pushed.

---

## What is in this folder

```
question-1/
├── README.md                        ← this file
├── q1-activation-plan.md            ← THE DELIVERABLE
├── reference/
│   └── GTM Engineer Assignment.pdf  ← the brief
├── evidence/
│   ├── recordings/                  ← the three mp4s + the capture logs
│   ├── *.ndjson                     ← raw CLI event streams, unmodified
│   ├── *.js / *.mjs / *.sh          ← the fifteen scripts that produced every number
│   └── *.json                       ← the capture and replay configs
├── journeys/
│   ├── human/first-run/              ← the human journey's working folder — empty, on purpose
│   ├── human/first-run-0100/         ← …the same on 0.10.0
│   ├── agent/first-run/              ← the agent journey's working folder
│   └── agent/first-run-0100/         ← …the same on 0.10.0
└── working/                          ← my own working files — included because the answer cites them
    ├── Q1-Activation-Plain-English.docx  ← the same answer in ordinary words
    ├── build-q1-docx.py, verify-q1-docx.py  ← the scripts that build and check it
    └── recordings-0.10.0/             ← the same three journeys on 0.10.0
```

64 files, 8.1 MB in the answer and its evidence, plus 7 files, 7.0 MB in `working/` — my own files, included because the answer cites them. Nothing else: no scratch notes, no build artefacts, no build intermediates.

**One folder is deliberately empty.** `journeys/human/first-run/` is the directory the human journey ran in, and it is still empty — that is the finding, not an oversight. The human's run wrote its evidence pack to the *account's* session directory instead of the folder they were standing in (§8.2b). Git cannot store an empty directory, so I put a `.gitkeep` in it to hold the folder in place — Kane CLI wrote nothing there, and that is the point. `journeys/human/first-run-0100/` carries the 0.10.0 pack, and §8.2b spells the finding out.

---

## The scripts, and how to re-run the measurement

| Script | What it does |
|---|---|
| `evidence/measure-0.10.14.sh` | **The live measurement protocol.** One clean folder per journey, one command, and a `kane-cli balance` read before and after every run. That bracket is the only way to find out what a run actually cost — and it is what produced finding #2. |
| `evidence/capture-term.mjs` | Live terminal screen recorder: headless Chrome + CDP `Page.startScreencast` → JPEG frames. |
| `evidence/replay-term.mjs` | Renders a captured NDJSON session back as a screen recording at its **true pace**. |
| `evidence/step-video.sh` | Assembles the frames into the mp4s. |
| `evidence/mine-kane.js`, `durations-kane.js`, `journey-kane.js`, `timeline-kane.js` | Mine the 35-day build transcript for invocations, verdicts, durations and error signatures. **These print aggregates only — no raw transcript content is ever written to disk.** |
| `evidence/stepin-kane.js` | Counts the **human step-ins** — the number the brief asks for. Separates genuine human turns from harness injections and from bare acknowledgements, then reports the count before the first verdict, before the first pass, and across the whole build. |
| `evidence/context-drop-kane.js` | Finds every context-compaction marker in the transcript and what `install skill` actually returned. |
| `evidence/agent-flag-kane.js` | Classifies every run-class invocation by output mode — `--agent`, agent-mode, read-only probe, or genuinely human-terminal — and counts the update-nag frequency. |
| `evidence/check-tables.mjs` | Validates that every markdown table in the deliverable has a consistent column count. |

Requirements: Node 22.16.0, `ffmpeg`, Git Bash on Windows. Kane CLI 0.10.14.

---

## Honesty notes

The deliverable's §8.3 lists its own limitations, and they are worth reading before the answer:

- All the *narrative* evidence (journey map, learning curve) was gathered on **0.10.0**; the *headline numbers* were re-measured on **0.10.14**, the current release.
- The human run was **piped**, not interactive — so the recorded human journey does not show the interactive result card a person actually sees at a TTY.
- A **17.75-credit balance drop** on 7–8 December is **unattributed**: the local session ledger records no session in that window, and `--version`, `plugin doctor`, `changelog` and `doctor` were all measured free. It is listed rather than explained away.
- The recordings are a faithful replay of the CLI's own event stream, not a screen grab of a live TTY.

---

*Prepared for TestMu AI · GTM Engineer assignment · Question 1 · 7–8 December 2026.*
