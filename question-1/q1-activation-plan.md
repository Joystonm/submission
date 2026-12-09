# Question 1 — Activation and Learning
## An activation improvement plan for Kane CLI

**Author:** (candidate) · **Date:** 7–8 December 2026 · **Evidence base:** my own machine, my own runs (four on Kane CLI 0.10.0, five on the current **0.10.14**), a 322 MB transcript of a real 35-day build, and the public issue tracker

---

## 0. The short version

**The one number: FRSR — first-run success rate, per journey. The share of first runs that end in a real verdict instead of an error.** It is the only number that is downstream of every other funnel stage, it cannot be gamed by advertising or by making installs easier, and it is computable *today* from the NDJSON you already emit (§5.4).

| My measurement | Value | Where |
|---|---|---|
| Human journey, first run, live on **0.10.14** | **75.9 s wall clock · PASSED · CLI says 9.41 credits, the account was charged 16.41** | §5.2 |
| Agent journey, first run, live on **0.10.14** | **66.7 s wall clock · PASSED · CLI says 12.93 credits, the account was charged 15.00** | §5.3 |
| The two runs I got wrong first | **44.37 credits · 184 s · both FAILED** | §5.2b |
| A failed run costs | **1.9× a successful one when *you* wrote the objective wrong** — and about the same when the *platform* failed | §5.2b |
| **The cost of a run tracks work done, not outcome** | **a bad objective burns the step budget; an infra timeout aborts early** | §5.2b |
| **What the CLI says a run cost vs what you are charged** | **up to 43% under-reported on a passing run** | §5.2c, §5.3 |
| The CLI's own `duration` field | **under-reports real time by 1.7–2.1×** | §5.2, §5.3 |
| The saved test the agent leaves behind | **10 lines, 198 bytes, no assertions — it cannot fail** | §5.3b |
| Agent journey, first verdict | **9.1 days and 29 invocations** (35-day build) | §5.1 |
| **How many times I had to step in** | **6 before the first verdict · 7 before the first pass · 82 across the build** (18 of them presses of "stop") | §5.1 |
| Invocations before the first *pass* | **74**, burning 84.17 credits | §5.1 |
| Context compactions in the build | **95 in 35 days** — each one drops the skill out of the agent's context | §5.1 |
| The readiness check | **4.8 s, ten sections — and it is agent-only** | §5.3 |
| Default project name on a fresh account | **`KaneAI Generated` / `Untitled`** | §5.3 |
| Stale `default_url` in settings | **`http://localhost:5174`**, months after that project died | §5.3 |
| Coverage on a first run | **`skipped` — `not_assurance_project`** | §5.2 |

**Recordings:** `evidence/recordings/human-first-run.mp4` · `agent-ready-check.mp4` · `agent-first-run.mp4` — all three rendered from the **0.10.14** runs, at the pace the CLI actually produced them. (A video may sit a second or two off the measured wall clock: the replay is built from the events' own timestamps, not from a stopwatch. The stopwatch number is the one in the table.) The earlier 0.10.0 versions of the same three are kept alongside as `*-0.10.0.mp4` so the difference is visible.

---

Kane CLI's first run is not the hard part. The hard part is everything around it, and almost none of the onboarding apparatus reaches the humans who need it most.

Three findings drove everything below:

1. **The entire onboarding story is agent-only.** The ready check, the tour, the three setup questions — all of it lives in the skill that ships to *coding agents*. A person at a terminal gets `kane-cli --help` and a set of 25 commands, and no "is this thing actually ready for me?" moment. There is a `kane-cli doctor` — it is simply not on the list. It is absent from `--help`; it is a *mobile tooling* doctor rather than a readiness check; and on Windows it will not run at all: `error: mobile runs are supported on macOS (Apple Silicon) only — detected win32/x64.` — empty stdout, exit code 2. I confirmed all of this on the current release (0.10.14) as well as on 0.10.0. The good readiness check does exist: it is `scripts/preflight.sh`, inside the agent skill, where no human will ever run it.

2. **The first verdict is expensive, can be fatal, and its price is wrong.** My very first Kane CLI run in the transcript cost **74.2 credits and failed**. Ten runs later the balance was **−4.8781**, and the run that exhausted it produced `{"error":"insufficient credits"}` — a 15-second "failure" that looked exactly like a product bug. The credit cost of a run is never stated anywhere on the path to a first run — and when the CLI *does* state it, it is wrong: on my 0.10.14 human run it reported **9.41** credits while the account fell **16.41**.

3. **The agent path is good but arrives late.** On my machine the agent's first `kane-cli --version` was on 4 November. The **first ready check did not run until 13 November — 9.1 days later** — and the first passing verdict came 9.5 days after first contact, across **74 invocations**. The gap was not ignorance of the product; it was that nothing told the agent (or me) what to do next. Worse, **the human had to step in 6 times before the tool produced a single verdict** — and the skill, correctly installed on day one, was not loaded into the agent's context until day nine, and only because a human pushed for it (§5.1).

**The one number I would have the team watch: FRSR — first-run success rate, measured per journey.** Not installs, not signups. The share of first runs that end in a real verdict instead of an error. Everything else in the funnel is upstream of that number, and today nobody can compute it, because the failure modes (credits exhausted, auth expired, screenshot timeout, usage error) collapse into the same `status` field.

**A note on what changed while I was measuring.** I started on 0.10.0 and finished on **0.10.14** (the current release), and I re-ran everything that mattered. Some of what I found has already been fixed — the update nag on every invocation is gone, and 0.10.13/0.10.14 added first-class `reason_code` values (`infra_error.screenshot_failed`, `success.complete`) and failure explanations. **Every finding below is stated against 0.10.14, and where 0.10.0 and 0.10.14 differ I say so.** The findings that survive the upgrade are the ones worth acting on.

---

## 1. The funnel

Nine stages, as specified in the brief. For each: what I define it as, the event I would log, and where I think the drop is worst. All event names are my proposal.

| # | Stage | Term | Definition (mine) | Event to log | Worst drop? |
|---|---|---|---|---|---|
| 1 | Registered for Kane CLI | Signup | Account exists in the KaneAI/TestMu org; CLI not yet installed | `kane_signup_completed` `{source, ref, has_kaneai_account, account_age}` | — (entry) |
| 2 | CLI on the machine | TTI | `kane-cli --version` exits 0 on the target host | `kane_cli_installed` `{method: npm\|brew\|script\|npx\|agent, os, node, ref, version, install_ms}` | **Yes — 12% of installs happen 4+ times** |
| 3 | Signed in | TTA | `kane-cli whoami` shows a valid token | `kane_auth_succeeded` `{method: oauth\|basic, profile, had_account, seconds_since_install}` | Yes — OAuth needs a human browser hop |
| 4 | Agent ready | Skill install rate | The Kane CLI skill is present for the host the person actually uses | `kane_skill_installed` `{host: claude-code\|codex\|gemini\|cursor\|copilot\|none, skill_version}` | **Yes — humans never install it; there is nothing for them to install** |
| 5 | First run started | TTFR | A run is launched (human or agent) | `kane_run_started` `{driver: human\|agent, target: playground\|public\|localhost\|mobile, url, max_steps}` | Yes — 12 starts before the first verdict in my own transcript |
| 6 | First verdict | FTR | A pass **or fail** appears on screen — the activation event | `kane_verdict` `{status: passed\|failed\|error, duration_s, credits, steps, reason_code}` | — (activation event) |
| 7 | First try worked | FRSR | The first verdict is a verdict, not an error | `kane_first_try_ok` `{reason_code: success.complete\|insufficient_credits\|auth.*\|timeout\|usage.*\|infra_error.*\|stuck.*}` | **Yes — the worst drop, and currently unmeasurable** |
| 8 | Came back | D1 / D7 return | Any Kane CLI command on a later calendar day | `kane_session_started` `{day_index, driver}` | Yes — token expiry at day 9 breaks the streak |
| 9 | Habit | Saved test rate / CI run rate | A test was saved and re-run, or a run happened from a pipeline | `kane_test_saved` `{first: bool}`, `kane_test_replayed`, `kane_ci_run` | Yes — the jump from "curious" to "kept" |

### 1.1 Where the biggest drop is, and why

**Stage 2 → 3 (install → auth) is the hardest wall, and it is a people problem.** `kane-cli login --oauth` opens a browser. On a headless box, over SSH, or in a container, there is no browser, and the documented fallback is to *ask the person to go run it themselves*. For a builder running in a cloud dev environment or a Docker container — the exact segment that ships fast with agents — activation ends at a browser window they cannot open.

**Stage 3 → 4 is where most users simply are not in the product at all.** The skill install rate is not low; it is *undefined for humans*. Nothing in the human path offers a skill, because for a human a skill is the wrong abstraction. That means the "agent ready" stage needs a human equivalent that does not exist yet. `kane-cli doctor` exists — but it is **not listed in `--help`**, it is a *mobile tooling* doctor rather than a readiness check, and on Windows it exits 2 with `error: mobile runs are supported on macOS (Apple Silicon) only` and prints nothing at all. A human on Windows cannot find it and cannot run it. The right answer is one command that answers "am I ready?" in one line, on the platform the user is actually on.

**Stage 5 → 6 → 7 is where the product loses people, and it is the stage I can prove.** In my own transcript the first run failed at 209.4 s having burned 74.2 credits. Nine days later the same run shape failed again because the balance was negative. Between the first contact and the first pass, 84.2 credits were gone and 74 CLI invocations had happened. **A user who signs up, installs, signs in, and gets unlucky with a long or failing objective can burn their entire free allowance without ever seeing a verdict.**

**And on 0.10.14 the same trap is still there, in a new shape.** Two of my five runs on the current release failed with the *same* infrastructure error I hit three-plus times in November: `reason_code: "infra_error.screenshot_failed"` — *"the automation platform waited 60 seconds for a screenshot and then timed out"*. The page had loaded. The books were on screen. The failure was in the platform's own screenshot step. From the user's seat that is a red FAIL that costs credits and teaches nothing. The CLI's diagnosis was excellent (`family: "environment_issue"`, `category: "platform_failure"`, `agent_fault_assessment` clearing the agent of fault, `suggestion: "Do not treat this as a books-page defect"`), and it still arrived 80 seconds later, at the end of a failed run, after the credits were gone.

### 1.2 The six errors that masquerade as product bugs

Every one of these produced a `status: "failed"` verdict — in my transcript and in my live runs — and every one is actually a distinct, fixable activation failure:

| Error as seen | What it really is | Evidence |
|---|---|---|
| `status: "failed"`, `reason: "Credits exhausted"` | Billing wall. A 15 s run that burned credits and told you nothing about your app | transcript 14 Nov 17:08 |
| `status: "failed"`, "screenshot process remained unfinished… exceeded its time limit" | Infra timeout in the agent's own screenshot step — **the app was fine** | transcript 14–15 Nov |
| `status: "failed"`, `reason_code: "infra_error.screenshot_failed"`, result_code 510 | **The same infra timeout, now with a first-class error code.** The page loaded; the platform's screenshot step did not | live runs, 0.10.14 |
| `status: "failed"`, `stuck.ap_stuck`, result_code 330 | **Your objective was wrong, not your app.** The page had no search box. The CLI knew this and said so | live run B, 0.10.0 |
| Exit 2, "unknown flag" / "a prompt asking for an explicit mode" | `--agent` vs `--mode agent` — the user's flag, not a broken install | docs audit finding 3 |
| Exit 3 | A *pause* for the assurance commands, a *timeout* for `run`/`testmd`/`testrun` | docs audit finding 4 |

**0.10.14 has fixed half of this.** The current release emits `reason_code` and `result_code` on `run_end` — `success.complete`, `infra_error.screenshot_failed`, `stuck.ap_stuck` — and writes a plain-English `one_liner` that names the cause and says whose fault it is. That is exactly the `error_code` field I would have asked for, and it shipped two weeks before this assignment was set. **The remaining problem is that nothing is built on top of it.** There is no `verdict` event, no per-error funnel, no dashboard, and the human terminal view still does not surface it.

None of these are distinguishable in a funnel built on `status` alone, and — this is the part that matters — **the product already knows the difference.** Live run B carried a full structured diagnosis (`family: "automation_bug"`, `bug_title: "Test assumes unavailable catalog search controls"`, `agent_fault_assessment` explicitly clearing the agent of fault). The information exists. It is simply not in the field a funnel is built on.

**So the ask is smaller than I thought: not a new taxonomy, but a funnel built on the `reason_code` you already emit.** And §5.4 shows you can compute a version of it today, for free, from `one_liner`.

---

## 2. Journey map (Part A)

I grouped the brief's six axes into **twelve named journeys**. The axes multiply to over ten thousand combinations; what actually matters is the *shape* of the path and where it breaks. Frequency and brokenness are my estimates from the evidence below, and I say which evidence backs each one.

**Legend** — 🟢 works today · 🟡 works but with friction · 🔴 broken

---

### J1 — Docs → npm → person at a terminal
*The canonical path in the quickstart. Also the least supported.*

| | |
|---|---|
| **Steps** | Read quickstart → `npm install -g @testmuai/kane-cli` → `kane-cli login --oauth` (browser) → `kane-cli run "<objective>" --url <url>` → read verdict |
| **Breaks** | (a) No readiness check the human can find — `kane-cli doctor` exists but is **not listed in `--help`**, and on Windows it exits 2 with `error: mobile runs are supported on macOS (Apple Silicon) only` and prints nothing, so a human on Windows cannot find it *or* run it. (b) `login --oauth` needs a browser; no fallback is documented on the page itself. (c) **On 0.10.0 the run then printed the human result table and waited for `q` or Esc — the process never exited on its own.** (My 0.10.14 runs were piped, so the interactive card was skipped and the process did exit; I could not test a real TTY in this environment, so I cannot tell you whether this is still true on the current release.) (d) No credit warning, and the credit number the CLI does report is wrong by up to 43% (§5.2c). (e) The one command in the CLI's own `--help` example, `kane-cli run "Search for a laptop"`, names **no URL and no target** — the most-repeated command in the product's help has no starting point. |
| **Improve** | 1. **Make `kane-cli doctor` real for humans**: list it in `--help`, make it run on desktop and on Windows, and give it the contents of the agent skill's ready check (auth, credits, Chrome, target reachability, skill installed for *my* agent). One command, human-readable, exit 0/1. 2. Make the terminal view **exit on its own** after the verdict, or print one line telling you to press `q`. 3. Put the *actual* credit cost of the run and the current balance on the verdict itself. 4. Give the `--help` example a real URL. 5. Warn when credits are low *before* the run, not after. |
| **How common** | Very common — the quickstart is the path most people copy. |
| **How broken** | 🔴 **Broken at the last step** — on the version I could measure it. The run works; the *process* doesn't exit. Every person hits this once and many will read it as a crash. **Caveat:** this was observed on 0.10.0; my 0.10.14 runs were piped, so the interactive path was not exercised and I cannot confirm the current behaviour either way. It is the cheapest thing on this list to re-test — one command at a real TTY. |

---

### J2 — Product page → signup → install → first run
*The path for someone who arrives with intent and no code.*

| | |
|---|---|
| **Steps** | Land on product page → create account → land on "install" → copy command → paste → sign in → run |
| **Breaks** | The signup and the install are separated by a page that has to teach an auth model (KaneAI org? personal? project? folder?) before it teaches the CLI. The default project auto-created for a new account was, in my account, literally named **"KaneAI Generated"** with a folder named **"Untitled"** — visible in the ready card on every single run. A brand-new user is told their results live in a project with a placeholder name. Also: `login --oauth` after signup is a *second* auth step, and the docs never say the signup already authenticated you. |
| **Improve** | 1. After signup, land directly on a **"your first run"** page with one copy-paste command and a target already chosen. 2. Name the default project after the user, not "KaneAI Generated"/"Untitled". 3. Make signup issue the CLI token so `login --oauth` is not needed twice — or say plainly that it is. 4. Put the ref code from `kane-setup --ref <code>` into the signup so the install is attributable. |
| **How common** | Common for non-technical evaluators; very common for a GTM motion that drives traffic to the product page. |
| **How broken** | 🟡 Works, but the first 60 seconds are confusing and the "where do my results live?" answer is a placeholder. |

---

### J3 — GitHub repo → clone → install → run
*For the developer who went straight to the source.*

| | |
|---|---|
| **Steps** | Find `LambdaTest/kane-cli` → read README → clone → find the install command → `npm i -g` → run |
| **Breaks** | The README is a *developer* README; the README of a project and the quickstart of a product are different documents, and only one of them is linked from the other. A visitor who lands on GitHub first never sees the tour, the three questions, or the credit model. The repo also hosts the user guide under `docs/user-guide/`, which the skill links to but the README does not surface prominently. **The public issue tracker is also where the evidence in this document comes from** — and it confirms that none of these are personal quirks. `github.com/LambdaTest/kane-cli` (Apache-2.0) had **91 open issues and 11 PRs** when I looked. Among them, verbatim: **#74 (open)** *"Credits/time are consumed before the failure"*; **#174 (open)** the CLI *"prompts the user for missing information… before finally surfacing the insufficient-credits error"*; **#29 (closed)** *"The browser never opens… No URL is shown, no actionable error message"*; **#24 (closed)** under pnpm *"the CLI exits silently with status 2 and produces no stdout/stderr"*; **#242 (open)** concurrent runs *"cross-contaminate evidence, both report passed"*; **#117/#152/#153 (fixed in 0.8.17)** Windows `install skill` tar failures. **Every one of those is a line in this document, reported by a stranger three months before I found it.** |
| **Improve** | Make the README's first screen the *user's* quickstart, and put a one-line "using the CLI? start here → docs/user-guide/running-tests.md" above the contributor instructions. Then treat the issue tracker as a funnel: every one of those titles is a `reason_code` that a first-run dashboard should be counting. |
| **How common** | Very common for this audience — they read source before they read marketing. It is also where the volume of real complaints is visible, which makes it the cheapest source of activation evidence the company has. |
| **How broken** | 🟡 Discoverable, but the two audiences are served by one document each and neither routes to the other. |

---

### J4 — npm page → `npx -y @testmuai/kane-setup --ref <code>`
*The one-command path, and the only one with attribution built in.*

| | |
|---|---|
| **Steps** | `npm view @testmuai/kane-cli` → copy the npx one-liner → it installs, signs in, and prints the first command |
| **Breaks** | The `--ref` code is the only attribution mechanism the product has, and it is opt-in: nothing tells a user that a ref code exists, and the marketing path (a post on X, a reply on Reddit) has to hand-write it. If a user drops the `--ref`, that install is **unattributable forever** — you cannot recover the source later. Meanwhile `npx -y` runs a package with no version pin, so the "one command" is also the least reproducible one. |
| **Improve** | 1. Emit a ref code in *every* landing URL and in the copy-paste block itself, so attribution is the default, not an opt-in. 2. Pin the version in the documented one-liner (`@testmuai/kane-setup@latest` is fine, but make the resolved version visible in the output). 3. Have `kane-setup` print, on completion, the exact command for the next step *and* the balance left — the one moment a user is guaranteed to be paying attention. |
| **How common** | Rarely used today; it should be the *most* used path, because it is the only one that closes the attribution loop. |
| **How broken** | 🟡 Works, but it is the path that makes the whole GTM funnel measurable and almost nobody uses it. |

---

### J5 — Skill directory / agent marketplace → skill install → agent drives
*The path that serves the "coding agent with the Kane CLI skill" user.*

| | |
|---|---|
| **Steps** | Discover the skill in a directory → install → restart the agent → ask for a test → the agent reads `SKILL.md`, runs preflight, launches the run, presents a card |
| **Breaks** | The skill is **large** (39 KB of `SKILL.md` plus 24 reference files). The agent has to load it correctly to behave correctly, and its own reference says the order "never changes: ready check → launch line → the run → result card." In my transcript, the first ready check came **9.1 days** after the first CLI command — the skill was installed on day one (`kane-cli install skill`, twice) but the preflight did not run until day ten. Separately: `kane-cli install skill` writes the skill for Claude Code, Codex CLI *and* Gemini CLI at once, but **there is no equivalent install for Cursor or Copilot** — those need a hand-written `agents.md`. |
| **Improve** | 1. Ship `agents.md` as a first-class, `kane-cli install`-able target for Cursor and Copilot, not a doc you copy by hand. 2. Move the ready check from "the agent remembers to do it" to "the agent cannot skip it" — e.g. `kane-cli run` itself refuses, with a one-line fix, when not signed in or out of credits. 3. Compress `SKILL.md` to a decision layer and keep the references out-of-band. |
| **How common** | The fastest-growing segment, and the one the assignment calls out. |
| **How broken** | 🟡 Works, but it depends on the agent doing the right thing unprompted, and on the agent being *installed at all* — a human on the same machine may have Claude Code with no Kane skill and never know it exists. |

---

### J6 — "My coding agent mentioned Kane CLI" → agent installs and drives
*The highest-intent, lowest-friction entry point, and the one nobody designed for.*

| | |
|---|---|
| **Steps** | User asks their agent "can you test this?" → the agent searches, finds Kane CLI → installs it → installs the skill → runs it |
| **Breaks** | This is the **agent-without-the-skill** journey, and it is the least supported path in the product. Without `SKILL.md` the agent has to discover the flag conventions, the NDJSON protocol, the `--agent` vs `--mode agent` split, the stdin redirect, the exit codes, and the preflight — all from `--help`. The odds it gets all of that right unsupervised are low. In my own transcript the agent needed **11 preflight runs** across the project and hand-rolled an NDJSON parser (`scripts/verify.mjs`, then a fix for it reading "into a fixed buffer, so a long browser run could be cut off before it finished"). |
| **Improve** | 1. `kane-cli` should self-describe to an agent: a machine-readable `kane-cli manifest --json` that names every command, its flags, its output mode and its exit codes. That single file removes the whole class of "the agent guessed the flag" failures. 2. Make `kane-cli install skill` idempotent and obvious when the host has no skill support, and point it at `agents.md` for Cursor/Copilot. 3. Ship the canonical one-command agent invocation in the README's first screen. |
| **How common** | Very common, and rising — it is how this audience discovers tools. |
| **How broken** | 🔴 **The most broken journey in the product**, and it is the one the assignment's audience uses most. |

---

### J7 — Teammate's repo has a `.testmuai/` folder → clone → run their test
*Where teams and open source meet.*

| | |
|---|---|
| **Steps** | Clone a repo containing `.testmuai/tests/*_test.md` → install the CLI → run the saved test → see a verdict |
| **Breaks** | The saved-test format is rich — an `assurance:` block, acceptance criteria, step-by-step plain English — and **the pack layout is not documented**, so pulling one failing step's screenshot out of an evidence pack took a guess. A new contributor must learn: the test file format, the `testmd run` vs `testrun run` distinction, the stdin redirect, the exit codes, and where the evidence lands. And a designed test fails for a reason that has nothing to do with the code when the UI is renamed — nothing warns you. |
| **Improve** | 1. Document the evidence pack layout in the same place as the "why trust this" claim. 2. Give `kane-cli testmd run` a `--explain` that prints what it is about to do, in one screen, before it spends credits. 3. State the rule for a criterion that has become false, and give the `maintain reconcile` command the prominence the exit-code table gets. |
| **How common** | Common in exactly the teams that would make Kane CLI sticky. |
| **How broken** | 🟡 Works for someone who reads the reference docs; opaque to a contributor who just cloned a repo. |

---

### J8 — KaneAI dashboard → "use it from your terminal"
*The user who already has a KaneAI account and a project full of history.*

| | |
|---|---|
| **Steps** | Open the dashboard → see a project → look for the CLI → install → sign in → pick the same project |
| **Breaks** | **Project and folder identity is the hard part.** The CLI auto-selects a project and folder and, in my account, chose `KaneAI Generated` / `Untitled`. My settings still carry `default_url: http://localhost:5174` — a stale URL from a project I deleted weeks earlier, still sitting in the config, ready to send a first run to a port where nothing listens. The CLI and the dashboard have different vocabularies for the same objects and the mapping is never stated on either side. |
| **Improve** | 1. `kane-cli config show` should flag a `default_url` that is not currently listening, and offer to clear it. 2. The dashboard should print the exact `kane-cli` command that points the CLI at the project you are looking at, with the ids filled in. 3. Never auto-create a project named "Untitled" — require one word, or name it from the signup. |
| **How common** | Common, and it is the audience most likely to pay. |
| **How broken** | 🟡 Functionally fine, identity-wise confusing. Two orgs, two sets of ids, no printed bridge. |

---

### J9 — Social post / blog / Reddit reply → quickstart
*The GTM path, and the one the second question is really about.*

| | |
|---|---|
| **Steps** | See a post → click a link → land somewhere → copy a command → install → run → get a verdict |
| **Breaks** | Every link needs to land on a page whose *only* job is to produce one verdict. Today the destination is a product page that also has to explain a pricing model, a product family, a dashboard and a signup form. Attribution dies here too: unless the reader copies the exact `--ref` code, the install is invisible to the funnel — and the reader has no way to know the code exists. |
| **Improve** | 1. One landing page per post that contains: the hook, the ref code **pre-filled in the command**, the one command, and the expected first verdict. 2. Every command on that page carries `--ref`. 3. The landing page ends with the balance, so the reader can see the price of the thing they are about to try. |
| **How common** | The highest-volume entry point for a GTM motion. |
| **How broken** | 🔴 **Broken for attribution**, which means the GTM engine cannot be measured. |

---

### J10 — Hackathon / skills directory → build something → submit
*The path with a deadline attached, and therefore the path with the most patience for setup pain.*

| | |
|---|---|
| **Steps** | See the hackathon → install the CLI + skill → read the docs → build → produce runs → submit a demo + posts |
| **Breaks** | Everything in J1–J9, plus a **deadline**. My own hackathon entry hit the credit wall on the last mile: the flows could not be re-run against the current build because the balance was at −4.8781, so the verification ledger described the build of the day rather than today's code. **A credit wall does not stop a demo; it stops the demo from being current.** |
| **Improve** | 1. A **starter credit grant** on signup, sized against the measured cost of a first suite: one designed suite of ~7 flows cost ~84 credits to first-pass in my project. 2. A `kane-cli replay` path that re-verifies from sealed evidence with **no AI cost** — the product already records replays, and using them to re-verify a commit is the cheapest possible answer to "is this still true?". 3. A credits-exhaustion banner in the ready check that says exactly how many credits each remaining flow needs. |
| **How common** | Small in volume, high in advocacy value — hackathon entrants become the organic mentions. |
| **How broken** | 🔴 **Broken by the billing model at exactly the wrong moment.** |

---

### J11 — CI / cloud dev environment / container
*Where "no browser, no display, no human" is the default.*

| | |
|---|---|
| **Steps** | Get the CLI into CI → sign in **without a browser** → run → gate the pipeline |
| **Breaks** | `login --oauth` opens a browser. The documented fallback is "ask the person to run `kane-cli login` in their own terminal". In CI that means exporting a token by hand, and the docs do not name the non-interactive path prominently. `--headless` is the only hint that CI is expected. And exit code 3 means *two* different things (see J1), so a pipeline that treats it as a failure retries a paused run and spends credits re-running something that already succeeded — **silently**. |
| **Improve** | 1. Document and stabilise one non-interactive auth path (`--access-key` / token env var) as a first-class, CI-documented route. 2. **Split the exit codes.** `3` should be pause, and timeout should be its own code. 3. Print the exit-code table in `kane-cli --help`, not only in a reference doc — the person who needs it is the one writing a pipeline, not the one reading the reference. 4. Add a `kane-cli ci init` that writes a working workflow. |
| **How common** | The destination for every team that adopts, and the hardest to get to. |
| **How broken** | 🔴 **Broken for CI**, because of auth and the overloaded exit code. |

---

### J12 — Mobile app target (emulator, simulator, cloud device)
*Named in the brief, and a different product.*

| | |
|---|---|
| **Steps** | Install → `kane-cli devices` → pick a device → run against an app build → get a verdict |
| **Breaks** | Requires `kane-cli apps` (an uploaded build), device tooling that only exists on Apple Silicon macOS for local simulators, or the cloud grid. The preflight has separate `## mobile` and `## grid` sections that are **only printed when a flag is passed** — so a user who tries a mobile target without knowing to pass `--mobile emulator` gets no diagnostic at all. `kane-cli plugin doctor` on my machine reports `plugin 'remote-execution' is not installed` at **error** level, for a plugin nobody asked for. **And the one command a user would reach for is a mobile command:** `kane-cli doctor` is not listed in `--help`, and on Windows it exits 2 with `error: mobile runs are supported on macOS (Apple Silicon) only — detected win32/x64.` So both the mobile user on Windows and the *desktop* user on Windows get the same mobile answer, and neither gets a readiness check. |
| **Improve** | 1. When a run's objective or environment implies mobile, run the mobile preflight **automatically**. 2. `plugin doctor` should not report an error for a plugin that is not required for the requested mode. 3. Put the cloud-device path in the ready card so the user knows the local requirement is optional. |
| **How common** | Narrower, but high-value for mobile shops. |
| **How broken** | 🟡 Works, but the diagnostics only appear if you already know the flags. |

---

## 3. Ranking — the three to fix first

| Rank | Journey | Why it beats the others |
|---|---|---|
| **1** | **J6 — agent without the skill** | It is the entry point this audience uses *by default*, it is the least supported path in the product, and it is the path with the largest downstream multiplier: every fix here also improves J5, J7, J9 and J11, because they all terminate in an agent driving the CLI. One machine-readable manifest fixes the flag-guessing class of failure across all of them. |
| **2** | **J11 — CI / cloud / container** | It is where adoption actually lives (a team, not a person), it is currently blocked by two concrete defects — browser-only auth and an exit code that means two things — and both are small, well-specified fixes with an obvious metric. It also gates J10 and the CI-run-rate half of "habit". |
| **3** | **J1 — the human quickstart** | It is the path the product's own help and README teach, so it is the path most new users take, and on the version I could measure it, it is broken at the last step in a way every single person hits: the process does not exit on its own. Fixing it is a day of work and it is the difference between a first run that feels like a tool and a first run that feels like a crash. |

**Runner-up: J9** — because it is not a product bug but a *measurement* bug, and until attribution works, nobody can tell whether any of the above fixes actually moved adoption.

---

## 4. Part B — the learning curve

### 4.1 What a user has to learn, in the order they actually learn it

| # | What must be learned | Where it is learned today | Gap |
|---|---|---|---|
| 1 | That Kane CLI exists and does their job | Product page, docs, README, a social post, or their agent mentioning it | The entry point varies; the *promise* is not stated the same way in any two places |
| 2 | That a run needs a reachable URL — and that `localhost` is not reachable from the cloud | Nowhere. You find out when the run returns an empty page | **Severe.** The single most common first-run error, and it is a *paying* error |
| 3 | How to write an objective the agent can execute | **Nowhere for humans.** The skill teaches it to agents | **Severe.** The objective language *is* the product's interface and it is undocumented for the person at the terminal |
| 4 | How to read a verdict and its evidence | The CLI's result card — genuinely good. The **evidence pack layout is not documented** | Partial: the card teaches the verdict, nothing teaches the pack |
| 5 | That a run costs credits, and roughly how many | Nowhere, until the balance goes negative — and the one figure the CLI does emit (`credits_consumed`) under-reports the real charge by up to 43% on a passing run | **Severe.** A wall you hit, not a price you see — and when you do see one, it is wrong |
| 6 | That the run wrote a test file, and what to do with it | The skill's first-payoff card prints "📁 Evidence auto-started" and "🔗 Test case + saved to project/folder" — **agent mode only** | Severe for humans — my human run wrote no `_test.md` at all (`persist: false`) |
| 7 | The maintenance loop: change the app → the test catches it | `maintain reconcile`, in a reference doc | **The saved test cannot fail.** The generated extraction carries `expected_value: ''` — it re-reads the page and reports whatever it finds, with nothing to compare against. The loop is a footnote, and the tripwire is not built |
| 8 | Running it in CI | `docs/user-guide/test-manager-integration.md` | Exists, but the exit codes make the CI path dangerous (exit 3 means two things) |
| 9 | Designing a whole suite | `docs/user-guide/assurance/overview.md` | Fine for those who go looking; nothing points them there after the first run — and **coverage is skipped entirely on a first run** (`not_assurance_project`) |

### 4.2 The three real gaps

**Gap 1 — the objective language is undocumented.** "Search for the word 'light' using the search box" is the entire interface. How specific must it be? How long? What happens if the page is slow, or if the search box is an `<input>` with a JS handler, or if the word appears in the footer? A user who writes a vague objective gets a vague verdict and a bill, and there is no tutorial for improving the prompt. **This is the highest-value documentation that does not exist**, because it sits directly on the metric: a bad objective burns steps, and steps burn credits.

**Gap 2 — the cost model is invisible.** Every service call bills: context extract, test design, and *each* browser run. My first run cost 74.2 credits and failed; my second cost 9.95 and passed. A user cannot predict their bill, cannot budget it, and cannot tell whether the tool is cheap or expensive — only whether they still have money. For a GTM motion this is the difference between "the free tier let me try it" and "I have no idea what this will cost me, so I won't."

**Gap 3 — the maintenance loop is not taught.** The first run proves the tool works. The *second* value — "I changed the UI and the saved test caught it" — is where retention lives, and it requires a concept (a saved test as a tripwire) plus a workflow (`maintain reconcile`). Today that workflow lives in a reference document, and the person who needs it is someone whose test just broke and who is deciding whether to fix the test or the app.

### 4.3 The proposed learning path

**One path, two audiences.** The agent's skill already *is* a learning path — it just isn't published as one, and the human has no equivalent. The stages below should exist in both forms: as skill sections for agents, and as a `kane-cli learn` / guided-first-run flow for people. **Each stage ends with a checkpoint the user can see pass.** No stage is allowed to be "read the docs."

| Stage | Time | What the user does | Checkpoint (must be visible) |
|---|---|---|---|
| **0 · Ready** | 2 min | A `kane-cli doctor` that is **listed in `--help`, runs on the user's platform, and answers everything**: signed in? credits left? Chrome present? target reachable? skill installed for *my* agent? | A green/red readiness card, exit 0 |
| **1 · One run** | 5 min | Run one objective against a target *they* choose. The CLI narrates the verdict in plain language and shows the evidence. | **A verdict on screen** (pass *or* fail) — the activation event |
| **2 · One saved test, deliberately broken** | 10 min | The CLI saves `_test.md` **with the values it just observed written in as expectations**. The user changes the app (or is shown a staged break), re-runs, and watches the saved test fail where it should. | **A saved test that failed for the right reason** — the tripwire moment |
| **3 · A suite** | 30 min | `context ingest` → `context extract` → `context review` → `design tests` → `testmd` → `cover` | **Coverage vs acceptance criteria**, not just a pass/fail count |
| **4 · A habit** | 30 min | Wire the saved suite into CI. | **A CI run rate > 0** and a green pipeline |

Stage 2 is the one that is missing and it is the one that decides retention. Nobody stays with a testing tool that only tells you things are fine; they stay with one that catches something. Today the tripwire is delivered *incidentally* — if you happen to read `maintain reconcile` — instead of as the second beat of the first session.

### 4.4 Person vs agent — the same path, two different failures

| | **Person at a terminal** | **Agent (with the skill)** | **Agent (without the skill)** |
|---|---|---|---|
| Learns by | reading the terminal output | reading `SKILL.md` (39 KB + 24 refs) | guessing from `--help` |
| The bottleneck | not knowing a run costs credits; not knowing what a good objective is | not knowing when to **ask the human** (login, credentials) | guessing flags: `--agent` vs `--mode agent`, stdin redirect, exit codes |
| Fails at | the first run's output being unfamiliar | retrying a failure instead of escalating, burning credits | producing a command that exits 2 on a flag |
| The fix | a `kane-cli doctor` a human can find and run, a priced example objective, a tour that names the cost | a hard preflight gate that *blocks* the run rather than advising | `kane-cli manifest --json` — the CLI describes itself to the agent |

The third column is the one the assignment's audience lives in, and it is the only journey in this document with **no** onboarding at all.

### 4.5 The stall point

The brief asks where people stop. In my data there are two distinct stalls, and they are at opposite ends of the funnel:

- **The agent stalls at the first non-pass.** In my own transcript: 12 CLI invocations before the first verdict, **74 before the first pass**, 8.57 hours from the first ready check to the first pass. The agent kept re-running with variations instead of escalating to the human. That is exactly what a skill with a "if it fails, try a different objective" section and *no* "if it fails twice, stop and ask" section produces. **The missing rule is an escalation rule, and it is a learning-curve fix, not a prompt-engineering fix.**

- **The human stalls at the first failure they cannot interpret.** The CLI's failure card is good — it says *why* it failed. But a first-time user sees a failed assertion on a page they have never seen, at 60 seconds of wall clock, with no bill shown. Their rational next move is to try again, with a different objective, and to spend more credits. **So the two stalls have the same shape: the failure is unexplained enough that retrying feels like the cheapest next step — and retrying is exactly what the credit model punishes.**

That is the single most important sentence in this document: **retry is the default response to an unexplained failure, and the product prices retries.** Every fix below should make a failure legible enough that retrying is a decision rather than a reflex.

---

## 5. My own timed numbers

Everything below is measured on this machine, by me, from my own runs. No estimates, no benchmarks from a vendor.

### 5.1 The agent journey — 35 days, real

Source: a 322 MB / 40,221-line Claude Code transcript, 15 Oct – 19 Nov 2026, 201 user turns, **162–176 Kane CLI invocations**. Durations are true wall clock, measured from each tool-call's start timestamp to its result timestamp.

| Milestone | Clock | From t0 | Invasions |
|---|---|---|---|
| **t0** — first `kane-cli` command on the machine | 4 Nov 2026 | — | 1 |
| First ready check (the skill's preflight) | 13 Nov 2026 | **9.1 days** | 29 |
| **t2** — first verdict of any kind | 13 Nov 2026 | **9.1 days** | 29 |
| **t3** — first **passing** verdict | 13 Nov 2026 | **9.5 days** | **74** |
| t1 → t3 (ready check to first pass) | | **8.57 hours** | |

**The first verdict was a failure.** It ran 209.4 s and consumed **74.22 credits** — a failed run that cost 7.5× what a successful one cost (9.95). Credits burned before the first pass: **84.17**, across two measured runs.

#### How many times the human had to step in

The brief asks for this explicitly — *"report the same numbers for the agent, plus how many times you had to step in"* — so here it is, measured rather than estimated.

Over the 35-day build I wrote **157 human turns** into the agent session. Sixteen were pure acknowledgements ("continue", "ok", "go on") — turn-taking noise, not interventions. Another **110** were harness injections (task-notification blocks, compaction summaries) rather than anything a human typed. That leaves **141 genuine human turns, of which 82 fall inside the Kane CLI journey** (first `kane-cli` command on 4 Nov → last event on 19 Nov).

**Before the first verdict: 6 step-ins.** That is the number that matters — the number of times a human had to reach in before the tool produced a single verdict of any kind.

| # | When | What the human did |
|---|---|---|
| 1 | 4 Nov 08:42 | Interrupted the agent mid-tool-call and took it back |
| 2 | 4 Nov 14:52 | Interrupted again |
| 3 | 4 Nov 14:53 | Asked why the agent was taking so long |
| 4 | 4 Nov 17:59 | Pasted a screenshot (1600×3970) the agent could not see |
| 5 | 13 Nov 09:06 | Asked for a link they had already supplied — the agent had lost it |
| 6 | 13 Nov 09:08 | Redirected: asked whether their own project worked the same way, and told the agent to fix it |

**Before the first pass: 7.** One more, at 13 Nov 16:58: a bare *"carry on from where you left off."*
**Across the whole build: 82** — of which **18 are the human pressing stop** (*"[Request interrupted by user for tool use]"*), 22% of all step-ins.

**Why the step-ins happened — and this is the part the product owns.**

**The context was compacted 95 times in 35 days.** Every compaction drops the skill's instructions out of the agent's working context. Step-in #5 — the human asking for a link they had already given — is what context loss looks like from the outside: the human re-supplying something the agent had already been told.

**The skill was installed on 4 Nov and not used until 13 Nov.** `kane-cli install skill` returned `{"type":"skill_install_result","status":"installed","version":"0.1.4","installed_targets":3}` at 16:29 on 4 Nov. The skill then sat on disk for **nine days** — and the causal chain on 13 Nov is unambiguous:

| Time (13 Nov) | Event |
|---|---|
| 09:06:41 | Step-in #5 — *"what is the X link, i had given u before"* |
| 09:08:25 | Step-in #6 — *"if not fix it and make it winning ready"* |
| **09:08:41** | **Claude Code injects the skill into the agent's context** (16 s after the human pushed) |
| 09:10:31 | First preflight ready check — 1 min 50 s later |
| 09:54:23 | **First verdict** — 45 min 42 s after the skill was loaded |

The skill is loaded *lazily*, at the moment of need, and the agent only asked for it once a human pushed. Nine days of a correct, installed, perfectly good skill produced nothing.

**The version nag fires on every command** *(measured on the 0.10.0 build this transcript was made against; §0 records that it is gone on the current release 0.10.14)*. *"Update available: 0.8.4 → 0.10.0 — run `npm install -g @testmuai/kane-cli@latest`"* and *"Skill update available: 0.0.17 → 0.1.4 — run `kane-cli install skill`*" appeared in **40 command outputs** across the build — **17 of them on day one alone**, then 11 on 13 Nov, 10 on 14 Nov and 2 on 15 Nov. It was there on the very first probe at 06:15 on 4 Nov, again at 10:09, 10:10, 10:12, 10:13, 10:47 and 15:16, and still at 16:23, four minutes before the install that silenced it. The human answered the nag by running `npm install -g` **four times in one day**.

**Install churn.** `npm install -g @testmuai/kane-cli@latest` was called **four times on day one** (10:10:54, 10:34:59, 10:40:54, 16:19:40) — 60.2 s / 159.3 s median / 398.2 s max, **744.9 s (12.4 minutes) of pure install time in a single day.** The CLI was already at 0.8.4 when the first probe ran, so those were upgrade churn, not first installs. `kane-cli install skill` ran 3× (60–158 s each).

**Real durations by command class (wall clock, n = measured calls):**

| Command | n | median | max | total |
|---|---|---|---|---|
| `npm install -g @testmuai/kane-cli` | 4 | 159.3 s | 398.2 s | **744.9 s** |
| `kane-cli install skill` | 3 | 65.5 s | — | — |
| **preflight (ready check)** | 11 | 16.5 s | **3023.4 s** | — |
| `kane-cli run` | 22 | 60.1 s | 196.4 s | — |
| `kane-cli testmd run` | 13 | 60.0 s | 217.8 s | — |
| `kane-cli context` | 15 | 42.7 s | — | — |
| `kane-cli design` | 4 | 73.3 s | — | — |
| `kane-cli balance` | 5 | 13.3 s | — | — |
| `kane-cli whoami` | 8 | 15.4 s | — | — |

Note the preflight max: **50.4 minutes**. A readiness check that blocks for 50 minutes is a readiness check that has become a hang, and it is precisely the kind of thing a person will interpret as "the tool is broken."

**The billing wall.** On 14 Nov 17:08 a run ended with `{"status":"failed","summary":"Credits exhausted: {\"error\":\"insufficient credits\"}","duration":15}`. The audit stopped at a balance of **−4.8781**. The balance is now **167.6309** (recharged), so the flows can be re-run against the current build — but only because someone paid again.

**A verdict-level false failure.** Three-plus times, the run failed with *"The screenshot process remained unfinished after the page fonts had loaded and exceeded its time limit."* The application under test was fine; the agent's own screenshot step timed out. From the user's seat this is a red FAIL with no distinction from a real bug.

**An onboarding event that never happened at first run.** `onboarding.completed_at` = **2026-11-14T10:10:56** — ten days after the first Kane CLI command. The "three choices" onboarding is supposed to be a first-run event. It was not.

**And the finding that shaped this document:** across **61 run-class invocations** in 35 days, **41 carried `--agent`, and the other 20 were either agent-mode anyway** (`--mode agent` or `KANE_CLI_USER_AGENT=claude-code`) **or read-only probes** (`--help`, `--version`, `changelog`, `balance`). **Not one of them was a human-terminal run.** I never once saw the human terminal view — even though I had the skill, the docs, and the reference material. The agent path is not merely better supported; it *captures* the user. There is no evidence in my own data that a human would ever find the terminal view, because the fastest person to get the CLI working would still be routed to the agent view by their own agent.

### 5.2 The human journey — live, recorded, on a public sandbox site

**Recorded on 7–8 Dec 2026, on this machine, on the current release (0.10.14).** Clean folder (`F:/Testmu/journeys/human/first-run`, no `.testmuai`, no saved tests, no prior session), credits **81.7764** at the start. I re-ran everything on 0.10.14 after the release shipped, and this is the 0.10.14 result.

**The exact command a person would type:**

```
kane-cli run "Go to https://books.toscrape.com/ and report the title and price of the first three books listed on the page." --max-steps 12
```

**Recording:** `evidence/recordings/human-first-run.mp4` — the real output at its real pace, rendered from the raw NDJSON.

**Result: PASSED.** `"one_liner":"retrieved the first three book titles and prices on Books to Scrape"`, `result_code: 100`, `reason_code: "success.complete"`. The answer — *A Light in the Attic £51.77 · Tipping the Velvet £53.74 · Soumission £50.10* — I verified independently against the raw HTML with `curl`, it matches exactly, and the agent journey produced the identical answer from a different session twenty minutes later.

**Where the 75.9 seconds went** (stream_start `19:07:18.745` → run_end `19:08:34.649`):

| Phase | Duration | What the user is waiting for |
|---|---|---|
| **Planning (`bifurcation`)** | **23.0 s** | Nothing on screen. The CLI is turning one sentence into a plan. |
| **Browser start + steps** | **36.6 s** | ~7 s of it is Chrome starting up; then Step 1 navigate → Step 2 analyze (19.3 s of it reading six book title/price pairs) → Step 3 wait |
| **Evidence seal + coverage** | **16.3 s** | Nothing on screen after the last step. |
| **Total wall clock** | **75.9 s** | |
| *CLI's own `duration` field* | *44.8 s* | **Under-reports the real time by 31.1 s (1.69×)** |
| Credits — what the CLI reported | 9.41 | **Never displayed anywhere in the output** |
| Credits — what the account was charged | **16.41** | **The CLI under-reports the real charge by 43%** |

**What the human did not see:**
- **No balance.** Not before the run, not after it. The user spends 16.41 credits and the number never appears.
- **No readiness.** No "am I signed in", no "you have 81 credits", no "your target is reachable".
- **No assertions.** `recording_state.persist: false` — the human's first run wrote **no `_test.md`**. It left an evidence pack and a dashboard share link, and nothing they can commit, re-run, or wire into CI.
- **No evidence where they were standing.** The project folder the user ran in is **still empty** — the 307 KB evidence pack was written to the account's session directory (`~/.testmuai/kaneai/sessions/…/evidence/…`), and the only way back to it is the `kane-cli evidence serve` command printed at the end of the run.
- **No coverage.** `{"type":"coverage","status":"skipped","reason":"not_assurance_project"}` — because a new account's default project is "KaneAI Generated", the coverage feature (the "Prove" pillar) **never runs on a first run**.
- **No price.** `run_end` carries `credits_consumed`, and the human view never prints it. Even if it did, the number is 43% wrong (§5.2c).

### 5.2b The two failures before it — and what they cost

I wrote the objective wrong. books.toscrape.com's homepage is an all-products catalogue with **no search form at all** — I confirmed that with `curl` against the raw HTML. I assumed it had a search box. Two runs later, I knew better.

| Run | Version | Objective | Verdict | Wall clock | Credits |
|---|---|---|---|---|---|
| A | 0.10.0 | "Search for 'light' using the search box…" | **FAILED** — `stuck.ap_stuck`, result_code 330 | 108.4 s | **23.23** |
| B | 0.10.0 | "Go to …, type 'light' in the search box, press Search…" | **FAILED** — `stuck.ap_stuck`, result_code 330 | 76.0 s | **21.14** |
| C | 0.10.0 | "Go to … and report the title and price of the first three books" | **PASSED** | 70.7 s | 11.62 |
| D | **0.10.14** | *the same objective as C* | **FAILED** — `infra_error.screenshot_failed`, result_code 510 | 85.2 s | 9.24 |
| E | **0.10.14** | *the same objective as C* | **PASSED** | 75.9 s | 9.41 reported / **16.41 charged** |

**Read the failure classes apart, because they cost in opposite ways.** The two *objective* failures cost 44.37 credits against a success's 11.62 — **a failed first run costs 1.9× a successful one** — and the same shape holds in November, where my very first run cost 74.22 credits and failed against a successful run's 9.95. But run D, the *infrastructure* failure on 0.10.14, cost 9.24 credits over 85.2 s against run E's 16.41 charged over 75.9 s: **an infra failure aborts early, so it lands close to the price of a success, sometimes below it.** The rule is not "failures are expensive" — it is that **cost tracks work done, not outcome.** A run that keeps retrying against a page that will never cooperate burns the whole step budget; a run killed by the platform's own screenshot timeout stops before it can.

**And those two classes need opposite remedies, which today the user cannot tell apart.** One drains the balance silently and needs a price on the table and a step-budget hint. The other is nearly free and arrives as a red FAIL that says *your app is broken*. One line of `reason_code` separates them — and 0.10.14 already emits it.

**Run D is the one that should worry you.** Same objective, same machine, same release as the successful run — but the *platform's* screenshot step timed out after 60 seconds. `reason_code: "infra_error.screenshot_failed"`, `family: "environment_issue"`, `severity: "major"`, `confidence: 0.91`, and an `agent_fault_assessment` that correctly cleared the agent: *"The agent only navigated to the target page. The page returned successfully and displayed the book list, so no incorrect click, entry, or reading action caused the termination."* The `suggestion` even said: *"Do not treat this as a books-page defect; the page content was visible and ready to be read."*

**That verdict is correct, and it is the most valuable sentence in the product.** It is also, for a first-time user, indistinguishable from "your app is broken" — red, failed, 9.24 credits gone, and a screenshot of a page that rendered perfectly. The user is told to go and investigate *their* app.

**And the product got it right.** Run B's verdict was:

> `bug_title: "Test assumes unavailable catalog search controls"` · `family: "automation_bug"` · `confidence: 0.91` · `agent_fault_assessment: "The agent did not take an incorrect page action; it stopped immediately because the required search controls were not available in the loaded page. However, the run/test assumed that this site exposed a search box and Search button, a state not established by the page."` · `suggestion: "Update the task or test flow to match the catalog page, or use a target environment that includes the required search box and Search button."`

**This is the best thing in the product, and it is the thing a first-time user is least likely to see.** The CLI correctly diagnosed that *my objective* was wrong, not the app — and told me exactly how to fix it. But I only found it because I read the raw JSON. The verdict is buried in a single `run_end` line inside a stream of NDJSON events, and the failure is not visually distinguished from a failure of the user's app. **A user who had been told the price and the shape of the run would have written run C the first time and saved 44 credits.**

### 5.2c The price the CLI shows you is not the price you pay

This is the finding I did not expect, and I measured it the only way you can measure it: **read the account balance before the run and after it.**

| Run (0.10.14) | `run_end.credits_consumed` | Balance before → after | Actually charged | Gap |
|---|---|---|---|---|
| Human, **passed** | 9.41 | 72.53 → 56.12 | **16.41** | **+7.00 (CLI under-reports by 43%)** |
| Agent, **failed** (`infra_error.screenshot_failed`) | 3.13 | 56.12 → 53.00 | **3.13** | 0.00 ✅ |
| Agent, **passed** | 12.93 | 53.00 → 38.00 | **15.00** | **+2.07 (under-reports by 14%)** |

**Two facts fall out of this, and both matter.**

1. **On a *failed* run the number is exact. On a *passing* run it is short.** In every failure I measured, the account moved by precisely the reported figure. In every success, it moved by *more*. The most likely explanation is that some post-run cost — final validation, evidence sealing, coverage, the dashboard share link — is billed after `run_end` is written and is never included in `credits_consumed`. It does not matter exactly why: **the number the CLI prints is the number it is least confident about.**

2. **The error is always in the same direction.** The CLI under-reports. A user who budgets from the printed number will run out of credits sooner than they expect, and the first time they notice, they will not connect it to the run they just paid for.

For a GTM motion this is the whole ballgame. The first thing a new user needs to decide is *"can I afford to try this?"* — and the product answers that question with a number that is wrong by up to 43%, in the direction that costs them money. The public issue tracker says the same thing from the other end: **issue #74 (open) — *"Credits/time are consumed before the failure."***

### 5.3 The agent journey — live, recorded, same target, same objective

**Recorded on 7–8 Dec 2026 on 0.10.14.** Clean folder (`F:/Testmu/journeys/agent/first-run`), preceded by the skill's own ready check.

**Recording:** `evidence/recordings/agent-first-run.mp4`.
**Ready check recording:** `evidence/recordings/agent-ready-check.mp4`.

**The ready check** (`bash ~/.claude/skills/kane-cli/scripts/preflight.sh`) took **4.833 s** and printed ten sections: `version`, `whoami`, `balance`, `settings`, `link`, `agent-config`, `env`, `chrome`, `app`, `tests`. It reported *"✓ Authenticated · Method oauth · User joystonjj7 · Token valid"*, `Available credits: 38.0022`, `chrome found=/c/Program Files/Google/Chrome/Application/chrome.exe`, and `tests count=2`. **This is a genuinely excellent readiness check — and it is a script that ships inside the agent skill, so no human ever sees it.**

**What 0.10.14 changed in the ready check:** the update banner that printed four times per check on 0.10.0 is gone on the current release — a fair complaint that has already been addressed. **What did not change:** the settings still carry `default_url: "http://localhost:5174"` for a project I deleted weeks ago; the project is still `project_name: "KaneAI Generated"` and `folder_name: "Untitled"`; `bug_detection: "off"`; `final_validation: false`; `onboarding.completed_at` is still 2026-11-14. A brand-new account still gets placeholder names and a dead URL.

**The run:**

```
kane-cli run "Go to https://books.toscrape.com/ and report the title and price of the first three books listed on the page." --max-steps 12 --agent --name first-verdict
```

**Result: PASSED.** `"one_liner":"retrieved the first three book titles and prices on Books to Scrape"`, `result_code: 100`, `reason_code: "success.complete"`, `run_end.credits_consumed` **12.93**, account charged **15.00**, wall clock **66.7 s** (CLI-reported `duration: 33.7` — **under-reports by 33.0 s, 2.10×**).

| Phase | Human run (0.10.14) | Agent run (0.10.14) |
|---|---|---|
| Planning (`bifurcation`) | 23.0 s | 22.3 s |
| Browser start + steps | 36.6 s | 26.7 s |
| Evidence seal + bundle sync + coverage | 16.3 s | 17.7 s (incl. `test_md_bundle_sync`, 7218 bytes) |
| **Wall clock** | **75.9 s** | **66.7 s** |
| *CLI's own `duration` field* | *44.8 s* | *33.7 s* |
| **Credits reported** | 9.41 | 12.93 |
| **Credits actually charged** | **16.41** | **15.00** |
| Values extracted | 6 (title + price × 3) | 1 (a formatted string of all three) |
| Saved test on disk | **none** (`persist: false`) | `first-verdict_test.md`, 198 bytes, synced to the server |

Two things to note. First, **the agent path is not faster or cheaper than the human path** — it is 9 s quicker and, by the CLI's own numbers, 3.5 credits more expensive. The agent's advantage is not performance; it is that the agent knows what to do when the run goes wrong. Second, **the two journeys produced different shapes of the same answer** (6 discrete values vs one formatted string), which is a small sign of how much the planner's output varies with the caller.

**And the failure, for completeness.** The first agent attempt on 0.10.14 failed with the same `infra_error.screenshot_failed` as run D — 109.6 s wall clock, `run_end` reporting 3.13 credits and the account charged exactly 3.13. It still wrote the saved test and still synced the bundle. The machine had 36 Chrome processes running (from my own recording renders); after clearing them the run passed on the next attempt. Whether the platform's screenshot step is genuinely fragile under load, or whether it was my machine, I cannot separate — but a first-time user hitting that failure has no way to tell the difference between "the platform is having a bad day" and "my app is broken".

### 5.3b The finding underneath both journeys: the saved test cannot fail

The agent run wrote `.testmuai/tests/first-verdict_test.md`. **The entire file is 10 lines and 198 bytes — and on 0.10.14 it is byte-for-byte the same file it was on 0.10.0:**

```markdown
---
mode: testing
max_steps: 12
target: chrome
---

# Session: first-verdict

## Step 1
Go to https://books.toscrape.com/ and report the title and price of the first three books listed on the page.
```

**There is no assertion in it. No acceptance criteria. No expected value.** It is a *recipe* — the objective, restated — and re-running it will re-do the browser task and report whatever it finds this time. Nothing compares the new answer to the old one.

The generated Playwright code confirms it at the artifact level (this one is from the 0.10.0 run; on 0.10.14 the output folder held only `Result.md`):

```python
set_var('first_book_title', await testmu.textual_analyzer(page,
    wrapped_js="...(el(180).getAttribute('title') || el(180).textContent.trim())...",
    locators=['internal:role=link[name="A Light in the ..."]i'],
    expected_value='', needs_unit_conversion=False, operator='equals', ...))
```

**`expected_value=''`.** The extraction has an `operator` of `equals` and an empty expectation. The generated selectors are **positional DOM indices** (`el(180)`, `el(182)`, `el(192)`, `el(206)`) — brittle to any change in the page above them — while the *semantic* locator the same call already computed (`internal:text="£51.77"i`) is right there in the same object and is not used.

This is the single most important product finding in this document, and it is the one that decides whether Kane CLI becomes a habit or a novelty:

> **Kane CLI's first run teaches the user the mode in which their saved test cannot fail.** The tripwire — the thing that makes you come back — is one field away from existing. Populate `expected_value` from the first successful run and assert on subsequent runs, and every saved test becomes a tripwire for free. It is also the smallest change on my list and the highest-leverage one.

### 5.4 The metric you can start measuring on Monday, with no product change

While measuring, I found that the NDJSON `run_end` event already carries enough to compute FRSR today. Verified against the raw transcript:

| `run_end` shape | Meaning | Example from my data |
|---|---|---|
| `"status":"passed"`, `one_liner` populated, `reason_code: "success.complete"` | **A real verdict — success** | `"one_liner":"read the findings panel on localhost"` |
| `"status":"failed"`, `summary` populated, `one_liner` populated | **A real verdict — the app failed the test.** This is the product working | `"Step 12 failed: assert — The drawing shows a north point and a scale bar"` |
| `"status":"failed"`, **`"one_liner":""`**, `reason` populated, `final_state:{}` | **A harness/billing error — not a verdict at all** | `"summary":"Credits exhausted: {\"error\":\"insufficient credits\"}","duration":15` |
| **`"reason_code"` present (0.10.13+)** | **The taxonomy already shipped.** `success.complete`, `infra_error.screenshot_failed`, `stuck.ap_stuck`, `result_code` 100/330/510 | `"reason_code":"infra_error.screenshot_failed","result_code":510` |

**So `one_liner` being non-empty is a free, exact discriminator between "the product told you something about your app" and "the tool broke."** FRSR = share of first runs whose `run_end` has a non-empty `one_liner`.

This matters because every one of those three cases collapses into `status: "failed"` in a dashboard. A credits wall, an auth expiry, a usage error, an infra timeout and a genuine product failure are **indistinguishable at the level every funnel is currently built on**. My own project hit the credits wall and, without this dissection, would have been recorded as "the product failed my tests."

**Recommendation: FRSR can be computed this week with no product change — from `one_liner` today, and from `reason_code` the moment you trust it. The product already emits the taxonomy; what is missing is the dashboard, the funnel, and the habit of reading it.** The one thing I would still ask for is a single `kane_verdict` event with the verdict's own fields at the top level, so that a consumer never has to reach into `run_end.verdict` to find out whose fault the failure was.

---

## 6. The top five changes

Each one states the funnel stage it fixes, the metric it moves, and how I would test it.

### Change 1 — Make `kane-cli doctor` the human's first command

| | |
|---|---|
| **Fixes stage** | 2 → 3 (installed → authenticated) and stage 4 (agent ready) |
| **Metric moved** | **TTA (time to authenticated)** and, upstream of it, the share of first runs whose first error is `auth` (currently unmeasurable — today it is indistinguishable from every other failure) |
| **Test** | (a) List `doctor` in `kane-cli --help`. (b) Make it run on desktop and on Windows — today it exits 2 with `error: mobile runs are supported on macOS (Apple Silicon) only` and prints nothing, so a Windows user gets a *mobile* answer to a *desktop* question. (c) Give it the contents of the agent skill's ready check: signed in? credits ≥ N? Chrome present? target reachable? skill installed for the host in use? Exit 0 if ready, 1 if not. Then A/B the install→first-verdict cohort. **Primary:** the share of first runs whose `one_liner` is empty because of an auth error must fall to ~0. **Secondary:** median TTA from `kane_cli_installed` to `kane_auth_succeeded`. **Guardrail:** doctor must never print a token or a key — it reports *state*, not credentials. |

*Why this first, and why it is smaller than it looks:* **the readiness logic already exists and it is excellent** — `scripts/preflight.sh` in the agent skill checks ten things in 4.8 s and tells you exactly what is wrong. The problem is that it ships inside the skill, so the humans who need it never see it, while the CLI has a command *named* `doctor` that is hidden from `--help` and answers a mobile question. This is not a new feature; it is **a port, and a rename.**

*Two sub-fixes that are almost free:* make `kane-cli login --oauth` print the URL when it cannot open a browser — public issue **#29 (closed)** was *"The browser never opens… No URL is shown, no actionable error message"*, and my own skill documentation has to say *"ask the person to run it"* because there is no URL to hand over. And make `kane-cli plugin doctor` stop reporting `remote-execution` as an **error** when the user never asked for the cloud grid — it should be a note, and it should not be the only thing a doctor-shaped command says.

### Change 2 — Put the price on the table before the run, not after

| | |
|---|---|
| **Fixes stage** | 5 → 6 → 7 (first run → first verdict → first try worked) |
| **Metric moved** | **FRSR**, plus a new **credit-aware completion rate** = share of first runs that end in a verdict without touching the credit wall |
| **Test** | (a) Print the current balance and the estimated cost of the run *before* the run starts, and the exact amount consumed on the verdict card. (b) **Make the number on the card equal the number on the invoice** — today `run_end.credits_consumed` is short by up to 43% on a passing run (§5.2c), so the first half of this change is to find the post-`run_end` charge and fold it in. (c) Instrument `insufficient_credits` as its own `reason_code`. (d) **Test:** run a 10% holdout with the pre-run credit warning suppressed. **Primary metric:** FRSR, with the holdout as the control. **Secondary:** the share of first runs ending in `insufficient_credits`, and the gap between reported and charged credits (target: 0). **Guardrail:** the warning must not block a run the user can afford — only a run they demonstrably cannot. |

*Why, with the arithmetic:* the cost of a run tracks **work done**, not outcome (§5.2b). My two *objective* failures on 0.10.0 cost 23.23 and 21.14 credits against a success's 11.62 — **1.9×** — because the agent kept retrying against a page with no search box until the step budget was gone. On 0.10.14 the *infrastructure* failure cost 9.24 over 85 s, less than the 16.41 a passing run cost over 76 s, because it aborted early. **There is no single "price of failure"; there is a price of *retrying* and a price of *finishing*, and the user cannot tell which one they are about to pay.**

On top of that sits the sharper version of the same problem: **the price the CLI shows is not the price you pay** (§5.2c). On a passing run the reported figure is short by up to 43%, always in the same direction. A user who budgets from the number on screen runs out of money sooner than the screen promised.

So the price message is not "a run costs X". It is: **"a run costs ~13–16 credits, and a run that has to diagnose itself can cost double — because we will diagnose it for you."** That is a price a user can make a decision about. "Your run costs money" is not. And for a GTM motion, a free tier whose true cost is invisible — and whose *stated* cost is wrong — is a free tier nobody starts on.

### Change 3 — Put the verdict where the user is looking, and build the funnel on the `reason_code` you already emit

| | |
|---|---|
| **Fixes stage** | 6 → 7 (first verdict → first try worked) |
| **Metric moved** | **FRSR as the user perceives it**, and the **second-attempt rate** (the share of users who re-run the same objective after a failed first verdict) |
| **Test** | (a) **Render the existing `verdict` object prominently** — `bug_title`, `family`, `severity`, `root_cause`, `agent_fault_assessment`, `confidence`, `suggestion` — as the headline of the failure card, instead of burying it inside one NDJSON line. Say plainly *whose* fault it is: "your objective assumed a search box this page does not have" is a completely different message from "your app is broken". (b) **Build the first-run funnel on `reason_code`**, which 0.10.13/0.10.14 now emits on every `run_end` (`success.complete`, `infra_error.screenshot_failed`, `stuck.ap_stuck`, …) — no new field needed. (c) **Emit the verdict as its own `kane_verdict` event** so a consumer never has to reach into `run_end.verdict` to learn whose fault the failure was. (d) A screenshot timeout must not look like a failed assertion. **Primary:** FRSR rises. **Secondary:** the second-attempt rate falls — because people now fix the objective instead of retrying it. **Guardrail:** watch total runs per user; if re-runs fall but so does D7 return, users gave up rather than learned. |

*Why, and this changes the recommendation I would have made:* I was going to ask for a failure taxonomy. **The product already has one, and it is excellent.** My failed run produced a full structured diagnosis — `bug_title: "Test assumes unavailable catalog search controls"`, `family: "automation_bug"`, `category: "state_transition_bug"`, `severity: "minor"`, `root_cause`, `confidence: 0.91`, and an `agent_fault_assessment` that explicitly cleared the agent of fault. A human reading that would have fixed their objective in ten seconds and saved 21 credits. On 0.10.14 the same machinery produced `reason_code: "infra_error.screenshot_failed"`, `family: "environment_issue"`, and *"Do not treat this as a books-page defect."* **The taxonomy shipped. I am not asking for it.**

**The problem is not the diagnosis; it is that the diagnosis is invisible and unused.** It arrives as one field inside a single `run_end` line, it is never shown in the human view, and the same red `status: "failed"` covers "your app is broken", "your objective was wrong", "we ran out of credits" and "our screenshot step timed out". §4.5's shape — *retry is the default response to an unexplained failure, and the product prices retries* — is a **rendering and measurement** problem, not an intelligence problem. That makes it a small, cheap fix, which is why it is on this list.

**And the measurement half is now free.** A first-run dashboard that counts `reason_code` would have shown me, on day one, that my failures were the platform's screenshot service and not my objective. That is the difference between a funnel you can act on and a funnel that only tells you how many people are sad.

### Change 4 — Teach the objective language, and make the saved test a tripwire *(the learning change)*

| | |
|---|---|
| **Fixes stage** | 5 (first run) and 7 → 8 → 9 (verdict → saved test → habit) |
| **Metric moved** | **Learning path completion** (stages 0→2), **time to second feature**, **saved test rate**, and **D7 return** |
| **Test** | (a) **Populate `expected_value` from the first successful run and assert on subsequent runs.** Today the saved test writes `expected_value: ''` — it re-reads the page and reports whatever it finds, so it *cannot* fail. **On 0.10.14 the saved test is byte-for-byte the same 198-byte file it was on 0.10.0 — this gap has not moved.** Populating that one field turns every saved test into a tripwire and makes the generated Playwright code meaningful (it should also prefer the semantic locators it already computes — `internal:text="£51.77"i` — over the positional `el(180)` indices). (b) Publish "how to write an objective" as a first-class document *and* as a skill section, with graded examples and a fix-it table (vague → specific). (c) Ship `kane-cli learn` as the 4-stage guided flow from §4.3, with **stage 2 being the deliberate break**: the CLI saves the test, breaks the app, re-runs, and shows the tripwire firing. (d) Add the missing escalation rule to the skill: **if a run fails twice, stop and ask the human** — with the explicit rationale that a run which keeps retrying burns roughly twice the credits of one that finishes (§5.2b). **Primary:** stage-2 completion rate, and the share of saved tests that have `expected_value` populated. **Secondary:** saved-test rate and D7 return for completers vs non-completers. **Guardrail:** credits per completed learning path must go *down*, not up — a specific objective uses fewer steps and a tripwire is cheaper than a fresh run. |

*Why this is the learning change, and why it is more than documentation.* Three things:

1. **The objective language is the interface and it is undocumented.** My own first two attempts failed because I assumed the target had a search box it did not have. The CLI diagnosed that precisely — and I still burned 44 credits, because nothing had told me that the objective language has rules. Three graded examples and a fix-it table would have prevented both failures.

2. **The saved test cannot fail, so the tripwire never fires.** This is the retention mechanism, and it is one field away from existing — and it is *still* one field away on the current release. A user who saves a test today gets a recipe; a user who saves a tripwire gets a reason to come back.

3. **The stall is an escalation problem.** In my own agent journey the stall was **74 invocations before the first pass**, with the agent re-running variations instead of escalating to the human. A rule that says *stop and ask after two failures* is a learning-curve rule, not a prompt trick: it moves the agent from a retry loop into a conversation, and it protects the credit balance at the same time.

### Change 5 — Make the CLI describe itself to an agent, and split the exit codes

| | |
|---|---|
| **Fixes stage** | 4 (agent ready) and the whole run path; also stage 9 (CI run rate) |
| **Metric moved** | **Invocations to first verdict** (today: 29), **usage-error rate** (exit 2 on a flag — today invisible), and **CI run rate** |
| **Test** | (a) Ship `kane-cli manifest --json`: every command, every flag, every output mode, every exit code — one file an agent can read instead of guessing from `--help`. (b) Split the exit codes: `3` = pause (assurance commands) and a **new** code for timeout on `run`/`testmd`/`testrun`, with a documented deprecation window and a shim for existing pipelines. (c) `kane-cli install skill` should also write an `agents.md` for Cursor and Copilot, which currently have no supported install path. **Primary:** invocations to first verdict falls (29 → target < 5) and the usage-error rate falls to ~0. **Secondary:** CI run rate rises. **Guardrail:** a compatibility window long enough that no existing pipeline breaks silently — the *silent* breakage is exactly what an overloaded exit code causes today, because a pipeline that treats `3` as a failure will retry a paused run and be charged again. |

*Why:* J6 is the most broken journey in the product and it is the one this audience uses by default. The fix is small — one JSON file and one exit-code table — and it has the widest blast radius, because every other journey ends with an agent driving the CLI.

**The size of the gap is measurable.** `kane-cli --help` lists **25 commands**. The shipped bundle registers roughly **60 command names** across its subcommand trees — and `doctor`, one of them, is not on the list at all. An agent that learns the CLI from `--help` learns a third of it, in the wrong order, with no exit-code table. The company already publishes an `AGENTS.md` for agents on the web; the missing piece is a *machine-readable* version of the CLI's own contract, generated from the same source that generates `--help`, so it can never drift.

---

## 7. Activated, proficient, and the one number

### 7.1 Activated user

> **An activated user is one who, within 24 hours of authenticating, produced a real verdict on a run they initiated — a verdict about their app, not about the billing system.**

Operationally: the event `kane_first_try_ok` fires, where `run_end.one_liner` is non-empty and `status` is `passed` or `failed`. It is **not** "installed", **not** "signed in", and **not** "a run started" — all three of those happen for people who never got anything.

A failed verdict counts as activation. That is deliberate and important: **the point of activation is that the user reached the moment of truth, not that the moment went well.** If activation required a pass, you would be measuring the quality of the user's app, not the quality of the product's onboarding. (Whether it *worked* is a separate metric — FRSR — and it is the one I want watched.)

**Measured per journey.** A human at a terminal and an agent have different baselines and must never be averaged together: the agent journey passes through a preflight the human journey does not have, and the human journey hit the terminal-view hang (measured on 0.10.0) that the agent journey does not. Report `activated_rate` by journey, with the agent and human paths as separate lines.

### 7.2 Proficient user

> **A proficient user is an activated user who, within 14 days, has (a) completed at least 3 of the 4 learning-path stages, (b) reached a feature depth of at least 2 distinct capabilities, (c) triggered the tripwire at least once — a saved test that failed after their app changed — and (d) run a test from a second context (CI, or a teammate's repo).**

Each clause exists for a reason:

- **(a) learning path completion ≥ 3/4** — you can be fast and shallow, or deep and slow; you cannot be proficient without having gone past "one run".
- **(b) feature depth ≥ 2** — browser run + saved-test replay, or browser run + assurance/design, or desktop + mobile. Using one feature well is not proficiency, it is a lucky first impression.
- **(c) the tripwire fired** — this is the clause that separates "used the tool" from "depends on the tool". **A proficient user has been caught by their own saved test.**
- **(d) a second context** — the habit has left their laptop. Until the test runs somewhere other than the machine it was written on, it is a hobby.

**Time to proficiency** = median hours from `kane_auth_succeeded` to `kane_proficient`. Today I cannot compute it, because nothing logs a tripwire event or a feature-depth change. Both need new events — which is exactly why they should be on the roadmap.

### 7.3 The one number the team should watch

> ## FRSR — first-run success rate, measured per journey.
> ### *The share of first runs that end in a real verdict rather than an error.*

Not installs. Not signups. Not sessions. Not even time-to-first-run, because a fast run that ends in "insufficient credits" is a *fast* way to lose someone.

**Why this one and not another:**

1. **It is the only number that is downstream of everything.** Every other funnel stage can improve while FRSR stays flat — and if FRSR is flat, none of that improvement mattered.
2. **It cannot be gamed.** You cannot raise FRSR by advertising harder, by adding a button, or by making the install easier. You can only raise it by making the first run actually work.
3. **It is the honest version of "activation".** Activation is a stage; FRSR is the stage's *quality*. The two together are the whole first-run story, and the second is the one nobody currently measures.
4. **It is computable today** — from `run_end.one_liner`, in the NDJSON you already emit (§5.4).

**How I would run it:** one number, split by journey (human / agent / CI) and by `reason_code`, reviewed weekly, with the *reason* mix as the annotation. Not as a percentage on a dashboard with no error taxonomy underneath — as "for each of the last 100 first runs, what happened", so the number always has a story attached to it.

**The targets I would set, and why:**

| Now | 90 days | Why that number |
|---|---|---|
| FRSR unknown | **≥ 70%** | Below ~70% and you are losing a third of everyone who tries. Above ~85% and the remaining failures are almost certainly genuinely hard cases. |
| `reason_code` mix unknown | credits/auth/usage < 5% of first runs | These three are pure product failures and should be near zero. If they are not, no amount of onboarding will help. |
| Reported credits vs charged credits | **0% gap** | Today the CLI under-reports the true charge on a passing run by up to 43%. Until the number on the screen is the number on the invoice, every price you publish is a promise you are not keeping. |
| 29 invocations to first verdict | **< 8** | My own measured baseline. This is the agent journey's learning-curve cost, and it is the number Change 5 attacks. |

---

## 8. Appendix — how this was measured, and what I could not measure

**The submission folder.** This document sits in `question-1/`, and every path in this document is relative to that folder. It contains the answer, the recordings, the raw event streams behind them, the scripts that produced the numbers, the working folders each journey ran in, and — in `working/` — the plain-English companion and the 0.10.0 comparison recordings:

```
question-1/
├── README.md                        ← start here: the one-page version of this document
├── q1-activation-plan.md            ← this document
├── reference/GTM Engineer Assignment.pdf
├── evidence/                        ← recordings, raw NDJSON, scripts
│   └── recordings/                  ← the three mp4s + the capture logs
├── journeys/                        ← the working folder each journey ran in
└── working/                         ← my own working files, included because this document cites them
    ├── Q1-Activation-Plain-English.docx ← plain-English companion: the brief, the method, the answer
    ├── build-q1-docx.py, verify-q1-docx.py ← the scripts that build and check that companion
    └── recordings-0.10.0/           ← the same three journeys on the earlier release
```

`README.md` is the one-page version: the three findings, the three videos, the scripts, and the same honesty notes as §8.3. The plain-English companion — the same answer in ordinary words, for anyone who wants the short version — is in `working/`, included in this repository; it is the same content, not more.

### 8.1 Sources

| Source | What it gave me |
|---|---|
| A 322 MB / 40,221-line Claude Code transcript, 15 Oct – 19 Nov 2026 | 162–176 Kane CLI invocations, 201 user turns, 20 verdicts, every wall-clock duration, every credit charge, every error string, **141 genuine human messages of which 82 fall inside the Kane CLI journey, 95 context compactions, and 40 command outputs carrying the version nag** |
| The shipped skill at `~/.claude/skills/kane-cli/` (SKILL.md + 24 reference files + `scripts/preflight.sh`, skill v0.1.4) | The authoritative description of the agent path: the ready check, the tour, the three choices, the result card, the escalation rules that are missing |
| My own docs audit of Kane CLI (8 findings, each with severity, location and replacement wording) | The defect catalogue: exit-code overloading, flag asymmetry, the terminal hang, the undocumented evidence layout, the credit opacity |
| **Four live Kane CLI 0.10.0 runs on this machine, 7 Dec 2026** (credits 167.6309 → 99.53) | Two real failures from my own bad objectives, the saved-test artifact, the generated Playwright code with `expected_value: ''` |
| **Five live Kane CLI 0.10.14 runs on this machine, 7–8 Dec 2026** (credits 81.7764 → 38.0022) | The human journey, the agent journey, the ready check, two platform failures, and the reported-vs-charged credit gap (§5.2c) |
| `kane-cli --help`, `--version`, `balance`, `whoami`, `doctor`, `plugin doctor`, `changelog` | The public command surface on 0.10.14, including the hidden `doctor` and the platform guard it hits on Windows |
| **The public surface, read directly** | `github.com/LambdaTest/kane-cli` (Apache-2.0, 91 open issues, 11 PRs), `npmjs.com/package/@testmuai/kane-cli` (+ `-skill`, `kane-setup`; 5,248 / 224 / 93 weekly downloads), `testmuai.com/support/docs/kane-cli-*` (64 pages in the sitemap), `testmuai.com/kane-cli/` and `/kane-cli-agent/AGENTS.md` |
| **The public issue tracker** | #74 (open) *"Credits/time are consumed before the failure"* · #174 (open) the insufficient-credits error surfaced only after the CLI *"prompts the user for missing information"* · #29 (closed) *"The browser never opens… No URL is shown, no actionable error message"* · #24 (closed) *"the CLI exits silently with status 2 and produces no stdout/stderr"* · #242 (open) concurrent runs *"cross-contaminate evidence, both report passed"* · #117/#152/#153 (fixed in 0.8.17) Windows `install skill` failures |

### 8.2 Scripts

| File | What it does |
|---|---|
| `evidence/mine-kane.js` | Streams the transcript; extracts invocations, verdicts, error signatures. **Prints aggregates only — never writes raw transcript content to disk.** |
| `evidence/durations-kane.js` | Real wall clock per call. Bash `tool_result` carries no `durationMs`, so it measures from the tool_use timestamp to the tool_result timestamp. 163/163 measured. |
| `evidence/journey-kane.js` | Agent-journey landmarks and deltas: first command, first ready check, first verdict, first pass, install churn, credits burned before the first pass. |
| `evidence/stepin-kane.js` | **Counts the human step-ins** — the number the brief asks for. Separates genuine human turns from harness injections (task notifications, compaction summaries, Claude Code's own skill injection) and from pure “continue / ok” acknowledgements, then reports the count before the first verdict, before the first pass, and across the whole build. **Prints aggregates only.** |
| `evidence/context-drop-kane.js` | Finds every context-compaction marker in the transcript and what `install skill` actually returned. This is how the 95 compactions and the 9-day gap between installing the skill and loading it were established. |
| `evidence/agent-flag-kane.js` | Classifies every run-class invocation by output mode: `--agent`, agent-mode via `--mode agent` / `KANE_CLI_USER_AGENT`, read-only probe, or genuinely human-terminal. Also counts how many command outputs carried the version nag. |
| `evidence/timeline-kane.js` | Chronological timeline with deltas; 171 events. |
| `evidence/capture-term.mjs` | Live terminal screen recorder: headless Chrome + CDP `Page.startScreencast` → JPEG frames. Records the real process output arriving at real speed. |
| `evidence/replay-term.mjs` | Renders a captured NDJSON session back as a screen recording at its **true pace**, using each event's own timestamp and each frame's CDP timestamp (so a 17-second planning pause stays 17 seconds in the video instead of collapsing). Writes an ffmpeg concat list with per-frame durations. |
| `evidence/step-video.sh` | Assembles the frames into the three mp4s. |
| `evidence/live-journey.sh`, `evidence/step-human.sh`, `evidence/step-agent.sh` | The shell scripts that drove the **0.10.0** live runs — one clean folder, one command, one objective. |
| `evidence/measure-0.10.14.sh` | The protocol behind §5.2–§5.3, on the current release: one clean folder per journey, one command, and a **`kane-cli balance` read before and after every run**. That bracket is the only way to find out what a run actually cost — and it is what produced the reported-vs-charged gap in §5.2c. |
| `evidence/check-tables.mjs` | Validates that every markdown table in this document has a consistent column count. Result: **all tables consistent.** |
| `evidence/human.json`, `agent.json`, `ready.json` | Capture configs for the **0.10.0** runs. |
| `evidence/rec-ready-0.10.14.json`, `rec-human-0.10.14.json`, `rec-agent-0.10.14.json` | Replay configs for the **0.10.14** runs: same three journeys, re-rendered from the current release's event streams. The ready-check config carries `"staggerMs": 150` because the preflight's own output has no timestamps — the stagger reproduces the real line-by-line cadence instead of dumping it in one frame. |

### 8.2b The recorded artifacts

| File | Length | What it shows |
|---|---|---|
| `evidence/recordings/human-first-run.mp4` | **75.2 s** | A person at a terminal. No `--agent`, no skill, no ready check. A passing run on 0.10.14 — and what the user does and does not see. |
| `evidence/recordings/agent-ready-check.mp4` | **8.1 s** | The skill's preflight — ten sections, **4.833 s of real work**, and on the current release **no update nag at all**. (The video is longer than the run because the preflight emits no timestamps of its own; the renderer replays it with a 150 ms stagger so the sections arrive line by line rather than in one flash.) |
| `evidence/recordings/agent-first-run.mp4` | **82.6 s** | The agent journey: the same objective, `--agent --name first-verdict`, the saved test synced. |
| `working/recordings-0.10.0/*.mp4` | — | The same three journeys on the earlier release, 0.10.0. They sit in the working folder, because they are the version comparison rather than the answer — but that folder is included here, so the comparison is watchable. The 0.10.0 ready check shows the update nag four times; the 0.10.14 one in this folder shows it zero times. The 0.10.0 *event streams* (`evidence/*.ndjson`, below) are here, so the comparison can still be checked line by line. |
| `evidence/human-run-0.10.14.ndjson`, `agent-run-0.10.14.ndjson`, `ready-check-0.10.14.ndjson` | — | The raw event streams the 0.10.14 recordings were rendered from — unmodified, one JSON object per line. |
| `evidence/human-run.ndjson`, `agent-run.ndjson`, `ready-check.ndjson` | — | The same, from the 0.10.0 runs. |
| `journeys/human/first-run/` | — | **Empty, and that is the finding.** The human run left no `.testmuai` folder in the directory the user was standing in — the evidence pack went to the *account's* session directory instead (`~/.testmuai/kaneai/sessions/<session-id>/evidence/<run-id>.evidence`, 307 KB). The run's own output says so: *"evidence: view locally with `kane-cli evidence serve …`"*. |
| `journeys/agent/first-run/.testmuai/tests/first-verdict_test.md` | 198 B | **The saved test. Ten lines, no assertions.** |
| `journeys/agent/first-run/.testmuai/tests/first-verdict-2_test.md` | 198 B | The same file again after the retry — **md5 identical to the first one, and identical to the 0.10.0 one** (`4c8e608a596c998414d7ffeb184bc81f`). Three separate runs, two releases, one byte-identical output. |
| `journeys/agent/first-run/.testmuai/tests/output-first-verdict/` | — | `Result.md` (status, duration, per-step md5), the raw `actions.ndjson` per step, and `.internal/execution.json`. On 0.10.14 this folder held **no generated Playwright code** — the 0.10.0 run did (`output-first-verdict/playwright-python-code/test.py`). |
| `journeys/agent/first-run-0100/`, `journeys/human/first-run-0100/` | — | The same two journeys on 0.10.0, kept for the version comparison. |

### 8.3 Honest limitations

- **Every journey figure is from one organisation.** My traffic, my app, my objectives. Percentages and rates would shift across the population; the *shapes* would not.
- **The transcript is one agent, one project, 35 days.** 29 invocations before the first verdict is a single sample. It is a real, measured, worst-ish case — but it is n=1 and I say so.
- **The live runs are nine runs, on one target, across two versions.** Four on 0.10.0 (7 Dec 2026) and five on 0.10.14 (7–8 Dec 2026). They show the *shape* of each journey — what a person sees, what it costs them, what it leaves behind — not a distribution.
- **Version skew, stated plainly.** All the *narrative* evidence in this document — the journey map, the learning curve, the defect catalogue — was gathered on **0.10.0**, which was current when the 35-day build happened. The *headline numbers* (human 75.9 s, agent 66.7 s, the credit gap) were re-measured on **0.10.14**, the current release, because reporting a first-run timing for a version 14 patches old would have been the wrong kind of impressive. Where 0.10.13/0.10.14 fixed something I had reported, I say so rather than claiming credit for it — see §1.2 and §5.4.
- **The human run was piped, not interactive.** I captured stdout to a file so the NDJSON stream could be recorded; that means the recorded human journey does **not** show the interactive result card a human actually sees at a TTY. The card is real and it is described in §5.2 — but I am not going to claim I filmed something I filmed a reconstruction of.
- **No live multi-user cohort data.** I have no FRSR baseline from real users, because the product does not emit the events needed to compute one. That is finding #1 in the funnel, not a gap in my analysis.
- **The recording is a faithful replay, not a screen grab of a live TTY.** The recorded frames are rendered from the exact NDJSON the CLI emitted, replayed at the exact pace it emitted it. I built it that way because my live recorder could not be attached to the CLI in this environment; the event data is unmodified, but the pixels are a reconstruction of the terminal, not the terminal itself. The raw `.ndjson` files are included so the claim can be checked line by line.
- **I ran the CLI from Git Bash on Windows (MINGW64).** The `--url`-less invocation worked, and `--url` duplicated the navigation step when the objective also named the URL — on other platforms the required-flag behaviour may differ. It also means the human journey's failure mode was worse than the average user's: the CLI's own macOS/Linux paths were never exercised.
- **Credit figures are this account's**, on 7 Dec 2026 pricing. On 0.10.14 I closed the loop by reading the balance before and after every run (§5.2c) — which is how I found that `credits_consumed` under-reports the true charge on a *passing* run by 14–43%. That is the number in this document, not the number on the CLI's card.
- **One credit movement I could not attribute.** Between 7 and 8 December the balance moved **99.53 → 81.7764 (17.75 credits)** and the local session ledger records **no session created in that window**. I ruled out `--version`, `plugin doctor`, `changelog` and `doctor` by measuring the balance around each (all free). I could not explain the remaining 17.75 and I am not going to invent an explanation for it; it may be another consumer of the same account, a retained subscription, or a metering correction. It is listed here rather than buried.
- **The frequency and brokenness ratings in §2 are my judgement**, informed by the evidence cited in each row. I have marked them 🟢/🟡/🔴 so a reader can see exactly which are judgement calls.
- **"How many times you had to step in" has no single right definition, so I defined mine and said so.** I count a step-in as a message a human wrote that unblocked or redirected the agent. I exclude pure acknowledgements ("continue", "ok") and I exclude harness injections — task notifications, compaction summaries, and Claude Code's own skill injection, which arrives in the transcript as a user-role message but was not written by a human. Under a looser definition the numbers would be larger; under a stricter one, smaller. The script is in `evidence/stepin-kane.js`, so the classification can be changed and the number re-derived. The one thing that is not a judgement call is that **not one of the 61 run-class invocations was a human-terminal run.**
- **I did not have a live Kane CLI install for the first 9 days of the transcript**, so TTI for that first period is measured from the recorded install calls, not from a stopwatch.

### 8.4 The recommendation, in one paragraph

Kane CLI's product is better than its onboarding. The verdicts are good, the evidence pack is genuinely sealed, the failure card tells you why and now even says whose fault it is, the agent asks rather than guesses, and 0.10.13/0.10.14 have already given the platform a machine-readable `reason_code` to build a funnel on. What is missing is the *apparatus around the first run*: a readiness check a human can actually run (the `doctor` command exists — it is hidden from `--help` and it is a *mobile* doctor that exits 2 on Windows), a price on the table that matches the invoice (today a passing run is under-reported by up to 43%), a documented objective language, a saved test that can actually fail, a CLI that describes itself well enough that an agent never has to guess, and a first-run card the user can act on rather than admire. Every one of those is small. None of them is a redesign. And until the funnel logs `reason_code` and `one_liner` as distinct outcomes, the team cannot even tell whether the fixes worked — which is why the first change I would make is not a feature at all, but a metric.

---

*Prepared for TestMu AI · GTM Engineer assignment · Question 1 · 7–8 December 2026 · All timings measured on Kane CLI 0.10.14 (current release), Windows 11 / Node 22.16.0 / Git Bash.*


