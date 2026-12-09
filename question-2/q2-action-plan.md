# Question 2, Part C — The action plan

*Three pages. Segment: solo builders shipping with a coding agent. All of it hangs off one mechanism: `npx -y @testmuai/kane-setup --ref <code>`.*

---

## C1. Message

**One line.** Your agent says it's done. Kane CLI opens the app and checks it — **with a judge that isn't the agent that wrote the code.**

**The proof I would show.** Not a feature list — a run, on a real page, with the verdict on screen:

> `KANE_CLI_USER_AGENT=cursor kane-cli run "Go to http://127.0.0.1:8787/ and add the Alpine Lamp to the cart, then go to checkout, enter email sam@example.com and address 1 Harbour Road Bristol, place the order, and confirm the order id and the total charged" --agent --name aurora-checkout --max-steps 12`
>
> → **`passed`** · `result_code: 100` · 94.3 s · order id **`AUR-8312`** read off the page · total confirmed · exit code 0 · and a committed Playwright test with the live assertion `/AUR-\d+/`.
>
> *(`evidence/runs/cursor-aurora.ndjson`, `evidence/recordings/cursor-aurora-run.mp4` — my own run, 8 December 2026.)*

Behind that, four things a builder can check for themselves:

- **The judge is not the coder.** Kane CLI runs its own separate testing agent against the app. That is the whole answer to *"who decides that it's done?"* — not the thing that wrote the code.
- **TestMu's own numbers.** On the [Verification Bench](https://www.testmuai.com/research/verification-bench/) (25 workflows, ~188 stages, ~270 checks a night, October 2026): Kane authored **75%** of workflows vs **66%** (Claude Code + Playwright MCP) and **50%** (Codex + MCP); **incorrectly reported successes 0.8% vs 16.8% and 13%**. On the five cloud-console workflows: **64% vs 0% vs 0%**. Published 2 November 2026.
- **The price, next to the alternative.** [Momentic](https://news.ycombinator.com/item?id=50339913) (YC W24), which finds bugs by driving your app, prices itself in its own HN thread at **"$2.67 per bug"** — one price per *finding*. Kane charges credits per *run*, and a run returns a verdict for every flow you asked about, not for one bug. I would put both numbers on the landing page and let the builder do the arithmetic.
- **What a run costs in money, not in credits.** At the published prices — [KaneAI Starter $17 for 2,000 credits, Pro $89 for 12,000, Max $179 for 25,000](https://www.testmuai.com/pricing/) — a credit is **$0.0072–$0.0085**. My 29.33-credit run was therefore **about $0.21–$0.25**, and the trial hands you 10,000 credits. **The number a builder cares about is not 29 credits; it is about a quarter of a dollar** — and a replay of a saved test costs *"far fewer credits"* ([`testrun.md`](https://github.com/LambdaTest/kane-cli/blob/main/docs/user-guide/testrun.md)).

**The claim I would avoid.** ~~"Kane CLI replaces your test suite."~~

Not because it is weak — because **it is false, and this segment will check.** TestMu's own comparison material says it plainly: *"Not for flows you already cover in code,"* and it recommends Playwright Test for maintained deterministic coverage. The Playwright crowd is a referral source for this segment and they will find that quote. So the honest line is the one below, and I would put it on the landing page:

> **Kane CLI judges the flow you're about to call done. For flows you already cover in code, keep Playwright.**

Four smaller claims I would also refuse:

- **"Verified."** It judges your objective against the page, not the correctness of your code.
- **"AI writes your tests"** as the headline. The authoring is the interesting part to engineers; the verdict is the interesting part to builders.
- **"Kane CLI gives your coding agent a browser."** That claim is **already taken** and I would lose the thread on it. Playwright owns the *"your stable, auto-updating Chrome, with the sandbox on"* position [officially](https://x.com/playwrightweb/status/2117638981454291252); [Anthropic ships browser control natively for Claude Code](https://www.youtube.com/watch?v=rBJnWMD0Pho) (795k views); [Stagehand v4](https://news.ycombinator.com/item?id=49756671) is already selling *"2x faster than Playwright and 80% more token efficient"* against it, and [MCP-vs-CLI token cost has converged](https://dev.to/garyparker/playwright-mcp-vs-cli-token-cost-per-step-is-now-the-same-1kj7) to nothing. **The browser is the commodity. The judge is the product.** So the line above leads with the judge, not the browser.
- **"Kane CLI never gives a false pass."** TestMu's own bench puts it at **0.8%** — not zero — and there are **two open false-pass bugs in the tracker right now**: [#239](https://github.com/LambdaTest/kane-cli/issues/239), where *"You pay 0.5 ETH"* was judged equal to *"You pay 0.05 ETH"* because both parsed to `0`; and [#250](https://github.com/LambdaTest/kane-cli/issues/250), where a heading-only step is never executed and the run still reports passed. **A claim of zero is falsifiable in an afternoon, and a builder who finds the counterexample stops believing the 0.8%.** The claim I would make instead is one this segment can audit: *"One verdict in 125 is wrong. Here is the benchmark, here are the two open bugs, here is how to file one."*

---

## C2. Where — 10 real places, and what I would do in each

| # | Place | Link | What I would do there | Ref code |
|---|---|---|---|---|
| 1 | **r/ClaudeCode** | [reddit.com/r/ClaudeCode](https://www.reddit.com/r/ClaudeCode/) | **Reply-first, never pitch.** The recurring question is *"how do you check none of them broke something else?"* Answer it with a run and a committed test, not a link. Both sample replies are from here. | `post-reddit-claudecode-<slug>` |
| 2 | **r/SideProject** | [reddit.com/r/SideProject](https://www.reddit.com/r/SideProject/) | Where the segment asks *"how are you handling QA?"* — the demo repo and the creator program. This is the highest-intent subreddit in the segment and the most self-promotion-saturated, so it gets the artifact, not the adjective. | `post-reddit-sideproject-<slug>` |
| 3 | **r/vibecoding** | [reddit.com/r/vibecoding](https://www.reddit.com/r/vibecoding/) | The *"code: done, project: stuck"* thread. Post the blog piece framed as shipping proof, not as a tool announcement. | `post-reddit-vibecoding-<slug>` |
| 4 | **r/IndieDev** | [reddit.com/r/IndieDev](https://www.reddit.com/r/IndieDev/) | Where the *"20 changes a day"* thread was cross-posted — the author is exactly the segment. The creator showcase goes here. | `post-reddit-indiedev-<slug>` |
| 5 | **Hacker News — Show HN** | [news.ycombinator.com/show](https://news.ycombinator.com/show) | Launch the demo repo with the test, the generated Playwright code and the recording **in the repo**. HN rewards the artifact and punishes the pitch. Expect the "how does this differ from Playwright MCP" question — answer with the Verification Bench. | `post-hn-aurora-show` |
| 6 | **GitHub — `LambdaTest/kane-cli`** | [github.com/LambdaTest/kane-cli](https://github.com/LambdaTest/kane-cli) | **Dogfood the prove pillar on our own repo.** 271 stars, 92 open issues, updated daily — that is a live issue tracker, and a visitor can read us using the tool in it. Every issue closed with a `--name` run. **But not the evidence pack, until [#247](https://github.com/LambdaTest/kane-cli/issues/247) is fixed** — the pack's HAR keeps bearer tokens, and I am not asking the company to teach the segment to paste live credentials into a public pull request. | `repo-lambdatest-kane-cli` |
| 7 | **GitHub — `LambdaTest/agent-skills`** and **`LambdaTest/kane-testing-skills`** | [github.com/LambdaTest/agent-skills](https://github.com/LambdaTest/agent-skills) (404★) · [github.com/LambdaTest/kane-testing-skills](https://github.com/LambdaTest/kane-testing-skills) | **The skill is distributed here** — 404 stars, and an audience that self-selected for agent-facing tooling. The second repo is where the **creator template would live**: every creator forks one repo that already has the rule installed, a first `_test.md`, the GitHub Action and the badge. **It is a placeholder today** — 1 star, no README, created 2 December 2026 — so the template is work to be done, not an asset we already have. | `repo-lambdatest-kane-skills` |
| 8 | **YouTube** | [youtube.com/watch?v=_SpNUXkE0m4](https://www.youtube.com/watch?v=_SpNUXkE0m4) (*"Claude Code Made It Green. The Bug Is Still There"*) · [youtube.com/watch?v=2nlxTKEz1ZM](https://www.youtube.com/watch?v=2nlxTKEz1ZM) (*"Browser Agents Explained"*) | **Answer the video with a video:** the same flow, the run that actually checks it, side by side with the green CI. Two long-form videos a month from creators, each with its own `--ref`. | `post-yt-<video-id>` |
| 9 | **X** | [x.com/testmuai](https://x.com/testmuai/) | The thread in `q2-samples.md`, one code per post. Demo clips of the run — 20 seconds of an order id being read off a page is the whole pitch. | `post-x-<slug>` |
| 10 | **Indie Hackers** *(developer community)* | [indiehackers.com](https://www.indiehackers.com/) · [this thread on production-ready apps with AI](https://www.indiehackers.com/post/production-ready-web-apps-with-ai-skills-tools-audits-to-achieve-it-65e5f740b5) | The product-and-revenue half of the segment. The thread's title — *"Skills / Tools / Audits to achieve it"* — is the same job, described by a founder, in their words. | `post-ih-<slug>` |

**Also, because the segment reads them and they are cheap:** the official [agent guides](https://www.testmuai.com/kane-cli/agents/), [llms.txt](https://www.testmuai.com/kane-cli/llms.txt), the [Kane CLI Cookbook](https://www.testmuai.com/kane-cli/), and the developer Discords behind Claude Code, Cursor and the agent-harness community — where the answer is written where the question was asked.

**And the four places I would add to that list, with the reason:**

- **dev.to** — the long-form engineer voice, and where the measurement posts live. The segment reads them for the same reason it reads Reddit: someone measured something. The posts that travel there are the ones with a number in them — *"I measured 11 ways to give an AI agent a browser. The token bill ranged from 30k to 2.5M"* ([t4zxxx1](https://dev.to/t4zxxx1/i-measured-11-ways-to-give-an-ai-agent-a-browser-the-token-bill-ranged-from-30k-to-25m-409l)), *"AI agents open 17 million pull requests a month. I built a gate that rejects the ones that lie"* ([Sarvar Nadaf](https://dev.to/aws-builders/ai-agents-open-17-million-pull-requests-a-month-i-built-a-gate-that-rejects-the-ones-that-lie-46n7)). **This is where the Verification Bench numbers belong** — a benchmark read by people who already read benchmarks.
- **YouTube, as a creator-recruitment surface rather than an ad surface.** The channel that teaches *"Claude Code + Playwright"* already has 61,000 views ([Mansel Scheffel](https://www.youtube.com/watch?v=O4_0IaIZKFI)), the one that teaches *"Claude Code Now Has Eyes"* has 75,000 ([Eric Tech](https://www.youtube.com/watch?v=NjOqPbUecC4)), and freeCodeCamp's four-hour Playwright-and-agents course has **271,163** ([freeCodeCamp](https://www.youtube.com/watch?v=jydYq7oAtD8)). **These are the creators the creator programme should recruit** — they have already made the argument that the agent must open the app; they need one command and a case to use it with. It is also the honest measure of the category: [Anthropic's own browser video has 795,109 views](https://www.youtube.com/watch?v=rBJnWMD0Pho), so **the conversation is already mainstream and we are joining it, not starting it.**
- **Product Hunt** — [Kane CLI was #1 Product of the Day on 13 August 2026](https://www.producthunt.com/products/lambdatest/awards) (and #3 Product of the Week), so the channel is already proven for this product and I do not have to argue for it. Two reasons it belongs in the plan anyway: the audience is early adopters who install things on the day they hear about them, which is exactly the try-rate behaviour the brief asks me to measure; and **the launch page is permanent**. A Reddit post dies in a day, a HN post dies in a day, a Product Hunt launch page keeps sending people to the same URL for months. I would re-launch the creator showcase there, with the `--ref` on the link.
- **The Kane CLI showcase itself** — [`/kane-cli/showcase/`](https://www.testmuai.com/kane-cli/showcase/) already lists **195 community-submitted projects, 130 with a live demo**. It is not a place we post *into*; it is a place the segment already *browses*, and it is the one surface where the audience has already proved it will install something. **It is also the creator programme's recruitment list** (§C3.2).

---

## C3. The two programs

Both hang off the brief's own `--ref` mechanism. That is the point: **the programs are the attribution engine made operational.**

### C3.1 The Ambassador Program — *the people the segment already trusts*

The segment does not trust a vendor. It trusts the peer in the thread who shipped last week. An ambassador programme is the only way to reach a segment that has learned to be sceptical of everyone who is being paid to say something.

| | |
|---|---|
| **Who** | **15 people**, one per community in the table above. Not influencers — people who are *already answering* the verification questions where the segment gathers. |
| **How I pick them** | 6+ months of real posts in the space; has shipped something with an agent; replies with specifics rather than opinions; and will say what does not work. |
| **What they get** | 25,000 credits each (≈2.5× the 10,000-credit trial — enough to actually build with, not a token gesture); early access to releases; a public **"Kane CLI Ambassador"** badge; a private Discord channel with the product team; co-authorship on the docs; and first triage on the issues they file. |
| **What they do** | Answer the verification questions where the segment already gathers. Run the ready check for people who cannot install. **File and reproduce issues** — a reproduction is a `--name` run plus the evidence pack attached. And write the posts I will not write, because they will not sound like a company. |
| **Why it works** | Trust transfers from a person, not a badge. The proof they can offer is a repo, not a testimonial. |
| **How it is measured** | Referred installs per ambassador (`--ref`), organic mentions, issue quality (confirmed vs rejected), and clicks on the link in their replies. |
| **30-day target** | 15 ambassadors · ≥3 referred installs each · **≥40 referred installs** · ≥20 issues filed and reproduced. |
| **What it costs** | 15 × 25,000 = **375,000 credits**, a badge, a channel, and one engineer's half-day a week. |
| **The risk, stated plainly** | Ambassadors are the loudest people in the world when something breaks. That is the point of hiring them — and it is why the support line item is the one I would protect if the budget were cut, not the credits. |

**Where I get the first 15, cheaply.** There are already **20+ open-source projects** in this niche — `nuhuh`, `agent-polygraph`, `claim-check`, `MaruCheck`, `Groundtruth`, `andon`, `receipt`, `agent-done-or-not` — whose maintainers are *the segment's trusted voices* and whose whole purpose is the problem Kane CLI solves. Their median star count is 0–8; the two exceptions are `reticlehq/reticle` (1.4k, browser verification) and `2akouwu/reverify` (1.4k, a different domain). **Recruiting the people who built the stop-hooks is the cheapest credibility available**, and most of them have been asking for a real instrument for a year.

### C3.2 The Creator Program — *ship something proven*

| | |
|---|---|
| **Who** | **25 builders.** Solo founders and indie hackers. |
| **The deliverable** | **Not a post about Kane CLI.** A real app, **shipped**, with a Kane CLI test committed to the repo and a CI step that runs it. **The artifact is the proof.** A reader can clone it and re-run it; that is the difference between a demonstration and a testimonial. |
| **Why this segment, and why now** | **The demand for exactly this already exists and is unpaid.** On [r/SideProject](https://www.reddit.com/r/SideProject/comments/1vtj873/ill_test_your_app_and_tell_you_what_breaks/) one person offered to click through strangers' apps for thirty minutes and send back *"what broke, with the steps to reproduce it"* — **179 comments** on the thread. Elsewhere, a founder with ~150k lines of agent-written code is looking for *"a really great manual QA tester… someone nontechnical"* ([r/vibecoding](https://www.reddit.com/r/vibecoding/comments/1siw6tt/manual_qa_test_recommendations/)). **Humans-as-QA has become a hiring problem, and its hiring market is a comment thread.** The creator programme is that trade, industrialised: the manual click-through already happens — it just happens by accident, it is unrecorded, and nobody gets to see the test that came out of it. |
| **The inventory already exists, and it is missing our category** | The [showcase](https://www.testmuai.com/kane-cli/showcase/) lists **195 community-submitted projects, 130 with a live demo** — people who already built something with Kane CLI and told the world. By agent: **90 Claude Code, 35 Codex, 10 Cursor, 15 Muse, 7 Antigravity, 5 Kiro, 5 OpenCode, 4 Gemini, 40 other.** **And 146 of the 195 are software-checking tools, not end-user apps.** So the showcase is crowded with people who built *other test tools* — the segment's peers — and nearly empty of the *apps* the segment is trying to ship. **The creator programme is the missing category: shipped end-user apps, each with a committed test and a CI badge.** That is a category, not a campaign — and the recruitment list is already written, it is just not the right 195 people yet. |
| **What they get** | A distinct `--ref` code; the starter template repo (app + committed `_test.md` + the GitHub Action + a "Tested" section in the PR + the README badge); 25,000 credits; the badge; and a slot in the monthly showcase. |
| **The template** | One `npx` command scaffolds a project with the rule already installed for Cursor and Claude Code, a first `_test.md`, the GitHub Action and a README badge. **Nobody should have to read documentation to take part.** |
| **The showcase** | Three shipped repos a month, written up with the test and the CI badge visible. The reader clones it and re-runs it. |
| **Why credits are the right reward** | The creator needs credits to build; the proof is the marketing. So the programme is close to self-funding, and it buys attention only for work that would have happened anyway. **The arithmetic is unusually kind here:** one first run costs about **$0.21–$0.25** at published prices, and every replay after that costs *"far fewer credits"* ([`testrun.md`](https://github.com/LambdaTest/kane-cli/blob/main/docs/user-guide/testrun.md)). **A creator who ships three apps with a committed test pays for roughly one run and gets three permanent referral assets.** |
| **The anti-pattern, named** | Do not run this as a *"post about a tool"* programme. Thirty posts about Kane CLI will all die, they will all sound the same, and they will spend the segment's patience — the segment has a low tolerance for vendor posts. **Thirty repos with a committed test will each keep working for months, and every future clone of one is a demo.** |
| **How it is measured** | Repos shipped per week; `--ref` installs from creator codes; click-to-install on the showcase posts; and **creators who ship a second project** — the creator is retained, not just the artifact. |
| **30-day target** | 25 creators enrolled · 10 repos shipped · **≥60 referred installs** · 1 showcase published. |
| **What it costs** | 25 × 25,000 = **625,000 credits**, plus the template and one showcase post a month. |

### C3.3 How the two interlock — *how one adopter brings the next*

```
   ambassador  ──answers a thread in r/ClaudeCode──▶  the person asking
      ▲                                                    │
      │ credits, badge, channel                           │ sees a creator's repo
      │                                                    ▼
   creator  ◀──ships a repo with a committed test────  the badge + the --ref
      ▲                                                    │
      │ recruited from the comments on that repo            ▼
      └────────────────────────────────────────────  the install lands in
                                                        the creator's bucket
```

**The loop is a repo, not a person.** A shipped repo with a committed test, a badge and a `--ref` link in the README is a **permanent, self-replenishing referral surface** — it keeps producing installs long after the post is gone. That is the answer to "how does one adopter bring the next": the adopter's own repo brings the next, and the ambassador is there to explain what they are looking at.

**The three artefacts that make it work:** the committed `_test.md` + CI badge (the proof), the `--ref` link (the attribution), and the showcase post (the distribution).

---

## C4. Try — from seeing a post to a first run

| Step | What it is |
|---|---|
| **The hook** | Not a feature. **The 60-second recording of the run** — an order id being read off a page, with the verdict on screen. Or the failure: *"My agent said the checkout worked. It hadn't. So I made the agent open the app."* |
| **The landing point** | One page: `testmuai.com/kane-cli/start` — the recording, three lines of pitch, the trial terms (**10,000 credits / 7 days, no card**), the badge, and the one command **with that post's `--ref` already in it**. |
| **The one command** | `npx -y @testmuai/kane-setup --ref post-x-checkout-lie` — installs the CLI, signs in on the trial, installs the rule for the reader's agent (Cursor/Copilot → `AGENTS.md`; Claude Code/Codex/Gemini → the skill), and runs the ready check. |
| **The first verdict** | Under 10 minutes, on the trial, with no card. |
| **One change to that command** | It installs the CLI **and** the skill — good. But a developer who installs the CLI by hand (`npm i -g @testmuai/kane-cli`) gets **no skill at all**: `kane-cli install skill` is a separate command, and the CLI does not do it for them. **The one command has to be the only command**, or the campaign ends up measuring installs of a tool their agent has never heard of. (Part B §B2b: 4,726 CLI downloads a week against 133 for the `npx` skill package — and the *other* skill route, `kane-cli install skill`, never touches npm, so 133 is a floor.) |

**How I would know which post or community each install came from.** One code per surface, carried through install:

| Code | Surface |
|---|---|
| `post-x-<slug>` | an X post or thread |
| `post-reddit-<sub>-<slug>` | a Reddit post |
| `post-hn-<slug>` | a Show HN |
| `post-yt-<video-id>` | a YouTube video |
| `post-ih-<slug>` | an Indie Hackers post |
| `amb-<handle>` | an ambassador's link |
| `creator-<handle>` | a creator's repo or badge |
| `repo-<owner>-<repo>` | a repo badge |
| `show-<month>` | a monthly showcase |

Every install carries its code server-side, so the code resolves to a post → a person → a surface. That gives me qualified reach (segment-matched views, not impressions), click-to-install by source, and referred installs split three ways: **ambassador, creator, post**.

**And the two things I need to fix first.** Today the `AGENTS.md` / `curl` install path carries **no `--ref` at all** — so every install that arrives via Cursor, Copilot or Kiro is **unattributable** (Part B, §B4). The campaign below is not measurable until that one line is fixed. **Put the `--ref` into `AGENTS.md` and into the skill's install script, and the campaign and the attribution become the same command.**

**Second: make `npm i -g` install the skill, or at least print the command that does.** A developer who installs the CLI the documented way has a working tool that their agent knows nothing about, and the campaign will count them as a try (Part B §B5, fix 2). These two fixes have the same shape, and that shape is the whole argument: **the campaign and the product have to be the same command.**

---

## C5. Adopt

**A solo builder has adopted when, within 30 days of their first run, all three are true:**

1. A `_test.md` is **committed to a real repository** — not a scratch file, not a demo.
2. **CI runs it on PRs**, and it has gone red at least once for a real reason (a test that has never been red is not a test).
3. **A second feature was verified by a run that passed.** The tool is in the loop, not on show.

**A team has adopted when:**

1. Kane CLI runs in CI on every PR to the main branch.
2. A saved suite covers the critical flows — checkout, signup, the money path.
3. **The verdict gates the merge**: exit 1 blocks the push.
4. The PR carries a **"Tested"** section (the convention in `LambdaTest/kane-testing-skills`).
5. The evidence is a **shared artefact** — the pack committed or attached to the Test Manager project, so a colleague can read it.

**What actually moves someone from a first try to adoption: the second run.** The first run is curiosity; the second run is on a feature they care about. Three things make the second one happen, and **two of them are things I need from the company, not things I can do with a campaign:**

1. **The saved test must be replayable and fast** — and it already is. The official docs: a replay costs *"far fewer credits"*, and unchanged steps *"replay from the recording in seconds, with no LLM cost."* My own measurement: **~23 s replayed against 96.7 s cold**. **A second run has to be cheaper than the first, and it is** — which is exactly why the second run is where a user either becomes an adopter or drifts away. Say it in money on the landing page: at **$0.0072–$0.0085 a credit**, a first run is **about a quarter of a dollar** and a replay is a fraction of that.
2. **The cost must be visible and correct.** `kane-cli balance` before and after every run. **My Cursor run reported 25.83 credits and was charged 29.33** — and Question 1 measured the same thing independently (14–43% under-reporting on passing runs, always in the same direction). A builder who is told a run costs 26 credits and is charged 29 will stop running it. **This is a marketing blocker wearing a billing costume.**
3. **The verdict must be legible to a human** — the result card, not "Test passed". And it must be **the agent's job**, not the user's: the agent should run it automatically at the moment it says "done", because that is the moment the builder is not watching.

---

## C6. Timeline

### Weeks 1–2 (days 1–14) — build the machine, not the posts

| Day | |
|---|---|
| 1–2 | **The `--ref` fix** in the `AGENTS.md` install path and the skill's install script. **Blocking** — nothing below is measurable without it. |
| 1–3 | **The skill-install fix** — `npm i -g` prints, or performs, `kane-cli install skill`. One line, and it closes the largest silent leak in the funnel. |
| 2–4 | The landing page `testmuai.com/kane-cli/start`: recording, trial terms, badge, one command. |
| 3–6 | The demo repo published — storefront, committed `_test.md`, the generated Playwright test, the GitHub Action, the README badge, the recording. |
| 5–8 | The starter template repo for creators — filling `LambdaTest/kane-testing-skills`, which is a **1-star placeholder today**, so this is work to be done rather than an asset we already have. |
| 7–10 | Recruit the 15 ambassadors. |
| 8–12 | The five samples drafted and **human-reviewed**; every quoted line re-read against the live thread (see `q2-samples.md`). |
| 12–14 | First creator cohort: 25 enrolled, template issued, `--ref` codes handed out. |

### Weeks 3–4 (days 15–30) — the first posts, and the first loop

| Day | |
|---|---|
| 15 | The blog post — **from my own account, as me.** |
| 16 | The X thread. |
| 17 | Reddit: the two replies, posted **as replies in the live threads** after re-reading them, never as new posts. |
| 18 | The Reddit post to r/SideProject (the QA thread). |
| 19 | Show HN — the demo repo, with the test and the recording in the repo. |
| 20–24 | The creators ship. I reproduce each repo and confirm the test fails when it should. |
| 25 | The first showcase — three repos. |
| 26–30 | The first review against the seven metrics. **Kill what is not working at day 30, not day 60.** |

### Days 31–90 (outline)

- **Month 2** — the creator programme goes to 100; the second showcase; a 6-minute video of the run published with a `--ref` per video; **office hours in the Discord, run by an ambassador, not by me** (this is how the ambassador programme becomes self-sustaining).
- **Months 2–3** — the **team playbook** aimed at segment B: `kane-testing-skills` as the entry point, the GitHub Action, the "Tested" PR section. By day 90, a solo builder who adopted is the reason a team tries.
- **Month 3** — the ambassador cohort becomes a customer council; the first creators ship their **second** project (the retention test); a public "verified flows" gallery; the first segment-B case studies.

### What I would need from you

1. **The `--ref` in the install paths, and the skill in the CLI install.** One line in `AGENTS.md`, one in the skill's install script, one line in `npm i -g`'s output. This is the whole attribution engine *and* the whole agent-facing distribution. **Week 1, please.**
2. **A landing page** with the trial terms, the badge and the `--ref` baked into the command.
3. **375,000 credits** (ambassadors) + **625,000 credits** (creators) for month one.
4. **One engineer, half a day a week, for the ambassador channel.** The line item most likely to be cut, and the one that decides whether the programme lives.
5. **Sign-off on the wording**: *"Kane CLI judges the flow you're about to call done. For flows you already cover in code, keep Playwright."*
6. **Install-side telemetry or a server-side `--ref` counter.** The seven metrics need one of the two.
7. **A referral badge asset** (SVG + markdown snippet).
8. **20 minutes of a founder's time** to post the first showcase. The creator programme's credibility comes from a person amplifying it, not from a banner.
9. **Permission to post as myself** on Reddit, X, HN, YouTube and Indie Hackers, with the samples in `q2-samples.md` held as drafts.
10. **A decision on [#247](https://github.com/LambdaTest/kane-cli/issues/247) before the "attach the evidence pack to your pull request" story ships.** The HAR keeps bearer tokens and has no response bodies. Either it is fixed, or the campaign does not tell people to share packs publicly — and the sharing story is the referral story. **I would rather launch one week late than teach the segment to paste live credentials into a public PR.**

---

## C7. Metrics — 30-day targets, and how each is tracked

| Metric | What it measures | 30-day target | How I track it |
|---|---|---|---|
| **Qualified reach** | Views from the target segment, not impressions | **25,000** | UTM on every link, plus the `--ref` code per post; Reddit/HN referrer breakdown; where a tracker is not allowed, the `--ref` in the command is the measurement |
| **Click to install** | Share of tracked link clicks that end in an install, by source | **30%** overall; **≥40%** for `creator-*` and `amb-*` codes | Landing-page click → install, per `--ref` |
| **Try rate** | Installs that reach a first test run | **70%** | A first `run_end` within 7 days of the install, keyed on the `--ref` |
| **Agent share** | Share of first runs started by a coding agent | **95%** | `KANE_CLI_USER_AGENT` on the first run. This should be near 100% because the rule file requires the tag — which is why it is a **sanity metric, not a growth metric**. Below 80%, the rule file is not being read. |
| **Adoption rate** | Activated users meeting the adoption definition within 30 days | **25%** | The three conditions in §C5, checked in the repo: a committed `_test.md`, a CI run that has gone red for a real reason, and a second passing run |
| **Organic mentions** | Unprompted Kane CLI mentions on X and Reddit, per week | **15/week** by week 8 | A daily sweep of the named subreddits and X search. **Unprompted only** — a mention inside a thread that is replying to our own post does not count |
| **Referred installs** | Installs that came from another user's link, repo or post | **120 of 300 installs (40%)** | `--ref` codes, split `amb-*` (40) / `creator-*` (60) / post (20) |

**The roll-up these imply:** ~1,000 tracked clicks at 30% → **300 installs** → 70% try rate → **210 first test runs** → 25% adoption → **~52 builders adopted** → **120 referred installs**, of which **100 come from the two programmes** rather than from posts.

**And the two numbers I would hold myself to beyond the metrics:** how many of the 10 creators ship a **second** project, and how many ambassadors are still answering threads in week 12. Everything above is a vanity graph; those two are the business.

**And one metric the brief does not list, which I would add anyway: skill install rate.** Question 1 calls it out, and it is the number that predicts *Agent share* — the metric that actually says whether the tool is in the loop rather than on show. If `Agent share` is 95% because the rule file requires the runtime tag, that is the file working. If it is 95% because the *skill* was installed and the agent reaches for the tool on its own, that is the product working. **Those are different numbers wearing the same label, and the campaign needs to know which one it is buying.**
