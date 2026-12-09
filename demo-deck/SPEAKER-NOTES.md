# Speaker notes — Kane CLI demo deck

The same text is in the PowerPoint's Notes pane for every slide. Use whichever you prefer while recording.

Deck: `Kane-CLI-Activation-Adoption-Demo-Deck.pptx`  ·  26 slides  ·  roughly 25 minutes with the recordings played in full.

All paths below are relative to the repository root -- on my machine that is `F:\Testmu\submission\`.

**How to record:** open the deck in PowerPoint, press `Alt+F5` for Presenter View (the notes appear on your screen only, the slides on the projector), and press the Windows key + `P` twice to start a screen recording of the second display. Advance with the arrow keys or `Space`. When a slide says `NOW PLAY`, switch to your file manager, open the recording it names, and press play -- then switch back.

**The three recordings to play:**

| Slide | File | Length |
|---|---|---|
| 9 | `question-1/evidence/recordings/human-first-run.mp4` | 75 s |
| 10 | `question-1/evidence/recordings/agent-ready-check.mp4` | 8 s |
| 10 | `question-1/evidence/recordings/agent-first-run.mp4` | 83 s |
| 23 | `question-2/evidence/recordings/cursor-aurora-run.mp4` | 157 s |

---

## Slide 1 — Title — Kane CLI: activation, adoption, and the campaign that follows

OPEN ON THIS SLIDE. Say:
"Hi -- this is my answer to the Kane CLI activation and adoption assignment.
It is two answers: Question 1 is the activation plan, Question 2 is the
go-to-market plan. I have built this deck so you can follow it while I talk,
and every number in it has a file behind it -- I will show you the file."

Then click to slide 2. Do not linger here.

## Slide 2 — The brief, in one slide

Say:
"Before I go further -- here is the brief, so you know exactly what I am
answering. Left column is Question 1: the activation plan. Right column is
Question 2: the go-to-market plan. Every one of those ten bullets is answered
in the folders, and I will show you where as I go."

Point at the panel at the bottom:
"And the rule for this whole deck: every number has a file behind it. When I
say a number, I open the file."

## Slide 3 — The running order — how to follow this demo

Say:
"Here is how to follow this. Six stops, twenty-six slides. I am going to be
strict about
one thing: I am not going to assert anything I cannot open on screen. On the
right are the four things I will actually open during the demo -- the two
answers, and the recordings."

Point at the right column:
"The recordings are the important bit. There are three in Question 1 and one
in Question 2. When I say 'this is the human journey', I will play it."

## Slide 4 — Divider — Question 1: activation

Say:
"Question one. Activation and adoption -- which on this product is two
different problems, and I want to keep them apart.

Activation is: does this person get one successful run. Adoption is: do they
come back. The whole answer is built around keeping those two apart, because
almost every metric you could put on this product would blur them.

Everything in this section is measured. Nine funnel stages with the event I
would log at each one, twelve journeys mapped and ranked, the learning curve
between them, and then two journeys I timed myself -- one human, one agent --
because I did not want to talk about a funnel I had only read about.

And then the number I would actually put on a dashboard: FRSR, first-run
success rate. One number, and it is the one at the end of this section."

## Slide 5 — The funnel — nine stages, the event for each, and the biggest drop

This is slide 5 -- the funnel. Nine stages, and for each one: my definition,
the event I would log, and where I think the drop is.

Walk the middle column left to right, do not read every event name aloud.

Say:
"Nine stages. The event names are my proposal -- none of them exist yet.
The right column is where I think people fall out."

Then land on stage 7:
"Stage seven is 'first try worked'. That is the worst drop in the funnel and
it is the one I cannot measure today, because the product counts success and
failure the same way. Stage seven is measurable right now, from a field the
CLI already emits -- `run_end.one_liner`. If it is non-empty, the run ended
in a real verdict. That gives me a first-run success rate with no product
change at all. That is the one number I want watched."

OPEN IN EDITOR (optional, if you want to show it): question-1/
q1-activation-plan.md, section 1. If you open it, jump to the table.

## Slide 6 — The journey map — twelve journeys, where each breaks

This is the journey map. Twelve journeys, because the brief's six axes
multiply into thousands of combinations and what actually matters is the
shape of the path and where it breaks.

Do NOT read the table. Say:
"This is the reference slide -- take a second to look. Four journeys are
red. Two of them, J6 and J11, are the paths this audience uses by default:
the agent that heard about Kane CLI from its own agent, and CI.

J9 is the one that matters for Question 2. It is broken for attribution.
A reader arrives from my post, copies the command, and unless the --ref is
already in the command the install is unattributable forever. That is not an
onboarding bug, it is a marketing bug."

Point at the panel:
"Every change I am about to show comes out of this table."

## Slide 7 — The three journeys to fix first

Say:
"Twelve journeys, three to fix first, and I want to be explicit about why
each one beats the others.

Number one is J6 -- the agent that heard about Kane CLI from its own agent.
It is the default entry point for this audience, it is the least supported
path, and it has the biggest multiplier: every fix here also improves J5,
J7, J9 and J11, because they all end with an agent driving the CLI.

Number two is J11 -- CI and containers. That is where adoption actually
lives, because adoption is a team behaviour. It is blocked by two concrete
defects, and both are small fixes with an obvious metric.

Number three is J1 -- the human quickstart. The path the product's own help
teaches. On the version I could measure, it is broken at the very last step,
and every single person hits it: the process does not exit on its own."

Then the panel:
"And the runner-up is J9, and it is the bridge into Question 2. J9 is not a
product bug, it is a measurement bug. Until attribution works, I cannot tell
whether any of these three fixes moved adoption."

## Slide 8 — The learning curve — three gaps and a four-stage path

Say:
"Part B of Question 1 is the learning curve, and this is the part I am
proudest of.

A user has to learn nine things. Three of them are taught nowhere, and they
are on the left.

Gap one: the objective language is the product's interface and it is
undocumented. 'Search for the word light using the search box' is the whole
interface. How specific does it have to be? My own first two runs failed
because I assumed the page had a search box it did not have -- the CLI
diagnosed that exactly, and I still burned 44 credits, because nobody told
me the language has rules.

Gap two: the cost is invisible. Gap three: the maintenance loop is a
footnote."

Move right:
"So I built one path with four stages -- the same path for the agent and
for the human. The important one is stage two: break your own app on
purpose. The CLI saves the test, you break the page, it re-runs, and the
tripwire fires. That is the moment a user stops experimenting and starts
depending on the tool.

Change four, which I show in a moment, is this path. The brief asked for at
least one learning change -- this is it, and it is more than documentation."

## Slide 9 — One human journey, timed — 75.9 seconds

Say:
"Here is my own human journey, timed. This is the brief's 'one human
journey, with the screen recording'.

I ran it on the current release, 0.10.14, against a public sandbox site, and
I timed it on a wall clock rather than trusting the tool's own field.

The objective is the whole interaction: go to a books site and report the
title and price of the first three books. It passed.

And here is what surprised me. Of the 75.9 seconds, 23 of them are planning,
where nothing is on screen -- the CLI is turning one sentence into a plan.
36.6 seconds are the browser and the steps. And then 16.3 seconds of evidence
sealing, after the last step, where again nothing is on screen. So 39 of the
75 seconds the user is staring at a blank terminal.

Two things the tool told me were wrong. The duration: it reported 44.8
seconds, the wall clock says 75.9 -- a factor of 1.69. And the credits: it
reported 9.41 and the account was charged 16.41. Forty-three percent more,
and always in the same direction."

NOW PLAY THE VIDEO:
question-1/evidence/recordings/human-first-run.mp4
Let it run. It is 75 seconds. Talk over the first ten seconds if you like:
"This is the run. Notice how little happens on screen for the first 23
seconds -- that is the planning phase."

## Slide 10 — One agent journey, timed — 35 days

Say:
"Now the agent journey -- the brief's 'one agent journey, with the screen
recording'. Same product, but the driver is a coding agent.

And this one is the honest number: 35 days.

Day one, the first kane-cli command. Day nine, the first ready check and the
first verdict of any kind -- 9.1 days, 29 invocations. Nine and a half days,
the first PASSING verdict, and by then 74 invocations had happened.

Here is what I think matters. The skill was installed on day one. The agent
did not load it into its context until day nine, and my human had to
intervene six times to get it there -- twice to interrupt the agent
mid-tool-call, once to paste a screenshot the agent could not see, once to
re-supply a link it had already been given.

Then it stalled. 74 invocations before the first pass. 18 of them were me
pressing stop. The first verdict failed after 209 seconds having burned 74
credits.

That is the learning curve, measured on myself. And it is exactly why Change
four includes the rule 'if a run fails twice, stop and ask the human' -- it
moves the agent out of a retry loop and into a conversation, and it protects
the credit balance at the same time."

PLAY, in this order:
question-1/evidence/recordings/agent-ready-check.mp4  (8 seconds -- the ten green preflight checks)
question-1/evidence/recordings/agent-first-run.mp4  (83 seconds -- the run itself)

## Slide 11 — The price on the screen is not the price on the invoice

Say:
"This is the single most uncomfortable slide in my answer, so I want to give
it its own moment.

Three runs on two releases. And there is a gap that always points the same
way: the number the CLI shows you is smaller than the number you are
charged.

On the human run, it reported 9.41 credits and I was charged 16.41 -- 43%
short. On my Question 2 run it reported 25.83 and I was charged 29.33. And
the duration: 44.8 seconds reported, 75.9 seconds actual, short by a factor
of 1.69.

Two more things from that table. There is no single price of failure. My
two wrong-objective runs cost 23.23 and 21.14 credits against a success's
11.62 -- 1.9 times -- and the reason is not that failing is expensive, it is
that retrying is. The agent kept retrying against a page with no search box
until the step budget was gone. Run D is the opposite: the platform's own
screenshot step timed out after 60 seconds, and it cost 9.24 because it
aborted early.

So the user cannot tell which bill they are about to pay. And that is a GTM
problem, not a billing bug: a user who budgets from the number on screen
runs out of money sooner than the screen promised. Every price a launch page
publishes is a promise the product is not keeping."

## Slide 12 — The top five changes — stage, metric, test

Say:
"Here are my top five changes. The table has exactly the three columns the
brief asked for: the stage it fixes, the metric it moves, and how I would
test it. I am not going to read all five -- the two I want to talk about
are underneath.

Change one is a port, not a feature. The readiness logic already exists --
the skill's preflight checks ten things in 4.8 seconds and tells you exactly
what is wrong. The problem is that it ships inside the skill, so the humans
who need it never see it, while the CLI has a command called doctor that is
hidden from --help and answers a mobile question to a Windows desktop user.

Change four is the learning change the brief asked for. And it is more than
documentation, because stage 2 of the learning path makes the saved test
fail on purpose. Which it cannot do today: expected_value is an empty
string. That file is byte-for-byte the same 198 bytes on 0.10.0 as on both
of my 0.10.14 runs. That gap has not moved.

Change five has the widest blast radius. --help lists 25 commands; the
bundle registers roughly 60, and doctor -- one of them -- is not on the
list at all."

## Slide 13 — Activated, proficient, and the one number: FRSR

Say:
"Two definitions, and then the one number.

An activated user is someone who, within 24 hours of authenticating,
produced a real verdict on a run they initiated -- a verdict about their app,
not about the billing system. Note what it is NOT: not installed, not signed
in, not a run started. All three of those happen to people who never got
anything.

And a failed verdict counts as activation. That is deliberate. The point of
activation is that the user reached the moment of truth, not that the moment
went well. If activation required a pass, I would be measuring the quality of
the user's app, not the quality of the onboarding.

A proficient user is an activated user who, within 14 days, does four
things. Three of the four learning stages. Two distinct features. Triggered
their own saved test -- the tripwire fired. And ran a test from a second
context, CI or a teammate's repo. That last clause is the one that separates
a hobby from a dependency: until the test runs somewhere other than the
machine it was written on, it is a hobby.

Now the number. FRSR -- first-run success rate: the share of first runs that
end in a real verdict rather than an error.

Why this one and not another? Because it is the only number downstream of
everything -- every other stage can improve while FRSR stays flat, and then
none of that improvement mattered. Because it cannot be gamed: you cannot
raise it by advertising harder. And because it is computable today, from a
field the CLI already emits.

My 90-day targets: FRSR at 70% or better. Credits, auth and usage failures
under 5% of first runs. And the reported-versus-charged gap at zero."

## Slide 14 — Divider — Question 2: go to market

Say:
"Question two. The go-to-market answer, and this is the part where I had to
make choices rather than just describe the product.

Four segments, with one of them first and the reason why. Where Kane CLI
plugs into the workflow -- eight fit points, not a generic 'AI testing'
box. The message, and importantly the claims I would refuse to make. The two
programmes the brief asked for: ambassadors and creators. A thirty-day
timeline where the first two weeks publish nothing at all. Seven metrics with
where each one is tracked.

And at the end, a demo I ran myself -- a storefront, my coding agent, a
94-second run, a verdict. Because everything before this point is an argument,
and that one is a recording."

## Slide 15 — Who I would go after first — solo builders

Say:
"Part A of Question 2: the audience. The brief offers four starting points
and I scored them on one question -- can a stranger's blog post turn this
person into a running user, without anyone's permission?

Segment A, solo builders shipping with a coding agent: there is no gatekeeper
at all. No approval, no procurement, no security review. Everyone else in
that table needs a person to say yes, and A needs a curl.

Their pain is total and their tooling is zero -- an agent writes ninety per
cent of the code, so they carry a hundred per cent of the verification burden
with none of the verification infrastructure.

They build in public, which makes them the distribution channel, and -- this
is the part that connects to the mechanics -- they are the top of the funnel
for teams. A solo builder who adopts with a committed test and a CI step is
already halfway to being the team's champion."

Point at the bottom:
"And the obvious objection: solo builders churn and do not pay. True. So I
would not start with a paid plan. I would start with the trial and treat
this segment as the acquisition channel for teams."

## Slide 16 — Where Kane CLI plugs into the workflow

Say:
"Part B: where Kane CLI plugs into the workflow. This is the brief's
workflow -- prompt, the agent writes the code, the change is reviewed, a PR
opens, CI runs, it ships, it is live -- with the fit points marked. [T] is
the trigger: the event that should make the agent reach for Kane CLI on its
own, without being asked.

The one I would build the whole campaign around is fit point 1, in stage
three: the agent says done. That is the moment the segment already has a
stake in -- the agent is about to tell them the work is finished and they
have no way to check. So the agent runs the objective against the real app
before it is allowed to call the task complete.

And fit point 8, at the other end: a user reports a bug, and the agent
reproduces it and attaches a sealed evidence pack. Fit point 1 is the pitch.
Fit point 8 is where they already lose money."

## Slide 17 — The install surface, audited — 4,726 / 133 / 57

Say:
"This is the row of the table that changed my plan.

I audited every way a person can end up with Kane CLI. And I counted what
each route actually downloads in the week of 1 to 7 December: 4,726 for the
CLI, 133 for the skill package, 57 for the setup wrapper -- and 133 is a
floor, not a count, because `kane-cli install skill` writes straight to the
skill directories and never touches npm.

Now look at the last column. Only one route carries a --ref, and it is the
one with 57 downloads. So the attribution the brief's own tracking command
depends on is on the least-used path in the product.

And the sentence at the bottom is the one I would put on a slide on its own:
installing the CLI does not install the skill. A developer who installs the
product the documented way ends up with a working tool and an agent that has
never heard of it -- and the campaign would count them as a try.

Two of the three things I need from you come out of this one row."

## Slide 18 — The message — one line, one proof, four refusals

Say:
"Part C, the message. One line:

'Your agent says it's done. Kane CLI opens the app and checks it -- with a
judge that isn't the agent that wrote the code.'

Then a proof, not a feature list. That is a real run of mine -- you will see
it later -- with the verdict on screen: passed, result code 100, 94.3
seconds, order id AUR-8312 read off the page, and a committed Playwright
test with a live assertion in it.

Behind that, four things a builder can check for themselves. The judge is
not the coder. Your own Verification Bench numbers. The price next to
Momentic's, which prices itself at $2.67 per bug in its own HN thread. And
what a run costs in money rather than credits -- about a quarter of a
dollar, not 29 credits.

And then the part I think is the most useful thing in the whole answer: the
claims I would REFUSE.

I would not say 'Kane CLI replaces your test suite' -- not because it is
weak, because it is false and this segment will check. Your own comparison
material says it.

I would not say 'Kane CLI gives your coding agent a browser' -- that claim
is already taken. Playwright owns it, Anthropic ships browser control
natively, Stagehand sells itself against Playwright. The browser is the
commodity. The judge is the product.

I would not say 'Kane CLI never gives a false pass' -- your own bench says
0.8%, and there are two open false-pass bugs right now. A claim of zero is
falsifiable in an afternoon. The auditable claim is: one verdict in 125 is
wrong, here is the benchmark, here are the two bugs, here is how to file one."

## Slide 19 — Two programmes — ambassador and creator

Say:
"Two programmes, and both are built around the brief's own --ref code, so
both are measurable from day one.

The ambassador programme: fifteen people, one per community where the
segment gathers. Not influencers -- people who are already answering the
verification questions there. What they get is 25,000 credits each, which is
about two and a half times the trial, enough to actually build with rather
than a token gesture. A badge, a private channel with the product team,
co-authorship on the docs, and first triage on the issues they file.

What they do: they answer the verification questions where the segment
already gathers, they run the ready check for people who cannot install, and
they file and reproduce issues -- a reproduction is a run plus the evidence
pack. Thirty-day target: fifteen ambassadors, at least forty referred
installs, and twenty issues filed and reproduced.

The creator programme is the one I care about more. Twenty-five builders. And
the deliverable is NOT a post about Kane CLI. It is a real app, shipped, with
a Kane CLI test committed to the repo and a CI step that runs it. The artifact
is the proof -- a reader can clone it and re-run it, and that is the
difference between a demonstration and a testimonial.

Why now: the demand already exists and nobody is paying for it. One
r/SideProject thread where a person offers to click through strangers' apps
has 179 comments. Humans-as-QA has become a hiring problem, and its hiring
market is a comment thread.

And the category is missing. The showcase lists 195 projects and 146 of them
are software-checking tools -- other people's tools, not the apps. The creator
programme is the missing category."

Point at the bottom:
"And the anti-pattern, named, because somebody will ask me to run this as a
posting programme. Thirty posts will all die and sound the same. Thirty repos
with a committed test will each keep working for months."

## Slide 20 — The first 30 days

Say:
"The 30-day timeline, and the thing I want to be clear about is the shape
of it.

Weeks one and two do not publish anything. They build the machine: the --ref
fix on day one to two, which is blocking -- nothing below is measurable
without it -- then the skill-install fix, then the landing page, then the
demo repo, then the creator template, then the ambassadors, then the
samples, then the first creator cohort.

Week three is when the first post goes out -- the blog on day 15, the X
thread on 16, the two Reddit replies on 17, and the Reddit post on 18. Then
Show HN on 19, the creators ship, the first showcase on 25, and the first
review against the seven metrics on day 30.

Point at the bottom:
"Day one is not a post. Day one is the --ref fix. If we launch without
attribution on the AGENTS.md path, every install that arrives through Cursor,
Copilot or Kiro is invisible -- and the whole 30-day plan is unmeasurable."

## Slide 21 — The seven metrics, and how each one is tracked

Say:
"Seven metrics, and every one of them is keyed on something the product
already emits or on the --ref code -- not on a tracker I would have to argue
for.

But two of them are the ones I would actually be judged on: try rate at 70%,
and adoption rate at 25%. Reach and clicks are inputs the team controls.
Try rate and adoption are the only two that tell you whether the product
kept them.

And notice how adoption is defined -- it is checked in the repo, not in a
dashboard. A committed _test.md, a CI run that has gone red for a real
reason, and a second passing run. If those three things are there, they
depend on the tool. That is the line between a user and an adopter, and it
is a line you can verify by looking at somebody's repository."

## Slide 22 — The four pieces of copy — all drafts

Say:
"The four pieces of copy. I have not posted any of them.

The blog post is 795 words and the hook is a failure I caused, not a feature
I found. The honest bit is the part I keep coming back to: I am not a bad
engineer, the code was fine, what was missing was an instrument.

The X thread is six posts and post two earns the thread: the gap was not the
code, it was that the agent's report was the only source of truth about
whether the app worked.

The Reddit post answers the QA thread that was already floating around
r/SideProject -- 179 comments of people looking for exactly this -- and the
first line is a full disclosure.

And the two replies answer a real question in r/ClaudeCode: how do you know
Claude Code actually fixed the bug instead of just making the test pass.

Point at the bottom, and say this one slowly:
"They are drafts. If any of them go out, they go out as me and not on behalf
of TestMu AI -- a post from a job applicant about their prospective
employer's product, without saying so, is the fastest way to lose the
segment this plan targets. And one caveat on the record: I could not read
Reddit in full from my environment, so both replies need a human re-read
before they go out."

## Slide 23 — The demo I ran myself — passed, 94.3 s, AUR-8312

Say:
"This is the working piece the brief asks for, and it is a real run.

A storefront I wrote -- no network dependencies, served locally. Two tools
are set up for it: a Cursor rule and the Claude Code skill, and the skill's
ready check ran green across all ten sections before any command ran.

The command is one instruction: go to the store, add the Alpine Lamp to the
cart, go to checkout, place the order, and confirm the order id and the
total charged.

And what came back is on the right. Passed. Result code 100. Ninety-four
point-three seconds. The agent read the order id -- AUR-8312 -- and the total
charged back off the page. Exit code zero.

Point at the credits row:
"And the same 43% story: it reported 25.83 credits and the balance dropped
29.33. Even on a run that passed cleanly."

Point at the green box:
"The thing I care about most: the agent did not report that it had placed
an order. It placed one and read the order id back off the page. And the
assertion it left behind is a live regex, not a screenshot. That is the
difference between a demo and a test."

Then the bottom:
"And the defect I found while building it. The committed test file is a
305-byte stub -- and the tool's own log says it is 15,523 bytes. The
assertions live in the generated Playwright file, and I have put that in the
folder as well, because a reviewer who opens the committed file sees a
sentence, not a test. That is the same defect Question 1 found on a
different flow: the saved test is a recipe, not a tripwire."

NOW PLAY: question-2/evidence/recordings/cursor-aurora-run.mp4

## Slide 24 — The things I found that I would rather say out loud

Say this slide slowly and do not rush it:
"I read the issue tracker, and I would rather say these out loud than have
you find them.

Number 239: a confirmation screen showing 'you pay 0.5 ETH' was judged equal
to 'you pay 0.05 ETH', because both parsed to zero. Number 250: a step that
was never executed is reported as a pass. Both are open.

Two of the three are false passes, so my plan does not claim 'Kane CLI never
gives a false pass'. Your own bench puts it at 0.8 percent. The auditable
claim is the one I make instead: one verdict in 125 is wrong, here is the
benchmark, here are the two open bugs, here is how to file one. A claim of
zero is falsifiable in an afternoon, and a builder who finds the counterexample
stops believing the 0.8.

And 247 constrains my plan rather than your product: the evidence pack keeps
bearer tokens in its HAR headers. So the 'attach the evidence pack to your
pull request' story should not ship until that is fixed -- because the
sharing story is the referral story.

And two caveats about my own evidence: the Verification Bench is first-party.
It is your benchmark of your product. It is the best numbers I have and they
are not independent. And the npm counts are a floor, not a census."

## Slide 25 — What I would need from you — three things

Say:
"Three things. And I have tried to rank them by cost, not by how good they
sound.

One: a --ref on every install path. One line, and it is blocking. Today
only the setup wrapper carries attribution -- the route with 57 downloads a
week against 4,726 for the CLI. Without it, every install that arrives
through Cursor, Copilot or Kiro is invisible, and the whole campaign is
unmeasurable.

Two: installing the CLI should install the skill. Also one line. Today it
does not, so the developer who installs the product the documented way gets
a working tool and an agent that has never heard of it.

Three: a real kane-cli doctor for humans. This one is a port, not a feature.
The readiness logic already exists and it is excellent -- it is just hidden
inside the skill, so the humans who need it never see it, while the CLI has a
command called doctor that answers a mobile question to a Windows desktop
user.

Point at the bottom:
"If it were mine to decide, I would start on the --ref fix and the doctor
port, in that order. They are the cheapest items on either answer, and
everything else in this deck depends on those two."

## Slide 26 — Close — FRSR, and where everything is

Say:
"Let me close with the whole thing in one sentence.

Kane CLI already knows whether a run failed because the app is broken, the
objective was wrong, the credits ran out, or the platform's screenshot step
timed out. The diagnosis is excellent. And nothing is built on top of it.

So the ask is smaller than it looks: a funnel built on the reason_code you
already emit, a doctor humans can actually find, and a price that matches
the invoice.

And the number: FRSR. First-run success rate. It is the share of first runs
that end in a real verdict rather than an error. It is computable today,
from a field you already emit, and I would want it at 70% in ninety days.

Everything is in the two folders -- the answers, the evidence, the raw event
streams, the recordings, and the scripts that produced every number on
these slides.

And what I would want you to hold me to: the benchmark I quoted is
first-party -- your benchmark of your product. The npm counts are a floor,
not a census. The Reddit replies need a human re-read before they go out.
The copy is drafts. The order id is from one run.

Every number in here has a file behind it. Please check them.

Thank you."

STOP RECORDING HERE.
