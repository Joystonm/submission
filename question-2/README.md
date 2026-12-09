# Question 2 — The action plan to market Kane CLI

**Kane CLI Activation and Adoption assignment (TestMu AI, GTM Engineer role). This folder is the submission: the plan, the working piece, and the recording.**

---

## Start here

| | |
|---|---|
| **The audience page (Part A)** | [`q2-audience.md`](q2-audience.md) — the four segments, why solo builders are first, and the evidence, all linked. |
| **Where it plugs in (Part B)** | [`q2-plug-in.md`](q2-plug-in.md) — the workflow diagram, the eight fit points, the two tools set up, and what is missing. |
| **The action plan (Part C)** | [`q2-action-plan.md`](q2-action-plan.md) — the message, the 10 places, the **ambassador and creator programmes**, the path to a first run, the adoption definition, the 30-day timeline, and the seven metrics. |
| **The samples (Part C)** | [`q2-samples.md`](q2-samples.md) — the blog post, the X thread, the Reddit post, and the two replies to real threads. **All held as drafts.** |
| **The brief it answers** | [`reference/GTM Engineer Assignment.pdf`](reference/GTM%20Engineer%20Assignment.pdf) |
| **The working piece** | [`demo/aurora-shop/`](demo/aurora-shop/) — the storefront I ran Kane CLI against, plus the Cursor rule and the committed test. |
| **The recording** | [`evidence/recordings/cursor-aurora-run.mp4`](evidence/recordings/cursor-aurora-run.mp4) — 157 seconds, my own run. |

---

## Where each of the brief's five "submit" bullets lives

| The brief asks for | Here |
|---|---|
| One page on the target audience, with evidence linked | [`q2-audience.md`](q2-audience.md) |
| One page showing where Kane CLI plugs into the workflow, diagram welcome | [`q2-plug-in.md`](q2-plug-in.md) — §B1 is the diagram |
| The action plan, 3 pages at most, with the 30-day timeline and your targets | [`q2-action-plan.md`](q2-action-plan.md) |
| The blog post, the X thread, the Reddit post and the two replies | [`q2-samples.md`](q2-samples.md) |
| *Optional:* one working piece, such as a demo repo or a small script, with a short recording | [`demo/aurora-shop/`](demo/aurora-shop/) + [`evidence/recordings/cursor-aurora-run.mp4`](evidence/recordings/cursor-aurora-run.mp4) — 157 seconds, my own run |

---

## The run

This is the spine of everything. I wrote a small storefront, served it locally, and made my coding agent open it and click through the whole flow.

| | |
|---|---|
| Command | `KANE_CLI_USER_AGENT=cursor kane-cli run "Go to http://127.0.0.1:8787/ and add the Alpine Lamp to the cart, then go to checkout, enter email sam@example.com and address 1 Harbour Road Bristol, place the order, and confirm the order id and the total charged" --agent --name aurora-checkout --max-steps 12` |
| Verdict | **`passed`** · `result_code: 100` · `reason_code: success.complete` |
| One-liner | `placed an Alpine Lamp order on the store site` |
| Duration | **94.3 s** |
| What it read off the page | order id **`AUR-8312`**, total charged confirmed |
| Exit code | `0` |
| Credits | CLI reported **25.83**; the balance actually dropped **29.33** (38.0022 → 8.6705) |
| What it left behind | A committed Playwright test with live assertions (`/AUR-\d+/`, `/Total charged:\s*[^\s]+/`) |

The second setup, for Claude Code, is the skill (`kane-cli install skill` → a 39,735-byte `SKILL.md`, 24 reference documents and two preflight scripts) whose ready check ran green across all ten sections before any command. Both are documented in [`q2-plug-in.md`](q2-plug-in.md) §B3.

---

## What is in this folder

```
question-2/
├── README.md                          ← this file
├── q2-audience.md                     ← Part A
├── q2-plug-in.md                      ← Part B
├── q2-action-plan.md                  ← Part C
├── q2-samples.md                      ← Part C: the four pieces of copy
├── reference/
│   └── GTM Engineer Assignment.pdf    ← the brief
├── demo/
│   └── aurora-shop/
│       ├── index.html                 ← the storefront (no network dependencies)
│       └── .cursor/rules/kane-cli.mdc ← the real AGENTS.md, 21,427 bytes
├── evidence/
│   ├── runs/cursor-aurora.ndjson      ← the raw event stream, 30 events, unmodified
│   ├── runs/cursor-aurora.stderr.txt
│   ├── cursor-run/
│   │   ├── aurora-checkout_test.md    ← the committed test (305 bytes — see Part B §B4)
│   │   ├── aurora-checkout_test.py    ← the generated Playwright test (5,966 bytes)
│   │   ├── Result.md                  ← the run's result card
│   │   └── requirements.txt
│   ├── run-output/                    ← the run's own output folder, including the .internal trace
│   ├── recordings/
│   │   ├── cursor-aurora-run.mp4      ← 157 s, the run replayed at its true pace
│   │   ├── cursor-run.json            ← the replay config
│   │   └── logs/cursor-aurora-run.ndjson
│   ├── replay-term.mjs                ← renders an NDJSON session as a video
│   ├── make-frames-txt.mjs            ← builds the ffmpeg list from the frame timestamps
│   └── check-tables.mjs               ← validates every markdown table in the answer
└── working/                            ← my own working files
    ├── Q2-Marketing-Plan-Plain-English.docx  ← the same plan in ordinary words
    ├── build-q2-docx.py, verify-q2-docx.py    ← the scripts that build and check it
    └── README.md                        ← what is in here
```

29 files, 7.2 MB in the plan, the demo and the evidence, plus 4 files, 0.1 MB in `working/` — my own files. Nothing else: no scratch notes, no build artefacts, no intermediate frames.

---

## Four things I found that changed the plan

1. **The committed `_test.md` is a 305-byte stub — and the tool's own log says it is 15,523 bytes.** The assertions live in `output-<stem>/playwright-python-code/test.py`, which is here as [`evidence/cursor-run/aurora-checkout_test.py`](evidence/cursor-run/aurora-checkout_test.py). A reviewer who opens the committed file sees a sentence, not a test. This is the same class of defect Question 1 found independently on a different flow.
2. **The install path carries no `--ref`.** The brief's own tracking command is `npx -y @testmuai/kane-setup --ref <code>`, but the `AGENTS.md` / `curl` install path has no code in it — so every install that arrives via Cursor, Copilot or Kiro is **unattributable**. The campaign in Part C is not measurable until that is fixed, and it is one line. It is the first item in "what I would need from you".
3. **Installing the CLI does not install the skill.** `npm i -g @testmuai/kane-cli` gives you the binary; `kane-cli install skill` is a separate command. Weekly npm downloads for 1–7 December 2026: **4,726** for the CLI, **133** for the skill package, **57** for `kane-setup` — the only route that carries a `--ref`. So a developer who installs the product the documented way ends up with a working tool and an agent that has never heard of it, and the campaign would count them as a try. **Two of the three fixes in "what I would need from you" come out of this one finding.** (The 133 is a floor, not a count — `kane-cli install skill` never touches npm. See Part B §B2b.)
4. **The competition is not empty, and it is not where I first looked.** Two YC-backed products already drive your app to find bugs — [Momentic](https://news.ycombinator.com/item?id=50339913) (YC W24, "$2.67 per bug") and [Ghostship](https://news.ycombinator.com/item?id=45215032) (YC S25) — and Anthropic ships browser control natively for Claude Code. So the claim *"Kane CLI gives your agent a browser"* is not available to me. Part A §A2b works out what is left, which is **the judge, not the browser**, and Part C §C1 is rewritten around it.

## And three things I found in the open issue tracker

I read it, and I would rather say these out loud than have the interviewer find them.

- **[#239](https://github.com/LambdaTest/kane-cli/issues/239)** — *"Assert marked passed although Kane's stored value and summary contradict it"*: a confirmation screen showing *"You pay 0.5 ETH"* was judged equal to *"You pay 0.05 ETH"*, because both parsed to `0`. Open.
- **[#250](https://github.com/LambdaTest/kane-cli/issues/250)** — *"testmd: heading-only step is never executed, yet run reports passed (0 skipped)"*. Open.
- **[#247](https://github.com/LambdaTest/kane-cli/issues/247)** — *"Evidence pack HAR has no request or response bodies, but keeps bearer tokens in headers"*. Open. **This one constrains the plan**: the "attach the evidence pack to your pull request" story should not ship until it is fixed, because the sharing story is the referral story.

Two of the three are false passes, so the plan does not claim *"Kane CLI never gives a false pass."* TestMu's own bench says **0.8%**, not zero, and Part C §C1 makes the auditable claim instead — *"one verdict in 125 is wrong; here is the benchmark, here are the two open bugs, here is how to file one."*

---

## Honesty notes

- **The samples are drafts.** The brief says I may keep them as drafts, and if I post, as myself and not on behalf of TestMu AI. They are drafts. Each one carries a disclosure line, because I am applying to work at TestMu AI and a post from a job applicant about their prospective employer's product — without saying so — is the fastest way to lose the segment this plan targets.
- **I could not read Reddit in full.** Reddit blocks automated requests from my environment, so for the two replies I have the thread titles, URLs and indexed excerpts rather than the full comment trees. Both replies need a human re-read against the live thread before they go out. Everything else in the folder was read in full.
- **The Verification Bench is first-party.** The 0.8%-vs-16.8% figures are TestMu AI's own benchmark of its own product against other agents. They are published, they are the best numbers I have, and they are not independent.
- **The npm counts are a floor, not a census.** There are two skill routes, and one of them does not touch npm — `kane-cli install skill` writes straight to the three skill directories. So 133 counts only the `npx` route, and the real skill install count is 133 plus an unknown number from the in-binary installer. The CLI (4,726) and `kane-setup` (57) figures are true counts. The claim the plan rests on is the weaker one that still holds: the CLI and the attribution wrapper are the routes with volume, and the skill is the route we cannot count.
- **The order id `AUR-8312` is from one run.** The demo app randomises it, so it will differ next time.
- **The recording is a faithful replay** of the CLI's own event stream at its true pace — every line carries the timestamp it was produced at, so the 94 seconds of the run are 94 seconds in the video. It is not a screen grab of a live TTY.
- **A plain-English companion** — the same plan in ordinary words — is in `working/`, included in this repository; it is the same content, not more.

---

*Prepared for TestMu AI · GTM Engineer assignment · Question 2 · 8 December 2026.*
