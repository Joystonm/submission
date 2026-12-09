# Kane CLI — Activation and Adoption

**The TestMu AI GTM Engineer assignment, answered in full: both questions, the recordings, and the raw evidence behind every number in them.**

This repository is the hand-over. Everything in it was produced on my own machine between 7 and 8 December 2026 — the two answers, the screen recordings, the unmodified event streams those recordings were rendered from, the scripts that produced the numbers, the working folders each journey ran in, and the demo I wrote and ran myself. There is nothing here that I did not measure or build.

**Start here:** [`question-1/README.md`](question-1/README.md) and [`question-2/README.md`](question-2/README.md). Each one maps every bullet of the brief to the section that answers it.

---

## The two answers

| | Answer | Where |
|---|---|---|
| **Question 1** — Activation and learning: a journey map, a funnel, my own timed numbers for one human and one agent journey, the ranking, the top five changes, and the one number to watch | One plan, 804 lines, ~17,400 words | [`question-1/q1-activation-plan.md`](question-1/q1-activation-plan.md) |
| **Question 2** — The action plan to market Kane CLI: the audience, where Kane CLI plugs into the workflow, the plan itself, and the samples | Parts A, B and C, in four files | [`question-2/`](question-2/) |

Q2 is four files because the brief asks for four separate things — an audience page, a plug-in page, an action plan and a set of samples. Q1 is one file because the brief asks for one plan.

**Q2 cites Q1, and it is the same file, not a copy.** Part B §B3 and note 3 of the samples point at `question-1/q1-activation-plan.md` §5.1 for the 35-day measurement.

---

## Where each of the brief's deliverables lives

| The brief asks for | Here |
|---|---|
| Q1: a journey map covering every journey — steps, drop-off points, what to improve, how common and how broken | [`question-1/q1-activation-plan.md`](question-1/q1-activation-plan.md) **§2** — twelve journeys, J1–J12, each with the steps, the drop-off, the fix, and 🟢/🟡/🔴 |
| Q1: a funnel with a definition and an event for each stage, and where the biggest drop is | §1 — nine stages, the `run_end` event for each, §1.1 for the biggest drop, §1.2 for the six errors that masquerade as product bugs |
| Q1: my own timed numbers for one human and one agent journey, with the screen recording | §5 — §5.2 the human journey, §5.3 the agent journey, §5.1 the 35-day agent journey. Recordings in [`question-1/evidence/recordings/`](question-1/evidence/recordings/) |
| Q1: the ranking, and the top five changes with the stage each fixes, the metric it moves, and how I would test it | §3 and §6. **Change 4 is the learning change** |
| Q1: the definition of an activated user, of a proficient user, and the one number to watch | §7 |
| Q2: one page on the target audience, with the evidence linked | [`question-2/q2-audience.md`](question-2/q2-audience.md) |
| Q2: one page showing where Kane CLI plugs into the workflow (a diagram is welcome) | [`question-2/q2-plug-in.md`](question-2/q2-plug-in.md) — §B1 is the diagram |
| Q2: the action plan, three pages at most, with the 30-day timeline and my targets | [`question-2/q2-action-plan.md`](question-2/q2-action-plan.md) |
| Q2: the blog post, the X thread, the Reddit post and the two replies | [`question-2/q2-samples.md`](question-2/q2-samples.md) — **all held as drafts** |
| Q2: *optional* — one working piece with a short recording | [`question-2/demo/aurora-shop/`](question-2/demo/aurora-shop/) + [`question-2/evidence/recordings/cursor-aurora-run.mp4`](question-2/evidence/recordings/cursor-aurora-run.mp4), 157 s, my own run |
| The brief itself | [`question-1/reference/`](question-1/reference/) and [`question-2/reference/`](question-2/reference/) — the same PDF, kept with each question so either half stands alone |

---

## The recordings

| File | Length | What it shows |
|---|---|---|
| [`question-1/evidence/recordings/human-first-run.mp4`](question-1/evidence/recordings/human-first-run.mp4) | 75.2 s | A person at a terminal. No `--agent`, no skill, no ready check. A passing run — and what the user does and does not see. |
| [`question-1/evidence/recordings/agent-first-run.mp4`](question-1/evidence/recordings/agent-first-run.mp4) | 82.6 s | The agent journey: the same objective, `--agent --name first-verdict`, the saved test synced. |
| [`question-1/evidence/recordings/agent-ready-check.mp4`](question-1/evidence/recordings/agent-ready-check.mp4) | 8.1 s | The skill's own preflight: ten sections, 4.833 s of real work. It ships inside the agent skill, where no human ever runs it. |
| [`question-1/working/recordings-0.10.0/`](question-1/working/recordings-0.10.0/) | 3 files | The same three journeys on the earlier release, 0.10.0 — the version comparison. The 0.10.0 ready check shows the update nag four times; the 0.10.14 one shows it zero times. |
| [`question-2/evidence/recordings/cursor-aurora-run.mp4`](question-2/evidence/recordings/cursor-aurora-run.mp4) | 157 s | My own Q2 run: the objective, the browser, the verdict, the order id and the total. |

Each video is rendered from the exact NDJSON the CLI emitted, replayed at the exact pace it emitted it — so a 23-second planning pause stays 23 seconds instead of collapsing. **They are faithful replays of the CLI's own event stream, not screen grabs of a live TTY.** The raw `.ndjson` is in the folder next to each video, so every claim can be checked line by line.

---

## Which tools I used, and for what

The brief says: *"Use any AI tools and coding agents you like. We expect you to. Tell us which ones you used and for what."* So:

| Tool | What I used it for |
|---|---|
| **Claude Code** | The agent in the 35-day build — it drove Kane CLI for the whole build, and every headline number in Question 1 is measured from that transcript. Also the agent I used to write these answers, to write the measurement scripts, and to build the demo deck. |
| **Cursor** | The second setup in Q2 §B3: the real `AGENTS.md` installed as a Cursor project rule (21,427 bytes, in `question-2/demo/aurora-shop/.cursor/rules/`), and the run tagged `KANE_CLI_USER_AGENT=cursor`. |
| **Kane CLI** | The product under test. 0.10.0 during the build; 0.10.14 for the headline numbers. |
| **Node.js 22.16.0 + headless Chrome (CDP)** | The screen recorder — `Page.startScreencast` → JPEG frames → mp4 — and the replay script that turns a captured event stream back into a video at its true pace. |
| **ffmpeg / ffprobe** | Assembling the mp4s and reading back their durations. |
| **Python** (`python-pptx`, `python-docx`, `pypdf`) | The demo deck, the plain-English companions, and extracting the brief's text so I could search it. |
| **PowerPoint, driven over COM** | Rendering the deck to images so I could read every slide and catch the clipping that `python-pptx` cannot see. Nine real layout defects were found that way. |
| **Web search and fetch** | The Question 2 evidence: the npm download counts, the showcase, the open issue tracker, the Verification Bench page, the competing products, and the real Reddit and Hacker News threads. |

**What no tool did:** decide a number. Every figure in Question 1 comes out of a script over my own machine, and the script is in the folder. Every figure in Question 2 either comes from my own run or is attributed in the text to where I took it from — including the ones that weaken my own argument.

**One thing to know about the measurement scripts:** they mine the build transcript and **print aggregates only**. No raw transcript content is written anywhere in this repository, deliberately.

---

## What is not in here, and why

| Left out | Why |
|---|---|
| The 324 intermediate JPEG frames the Q2 recording was rendered from (117 MB) | Build intermediates. The finished video is in `question-2/evidence/recordings/`. |
| Research scratch — scraped pages, half-written notes | Not evidence. Whatever ended up in an answer is in the answer, with its source attached. |
| The raw 322 MB build transcript | It is the source of Question 1's numbers, but it is 322 MB and the environment it was recorded in holds a live credential, so it stays on my machine. The scripts that mine it are here, and they print aggregates only. |
| The plain-English DOCX companions' build intermediates | The finished `.docx` files are in each question's `working/` folder; their build scripts sit next to them. |

Nothing in this repository is over 100 MB — the largest file is 5.9 MB (question-2/evidence/recordings/cursor-aurora-run.mp4).

---

## How to check the numbers

Every number in the answers has a file behind it, and the scripts that produced them are in the repository:

- **`question-1/evidence/measure-0.10.14.sh`** — the live measurement protocol. One clean folder per journey, one command, and a `kane-cli balance` read before and after every run. That bracket is the only way to find out what a run actually cost, and it is what produced the credit-gap finding.
- **`question-1/evidence/mine-kane.js`, `durations-kane.js`, `journey-kane.js`, `timeline-kane.js`, `stepin-kane.js`, `context-drop-kane.js`, `agent-flag-kane.js`** — mine the build transcript for invocations, verdicts, durations, error signatures, human step-ins and context compactions. Aggregates only.
- **`question-1/evidence/replay-term.mjs`** — renders a captured NDJSON session back as a screen recording at its true pace. The same script produced every video here.
- **`question-2/evidence/check-tables.mjs`** — validates that every markdown table in the answer has a consistent column count.

Requirements to re-run them: Node 22.16.0, `ffmpeg`, Git Bash on Windows, and Kane CLI 0.10.14.

---

## The honest limits

Both answers carry their own, and they are worth reading before either:

- **[`question-1/README.md`](question-1/README.md) → "Honesty notes"** — the narrative evidence was gathered on 0.10.0 and the headline numbers re-measured on 0.10.14; the human run was piped, not interactive; a 17.75-credit balance drop is unattributed and is listed rather than explained away. And **one folder in the answer is deliberately empty** — `question-1/journeys/human/first-run/` — because that is the finding, not an oversight.
- **[`question-2/README.md`](question-2/README.md) → "Honesty notes"** — the samples are drafts; I could not read Reddit in full, so the two replies need a human re-read against the live thread before they go out; the Verification Bench figures are first-party; the npm counts are a floor, not a census; the order id is from one run.
- **The Q1 appendix §8.3** lists thirteen limitations of the measurement itself, and **Q2 §A5** ("What I have to be careful about") covers the claims I am least sure of.

---

## What I would ask for

Not asked for — just stated, because a plan that cannot be executed is not a plan. It is in [`question-2/q2-action-plan.md`](question-2/q2-action-plan.md) §C6: a `--ref` on the `AGENTS.md` install path, a first-class `agents.md` target for `kane-cli install`, and the exit-code split. The first of those three is one line of code, and until it lands the campaign in Part C cannot be measured at all.

---

## The shape of the repository

```
submission/
├── README.md                        ← this file
├── question-1/
│   ├── README.md                    ← start here for Question 1
│   ├── q1-activation-plan.md        ← THE DELIVERABLE
│   ├── reference/                   ← the brief
│   ├── evidence/                    ← recordings, raw NDJSON, the scripts
│   ├── journeys/                    ← the working folder each journey ran in
│   └── working/                     ← my own files, included because the answer cites them
├── question-2/
│   ├── README.md                    ← start here for Question 2
│   ├── q2-audience.md               ← Part A
│   ├── q2-plug-in.md                ← Part B
│   ├── q2-action-plan.md            ← Part C
│   ├── q2-samples.md                ← Part C: the four pieces of copy
│   ├── reference/                   ← the brief
│   ├── demo/aurora-shop/            ← the storefront I ran the CLI against
│   ├── evidence/                    ← the raw event stream, the run's output, the recording
│   └── working/                     ← my own files
└── demo-deck/                       ← the deck I present from, with speaker notes
```

`question-1/` holds **71 files, 15.0 MB** — the answer, the evidence and the working files it cites.
`question-2/` holds **33 files, 7.4 MB** — the plan, the demo, the evidence and the working files it cites.
`demo-deck/` holds **6 files, 0.3 MB**.

**113 files, 22.7 MB in total**, and no file over 5.9 MB.

---

*Prepared for TestMu AI · GTM Engineer assignment · 7–9 December 2026.*
