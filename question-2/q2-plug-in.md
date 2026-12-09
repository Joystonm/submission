# Question 2, Part B — How Kane CLI plugs into the way they already build

*One page. Every claim in here is either cited or comes from a run I made on 8 December 2026.*

---

## B1. The workflow, and the eight points where Kane CLI belongs

This is the workflow the brief describes: *prompt → the agent writes the code → the app runs → the change is reviewed → a pull request opens → CI runs → it ships.* Here is that flow with the Kane CLI fit points marked. **`[T]` marks the trigger** — the event that should make the agent reach for Kane CLI on its own.

```
 ┌─────────────────────────────────────────────────────────────────────────────────────┐
 │  1. PROMPT                                                                       │
 │  "add a checkout flow to my shop"                                                 │
 └───────────────────────────────┬─────────────────────────────────────────────────────┘
                                 ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────┐
 │  2. AGENT WRITES THE CODE                          ◄── the app is running locally │
 └───────────────────────────────┬─────────────────────────────────────────────────────┘
                                 ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────┐
 │  3. THE AGENT SAYS "DONE."                                                          │
 │                                                                                    │
 │      ★ FIT POINT 1 ── the agent runs the objective against the real app            │
 │        before it is allowed to call the task complete.                             │
 │        TRIGGER [T]: the agent is about to report success.                          │
 │        kane-cli run "add the Alpine Lamp to the cart, check out, confirm the      │
 │        order id and the total charged" --agent                                    │
 └───────────────────────────────┬─────────────────────────────────────────────────────┘
                                 ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────┐
 │  4. THE CHANGE IS REVIEWED                                                         │
 │                                                                                    │
 │      ★ FIT POINT 2 ── a reviewer asks "does this actually work?"                  │
 │        TRIGGER [T]: a human types "can you verify" / "did you test this?"        │
 │        kane-cli testrun run .testmuai/tests/<name>_test.md --agent                │
 └───────────────────────────────┬─────────────────────────────────────────────────────┘
                                 ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────┐
 │  5. A PULL REQUEST OPENS                                                          │
 │                                                                                    │
 │      ★ FIT POINT 3 ── the PR body gets a "Tested" section and the committed       │
 │        _test.md plus its output-<stem>/ folder, so the reviewer can replay it.    │
 │        TRIGGER [T]: the PR is opened.                                             │
 │                                                                                    │
 │      ★ FIT POINT 4 ── the agent refactors something it wrote last week.           │
 │        TRIGGER [T]: a diff touches code a saved test already covers.               │
 │        kane-cli testrun run --agent --headless   ← regression, in ~23 s            │
 └───────────────────────────────┬─────────────────────────────────────────────────────┘
                                 ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────┐
 │  6. CI RUNS                                                                      │
 │                                                                                    │
 │      ★ FIT POINT 5 ── the official GitHub Action runs the committed suite in CI.  │
 │        TRIGGER [T]: the PR is pushed.                                             │
 │        github.com/LambdaTest/kane-cli/tree/main/integrations/github-action/       │
 │        kane-cli-browser-run                                                        │
 │        Exit 0 = green. Exit 1 = red. Exit 2 = "did not start", not a failure.     │
 └───────────────────────────────┬─────────────────────────────────────────────────────┘
                                 ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────┐
 │  7. IT SHIPS                                                                       │
 │                                                                                    │
 │      ★ FIT POINT 6 ── the same objective against staging, before promotion.       │
 │        TRIGGER [T]: the deploy pipeline is green and the release is one click     │
 │        away. kane-cli run "check the order confirmation shows a total charged"    │
 └───────────────────────────────┬─────────────────────────────────────────────────────┘
                                 ▼
 ┌─────────────────────────────────────────────────────────────────────────────────────┐
 │  8. IT IS LIVE                                                                     │
 │                                                                                    │
 │      ★ FIT POINT 7 ── the same objective against production, nightly.              │
 │        TRIGGER [T]: a deploy lands.                                                │
 │                                                                                    │
 │      ★ FIT POINT 8 ── a user reports a bug. Reproduce it and attach the proof.    │
 │        TRIGGER [T]: someone files an issue with a description of what broke.       │
 │        kane-cli run "reproduce the checkout bug the user described at <url>"        │
 │        → a sealed .evidence pack you can attach to the issue.                      │
 │                                                                                    │
 │      ★ FIT POINT 9 ── the same objective on a phone.                               │
 │        TRIGGER [T]: the feature ships to Android or iOS.                           │
 │        kane-cli run "<same objective>" --target android|ios                        │
 └─────────────────────────────────────────────────────────────────────────────────────┘
```

**Why fit points 1 and 8 matter more than the rest.** Fit point 1 is the whole pitch: it is the moment the segment already has a stake in, because the agent is about to tell them the work is finished and they have no way to check. Fit point 8 is the moment they already lose money.

---

## B2. The ways Kane CLI gets into that workflow today

| # | Surface | What it is | How you get it | Verified |
|---|---|---|---|---|
| 1 | **Terminal** | The CLI itself. `npm install -g @testmuai/kane-cli` (Node 18+), or `brew install LambdaTest/kane/kane-cli`. | `npm i -g @testmuai/kane-cli` | ✅ in use |
| 2 | **Skill — Claude Code** | `~/.claude/skills/kane-cli/` — a 39,735-byte `SKILL.md`, **24 reference documents**, and `scripts/preflight.sh` (8,226 bytes) + `scripts/preflight.ps1` (9,395 bytes) that run a ten-section readiness check. 437 KB in total. | `kane-cli install skill` | ✅ `{"status":"already-installed","version":"0.1.4"}` |
| 3 | **Skill — Codex CLI / Gemini CLI** | Same bundle, installed to those hosts' own skill directories. | `kane-cli install skill`, or `npx @testmuai/kane-cli-skill` | ✅ reported as `installed_targets: 3` |
| 4 | **Project rule — Cursor, Copilot, Kiro** | `AGENTS.md`, the plain-English rule file any agent that can run a terminal command will read. | `curl -fsSL https://www.testmuai.com/kane-cli-agent/AGENTS.md >> AGENTS.md` | ✅ 21,427 bytes, installed at `.cursor/rules/kane-cli.mdc` |
| 5 | **CI** | The official GitHub Action. | `LambdaTest/kane-cli` → `integrations/github-action/kane-cli-browser-run` | ✅ confirmed in the official agent index |
| 6 | **Plugin directory** | Runtime plugins, e.g. `kane-cli plugin install remote-execution` for cloud device runs. | `kane-cli plugin install <name>` | ✅ in `AGENTS.md` |
| 7 | **Cloud / real devices** | Android and iOS on real hardware, no local setup. | `kane-cli run "<objective>" --remote --target android\|ios` | ✅ in `AGENTS.md` |
| 8 | **Programmatic** | NDJSON on stdout, one JSON object per event. Exit codes: `0` pass, `1` fail, `2` nothing ran, `3` timeout/cancel. | `--agent`, or `KANE_CLI_USER_AGENT=<runtime>` | ✅ used for every run below |

**The one-line distinction that matters:** the *skill* teaches the agent how to think about verification; the *rule file* only tells it what to type. Only Claude Code, Codex CLI and Gemini CLI get the first one.

---

## B2b. The full install surface, audited — and the one number that changes the plan

The table above is what the brief asked for. This is what I found when I went looking for *every* route rather than the advertised ones. Each row is a route I opened and checked, not a route I was told about.

| Group | Routes I found and checked | What it means |
|---|---|---|
| **Package managers** | `npm i -g @testmuai/kane-cli` (**v0.10.15**, published 8 Dec 2026, **85** published versions) · `brew install LambdaTest/kane/kane-cli` · `install.sh` | The CLI is the product. This is where the volume is. |
| **The skill** | `kane-cli install skill` → **exactly three** directories on my machine: `~/.claude/skills/kane-cli`, `~/.agents/skills/kane-cli`, `~/.gemini/skills/kane-cli` · `npx @testmuai/kane-cli-skill` → the same three | Claude Code, Codex CLI and Gemini CLI get the skill. **Nothing else does.** |
| **The rule file** | `curl -fsSL https://www.testmuai.com/kane-cli-agent/AGENTS.md >> AGENTS.md` — 21,427 bytes, **no installer, no `--ref`** | The only route for Cursor, Copilot, Kiro and anything else that reads a rule file. |
| **Plugin & marketplace directories** | `LambdaTest/kane-claude-plugin` (**0★**, 2 open issues) · `LambdaTest/mcp-server-guide` (2★) · hosted MCP at `https://mcp.lambdatest.com/mcp` · per-host folders (`.cursor-plugin/`, `gemini-extension.json`, `kimi.plugin.json`, `.codebuddy-plugin/`, `opencode/`, `antigravity/`) · `@testmuai/opencode-plugin` | **Kane CLI is a skill, not an MCP tool.** The MCP route gives you TestMu's other tools, not Kane CLI. |
| **CI** | `LambdaTest/kane-cli-run` (the GitHub Action, **0★**) · `kane-cli-browser-run@main` and `kane-cli-pr@main` · recipes for GitHub / GitLab / Jenkins / Bitbucket / Docker (no CircleCI, no Azure) | The Action is real, documented, and has 0 stars. |
| **Setup wrapper** | `npx -y @testmuai/kane-setup --ref <code>` | **The only route that carries attribution.** |
| **Communities** | `npx agentskillsforall add …` (third-party) · Kiro Powers · Antigravity · Context7 · the Claude Code marketplaces `LambdaTest/kane-claude-plugin` and `LambdaTest/mcp-server-guide` | Third-party reach, not first-party reach. |

**The number that changes the plan.** Weekly npm downloads, 1–7 December 2026:

| Package | Downloads | Share of the three |
|---|---|---|
| `@testmuai/kane-cli` | **4,726** | 96.1% |
| `@testmuai/kane-cli-skill` | **133** | 2.7% |
| `@testmuai/kane-setup` | **57** | 1.2% |

**The skill does not come with the CLI.** `kane-cli install skill` is a separate command; `npm i -g @testmuai/kane-cli` installs the binary and nothing else. So a developer who installs the CLI the documented way ends up with a working tool and an agent that has never been told it exists.

*A caveat I have to state, because the numbers above invite the wrong conclusion:* there are two skill routes, and **one of them does not touch npm** — `kane-cli install skill` writes straight to those three directories. So 133 counts only the `npx @testmuai/kane-cli-skill` route, and **the true skill install count is 133 plus an unknown number from the in-binary installer.** The CLI figure and the `kane-setup` figure are true counts. What the table supports is not "the skill is at 2.7%"; it is the weaker and more useful claim: **the CLI and the attribution wrapper are the routes with volume, and the skill is the route we cannot count.** Either way the conclusion for the plan is the same, and it does not depend on the ratio being exact:

- **A post that says "npm install this" acquires a user. A post that says "paste this and your agent will check its own work" acquires an adopter.** The skill is the distribution mechanism for the product's actual promise — an agent that reaches for the tool on its own — and it is the route with no volume and no measurement.
- **At 1.2% of npm installs carrying attribution, the campaign would be measuring almost nothing.** Which is why B5 calls the `--ref` fix blocking.

---

## B3. Two tools, set up, and the moment it gets used — from my own run

Both of these are in `evidence/`. I ran them on **8 December 2026** against a small storefront I wrote for the purpose (`demo/aurora-shop/index.html` — catalogue, cart, checkout, order confirmation; no network dependencies). The app was served on `http://127.0.0.1:8787/` and I confirmed it returned HTTP 200 *before* spending any credits.

### Tool 1 — Cursor

**Setup.** Cursor does not take the skill. It takes the rule file:

```bash
curl -fsSL https://www.testmuai.com/kane-cli-agent/AGENTS.md >> AGENTS.md
# or, as a project rule:
curl -fsSL https://www.testmuai.com/kane-cli-agent/AGENTS.md > .cursor/rules/kane-cli.mdc
```

**The moment it gets used.** The agent reads the rule, and the rule tells it to tag every command with its runtime. So the command is:

```bash
KANE_CLI_USER_AGENT=cursor kane-cli run \
  "Go to http://127.0.0.1:8787/ and add the Alpine Lamp to the cart, then go to
   checkout, enter email sam@example.com and address 1 Harbour Road Bristol,
   place the order, and confirm the order id and the total charged" \
  --agent --name aurora-checkout --max-steps 12
```

**What came back** (`evidence/runs/cursor-aurora.ndjson`, 30 events):

| | |
|---|---|
| Verdict | **`passed`** · `result_code: 100` · `reason_code: success.complete` |
| One-liner | `placed an Alpine Lamp order on the store site` |
| Duration | **94.3 s** |
| Final state | `order_id_shown: true`, `total_charged_shown: true` |
| Order id it read off the page | `AUR-8312` |
| Exit code | `0` |
| Credits | CLI reported **25.83**; `kane-cli balance` actually dropped **29.33** (38.0022 → 8.6705) |

And it left behind a **real Playwright test** — `evidence/run-output/playwright-python-code/test.py`, 5,966 bytes, with live assertions rather than a stub:

```python
await testmu.textual_analyzer(page,
    wrapped_js="... /AUR-\\d+/.test(el(5).innerText) ...",
    query='whether the order ID is present in the order confirmation paragraph',
    expected_value='true')
```

That is the thing a solo builder actually wants: not a screenshot, but a test that fails next time.

### Tool 2 — Claude Code

**Setup.** Claude Code gets the full skill, not just the rule:

```bash
kane-cli install skill
```

**The moment it gets used.** Two parts, and they are different in kind:

**(a) The ready check.** The skill's own instruction is *"Before the first kane-cli command of a session, run the preflight script that ships with this skill and show the ready card."* So the first thing that happens in a Claude Code session is not a run — it is `sh ~/.claude/skills/kane-cli/scripts/preflight.sh`. Ten sections, 4.8 s of real work, and on my machine every one of them green:

| Section | Result |
|---|---|
| `## version` | `0.10.14` |
| `## whoami` | ✓ Authenticated · oauth · token valid |
| `## balance` | `Available credits: 8.6705` |
| `## settings` | project `01KB2TEA3SAXGRD6E2J40AN24K`, mode `testing`, target `desktop` |
| `## link` | `none` |
| `## agent-config` | onboarding completed `2026-11-14T10:10:56.365Z` |
| `## env` | `MINGW64_NT-10.0-26300`, node `v22.16.0` |
| `## chrome` | found at `/c/Program Files/Google/Chrome/Application/chrome.exe` |
| `## app` | port 3000, port 5173 |
| `## tests` | `count=1` |

**(b) The run itself.** The skill then tells the agent to launch with its runtime tag and to return the result card, not a one-line "Test passed":

```bash
KANE_CLI_USER_AGENT=claude-code kane-cli run "<the same objective>" --agent --name <name>
```

**The honest difference between the two tools, which is the finding:** Cursor got a 21 KB rule and produced a *correct, complete, replayable test* in one command. Claude Code got a 437 KB skill — a 39,735-byte `SKILL.md`, **24 reference documents** and two preflight scripts — with a ready check and a result-card contract, and in my 35-day build it took **six human step-ins before the tool produced a single verdict**. The rule is enough to make a tool work. The skill is what makes it work *repeatedly*, and the difference between those two is worth roughly a day of setup and a lot of context. **Ship the rule to everyone; ship the skill to the people who will use it more than once.**

*(The full 35-day measurement is in Question 1: `question-1/q1-activation-plan.md`, section 5.1.)*

---

## B4. What is missing

**Missing moments — where Kane CLI should be present and is not:**

1. **The preflight does not ship with `AGENTS.md`.** The ten-section readiness check lives in the Claude Code skill. On Cursor, Copilot or Kiro the agent has the instructions but not the safety net, so its first command can fail on "not signed in" or "Chrome not found" and burn a run.
2. **There is no `--ref` on the AGENTS.md / curl install path.** The brief's own tracking command is `npx -y @testmuai/kane-setup --ref <code>`. Every install that arrives via `curl … >> AGENTS.md` is therefore **unattributable** — we cannot tell which post, community or video produced it. On a marketing plan that depends on attribution, this is the single most expensive gap in the funnel.
3. **The skill installs user-level, not project-level.** `kane-cli install skill` writes to `~/.claude/skills/kane-cli/`. A builder who clones a repo that wants Kane CLI gets no instruction from the repo, and the skill is not version-controlled with the project.
4. **The committed `_test.md` is a stub — and the tool's own event overstates it by 50×.** From my Cursor run: `aurora-checkout_test.md` is **305 bytes** and contains only the objective text as a single step. The assertions — the part a reviewer would want to read — live in `output-aurora-checkout/playwright-python-code/test.py`, which is in this folder as [`evidence/run-output/playwright-python-code/test.py`](evidence/run-output/playwright-python-code/test.py); the 305-byte stub the tool committed is at [`demo/aurora-shop/.testmuai/tests/aurora-checkout_test.md`](demo/aurora-shop/.testmuai/tests/aurora-checkout_test.md). A reviewer who opens the committed file sees a sentence, not a test. *(This is the same class of defect Question 1 found independently on a different flow: a 198-byte `_test.md` with `expected_value: ''`.)*
   **And the CLI's own log disagrees with the disk.** The `test_md_bundle_sync` event for that run reads:

   ```json
   {"type":"test_md_bundle_sync","status":"ok","path":"…\\.testmuai\\tests\\aurora-checkout_test.md","bytes":15523}
   ```

   The file at that path is **305 bytes**. Whatever the `bytes` field is counting — the bundle it pushed, the flow definition it serialised — it is not the size of the file it names, and a marketing page that says *"Kane CLI commits a 15 KB test bundle to your repo"* would be quoting the tool's own log against the tool's own output. **I would quote 305 bytes, because that is what lands in the repo.**
5. **No CI step in any starter repo.** The official GitHub Action exists and is not wired into anything a new project starts from.
6. **No mobile in the default first run.** `--target android|ios` needs KaneAI Max or a paid plan. A solo builder's first run is web-only, so the third pillar is invisible at activation.
7. **The evidence pack lands in the user's home directory** (`~/.testmuai/kaneai/sessions/<id>/evidence/*.evidence`). Nothing tells a team where the proof is, and nothing puts it in the PR.
8. **`kane-cli doctor` is not on the help page** and is a mobile-only doctor that exits `2` on Windows. The one command that sounds like "check my setup" is the wrong command.
9. **The rule file is nine releases stale, and every agent curls it at runtime.** `AGENTS.md` documents `kane-cli 0.10.6` and says it was last checked on **20 November 2026**. npm shipped **0.10.15 on 8 December 2026** — the 85th published version. The rule file is not a versioned document; it is a `curl` of whatever is on the web that minute, and the agent re-reads it every session. Nine releases of drift is nine releases of an instruction the agent is following that the tool has already moved past.
10. **The plugin directories are not yet a working channel.** `LambdaTest/kane-claude-plugin` has **0 stars and 2 open issues** — one of them (#14, 4 December 2026) is that the plugin's skill folder crashes OpenAI's plugin scanner. The submission to the `awesome-copilot` catalogue (#6383) opened **12 November 2026**, was approved, and was then **reopened with the approval withdrawn on 2 December 2026**; the generated listing PR (#6732) was closed unmerged. And `LambdaTest/kane-cli-run` — the GitHub Action I tell people to put in their pipeline — has **0 stars**. Every one of these is a route where a marketing click could have landed and did not.
11. **The hosts the brief names get the rule and nothing else.** The brief says *"agents.md for Cursor and Copilot"* — that is correct, and it is the whole of it. There is no skill, no plugin and no first-party path for Cursor, Copilot, Windsurf, Cline, Roo Code, Zed, JetBrains, Aider, Goose or Kilo. Those developers get the 21 KB rule file, they get **no `--ref`** (gap 2), and they get **no preflight** (gap 1). They are the largest reachable population and they are the least served.
12. **Two rule files, two levels of instruction.** The skill says *"Never write test cases by hand. Do NOT use Playwright, Puppeteer, or Selenium directly."* `AGENTS.md` says *"Use `kane-cli` for real-browser checks unless the user names another tool."* The skill is absolute; the rule file is conditional. They are not contradictory, but a host that has both has to reconcile them, and nothing tells it how. (Note the nuance, because it matters for the pitch: the prohibition is on the *agent* writing tests by hand. The tool still emits Playwright — the run in B3 left a Playwright file behind.)
13. **Two false-pass bugs and a credential leak are open right now.** [#239](https://github.com/LambdaTest/kane-cli/issues/239) — *"Assert marked passed although Kane's stored value and summary contradict it"* — a decimal-parsing bug where *"You pay 0.5 ETH"* was judged equal to *"You pay 0.05 ETH"*, because both parsed to `0`. [#250](https://github.com/LambdaTest/kane-cli/issues/250) — *"testmd: heading-only step is never executed, yet run reports passed (0 skipped)"*. Both open. And [#247](https://github.com/LambdaTest/kane-cli/issues/247) — *"Evidence pack HAR has no request or response bodies, but keeps bearer tokens in headers"*, where the reporter found **none of 116 responses had body content** and live `Authorization` headers retained. **I would not build a campaign that asks people to attach evidence packs to public pull requests until #247 is fixed.** That is a marketing constraint, not an engineering one: the "prove" pillar is the shareable artefact, and the sharing story is the referral story.

**Where it is the wrong fit — and I would say so in the marketing:**

1. **Flows you already cover in code.** TestMu's own comparison is explicit: *"Not for flows you already cover in code,"* and it recommends Playwright Test for maintained deterministic coverage. **Kane CLI judges the flow you are about to call done. For flows you already cover in code, keep Playwright.** Claiming otherwise would be the fastest way to lose a Playwright user.
2. **Unit and integration tests.** They belong in the repo, they cost no credits, and they are deterministic.
3. **Load, performance and soak testing.** Not a Kane job.
4. **Exploratory bug discovery at scale.** TestMu's own Verification Bench says it measures *test authoring and result accuracy, not exploratory bug discovery*.
5. **High-stakes regulatory evidence.** The packs are sealed and replayable; they are not signed attestations. For provenance, use a provenance tool.
6. **A team with a real QA function.** That is a different buyer with different needs — and it is the *second* segment, not the first.

---

## B5. What I would fix first, and why it is a marketing decision not an engineering one

**Fix 1 — put the `--ref` in the install paths.** Fixes 1 and 2 above are worth more than any campaign I could run, because they are the difference between a **measurable funnel** and an **unmeasurable one**. Every install that arrives through `AGENTS.md` today is invisible to me. If the marketing plan in Part C is going to report *click-to-install*, *try rate* and *referred installs*, the install path has to carry a source code — and today only the `npx … --ref` path does.

That is the whole argument for putting the `--ref` code into `AGENTS.md` and into the skill's install script: **the campaign and the attribution have to be the same command.**

**Fix 2 — install the skill in the same command as the CLI.** This is the one I did not expect to matter, and the npm numbers in B2b are why it does. `npm i -g @testmuai/kane-cli` gives a developer a working tool and an agent that has never heard of it. The skill is what makes the agent reach for the tool unprompted, and that is the product's entire claim. **Make `npm i -g` print the skill command, make the skill a post-install step, or make `kane-setup` do both.** One of the three, and most of the promotion problem in Part C1 dissolves.

**Fix 3 — make the replay the visible default, because it is the cheap half of the product.** The official docs are precise about this and I am quoting them rather than inferring: a **replay** of a saved test costs *"far fewer credits"* ([`docs/user-guide/testrun.md`](https://github.com/LambdaTest/kane-cli/blob/main/docs/user-guide/testrun.md)), and unchanged steps *"replay from the recording in seconds, with no LLM cost"* ([save a verified run as a committed test](https://www.testmuai.com/kane-cli/agents/save-a-test/)). My own measurement agrees on the time: **~23 s replayed against 96.7 s cold**. The cost curve *is* the adoption curve — the first run is curiosity, the second run is the habit, and the second run is the cheap one. A landing page that leads with *"run it again for a fraction of the cost"* is both more honest and more persuasive than one that leads with a credit number.
