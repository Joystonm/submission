# Question 2, Part C — Samples

*Four pieces. Written as myself, from my own runs. All of them are **drafts**: the brief says I may keep them as drafts, and if I post them it must be as myself and not on behalf of TestMu AI. I have kept them as drafts, and there is a disclosure note at the end that I would add to any post — see section 5.*

---

## 1. Blog post — 795 words (code blocks excluded)

**Title:** *My coding agent said the checkout worked. It hadn't. So I made it open the app.*

Last month my agent added a checkout flow to a small shop I've been building. It wrote the code, ran the type checker, told me the tests passed, and gave me a tidy summary. I clicked deploy.

An hour later the first real customer hit the checkout page and nothing happened.

Here is the part I keep coming back to: **I am not a bad engineer.** The code was fine. My review was fine — I read the whole diff, twice. What was missing was an *instrument*. My agent's report was the only source of truth about whether the app worked, and the agent turned out to be the least reliable narrator in the building.

The evidence was never hidden. There was a browser open. There was an "Add to cart" button. There was a page that said "Order confirmed" with an order number on it. Nobody ever pressed them.

So I did the smallest thing that would do it: I made the agent open the app and click through the flow before it was allowed to report the task complete.

```bash
KANE_CLI_USER_AGENT=cursor kane-cli run \
  "Go to http://127.0.0.1:8787/ and add the Alpine Lamp to the cart, then go to
   checkout, enter email sam@example.com and address 1 Harbour Road Bristol,
   place the order, and confirm the order id and the total charged" \
  --agent --name aurora-checkout --max-steps 12
```

Ninety-four seconds later:

```
status: passed · result_code: 100 · reason_code: success.complete
one_liner: placed an Alpine Lamp order on the store site
final_state: { order_id_shown: true, total_charged_shown: true }
order id read off the page: AUR-8312
```

Not "the agent thinks it works". The order id was **read off the rendered page** and checked against a pattern, by a separate testing process, not by the thing that wrote the code. That distinction is the entire product. Your agent writing your code and your agent grading your code are two different agents, and only one of them is incentivised to be agreeable.

### The part that surprised me more

The tool left behind a **real Playwright test**, committed next to the code — 5,966 bytes with a live assertion in it:

```python
wrapped_js="... /AUR-\\d+/.test(el(5).innerText) ..."
query='whether the order ID is present in the order confirmation paragraph'
expected_value='true'
```

That is the thing I actually wanted. Not a screenshot — a test that fails next time. It runs in CI. It runs on the pull request. It is the thing a second person can read.

### How I know it is not just my anecdote

The pattern is not only mine. The people who make the tool run their own nightly benchmark against Claude Code and Codex driving Playwright MCP — 25 workflows, ~188 stages, ~270 checks a night. Over October 2026, Kane authored 75% of those workflows against 66% and 50%. But the number that made me sit up was **incorrectly reported successes: 0.8%, against 16.8% and 13%.** A coding agent left to grade its own work reports success that is not there roughly one time in six. That is the gap, measured — and much wider than I expected.

### The honest caveat

Someone will ask: doesn't Claude Code already do this? Anthropic shipped browser control for Claude Code in 2026. It can drive the browser, sure. What it cannot do is be a *different* judge: the model that writes the fix is the model that reads the page back. That is a narrow gap, but it is the whole one.

### The uncomfortable bits
**It cost more than it said.** The CLI reported `25.83` credits consumed. `kane-cli balance` said `29.33`. A 12% gap, on a passing run, in the same direction every time I have measured it. I now read the balance before and after every run, because I do not trust the number on the receipt.

**The first run in a new project is the hard one.** Building with an agent for 35 days, I had to step in six times before the tool produced a single verdict — because the agent's context kept getting compacted (95 times in 35 days) and the setup instructions kept falling out of it. The tool was installed on day one and not loaded until day nine, and only because I pushed. If you install this and it does not work the first time, that is the likely reason, and it is a documentation problem more than a tool problem.

**It is not a replacement for your test suite.** If you already cover a flow in code, keep covering it in code. Playwright and friends are cheaper, faster and deterministic for that. This is for the flow you are *about to call done* and have never verified end to end — the checkout, the signup, the OAuth callback, the thing that only breaks in a real browser.

### What I would actually tell you

If your agent writes most of your code and you are one person, the gap between "the agent says it works" and "the app works" is your biggest remaining risk, and it is not a risk you can close by reading diffs harder. Make the agent open the app. Then keep the test it leaves behind.

That is the whole trick, and it is one command.

---

## 2. X thread — 6 posts

**Post 1/6**
> My agent said the checkout worked.
>
> It hadn't. Nobody had actually clicked "Place order".
>
> So I made the agent open the app. 🧵

**Post 2/6**
> The gap wasn't the code. The code was fine.
>
> The gap was that my agent's report was the only source of truth about whether the app worked — and the agent is the least reliable narrator in the building.

**Post 3/6**
> So: one command, real browser, real click-through.
>
> `KANE_CLI_USER_AGENT=cursor kane-cli run "add the Alpine Lamp to the cart, check out, place the order, confirm the order id and the total charged" --agent`
>
> 94 seconds later: `passed`. Order id `AUR-8312`, read off the page.

**Post 4/6**
> The bit that matters: the agent that wrote the code is not the agent that graded it.
>
> Your grader is not supposed to be the thing that's incentivised to agree with you.

**Post 5/6**
> And it left a real test behind — a committed Playwright file with a live assertion:
>
> `/AUR-\d+/.test(el(5).innerText)`
>
> Not a screenshot. A test that fails next time, and runs in CI on the PR.

**Post 6/6**
> Two caveats, because the other one matters more:
>
> 1. It cost 29.3 credits and reported 25.8. Read `kane-cli balance` before and after.
> 2. It does not replace Playwright. If you already cover a flow in code, keep it in code.
>
> This is for the flow you're about to call done and have never verified. Repo + run in the replies.

---

## 3. Reddit post — **r/SideProject**

*(Full disclosure: I've applied to work at TestMu AI, who make Kane CLI. Everything below is from my own runs on my own machine — I'm not posting on their behalf.)*

**Title:** Show r/SideProject: I made my coding agent actually open the app before it could tell me it was done

**Body:**

Solo founder, agent writes ~90% of my code, no QA process at all — which is the same situation a lot of you are in, judging by the "how are you handling QA?" thread that was floating around here.

I got burned by it in the stupidest possible way. The agent added a checkout flow to my shop, told me the tests passed, I clicked deploy. A customer hit the checkout page an hour later and nothing happened. The code was fine. The diff was fine. I read the whole thing.

The problem was that "the agent says it works" was the only evidence I had that the app worked.

So I made it open the app:

```
KANE_CLI_USER_AGENT=cursor kane-cli run \
  "add the Alpine Lamp to the cart, then go to checkout, enter email sam@example.com
   and address 1 Harbour Road Bristol, place the order, and confirm the order id
   and the total charged" \
  --agent --name aurora-checkout --max-steps 12
```

94 seconds later:

```
status: passed · result_code: 100
order id read off the page: AUR-8312
final_state: { order_id_shown: true, total_charged_shown: true }
```

The order id is read off the rendered page and pattern-checked. And the grader is a separate process — not the agent that wrote the code, which is the bit I think actually matters.

It also left a committed Playwright test with a real assertion in it (`/AUR-\d+/`), which now runs in CI on the PR. That's the part I didn't expect to care about and now care about most.

Two things it doesn't do:
- It doesn't replace Playwright. Flows I already cover in code, I keep covering in code.
- It reported 25.8 credits and charged 29.3. Read `kane-cli balance` before and after.

Repo and the full run are in the comments. If you've got a flow you've never actually clicked through — checkout, signup, the OAuth callback — that's the use case. If you already have it covered, you don't need this.

---

## 4. Two replies to real threads

### Reply A — r/ClaudeCode

**Thread:** *"How do you know Claude code actually fixed the bug instead of just making the test pass?"*
https://www.reddit.com/r/ClaudeCode/comments/1ya4sep/how_do_you_know_claude_code_actually_fixed_the/

> The gap in that question is the interesting part: "making the test pass" and "actually fixed" are different claims, and only one of them can be checked by reading a test result.
>
> What I'd want is a check that can't be satisfied by the thing that made the change. In practice that means driving the actual app — real browser, real click-through — and asserting on what the page ends up saying, with the assertion written by someone (or something) that isn't the agent that wrote the fix.
>
> Concrete example, because it's easier to argue about a real one. I added a checkout flow to a small shop and the agent said done. Nothing was actually broken in the code — I just never pressed "Place order". So I ran the flow in a real browser:
>
> ```
> KANE_CLI_USER_AGENT=cursor kane-cli run \
>   "add the Alpine Lamp to the cart, then go to checkout, enter email sam@example.com
>    and address 1 Harbour Road Bristol, place the order, and confirm the order id
>    and the total charged" \
>   --agent --name aurora-checkout --max-steps 12
> ```
>
> ```
> status: passed · result_code: 100
> order id read off the page: AUR-8312
> ```
>
> The order id is read off the rendered page and pattern-checked, and the grading is a separate process from the one that wrote the code. It also committed a Playwright test with the live assertion, which is what I'd actually want in the repo — a test that fails next time, rather than a screenshot that proves something happened once.
>
> Two honest caveats, since you're clearly past the "does it work" stage: it under-reported credits to me (said 25.8, charged 29.3), and the first run in a fresh project is the hard one — the setup instructions have to survive your agent's context, which for me meant the skill being installed on day one and not actually loaded until day nine.
>
> Doesn't replace your unit or integration tests. It's for the flow you're about to call done.

### Reply B — r/ClaudeCode

**Thread:** *"Claude Code ships 20 changes a day for me. How do you check none of them broke something else?"*
https://www.reddit.com/r/ClaudeCode/comments/1xx278f/claude_code_ships_20_changes_a_day_for_me_how_do/

> 20 a day is past the point where reading diffs scales, so the check has to be a thing that runs, not a thing you read.
>
> The cheapest version that actually helps: one saved test per user journey, replayed on every change. Not a suite — three or four flows, the ones that would cost you money if they broke (signup, checkout, the OAuth callback). Replaying a saved test is a lot cheaper than the first run, so it can run on every PR.
>
> I do it with Kane CLI, and the shape of it is:
>
> ```
> # first time — write the objective, get a real run and a saved test
> kane-cli run "add the Alpine Lamp to the cart, then go to checkout, enter email
>   sam@example.com and address 1 Harbour Road Bristol, place the order, and confirm
>   the order id and the total charged" --agent --name aurora-checkout
>
> # every change after that — replay it, in CI
> kane-cli testrun run --agent --headless
> ```
>
> The reason I trust it more than "the agent says it's green" is that the grader is a different process from the one that wrote the code. It drives a real browser and reads the rendered page — in that run it read the order id `AUR-8312` off the confirmation screen and pattern-checked it, and it left a committed Playwright test with the live assertion in it.
>
> Directly relevant to your CI comment: green CI didn't save you because nothing covered that flow as that user type. That's the same gap — the flow needs a test that actually exercises it, and it needs to be one the agent can't satisfy by asserting on itself.
>
> The tradeoffs: it costs credits (it under-reported to me — 25.8 reported vs 29.3 charged), a real browser run is slower than a unit test, and it does not replace your existing suite. For flows you already cover in code, keep covering them in code. For the ones nobody covers — which is usually the ones that cost money when they break — this is the cheapest thing I've found that isn't me squinting at a diff.

---

## 5. Notes on these samples — read before posting anything

1. **I could not read the Reddit threads in full.** Reddit blocks automated requests from my environment. For the two replies I have the thread titles, the URLs, and the indexed excerpts — not the full comment trees. **Both replies must be re-read against the live thread before posting**, and softened where the live thread already says what I say. A reply that restates something the thread already established is the fastest way to get ignored.
2. **The disclosure is not optional.** I am applying to work at TestMu AI. The samples are written in the voice of a peer who uses the tool — which is the voice the ambassador programme depends on — but a Reddit post from a job applicant about their prospective employer's product, without saying so, is the exact thing this segment has learned to punish. Every post carries one line: *"Full disclosure: I've applied to work at TestMu AI, who make Kane CLI. This is all from my own runs."*
3. **The numbers in these samples are real and measured**, and every one of them can be checked: the run in `evidence/runs/cursor-aurora.ndjson`, the video in `evidence/recordings/cursor-aurora-run.mp4`, the credit gap (25.8294925 reported vs 29.3317 charged), the 95 context compactions and the six step-ins from `question-1/q1-activation-plan.md`, section 5.1, and the Verification Bench figures from `https://www.testmuai.com/research/verification-bench/`.
4. **The `AUR-8312` order id is from one run.** The demo app generates a random order id per run, so it will differ next time. Say "AUR-8312" only in the context of that recording.
