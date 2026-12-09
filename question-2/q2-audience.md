# Question 2, Part A — The target audience

*One page. Every statement is either a link to a real post or something I measured myself.*

---

## A1. The four segments, and which one I would go after first

The brief offers four starting points. Here they are, scored on the only thing that matters for a first campaign — **can a stranger's blog post turn this person into a running user, without anyone's permission?**

| Segment | Who they are | What they already have | What stands between them and a first run | Fit for me |
|---|---|---|---|---|
| **A. Solo builders shipping with a coding agent** | One person, no team, agent writes most of the code | A coding agent, a deploy script, no QA function at all | **Nothing.** No approval, no procurement, no security review, no CI to integrate with | ✅ **First** |
| B. Product engineers on teams | Agents write much of the code on a real team | CI, a review process, a QA team | Their manager's roadmap; the team's existing test framework | Second |
| C. Testers / SDETs moving to agent-driven testing | Testing is their job | A test framework, a test plan, a budget | A tool decision with a procurement tail; they need to *replace* something, not add to it | Third |
| D. Engineering leads who decide what agents may use | One person, many agents, real blast radius | Policy, allowlists, a vendor process | Security review, legal, a quarterly budget cycle | Fourth |

**I am going after A: solo builders shipping with a coding agent.** Four reasons:

1. **There is no gatekeeper.** The buyer, the user and the person who decides to try are the same person, at 11pm, with an app that is almost working. Segment B needs a team's agreement, C needs a testing budget, D needs a procurement cycle. A needs a `curl`.
2. **Their pain is total, and their tooling is zero.** A solo builder with an agent writing 90% of their code has 100% of the verification burden and 0% of the verification infrastructure. Everyone else in the table already has *some* answer, even if it is the wrong one.
3. **They build in public.** This segment posts what they built, what broke, and what they paid for. It is the only one of the four where a customer is also the distribution channel — which is exactly what the `--ref` mechanism in the brief assumes.
4. **They are the top of the funnel for B and D.** The official `LambdaTest/kane-testing-skills` repo is written for teams ("tests in the repo's existing framework", "results only from a runner's exit code", "a *Tested* section in the PR"). A solo builder who adopts the CLI with a committed `_test.md` and a CI step is already halfway to being the team champion.

**The obvious objection, answered:** solo builders churn and do not pay. True — and I would not start with a paid plan. I would start with the **trial (10,000 credits / 7 days)** and the **skills repo**, and treat the segment as the acquisition channel for segments B and D, not as the revenue segment. The creator program in Part C is the mechanism: a solo builder who ships a repo with a committed Kane CLI test is a reference implementation for a team.

---

## A2. How they build and ship today

**The tools.** A coding agent (Claude Code, Cursor, Codex) in a terminal or an IDE. A framework the agent chose (Next.js, Vite+React, Rails, Django). Git and GitHub. A deploy button — Vercel, Netlify, Railway, Fly, or a VPS. A database — Supabase, Postgres, PlanetScale. Some Stripe. A domain.

**A normal day**, from the threads people actually write about it:

- Morning: open the repo, write a prompt, walk away. The agent writes the feature.
- Midday: read the diff. The threads are clear that reading the diff is the *main* activity — one commenter puts it as reviewing *"actual code what it writes and what is affected,"* which they credit with preventing *"95% of errors"* ([r/SideProject](https://www.reddit.com/r/SideProject/comments/1vlyosz/solo_devs_how_are_you_handling_qa_anyone_using_ai/)). That is a person acting as the test suite.
- Afternoon: fix what the diff review found, because the agent got it wrong. Ask the agent to fix it. Read the diff again.
- Evening: click deploy. Watch the deploy logs. Hope.

**What they do about testing now.** This is the important part, and the answer is: **almost nothing, and they know it.** The tooling has not caught up with the agents. [r/SaaS](https://www.reddit.com/r/SaaS/comments/1uo1tlv/does_anyone_have_a_good_qa_protocol_for_vibecoded/) has a standing thread literally titled *"Does anyone have a good QA protocol for vibe-coded software to cut down [on bugs]?"* The best-practice answer that has emerged is manual: *"Humans and AI both ship bugs but if you actually care about preventing bugs you'll look at the code yourself or get another person to"* ([r/vibecoding](https://www.reddit.com/r/vibecoding/comments/1o9sprj/the_problem_with_vibe_coding_debugging_in/)).

The best workaround I found is red-green discipline — every agent must *"write a test that's proven to fail first (revert the fix, watch it fail, restore)"* before it opens the PR ([r/saasbuild](https://www.reddit.com/r/saasbuild/comments/1w8xbgc/im_a_solo_founder_shipping_with_a_fleet_of_ai/)). That is the right instinct and it is exactly what Kane CLI's `--name` + saved-test + replay model automates. But almost nobody is doing it, because doing it by hand is slow.

**The state of the art is being invented in public, badly, in about thirty different repos.** I found **20+ projects** that all claim to solve the same problem — "stop the agent saying *done* when it isn't". Median star count across them is **0–8**. Only three have traction, and one of those ([`reverify`](https://github.com/2akouwu/reverify), 1.4k★) is a binary-analysis tool, a different problem entirely). The single closest competitor is [`reticlehq/reticle`](https://github.com/reticlehq/reticle) (1.4k★, Apache-2.0): *"Your AI agent says 'done.' Reticle finds out if that is true."* Its own docs say it is *"not a screenshot tool and not a browser automation library"* and that it has *"no model of its own for the verify loop."* Every one of these tools checks **the agent's own report** — the log, the diff, the exit code, the session transcript. **Not one of them opens the app.**

**But that set is not the whole market, and a plan built on that claim would fall over the first time somebody replied "what about Momentic?"** So, before the segment, the adjacent class.

---

## A2b. The adjacent class — and the claim I would not make

There is a whole layer of products I did not have in my first pass: **ones that drive your app to find bugs.** Two of them are YC-backed and well funded, and one of them is Anthropic's own browser feature. A GTM plan that has not met them is not a plan, it is a wish.

| Product | What it is | Where it runs | What it leaves behind | Proof it is real |
|---|---|---|---|---|
| **[Momentic](https://news.ycombinator.com/item?id=50339913)** *(YC W24)* | *"Agents that catch bugs by using your app"* | Their cloud SaaS; your app deployed and reachable | A bug report | Launch HN, 2 Nov 2026 — **168 points, 136 comments**. Priced in-thread at **"$2.67 per bug"** |
| **[Ghostship](https://news.ycombinator.com/item?id=45215032)** *(YC S25)* | *"AI agents that find bugs in your web app"* | Their cloud SaaS | A bug report | Launch HN, 11 Sep 2025 — 53 points, 23 comments |
| **[ProofShot](https://news.ycombinator.com/item?id=47499672)** | *"Give AI coding agents eyes to verify the UI they build"* | Its own CLI | A screenshot record | Show HN, 24 Mar 2026 — 161 points, 106 comments |
| **[Stagehand v4](https://news.ycombinator.com/item?id=49756671)** *(Browserbase)* | Browser automation *"2x faster than Playwright and 80% more token efficient"* | Its own library | Whatever you script | Show HN, 18 Sep 2026 — 155 points, 41 comments; **24k★, 4M monthly npm downloads** |
| **[web-eval-agent](https://news.ycombinator.com/item?id=43822659)** *(E2B)* | *"Let the coding agent debug itself"* | Its own CLI | A report | Show HN, 28 Apr 2025 — 84 points, 12 comments |
| **[Intuned](https://news.ycombinator.com/item?id=48445171)** *(YC S22)* | *"Build and run reliable browser automations as code"* | Its own service | Code | Launch HN, 8 Jun 2026 — 117 points, 58 comments |
| **[caw](https://www.reddit.com/r/ClaudeCode/comments/1y9z7op/caw_ask_claude_code_for_a_web_test_in_one/)** | Record once, replay with Playwright, **no AI, no tokens** | Your machine, in CI | A replayable test | Show HN-adjacent, r/ClaudeCode, 1 Dec 2026 |
| **[Anthropic — browser control for Claude Code](https://www.youtube.com/watch?v=rBJnWMD0Pho)** | Claude drives the browser itself | Inside Claude Code | A session | **795,109 views** on the official video — the mindshare for this category is already taken |

**So the claim "Kane CLI gives your coding agent a browser" is gone.** It is not true as a differentiator: Playwright owns the *"your stable, auto-updating Chrome, with the sandbox on"* position [officially](https://x.com/playwrightweb/status/2117638981454291252), Anthropic ships it natively, and Stagehand is already selling token efficiency against it — a pitch that has [converged to nothing](https://dev.to/garyparker/playwright-mcp-vs-cli-token-cost-per-step-is-now-the-same-1kj7) because MCP and CLI now cost the same per step. If I ran that claim, the first informed reply would kill the thread.

**What survives the competition — three things, and I would build the whole message on them:**

1. **The judge is not another agent that can be agreeable.** Momentic and Ghostship are *AI agents that find bugs* — an AI grading an AI. That is precisely the population the [Verification Bench](https://www.testmuai.com/research/verification-bench/) measures, and on it Kane reported **incorrect successes 0.8%** against **16.8%** and **13%**. The class I am competing with is where the false green lives.
2. **It runs inside the terminal the agent is already in.** No account, no dashboard, no second browser session, no MCP server to mount, no new IDE: `KANE_CLI_USER_AGENT=cursor kane-cli run "…" --agent`. A Momentic user has to leave their editor, sign up, and point a cloud service at a deployed app.
3. **It leaves an artefact, not a report.** A committed Playwright test and a sealed evidence pack in the repo. `caw` proves the demand for that shape — *"records the test once… replays it with Playwright, locally and in CI, without AI and without tokens"* — and a bug report you cannot re-run is a story.

**The objection from inside the class, which I would quote rather than hide.** In Momentic's own HN thread:

> *"how often the tool says pass on a flow that is already broken, and a silent pass is worse than a flaky test, since the flaky one at least makes some noise."*
> — [u/daniiel](https://news.ycombinator.com/item?id=50339913)

> *"Agent written assertions drift to whatever is stable to assert: page copy, a fixed config value, an element existing. Those stay green through a redesign that breaks the flow, so the suite told me nothing."*
> — [u/haukebri](https://news.ycombinator.com/item?id=50339913)

That second one cuts at me, because the Playwright test Kane CLI leaves behind *is* agent-written. My answer, and I would give it in the open: **the verdict does not come from that assertion.** The verdict comes from the runtime observation of the rendered page — the order id was read off the confirmation screen and pattern-checked — and the assertion is the bonus artefact, not the evidence. If the page said something else, the run would have failed regardless of what the generated test asserts. I would rather say that than pretend the generated test is the proof.

**And the constraint from the same thread, which is the reason the plan puts the second run before the first:**

> *"And likely this type of thing is not suitable for CI use. CI systems are already too slow and flaky. You want to run this type of thing nightly."*
> — [comment on Ghostship's Launch HN](https://news.ycombinator.com/item?id=45215032)

Kane CLI's saved-test replay is ~23 s against a 96.7 s cold run, which is what makes the PR-time case survivable — but the honest position is a **fast replay on every PR** and the **full run nightly**, not a claim that a 96-second run belongs in a PR queue.

---

## A3. The moment it goes wrong, in their words

This is the moment. Five real threads, quoted:

> **"Both bugs shipped with green CI because no test covered that flow as that user type."**
> — [r/ClaudeCode — *"Claude Code ships 20 changes a day for me. How do you check none of them broke something else?"*](https://www.reddit.com/r/ClaudeCode/comments/1xx278f/claude_code_ships_20_changes_a_day_for_me_how_do/) *(also cross-posted to [r/IndieDev](https://www.reddit.com/r/IndieDev/comments/1xx26am/claude_code_ships_20_changes_a_day_for_me_how_do/) — the author is an indie dev)*

> **"the agent has no way to verify what it just wrote before it touches a real API."**
> — [r/ClaudeAI — *"The agent shipped the integration. Prod found the bug."*](https://www.reddit.com/r/ClaudeAI/comments/1vs1ien/the_agent_shipped_the_integration_prod_found_the/)

> **"AI code looks done until you actually run it."**
> — [r/NoCodeSaaS](https://www.reddit.com/r/NoCodeSaaS/comments/1uz2euh/ai_code_looks_done_until_you_actually_run_it/)

> **"Working implementations pass tests in one environment while canonical main stays unchanged, leaving stale checkpoints everywhere."**
> — [r/SideProject — *"1 year of solo-building with AI left me with 30+ projects, 5 coding agents, worktree sprawl, and enterprise-level verification paralysis."*](https://www.reddit.com/r/SideProject/comments/1y6qra8/1_year_of_solobuilding_with_ai_left_me_with_30/)

> **"as someone who can't read code, how do you know when Claude is actually fixing a bug vs creating spaghetti?"**
> — [r/ClaudeCode](https://www.reddit.com/r/ClaudeCode/comments/1y8fqdw/as_someone_who_cant_read_code_how_do_you_know/) — **this is the segment in one line.** A builder who cannot review the diff cannot use "read the diff" as a strategy.

And the two that name the disease, which are the best evidence I have for the whole page:

> **"It's basically marking its own homework."**
> — [r/vibecoding — *"How do you trust tests written by the same model?"*](https://www.reddit.com/r/vibecoding/comments/1v6hri0/how_do_you_trust_tests_written_by_the_same_model/) (25 Jul 2026) — *"Our startup doesnt have budget for a QA team, and basically all our code gets written by agents now, and so do the tests. Usually same session, same model… the tests were checking what the code does, not what the ticket asked for. Suite was green the whole time."*

> **"AI made code cheap to write, not cheap to verify!!!"**
> — [r/indiehackers — *"AI made code cheap to write, not cheap to verify"*](https://www.reddit.com/r/indiehackers/comments/1vrbe6m/ai_made_code_cheap_to_write_not_cheap_to_verify/) (18 Aug 2026 — **38 upvotes, 186 comments**) — *"Instead of 'took me 3 days to write,' it's now 'took me 3 days to verify it actually works in prod.' The review and validation cost didn't go away. It just shifted."*

**And the one that shows what they do about it today, when they have no instrument and no budget.** Not a complaint — a *marketplace*:

> **"Comment with your app link and the one flow you care about most. I'll use it for about 30 minutes and send back two things: technical: what broke, with the steps to reproduce it…"**
> — [r/SideProject — *"I'll test your app and tell you what breaks"*](https://www.reddit.com/r/SideProject/comments/1vtj873/ill_test_your_app_and_tell_you_what_breaks/) (20 Aug 2026, 31 upvotes, **179 comments**)

One person offered to click through strangers' apps for thirty minutes. The thread got 179 comments. Alongside it, a founder with ~150k lines of agent-written code asking for *"a really great manual QA tester… someone nontechnical"* ([r/vibecoding](https://www.reddit.com/r/vibecoding/comments/1siw6tt/manual_qa_test_recommendations/), 11 Apr 2026). **Humans as QA has become a hiring problem, and the hiring market for it is a Reddit thread.** That is the demand the creator programme in Part C is built on — the manual click-through is already happening; it is just happening by accident, in comments.

And the macro version, which is the shape of the whole problem:

> **"After months with Claude Code, the biggest time sink isn't bugs — it's silent fake success."**
> — [r/ClaudeAI](https://www.reddit.com/r/ClaudeAI/comments/1sdmohb/after_months_with_claude_code_the_biggest_time/)

The words that show up across all of them are **"done"**, **"green CI"**, **"prod"**, and **"silent"**. Not "the agent is slow". Not "the agent is wrong about the syntax". The complaint is that **the agent is confidently, verifiably wrong, and there is no instrument in the room.** The tool builders found the same shape: *"Claude Code says 'done' or 'fixed' when it didn't verify the change"* ([`claude-code-claim-check`](https://github.com/Balance0014/claude-code-claim-check)); *"75.8% of failing AI coding runs still say 'Done'"* ([`nuhuh`](https://github.com/sjh9714/nuhuh)).

Two more, for scale: [r/webdev](https://www.reddit.com/r/webdev/comments/1pqfwjq/ai_helps_ship_faster_but_it_produces_17_more_bugs/) — *"AI helps ship faster but it produces 1.7× more bugs"*; and [Hacker News](https://news.ycombinator.com/item?id=50059523) — *"AI coding agents generate more code, but not more software."*

**And it is a known defect, not a mystery.** Two open issues on Claude Code itself: [#12369 — *"Claude Code fails to verify task completion against documented requirements"*](https://github.com/anthropics/claude-code/issues/12369) and [#32281 — *"Claude Code reports task completion without actually executing operations"*](https://github.com/anthropics/claude-code/issues/32281).

---

## A4. Where they hear about new tools — and what makes them try one, or ignore one

**Where they gather** (Part C turns this into the 10 named places with links): Reddit first — [r/ClaudeCode](https://www.reddit.com/r/ClaudeCode/), [r/ClaudeAI](https://www.reddit.com/r/ClaudeAI/), [r/vibecoding](https://www.reddit.com/r/vibecoding/), [r/SideProject](https://www.reddit.com/r/SideProject/), [r/IndieDev](https://www.reddit.com/r/IndieDev/), [r/saasbuild](https://www.reddit.com/r/saasbuild/), [r/SaaS](https://www.reddit.com/r/SaaS/); then GitHub — [LambdaTest/kane-cli](https://github.com/LambdaTest/kane-cli) and [LambdaTest/kane-testing-skills](https://github.com/LambdaTest/kane-testing-skills); then Hacker News — [Show HN](https://news.ycombinator.com/show); then [Indie Hackers](https://www.indiehackers.com/); then X; then YouTube; then Discord.

**What makes them try one.** Four things, in order:

1. **It shows the artifact, not the feature.** Not "Kane CLI has sealed evidence packs" — *the order confirmation, with the order id, and the test that checks it.* The generator tools that got traction in this niche all lead with a picture of the proof.
2. **It is one command and it works the first time.** The trial (10,000 credits / 7 days) means the cost of trying is a decision, not a purchase. The friction is not the price — it is the *first run failing* and the person never coming back.
3. **A peer they already trust used it.** This segment does not trust vendors; it trusts the person in the thread who shipped last week.
4. **It fits the tool they already have.** If it is a rule file for Cursor and a skill for Claude Code, it is not a new habit. If it is a new IDE, it is.

**What makes them ignore one.** Five things, and every one is a decision I have to make *before* the campaign runs:

1. **A second subscription.** "Add this to your stack" loses to "this is free for 7 days and it needs no card."
2. **A workflow rewrite.** If it needs them to change how they prompt, it dies. It has to be one command the agent already knows to type.
3. **Anything that smells like QA.** The moment it sounds like "write a test suite", a solo builder assumes it is a day of work and skips it.
4. **A pitch instead of a proof.** [r/SideProject](https://www.reddit.com/r/SideProject/) is heavily self-promotion; the readers have calibrated against it.
5. **A claim they can check and find broken.** In this niche the credibility of the *claim* is the product. If the tool claims to prove the agent was right and the tool is wrong once, in public, in a comment thread, the campaign is over.

---

## A5. What I have to be careful about

Two honest limits on this page:

- **How I read them.** Reddit blocks direct automated requests from my environment (403 on `www.reddit.com` and `api.reddit.com`; `old.reddit.com` returns a block page; `safereddit.com` sits behind a proof-of-work wall). So I read Reddit and Hacker News two ways: through a **commercial Reddit/HN API** that returns the full comment trees — the threads quoted in §A3 and §A2b were read that way, complete with dates, vote counts and reply counts — and through the **search index** for everything else, where I have the title, URL and the indexed excerpt but not the whole thread. I did not want to quote what I could not verify, so quotes are limited to lines that appeared verbatim in one or the other. **Before anything goes live, every quote needs a human re-read of the live thread.** One thing I could not verify at all: **subscriber counts** — the API returned no member counts for any subreddit, so I have not cited a single one. Everything on this page about audience size comes from post engagement, not community size.
- **I did not speak to any of these people.** The brief asks for "real posts, threads, repos **or people you spoke to**." I have the first three. The first week of the plan in Part C is to actually talk to ten of them — and to say so here rather than imply I had already done it.
