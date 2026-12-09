#!/usr/bin/env python
"""
Build the plain-English companion document for Question 2.

Produces:
    question-2/working/Q2-Marketing-Plan-Plain-English.docx

A readable digest for the reviewer (and for me): what the brief asks,
what I did, what the plan says, and what I could not verify.
The full answer stays in q2-audience.md / q2-plug-in.md / q2-action-plan.md /
q2-samples.md -- this is the "explain it to me" version.
"""
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "Q2-Marketing-Plan-Plain-English.docx")

ACCENT = RGBColor(0x1F, 0x3B, 0x57)
GREY = RGBColor(0x55, 0x5D, 0x66)

doc = Document()

# ---------------------------------------------------------------- page setup
for s in doc.sections:
    s.left_margin = Inches(0.9)
    s.right_margin = Inches(0.9)
    s.top_margin = Inches(0.8)
    s.bottom_margin = Inches(0.8)

normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.12


def shade(cell, hexcolor):
    el = OxmlElement("w:shd")
    el.set(qn("w:val"), "clear")
    el.set(qn("w:fill"), hexcolor)
    cell._tc.get_or_add_tcPr().append(el)


def h(text, level=1, space_before=14):
    p = doc.add_heading(text, level=level)
    for r in p.runs:
        r.font.color.rgb = ACCENT
        r.font.name = "Calibri"
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(4)
    return p


def para(text=None, bold=False, italic=False, size=None, color=None,
         space_after=6, align=None):
    p = doc.add_paragraph()
    if text:
        r = p.add_run(text)
        r.bold = bold
        r.italic = italic
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = color
    p.paragraph_format.space_after = Pt(space_after)
    if align:
        p.alignment = align
    return p


def rich(parts, space_after=6):
    """parts = list of (text, bold) tuples."""
    p = doc.add_paragraph()
    for text, bold in parts:
        r = p.add_run(text)
        r.bold = bold
    p.paragraph_format.space_after = Pt(space_after)
    return p


def bullet(text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
    p.add_run(text)
    p.paragraph_format.space_after = Pt(3)
    return p


def numbered(text, bold_prefix=None):
    p = doc.add_paragraph(style="List Number")
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
    p.add_run(text)
    p.paragraph_format.space_after = Pt(3)
    return p


def mono(text, size=8.5):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.name = "Consolas"
    r.font.size = Pt(size)
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_after = Pt(6)
    return p


def table(headers, rows, widths=None, header_fill="1F3B57", zebra=True):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, txt in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        r = p.add_run(txt)
        r.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        p.paragraph_format.space_after = Pt(2)
        shade(hdr[i], header_fill)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for ci, val in enumerate(row):
            cells[ci].text = ""
            p = cells[ci].paragraphs[0]
            bold = False
            if isinstance(val, tuple):
                val, bold = val
            r = p.add_run(str(val))
            r.bold = bold
            r.font.size = Pt(9.5)
            p.paragraph_format.space_after = Pt(2)
            if zebra and ri % 2 == 1:
                shade(cells[ci], "F2F5F8")
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def callout(title, body):
    t = doc.add_table(rows=1, cols=1)
    t.style = "Table Grid"
    c = t.rows[0].cells[0]
    c.text = ""
    p = c.paragraphs[0]
    r = p.add_run(title)
    r.bold = True
    r.font.size = Pt(10)
    r.font.color.rgb = ACCENT
    p2 = c.add_paragraph()
    r2 = p2.add_run(body)
    r2.font.size = Pt(10)
    p2.paragraph_format.space_after = Pt(2)
    shade(c, "EEF3F8")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


# ==================================================================== TITLE
tp = doc.add_paragraph()
tp.alignment = WD_ALIGN_PARAGRAPH.LEFT
r = tp.add_run("Question 2 — The Marketing Action Plan")
r.bold = True
r.font.size = Pt(24)
r.font.color.rgb = ACCENT
tp.paragraph_format.space_after = Pt(2)

sp = doc.add_paragraph()
r = sp.add_run("Kane CLI Activation and Adoption — GTM Engineer assignment, TestMu AI")
r.font.size = Pt(12)
r.font.color.rgb = GREY
sp.paragraph_format.space_after = Pt(2)

sp2 = doc.add_paragraph()
r = sp2.add_run("A plain-English companion: what the brief asks, what I did, what the plan says, "
                 "and what I could not verify.")
r.italic = True
r.font.size = Pt(10.5)
r.font.color.rgb = GREY
sp2.paragraph_format.space_after = Pt(10)

callout(
    "If you read only one thing",
    "The campaign hangs off one line of code that is missing. The brief's own tracking command is "
    "npx -y @testmuai/kane-setup --ref <code>, but the AGENTS.md / curl install path — the one used by "
    "every Cursor, Copilot and Kiro user — carries no code at all. So today every install that arrives "
    "through those hosts is unattributable, and the plan in §7 is unmeasurable until that one line is "
    "fixed. Everything else here is a campaign; that is a fix, and it is the first thing I would ask for. "
    "The second thing is the same shape: installing the CLI does not install the skill — kane-cli install "
    "skill is a separate command — so most people who have “installed Kane CLI” have an agent that has "
    "never heard of it. One command has to do both, or the campaign is measuring installs of a tool their "
    "agent cannot use. And the third thing: the browser is a commodity now (Anthropic ships one for "
    "Claude Code, Playwright owns the official real-browser position, Stagehand is already selling token "
    "efficiency against it). The browser is not the product. The judge is.")

# ================================================================ 1. THE BRIEF
h("1. What Question 2 actually asks", 1)

para("The question, in one sentence:")
rich([("“How would you market Kane CLI to the developers who build with AI agents — and what would you "
       "do to get them to install it, use it, and keep using it?”", True)])

para("It splits into three parts, and the brief lists five things I must submit.")

table(
    ["Part", "What the brief is asking for, in plain English"],
    [
        ("Part A — the audience",
         "One page on who this is for. The brief offers four candidate segments; pick one, and say why "
         "with real posts, threads or repos linked rather than asserted. Evidence over adjectives."),
        ("Part B — where it plugs in",
         "One page (a diagram is welcome) showing where Kane CLI sits in a developer's workflow — what "
         "it does, when it runs, what comes out the other end."),
        ("Part C — the plan",
         "The action plan, three pages at most. Where you would post and say what. How you get from a "
         "post to a first run. What “adopted” means. A 30-day timeline with your targets. And the "
         "samples: a blog post, an X thread, a Reddit post, and two replies to real threads."),
    ],
    widths=[1.7, 5.0])

h("What the brief says you must submit, and where each one landed", 2)
table(
    ["#", "The brief's requirement", "Where it is", "Status"],
    [
        ("1", "One page on the target audience, with evidence linked",
         "q2-audience.md — four segments scored, one chosen, every quote a link", "Done"),
        ("2", "One page showing where Kane CLI plugs into the workflow, diagram welcome",
         "q2-plug-in.md — the workflow diagram is §B1", "Done"),
        ("3", "The action plan, three pages at most, with the 30-day timeline and your targets",
         "q2-action-plan.md — message, 10 places, two programmes, adoption, timeline, metrics", "Done"),
        ("4", "The blog post, the X thread, the Reddit post and the two replies",
         "q2-samples.md — all four written, all held as drafts", "Done — drafts"),
        ("5", "Optional: one working piece, such as a demo repo or a small script, with a short recording",
         "demo/aurora-shop/ plus a 157-second recording of my own run", "Done"),
    ],
    widths=[0.3, 2.85, 2.9, 0.65])

# ============================================================== 2. WHAT I DID
doc.add_page_break()
h("2. What I did", 1)

para("The brief says real numbers from your own machine beat estimates, so most of this is something I "
     "ran, measured or read.")

numbered("I read the brief, the public agent guides, and the real AGENTS.md that ships to Cursor and "
         "Copilot (21,427 bytes). Then I set it up twice on my own machine: the rule file for Cursor, "
         "and the skill for Claude Code — 39,735 bytes of SKILL.md, twenty-four reference documents and "
         "a preflight script whose ready check went green across all ten sections before I ran anything.",
         "Set the product up, for real, twice. ")
numbered("I wrote a small storefront — three products, a cart, a checkout form, a confirmation screen "
         "with an order number on it — served it locally, and made my coding agent drive it: add the "
         "lamp, go to checkout, type the email and address, place the order, confirm the order id and "
         "the total charged. It passed in 94.3 seconds and read the order id off the rendered page.",
         "Ran it against a real app. ")
numbered("I kept everything: the raw event stream (30 events, unmodified), the generated Playwright test, "
         "the result card, the committed test file, and a 157-second recording rendered from the CLI's "
         "own event stream at its true pace — so a 20-second pause in the run stays 20 seconds in the "
         "video. The whole event stream is in the folder, so any claim can be checked line by line.",
         "Kept the evidence. ")
numbered("I read Reddit and Hacker News: 38 Reddit threads with their comment trees, 11 HN threads, "
         "~50 YouTube videos, ~35 X posts, ~35 dev.to articles. Reddit blocks direct requests from my "
         "environment, so this went through a commercial Reddit/HN API plus the search index. Every "
         "quote in the answer is from one of those, with a URL.",
         "Read the audience, not the marketing about the audience. ")
numbered("Then I looked hard at what already exists, because a plan that has not met the competition "
         "is not a plan. That turned out to be the most important correction I made: two YC-backed "
         "products already drive your app to find bugs, and Anthropic ships browser control for Claude "
         "Code. §4 is what I did about that.",
         "Found the competition, and checked myself against it. ")
numbered("The four pieces of copy in q2-samples.md, plus the plan in q2-action-plan.md.",
         "Wrote the plan and the copy. ")

h("The run, measured", 2)
table(
    ["", "What it says"],
    [
        ("The command",
         "KANE_CLI_USER_AGENT=cursor kane-cli run \"Go to http://127.0.0.1:8787/ and add the Alpine "
         "Lamp to the cart, then go to checkout, enter email sam@example.com and address 1 Harbour Road "
         "Bristol, place the order, and confirm the order id and the total charged\" --agent --name "
         "aurora-checkout --max-steps 12"),
        ("The verdict", "passed · result_code 100 · reason_code success.complete · exit code 0"),
        ("The one-liner", "placed an Alpine Lamp order on the store site"),
        ("What it read off the page", "order id AUR-8312, and the total charged — both asserted against "
                                      "the rendered text, not against the code that wrote the page"),
        ("How long", "94.3 seconds"),
        ("What it cost", "the CLI said 25.83 credits; the balance dropped 29.33 — a 12% gap, on a "
                         "passing run, in the same direction Question 1 measured independently"),
        ("What it left behind", "a committed Playwright test with live assertions (/AUR-\\d+/ and "
                                 "/Total charged:\\s*[^\\s]+/) — a test that can fail next time"),
    ],
    widths=[1.55, 5.15])

h("Three things I found that changed the plan", 2)
para("The first two came out of the run above. The third came out of auditing every route the product "
     "can be installed by. All three are the kind of thing you only find by actually doing it.")

rich([("1. The committed test file is a 305-byte stub — and the tool's own log says it is 15,523 "
       "bytes.", True)])
para("The file the run commits to the repo, aurora-checkout_test.md, is 305 bytes: a front-matter "
     "header and one sentence of prose — the objective, restated. The assertions live somewhere else, "
     "in output-aurora-checkout/playwright-python-code/test.py. A reviewer who opens the committed "
     "file sees a sentence, not a test.")
para("And the CLI's own event for that path says:")
mono("{\"type\":\"test_md_bundle_sync\",\"status\":\"ok\",\n"
     " \"path\":\"…\\\\.testmuai\\\\tests\\\\aurora-checkout_test.md\",\"bytes\":15523}")
para("So the tool reports a 15 KB bundle and the repo receives 305 bytes. Whatever the bytes field is "
     "counting, it is not the size of the file it names — and a landing page that said “Kane CLI "
     "commits a 15 KB test bundle to your repo” would be quoting the log against the output. I would "
     "quote 305 bytes, because that is what lands in the repo.")

rich([("2. The install path carries no --ref, so most of the funnel is invisible.", True)])
para("The brief's own tracking command is npx -y @testmuai/kane-setup --ref <code>. The AGENTS.md / "
     "curl path — the one used by every Cursor, Copilot and Kiro user — has no code in it at all. So "
     "every install arriving through those hosts is unattributable. On a plan built on referred "
     "installs, that is not a small gap: it is the whole measurement layer, missing. It is one line, "
     "and it is the first thing in §9.")

rich([("3. The skill does not come with the CLI, and nobody can see how often it is installed.", True)])
para("I enumerated every route into the product — npm, brew, install.sh, the skill installer (which "
     "writes to exactly three directories: Claude Code, Codex CLI and Gemini CLI), the curl-able "
     "AGENTS.md, the plugin and marketplace directories, CI, and the kane-setup wrapper — and then "
     "checked the weekly npm download counts for 1–7 December 2026:")
table(
    ["Package", "Downloads that week", "What it means"],
    [
        ("@testmuai/kane-cli", "4,726", "The CLI. This is where the volume is."),
        ("@testmuai/kane-cli-skill", "133", "The skill — and this is a floor, not a count: there are two "
                                            "skill routes, and the other one, kane-cli install skill, "
                                            "writes straight to the three skill directories and never "
                                            "touches npm."),
        ("@testmuai/kane-setup", "57", "The only route that carries a --ref, so the only route that "
                                       "carries attribution."),
    ],
    widths=[1.75, 1.25, 3.7])
para("The point is not the ratio, it is the shape. npm i -g @testmuai/kane-cli installs the binary and "
     "nothing else — kane-cli install skill is a separate command. So a developer who installs the "
     "product the documented way ends up with a working tool and an agent that has never been told it "
     "exists. That is the product's entire claim — an agent that reaches for the tool on its own — and "
     "the route that delivers it is the route with no volume and no measurement. Two of the three fixes "
     "in §9 come out of this one finding.")

h("What is missing where it plugs in — the short version", 2)
para("The brief asks what is missing: the tools, directories or moments where Kane CLI should be present "
     "and is not. Six of them, and every one of them is a place a campaign would otherwise have to "
     "work around.")
table(
    ["Where", "What is missing", "Why it matters to the campaign"],
    [
        ("The attribution code", "The --ref is absent from the AGENTS.md / curl install path, and the "
                                 "skill does not come with the CLI install either.",
         "Every Cursor, Copilot and Kiro install is unattributable, and three of the brief's seven "
         "metrics depend on that number."),
        ("The skill itself", "npm i -g installs the binary only; kane-cli install skill is a separate "
                              "command the developer has to know about.",
         "A developer who installs the product the documented way has an agent that has never heard of "
         "it — and the campaign would count them as a try."),
        ("The hosts the brief names", "Cursor and Copilot get the rule file and nothing else. No skill, "
                                      "no plugin, no first-party path for Cursor, Copilot, Windsurf, "
                                      "Cline, Roo Code, Zed, JetBrains, Aider, Goose or Kilo.",
         "The largest reachable population is the least served, and it is the population the brief "
         "names first."),
        ("The rule file's own freshness", "AGENTS.md documents kane-cli 0.10.6 and says it was last "
                                          "checked on 20 November 2026; npm shipped 0.10.15 on 8 "
                                          "December 2026.",
         "Agents curl this file at runtime and follow it every session, so drift is drift the agent "
         "acts on."),
        ("The plugin directories", "kane-claude-plugin has 0 stars and 2 open issues; the "
                                   "awesome-copilot submission (#6383) had its approval withdrawn on 2 "
                                   "December 2026; the GitHub Action repo has 0 stars.",
         "Every one of these is a route where a marketing click could have landed and did not."),
        ("Open bugs a campaign must not step on", "#239 — “You pay 0.5 ETH” judged equal to “You pay "
                                                  "0.05 ETH” because both parsed to zero. #250 — a "
                                                  "heading-only step is never executed and the run still "
                                                  "reports passed. #247 — the evidence-pack HAR keeps "
                                                  "bearer tokens.",
         "0.8% is not zero, so “never gives a false pass” is not a claim I would make. And I would not "
         "tell the segment to attach packs to public pull requests until #247 is fixed."),
    ],
    widths=[1.35, 2.55, 2.8])

# ============================================================= 3. THE AUDIENCE
doc.add_page_break()
h("3. Who I am going after, and why", 1)

para("The brief offers four segments. I scored all four on one question: can a stranger's post turn "
     "this person into a running user, without anyone's permission?")

table(
    ["Segment", "Who they are", "What stands between them and a first run", "Order"],
    [
        ("A. Solo builders shipping with a coding agent",
         "One person, no team, the agent writes most of the code",
         "Nothing. No approval, no procurement, no security review, no CI to integrate with",
         ("First", True)),
        ("B. Product engineers on teams", "Agents write much of the code on a real team",
         "Their manager's roadmap; the team's existing test framework", "Second"),
        ("C. Testers / SDETs moving to agent-driven testing", "Testing is their job",
         "A tool decision with a procurement tail; they need to replace something, not add to it",
         "Third"),
        ("D. Engineering leads who decide what agents may use", "One person, many agents, real blast "
         "radius", "Security review, legal, a quarterly budget cycle", "Fourth"),
    ],
    widths=[1.55, 1.7, 2.6, 0.65])

h("Four reasons I picked A", 2)
bullet("There is no gatekeeper. The buyer, the user and the person who decides to try are the same "
       "person, at 11pm, with an app that is almost working. B needs a team's agreement, C needs a "
       "testing budget, D needs a procurement cycle. A needs a curl.",
       "No gatekeeper. ")
bullet("Their pain is total and their tooling is zero. A solo builder whose agent writes 90% of the "
       "code has 100% of the verification burden and 0% of the verification infrastructure. Everyone "
       "else in that table already has some answer, even if it is the wrong one.",
       "Total pain, zero tooling. ")
bullet("They build in public. This segment posts what they built, what broke and what they paid for. "
       "It is the only one of the four where a customer is also the distribution channel — which is "
       "exactly what the brief's --ref mechanism assumes.",
       "They build in public. ")
bullet("They are the top of the funnel for B and D. The official kane-testing-skills repo is written "
       "for teams. A solo builder who adopts the CLI with a committed test and a CI step is already "
       "halfway to being the team champion.",
       "They feed the other segments. ")

callout("The objection, answered",
        "“Solo builders churn and do not pay.” True — and I would not start with a paid plan. I would "
        "start with the trial (10,000 credits, 7 days, no card) and the skills repo, and treat the "
        "segment as the acquisition channel for teams, not as the revenue segment. The creator programme "
        "in §6 is the mechanism: a solo builder who ships a repo with a committed Kane CLI test is a "
        "reference implementation for a team.")

h("What they said, in their words", 2)
para("Five threads from the answer, quoted, because this is the segment:")
mono("“Both bugs shipped with green CI because no test covered that flow as that user type.”\n"
     "— r/ClaudeCode, “Claude Code ships 20 changes a day for me. How do you check none of them broke "
     "something else?”\n\n"
     "“It's basically marking its own homework.”\n"
     "— r/vibecoding, “How do you trust tests written by the same model?”\n"
     "   “…all our code gets written by agents now, and so do the tests. Usually same session, same "
     "model… Suite was green the whole time.”\n\n"
     "“AI made code cheap to write, not cheap to verify!!!”\n"
     "— r/indiehackers, 38 upvotes, 186 comments\n"
     "   “Instead of ‘took me 3 days to write,’ it's now ‘took me 3 days to verify it actually works "
     "in prod.’”")

para("And the one that shows what they do about it today, when they have no instrument and no budget — "
     "not a complaint, a marketplace:")
mono("“Comment with your app link and the one flow you care about most. I'll use it for about 30 "
     "minutes and send back two things: technical: what broke, with the steps to reproduce it…”\n"
     "— r/SideProject, “I'll test your app and tell you what breaks” — 179 comments.")

para("One person offered to click through strangers' apps for thirty minutes, and the thread got 179 "
     "comments. Alongside it, a founder with roughly 150,000 lines of agent-written code asking for "
     "“a really great manual QA tester… someone nontechnical.” Humans-as-QA has become a hiring "
     "problem, and its hiring market is a Reddit thread. That is the demand the creator programme is "
     "built on.")

# =========================================================== 4. THE COMPETITION
doc.add_page_break()
h("4. The competition, and the claim I would not make", 1)

para("This is the part I got wrong first, and it is worth showing, because it is what the plan was "
     "built around.")

para("My first read was: nobody else opens the app. I had found 20-odd open-source projects — "
     "stop-hook tools, claim checkers, “did it really do it” plugins — and every one of them inspects "
     "the agent's own report: the log, the diff, the exit code. Median star count across them is 0–8. "
     "That is real, and it is a genuine gap.")

para("Then I checked properly, and there is a whole adjacent class I had not met:")

table(
    ["Product", "What it is", "Where it runs", "Proof"],
    [
        ("Momentic (YC W24)", "“Agents that catch bugs by using your app”", "Their cloud SaaS",
         "Launch HN, 2 Nov 2026 — 168 points, 136 comments. Priced at “$2.67 per bug”"),
        ("Ghostship (YC S25)", "“AI agents that find bugs in your web app”", "Their cloud SaaS",
         "Launch HN, 11 Sep 2025 — 53 points, 23 comments"),
        ("ProofShot", "“Give AI coding agents eyes to verify the UI they build”", "Its own CLI",
         "Show HN — 161 points, 106 comments"),
        ("Stagehand v4 (Browserbase)", "Browser automation, “2x faster than Playwright and 80% more "
         "token efficient”", "Its own library", "Show HN — 155 points, 41 comments; 24k★, 4M monthly "
         "npm downloads"),
        ("web-eval-agent (E2B), Intuned (YC S22), caw, Decipher, Frontend-VisualQA",
         "The rest of the layer", "Their own tools",
         "Show HN / Launch HN, 2025–2026"),
        ("Anthropic — browser control for Claude Code", "Claude drives the browser itself",
         "Inside Claude Code", "795,109 views on the official video"),
    ],
    widths=[1.5, 1.95, 1.25, 2.0])

h("So: the claim I would refuse", 2)
rich([("“Kane CLI gives your coding agent a browser.” ", True),
      ("That claim is already taken and I would lose the thread on it. Playwright owns the "
       "“your stable, auto-updating Chrome, with the sandbox on” position officially; Anthropic ships "
       "it natively for Claude Code; Stagehand is already selling token efficiency against it — and "
       "MCP-versus-CLI token cost has converged to nothing anyway. ", False),
      ("The browser is the commodity. The judge is the product.", True)])

h("What survives the competition — three things", 2)
bullet("Momentic and Ghostship are AI agents that find bugs — an AI grading an AI. That is precisely "
       "the population TestMu's own Verification Bench measures, and on it Kane reported 0.8% "
       "incorrectly reported successes against 16.8% and 13%. The class I would be competing with is "
       "where the false green lives.",
       "The judge is not another agent that can be agreeable. ")
bullet("No account, no dashboard, no second browser session, no MCP server to mount, no new IDE. One "
       "command in the terminal the agent is already in. A Momentic user has to leave their editor, "
       "sign up, and point a cloud service at a deployed app.",
       "It runs inside the terminal your agent is already in. ")
bullet("A committed Playwright test and a sealed evidence pack in the repo. A bug report you cannot "
       "re-run is a story; caw proves the demand for the other shape — records the test once, replays "
       "it in CI, without AI and without tokens.",
       "It leaves an artefact, not a report. ")

callout("The objection from inside the class, which I would quote rather than hide",
        "From Momentic's own launch thread: “how often the tool says pass on a flow that is already "
        "broken, and a silent pass is worse than a flaky test, since the flaky one at least makes some "
        "noise.” And: “Agent written assertions drift to whatever is stable to assert: page copy, a "
        "fixed config value, an element existing. Those stay green through a redesign that breaks the "
        "flow, so the suite told me nothing.”\n\n"
        "That second one cuts at me, because the Playwright test Kane CLI leaves behind is "
        "agent-written. My answer, which I would give in the open: the verdict does not come from that "
        "assertion. The verdict comes from the runtime observation of the rendered page — the order id "
        "was read off the confirmation screen and pattern-checked — and the assertion is the bonus "
        "artefact, not the evidence. I would rather say that than pretend the generated test is the "
        "proof.")

# =============================================================== 5. THE MESSAGE
h("5. The message", 1)

rich([("One line: ", False), ("“Your agent says it's done. Kane CLI opens the app and checks it — with "
                              "a judge that isn't the agent that wrote the code.”", True)])

h("The proof I would show", 2)
para("Not a feature list — a run, on a real page, with the verdict on screen:")
mono("→ passed · result_code: 100 · 94.3 s\n"
     "→ order id AUR-8312 read off the page · total confirmed · exit code 0\n"
     "→ and a committed Playwright test with the live assertion /AUR-\\d+/")

para("And three things behind it that a builder can check for themselves: the judge is a separate "
     "process from the coder; TestMu's own Verification Bench puts incorrectly reported successes at "
     "0.8% against 16.8% and 13%; and what a run costs in money rather than credits. At the published "
     "prices — Starter $17 for 2,000 credits, Pro $89 for 12,000, Max $179 for 25,000 — a credit is "
     "$0.0072 to $0.0085, so my 29.33-credit run was about $0.21 to $0.25, and a replay of a saved "
     "test costs “far fewer credits”. The number a builder cares about is not 29 credits; it is about "
     "a quarter of a dollar.")

h("The claims I would refuse", 2)
table(
    ["Claim", "Why I would refuse it"],
    [
        ("“Kane CLI replaces your test suite.”",
         "Because it is false and this segment will check. TestMu's own comparison says “Not for flows "
         "you already cover in code” and recommends Playwright Test for maintained deterministic "
         "coverage. The Playwright crowd is a referral source and they will find that quote."),
        ("“Verified.”",
         "It judges your objective against the page, not the correctness of your code."),
        ("“AI writes your tests” as the headline.",
         "The authoring is the interesting part to engineers; the verdict is the interesting part to "
         "builders."),
        ("“Kane CLI gives your coding agent a browser.”",
         "Already taken — Playwright, Anthropic and Stagehand own it. The browser is the commodity."),
        ("“Kane CLI never gives a false pass.”",
         "The bench says 0.8%, not zero, and there are two open false-pass bugs right now: issue #239, "
         "where “You pay 0.5 ETH” was judged equal to “You pay 0.05 ETH” because both parsed to zero, "
         "and issue #250, where a heading-only step is never executed and the run still reports passed. "
         "A claim of zero is falsifiable in an afternoon, and a builder who finds the counterexample "
         "stops believing the 0.8%. The auditable claim is better: one verdict in 125 is wrong — here "
         "is the benchmark, here are the two open bugs, here is how to file one."),
    ],
    widths=[1.85, 4.85])

para("The honest line I would put on the landing page:")
rich([("“Kane CLI judges the flow you're about to call done. For flows you already cover in code, keep "
       "Playwright.”", True)])

# ========================================================== 6. THE PROGRAMMES
doc.add_page_break()
h("6. The two programmes", 1)

rich([("Both hang off the brief's own ", False), ("--ref", True),
      (" mechanism, and that is the whole point: ", False),
      ("the programmes are the attribution engine made operational.", True)])

para("Everything in the campaign is measured by referred installs, split three ways — ambassador, "
     "creator, post. The programmes are where most of the referred installs come from (100 of 120 in "
     "the 30-day model).")

h("6.1 The Ambassador Programme — the people the segment already trusts", 2)
para("The segment does not trust a vendor. It trusts the peer in the thread who shipped last week. An "
     "ambassador programme is the only way to reach a segment that has learned to be sceptical of "
     "everyone who is being paid to say something.")

table(
    ["", "The programme"],
    [
        ("Who", "15 people, one per community. Not influencers — people who are already answering the "
                "verification questions where the segment gathers."),
        ("How I pick them", "6+ months of real posts in the space; has shipped something with an agent; "
                            "replies with specifics rather than opinions; and will say what does not work."),
        ("What they get", "25,000 credits each (2.5x the trial — enough to build with, not a token "
                          "gesture); early access; a public “Kane CLI Ambassador” badge; a private "
                          "Discord channel with the product team; co-authorship on the docs; first "
                          "triage on the issues they file."),
        ("What they do", "Answer the verification questions where the segment already gathers. Run the "
                         "ready check for people who cannot install. File and reproduce issues — a "
                         "reproduction is a --name run plus the evidence pack, redacted, until issue #247 "
                         "is fixed. And write the posts I will not write, because they will not sound "
                         "like a company."),
        ("Why it works", "Trust transfers from a person, not a badge. The proof they can offer is a "
                         "repo, not a testimonial."),
        ("How it is measured", "Referred installs per ambassador (--ref); organic mentions; issue "
                               "quality (confirmed vs rejected); clicks on the link in their replies."),
        ("30-day target", "15 ambassadors · 3+ referred installs each · 40+ referred installs · 20+ "
                          "issues filed and reproduced."),
        ("What it costs", "15 x 25,000 = 375,000 credits, a badge, a channel, and one engineer's "
                          "half-day a week."),
        ("The risk, stated plainly", "Ambassadors are the loudest people in the world when something "
                                     "breaks. That is the point of hiring them — and it is why the "
                                     "support line item is the one I would protect if the budget were "
                                     "cut, not the credits."),
    ],
    widths=[1.6, 5.1])

para("Where I get the first 15, cheaply: there are already 20+ open-source projects in this niche — "
     "nuhuh, agent-polygraph, claim-check, MaruCheck, Groundtruth, andon, receipt, agent-done-or-not "
     "— whose maintainers are the segment's trusted voices and whose whole purpose is the problem Kane "
     "CLI solves. Recruiting the people who built the stop-hooks is the cheapest credibility "
     "available, and most of them have been asking for a real instrument for a year.")

h("6.2 The Creator Programme — ship something proven", 2)

table(
    ["", "The programme"],
    [
        ("Who", "25 builders. Solo founders and indie hackers."),
        ("The deliverable", "Not a post about Kane CLI. A real app, shipped, with a Kane CLI test "
                            "committed to the repo and a CI step that runs it. The artifact is the "
                            "proof. A reader can clone it and re-run it — that is the difference "
                            "between a demonstration and a testimonial."),
        ("Why this segment, and why now", "The demand for exactly this already exists and is unpaid. On "
                                          "r/SideProject one person offered to click through strangers' "
                                          "apps for thirty minutes and send back what broke, with "
                                          "steps to reproduce it — 179 comments on the thread. "
                                          "Elsewhere, a founder with ~150k lines of agent-written code "
                                          "is looking for “a really great manual QA tester… someone "
                                          "nontechnical.” Humans-as-QA has become a hiring problem, "
                                          "and its hiring market is a comment thread. The creator "
                                          "programme is that trade, industrialised."),
        ("The inventory already exists, and it is missing our category",
         "The showcase already lists 195 community-submitted projects, 130 with a live demo — people who "
         "built something with Kane CLI and told the world. By agent: 90 Claude Code, 35 Codex, 10 "
         "Cursor, 15 Muse, 7 Antigravity, 5 Kiro, 5 OpenCode, 4 Gemini, 40 other. And 146 of the 195 are "
         "software-checking tools, not end-user apps. So the showcase is crowded with people who built "
         "other test tools — the segment's peers — and nearly empty of the apps the segment is trying to "
         "ship. The creator programme is the missing category: shipped end-user apps, each with a "
         "committed test and a CI badge. That is a category, not a campaign, and the recruitment list is "
         "already written — it is just not the right 195 people yet."),
        ("What they get", "A distinct --ref code; the starter template repo (app + committed _test.md + "
                          "the GitHub Action + a “Tested” section in the PR + the README badge); "
                          "25,000 credits; the badge; a slot in the monthly showcase."),
        ("The template", "One npx command scaffolds a project with the rule already installed for "
                         "Cursor and Claude Code, a first _test.md, the GitHub Action and a README "
                         "badge. Nobody should have to read documentation to take part. The repo it "
                         "would live in, LambdaTest/kane-testing-skills, is a one-star placeholder "
                         "today, so this is work to be done rather than an asset we already have."),
        ("The showcase", "Three shipped repos a month, written up with the test and the CI badge "
                         "visible. The reader clones it and re-runs it."),
        ("Why credits are the right reward", "The creator needs credits to build; the proof is the "
                                             "marketing. So the programme is close to self-funding, and "
                                             "it buys attention only for work that would have "
                                             "happened anyway. The arithmetic is unusually kind: one "
                                             "first run costs about $0.21 to $0.25 at published prices, "
                                             "and every replay after that costs “far fewer credits”. A "
                                             "creator who ships three apps with a committed test pays "
                                             "for roughly one run and gets three permanent referral "
                                             "assets."),
        ("The anti-pattern, named", "Do not run this as a “post about a tool” programme. Thirty posts "
                                    "about Kane CLI will all die, they will all sound the same, and "
                                    "they will spend the segment's patience. Thirty repos with a "
                                    "committed test will each keep working for months, and every future "
                                    "clone of one is a demo."),
        ("How it is measured", "Repos shipped per week; --ref installs from creator codes; "
                               "click-to-install on the showcase posts; and creators who ship a second "
                               "project — the creator is retained, not just the artefact."),
        ("30-day target", "25 creators enrolled · 10 repos shipped · 60+ referred installs · 1 "
                          "showcase published."),
        ("What it costs", "25 x 25,000 = 625,000 credits, plus the template and one showcase post a "
                          "month."),
    ],
    widths=[1.6, 5.1])

h("6.3 How the two interlock", 2)
mono("  ambassador  ──answers a thread in r/ClaudeCode──▶  the person asking\n"
     "     ▲                                                    │\n"
     "     │ credits, badge, channel                           │ sees a creator's repo\n"
     "     │                                                    ▼\n"
     "  creator  ◀──ships a repo with a committed test────  the badge + the --ref\n"
     "     ▲                                                    │\n"
     "     │ recruited from the comments on that repo            ▼\n"
     "     └────────────────────────────────────────────  the install lands in\n"
     "                                                       the creator's bucket")

rich([("The loop is a repo, not a person. ", True),
      ("A shipped repo with a committed test, a badge and a --ref link in the README is a permanent, "
       "self-replenishing referral surface — it keeps producing installs long after the post is gone. "
       "That is the answer to “how does one adopter bring the next”: the adopter's own repo brings the "
       "next, and the ambassador is there to explain what they are looking at. The three artefacts "
       "that make it work are the committed test and CI badge (the proof), the --ref link (the "
       "attribution) and the showcase post (the distribution).", False)])

# ================================================================ 7. WHERE
doc.add_page_break()
h("7. Where I would post, and how a post becomes a first run", 1)

h("The ten places", 2)
table(
    ["#", "Place", "What I would do there"],
    [
        ("1", "r/ClaudeCode", "Reply-first, never pitch. The recurring question is “how do you check "
                              "none of them broke something else?” Answer it with a run and a committed "
                              "test, not a link. Both sample replies are from here."),
        ("2", "r/SideProject", "Where the segment asks “how are you handling QA?” — the demo repo and "
                               "the creator programme. Highest-intent subreddit in the segment and the "
                               "most self-promotion-saturated, so it gets the artifact, not the "
                               "adjective."),
        ("3", "r/vibecoding", "The “code: done, project: stuck” thread. The blog piece framed as "
                               "shipping proof, not as a tool announcement."),
        ("4", "r/IndieDev", "Where the “20 changes a day” thread was cross-posted — the author is "
                            "exactly the segment. The creator showcase goes here."),
        ("5", "Hacker News — Show HN", "Launch the demo repo with the test, the generated Playwright "
                                       "code and the recording in the repo. HN rewards the artefact and "
                                       "punishes the pitch. Expect the “how does this differ from "
                                       "Playwright MCP” question — answer with the Verification Bench."),
        ("6", "GitHub — LambdaTest/kane-cli", "Dogfood the prove pillar on our own repo. 271 stars, 92 "
                                              "open issues, updated daily — a visitor can read us using "
                                              "the tool in it. Every issue closed with a --name run. But "
                                              "not the evidence pack until #247 is fixed: the pack's "
                                              "HAR keeps bearer tokens, and I am not asking the company "
                                              "to teach the segment to paste live credentials into a "
                                              "public pull request."),
        ("7", "GitHub — LambdaTest/agent-skills and kane-testing-skills", "The skill is distributed "
                                                                        "here — 404 stars, and an audience "
                                                                        "that self-selected for agent-facing "
                                                                        "tooling. The second repo is where "
                                                                        "the creator template would live. It "
                                                                        "is a placeholder today: 1 star, no "
                                                                        "README, created 2 December 2026."),
        ("8", "YouTube", "Answer the video with a video: the same flow, the run that actually checks it, "
                         "side by side with the green CI. Two long-form videos a month from creators, "
                         "each with its own --ref."),
        ("9", "X", "The thread in q2-samples.md, one code per post. Demo clips of the run — 20 seconds "
                   "of an order id being read off a page is the whole pitch."),
        ("10", "Indie Hackers", "The product-and-revenue half of the segment. The thread's title — "
                                "“Skills / Tools / Audits to achieve it” — is the same job, described by "
                                "a founder, in their words."),
    ],
    widths=[0.28, 1.55, 4.87])

para("Plus four I would add, with the reason. dev.to — where the measurement posts live and where the "
     "Verification Bench numbers belong. YouTube as a creator-recruitment surface rather than an ad "
     "surface: the channels that already teach “Claude Code + Playwright” have 61,000 and 75,000 "
     "views, and freeCodeCamp's four-hour course has 271,163, so these are the creators to recruit. "
     "Product Hunt — Kane CLI was already #1 Product of the Day on 13 August 2026 and #3 Product of the "
     "Week, so the channel is proven for this product, its audience installs things on the day they "
     "hear about them, and the launch page is permanent, unlike a Reddit post. And the Kane CLI "
     "showcase itself — 195 community-submitted projects, 130 with a live demo — which is not a place "
     "we post into but a place the segment already browses, and the creator programme's recruitment "
     "list. Also, because the segment reads them and they are cheap: the official agent guides, "
     "llms.txt, the Kane CLI Cookbook and the developer Discords.")

h("From a post to a first run", 2)
table(
    ["Step", "What it is"],
    [
        ("The hook", "Not a feature. The 60-second recording of the run — an order id being read off a "
                     "page, with the verdict on screen."),
        ("The landing point", "One page — testmuai.com/kane-cli/start — the recording, three lines of "
                              "pitch, the trial terms (10,000 credits, 7 days, no card), the badge, and "
                              "the one command with that post's --ref already in it."),
        ("The one command", "npx -y @testmuai/kane-setup --ref post-x-checkout-lie — installs the CLI, "
                            "signs in on the trial, installs the rule for the reader's agent "
                            "(Cursor/Copilot → AGENTS.md; Claude Code/Codex/Gemini → the skill) and runs "
                            "the ready check."),
        ("The first verdict", "Under ten minutes, on the trial, with no card."),
        ("One change to that command", "It installs the CLI and the skill — good. But a developer who "
                                       "installs the CLI by hand gets no skill at all: kane-cli install "
                                       "skill is a separate command, and the CLI does not do it for "
                                       "them. The one command has to be the only command, or the "
                                       "campaign ends up measuring installs of a tool their agent has "
                                       "never heard of."),
    ],
    widths=[1.35, 5.35])

h("And the two things I need to fix first", 2)
rich([("Today the AGENTS.md / curl install path carries ", False), ("no --ref at all", True),
      (", so every install that arrives via Cursor, Copilot or Kiro is unattributable. The campaign "
       "below is not measurable until that one line is fixed. ", False),
      ("Put the --ref into AGENTS.md and into the skill's install script, and the campaign and the "
       "attribution become the same command.", True)])
para("Second: make npm i -g install the skill, or at least print the command that does. A developer who "
     "installs the product the documented way has a working tool their agent knows nothing about, and the "
     "campaign will count them as a try. These two fixes have the same shape, and that shape is the whole "
     "argument: the campaign and the product have to be the same command.")

# ============================================================== 8. ADOPTION
doc.add_page_break()
h("8. What “adopted” means", 1)

para("A solo builder has adopted when, within 30 days of their first run, all three are true:")
numbered("A _test.md is committed to a real repository — not a scratch file, not a demo.")
numbered("CI runs it on PRs, and it has gone red at least once for a real reason. A test that has never "
         "been red is not a test.")
numbered("A second feature was verified by a run that passed. The tool is in the loop, not on show.")

para("A team has adopted when Kane CLI runs in CI on every PR to the main branch, a saved suite covers "
     "the critical flows, the verdict gates the merge (exit 1 blocks the push), the PR carries a "
     "“Tested” section, and the evidence is a shared artefact a colleague can read.")

rich([("What moves someone from a first try to adoption is the second run. ", True),
      ("The first run is curiosity; the second run is on a feature they care about. Three things make "
       "it happen, and two of them are things I need from the company rather than things a campaign can "
       "do: the saved test must be replayable and fast — and it already is, because the official docs "
       "say a replay costs “far fewer credits” and unchanged steps “replay from the recording in "
       "seconds, with no LLM cost” (my own measurement: about 23 seconds replayed against 96.7 seconds "
       "cold). The cost curve is the adoption curve. At $0.0072 to $0.0085 a credit, a first run is "
       "about a quarter of a dollar and a replay is a fraction of that. The cost must also be visible "
       "and correct: my Cursor run said 25.83 credits and was charged 29.33 — a marketing blocker "
       "wearing a billing costume. And the verdict must be legible to a human, and it must be the "
       "agent's job to run it, not the user's.", False)])

# ============================================================ 9. THE TIMELINE
h("9. The 30-day timeline", 1)

table(
    ["Day", "What happens"],
    [
        ("1–2", "The --ref fix in the AGENTS.md install path and the skill's install script. Blocking — "
                "nothing below is measurable without it."),
        ("1–3", "The skill-install fix — npm i -g prints, or performs, kane-cli install skill. One line, "
                "and it closes the largest silent leak in the funnel."),
        ("2–4", "The landing page: recording, trial terms, badge, one command."),
        ("3–6", "The demo repo published — storefront, committed _test.md, the generated Playwright "
                "test, the GitHub Action, the README badge, the recording."),
        ("5–8", "The starter template repo for creators — filling LambdaTest/kane-testing-skills, which "
                "is a one-star placeholder today."),
        ("7–10", "Recruit the 15 ambassadors."),
        ("8–12", "The five samples drafted and human-reviewed; every quoted line re-read against the "
                 "live thread."),
        ("12–14", "First creator cohort: 25 enrolled, template issued, --ref codes handed out."),
        ("15–19", "The posts: blog (15), X thread (16), the two Reddit replies posted as replies in "
                  "the live threads (17), the r/SideProject post (18), Show HN (19)."),
        ("20–24", "The creators ship. I reproduce each repo and confirm the test fails when it should."),
        ("25", "The first showcase — three repos."),
        ("26–30", "The first review against the seven metrics. Kill what is not working at day 30, not "
                  "day 60."),
    ],
    widths=[0.7, 6.0])

para("Days 31–90, in outline: month 2 — the creator programme goes to 100, the second showcase, a "
     "six-minute video of the run with a --ref per video, and office hours in the Discord run by an "
     "ambassador rather than by me. Months 2–3 — the team playbook aimed at segment B, with "
     "kane-testing-skills as the entry point. Month 3 — the ambassador cohort becomes a customer "
     "council, and the first creators ship their second project, which is the retention test.")

h("What I would need from you", 2)
table(
    ["#", "What I need", "By when"],
    [
        ("1", "The --ref in the install paths, and the skill in the CLI install — one line in AGENTS.md, "
              "one in the skill's install script, one line in npm i -g's output. This is the whole "
              "attribution engine and the whole agent-facing distribution.", "Week 1"),
        ("2", "A landing page with the trial terms, the badge and the --ref baked into the command.",
         "Week 1"),
        ("3", "375,000 credits for the ambassadors and 625,000 for the creators, for month one.",
         "Week 2"),
        ("4", "One engineer, half a day a week, for the ambassador channel — the line item most likely "
              "to be cut, and the one that decides whether the programme lives.", "Week 2"),
        ("5", "Sign-off on the wording: “Kane CLI judges the flow you're about to call done. For flows "
              "you already cover in code, keep Playwright.”", "Before day 15"),
        ("6", "Install-side telemetry or a server-side --ref counter. The seven metrics need one of the "
              "two.", "Week 1"),
        ("7", "A referral badge asset (SVG + markdown snippet).", "Week 2"),
        ("8", "Twenty minutes of a founder's time to post the first showcase — the creator programme's "
              "credibility comes from a person amplifying it, not from a banner.", "Week 3"),
        ("9", "Permission to post as myself on Reddit, X, HN, YouTube and Indie Hackers, with the "
              "samples held as drafts.", "Before day 15"),
        ("10", "A decision on issue #247 before the “attach the evidence pack to your pull request” story "
               "ships. The HAR keeps bearer tokens and has no response bodies. Either it is fixed, or "
               "the campaign does not tell people to share packs publicly — and the sharing story is the "
               "referral story. I would rather launch one week late than teach the segment to paste "
               "live credentials into a public PR.", "Before day 15"),
    ],
    widths=[0.28, 5.32, 1.1])

# ============================================================== 10. METRICS
doc.add_page_break()
h("10. The seven metrics", 1)

table(
    ["Metric", "What it measures", "30-day target", "How I track it"],
    [
        ("Qualified reach", "Views from the target segment, not impressions", "25,000",
         "UTM on every link plus the --ref per post; where a tracker is not allowed, the --ref in the "
         "command is the measurement"),
        ("Click to install", "Share of tracked link clicks that end in an install", "30% overall; 40%+ "
                             "for creator-* and amb-*", "Landing-page click → install, per --ref"),
        ("Try rate", "Installs that reach a first test run", "70%",
         "A first run_end within 7 days of the install, keyed on the --ref"),
        ("Agent share", "Share of first runs started by a coding agent", "95%",
         "KANE_CLI_USER_AGENT on the first run. A sanity metric, not a growth metric — below 80% the "
         "rule file is not being read"),
        ("Adoption rate", "Activated users meeting the adoption definition within 30 days", "25%",
         "The three conditions in §8, checked in the repo"),
        ("Organic mentions", "Unprompted Kane CLI mentions on X and Reddit, per week", "15/week by week 8",
         "A daily sweep of the named subreddits and X search. Unprompted only — a mention inside a "
         "thread replying to our own post does not count"),
        ("Referred installs", "Installs that came from another user's link, repo or post",
         "120 of 300 installs (40%)", "--ref codes, split amb-* (40), creator-* (60), post (20)"),
    ],
    widths=[1.05, 1.75, 1.15, 2.75])

para("The roll-up these imply: about 1,000 tracked clicks at 30% gives 300 installs, a 70% try rate "
     "gives 210 first runs, 25% adoption gives about 52 builders adopted, and 120 referred installs — "
     "100 of which come from the two programmes rather than from posts.")

para("And the two numbers I would hold myself to beyond the metrics: how many of the creators ship a "
     "second project, and how many ambassadors are still answering threads in week 12. Everything above "
     "is a vanity graph; those two are the business.")

para("And one metric the brief does not list, which I would add anyway: skill install rate. Question 1 "
     "calls it out, and it is the number that predicts Agent share — the metric that actually says "
     "whether the tool is in the loop rather than on show. If Agent share is 95% because the rule file "
     "requires the runtime tag, that is the file working. If it is 95% because the skill was installed "
     "and the agent reaches for the tool on its own, that is the product working. Those are different "
     "numbers wearing the same label, and the campaign needs to know which one it is buying.")

# ============================================================== 11. SAMPLES
h("11. The samples", 1)

table(
    ["Piece", "What it is", "Words / length"],
    [
        ("Blog post", "“My coding agent said the checkout worked. It hadn't. So I made it open the app.” "
                      "The agent's report was the only source of truth about whether the app worked, and "
                      "it turned out to be the least reliable narrator in the building.",
         "795 words"),
        ("X thread", "6 posts. The hook, the diagnosis, the command, the separation of judge from "
                     "coder, the committed test, and the two caveats — credits and “this does not replace "
                     "Playwright.”", "6 posts"),
        ("Reddit post", "r/SideProject, with a full disclosure line at the top. The QA thread is the "
                        "highest-intent place in the segment.", "~430 words"),
        ("Reply A", "r/ClaudeCode — “How do you know Claude code actually fixed the bug instead of just "
                    "making the test pass?”", "one reply"),
        ("Reply B", "r/ClaudeCode — “Claude Code ships 20 changes a day for me. How do you check none of "
                    "them broke something else?” Cross-posted to r/IndieDev.", "one reply"),
    ],
    widths=[0.95, 4.55, 1.2])

callout("Two rules on the samples",
        "They are drafts, and they stay drafts until I am told otherwise. And every one carries a "
        "disclosure line: “Full disclosure: I've applied to work at TestMu AI, who make Kane CLI. "
        "Everything below is from my own runs on my own machine — I'm not posting on their behalf.” I "
        "am applying to work at TestMu AI. A post from a job applicant about their prospective "
        "employer's product, without saying so, is the fastest way to lose the segment this plan "
        "targets — and every number in these samples is real and checkable: the run, the recording, the "
        "credit gap, the 95 context compactions and the six step-ins from Question 1, and the "
        "Verification Bench figures.")

# ================================================================ 12. LIMITS
doc.add_page_break()
h("12. What I could not verify", 1)

table(
    ["Limitation", "What it means"],
    [
        ("I could not read Reddit directly",
         "Reddit blocks automated requests from my environment — 403 on www.reddit.com and "
         "api.reddit.com, a block page on old.reddit.com, a proof-of-work wall on safereddit.com. I "
         "read Reddit and HN through a commercial API and the search index instead. Some threads I have "
         "complete comment trees; others I have only the indexed excerpt. Every quote needs a human "
         "re-read against the live thread before it goes out."),
        ("I could not verify a single subscriber count",
         "The API returned no member counts for any subreddit, so this plan cites no community sizes "
         "at all. Everything about audience size comes from post engagement — upvotes, comment counts, "
         "view counts."),
        ("The Verification Bench is first-party",
         "The 0.8% versus 16.8% figures are TestMu AI benchmarking its own product against other "
         "agents. They are published, they are the best numbers I have, and they are not independent. "
         "The launch threads for Momentic and Ghostship are first-party for them in the same way."),
        ("I did not speak to any of these people",
         "The brief asks for “real posts, threads, repos or people you spoke to.” I have the first "
         "three. The first week of the plan is to actually talk to ten of them, and I say so here "
         "rather than imply I had already done it."),
        ("The order id AUR-8312 is from one run",
         "The demo app generates a random order id per run, so it will differ next time. Say it only in "
         "the context of that recording."),
        ("The recording is a faithful replay, not a screen grab",
         "It is rendered from the CLI's own event stream at its true pace — every line carries the "
         "timestamp it was produced at. The raw JSON is in the folder so any claim can be checked line "
         "by line."),
        ("The npm counts are a floor, not a census",
         "There are two skill routes, and one of them does not touch npm — kane-cli install skill "
         "writes straight to the three skill directories. So 133 counts only the npx route, and the real "
         "skill install count is 133 plus an unknown number from the in-binary installer. The CLI and "
         "kane-setup figures are true counts. My claim is the weaker one that still holds — the CLI and "
         "the attribution wrapper are the routes with volume, and the skill is the route we cannot "
         "count."),
        ("The campaign numbers are targets, not forecasts",
         "1,000 clicks, 300 installs, 52 adopted builders — those are the model I would hold myself "
         "to. I have no basis to claim they will happen, and I would want the day-30 review to kill "
         "what is not working."),
    ],
    widths=[2.2, 4.5])

# ============================================================== 13. THE FOLDER
h("13. Where everything is", 1)

para("Everything for Question 2 lives in one folder. This document sits in submission/ "
     "— the folder to hand over — and working/ holds the files I made for my own use.")
mono("question-2/\n"
     "├── submission/                           ← HAND THIS OVER\n"
     "│   ├── README.md                         ← one-page index\n"
     "│   ├── q2-audience.md                    ← Part A\n"
     "│   ├── q2-plug-in.md                     ← Part B\n"
     "│   ├── q2-action-plan.md                 ← Part C\n"
     "│   ├── q2-samples.md                     ← the four pieces of copy\n"
     "│   ├── reference/GTM Engineer Assignment.pdf\n"
     "│   ├── demo/aurora-shop/\n"
     "│   │   ├── index.html                    ← the storefront I ran it against\n"
     "│   │   └── .cursor/rules/kane-cli.mdc    ← the real AGENTS.md\n"
     "│   └── evidence/\n"
     "│       ├── runs/cursor-aurora.ndjson     ← the raw event stream, 30 events\n"
     "│       ├── cursor-run/                   ← the committed test, the generated Playwright code\n"
     "│       ├── recordings/cursor-aurora-run.mp4  ← 157 s, my own run\n"
     "│       └── replay-term.mjs, make-frames-txt.mjs\n"
     "└── working/                              ← mine, not submitted\n"
     "    └── Q2-Marketing-Plan-Plain-English.docx  ← this document")

doc.add_paragraph()
ep = doc.add_paragraph()
r = ep.add_run("Prepared for TestMu AI · GTM Engineer assignment · Question 2 · 8 December 2026 · "
               "The run was measured on Kane CLI on Windows 11 / Node 22.16.0 / Git Bash.")
r.italic = True
r.font.size = Pt(9)
r.font.color.rgb = GREY
ep.alignment = WD_ALIGN_PARAGRAPH.LEFT

doc.save(OUT)
print("wrote", OUT)
