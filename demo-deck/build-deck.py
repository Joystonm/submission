# -*- coding: utf-8 -*-
"""
Builds the demo deck for the TestMu AI GTM Engineer assignment
(Kane CLI Activation and Adoption) -- Question 1 + Question 2.

Every number in the deck comes from the two answer folders; every speaker
note names the file or recording to open on screen.

    python build-deck.py

Outputs (next to this script):
    Kane-CLI-Activation-Adoption-Demo-Deck.pptx
    SPEAKER-NOTES.md
"""

import os

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Kane-CLI-Activation-Adoption-Demo-Deck.pptx")
NOTES = os.path.join(HERE, "SPEAKER-NOTES.md")

# --------------------------------------------------------------------------
# design system
# --------------------------------------------------------------------------
INK    = RGBColor(0x1A, 0x1F, 0x26)
NAVY   = RGBColor(0x1F, 0x3B, 0x57)
STEEL  = RGBColor(0x4A, 0x6B, 0x88)
SLATE  = RGBColor(0x55, 0x60, 0x6B)
FAINT  = RGBColor(0x8A, 0x94, 0x9E)
RULE   = RGBColor(0xDD, 0xE3, 0xE9)
PANEL  = RGBColor(0xF4, 0xF7, 0xF9)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
SIGNAL = RGBColor(0xB4, 0x53, 0x09)
RED    = RGBColor(0xB3, 0x26, 0x1E)
GREEN  = RGBColor(0x1B, 0x6E, 0x4A)
CREAM  = RGBColor(0xFD, 0xF5, 0xE9)
ROSE   = RGBColor(0xFC, 0xF2, 0xF1)
MINT   = RGBColor(0xF1, 0xF7, 0xF3)

BODY = "Calibri"
MONO = "Consolas"

SLIDE_W, SLIDE_H = 13.333, 7.5
L = 0.62                 # left margin
CW = 12.10               # content width
FOOT = "Kane CLI  ·  GTM Engineer assignment  ·  TestMu AI"

NOTES_LOG = []           # (slide_no, title, note_text)


# --------------------------------------------------------------------------
# primitives
# --------------------------------------------------------------------------
def _next_p(tf):
    p0 = tf.paragraphs[0]
    if len(tf.paragraphs) == 1 and not p0.runs and not p0.text:
        return p0
    return tf.add_paragraph()


def tb(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    return tf


def para(tf, content, size=13, color=INK, bold=False, font=BODY,
         align=PP_ALIGN.LEFT, space_after=6, space_before=0, line=1.08,
         italic=False):
    """content is a string, or a list of (text, overrides-dict) pairs."""
    p = _next_p(tf)
    p.alignment = align
    p.space_after = Pt(space_after)
    p.space_before = Pt(space_before)
    p.line_spacing = line
    if isinstance(content, str):
        parts = [(content, {})]
    else:
        parts = content
    for txt, ov in parts:
        r = p.add_run()
        r.text = txt
        f = r.font
        f.size = Pt(ov.get("size", size))
        f.bold = ov.get("bold", bold)
        f.italic = ov.get("italic", italic)
        f.name = ov.get("font", font)
        f.color.rgb = ov.get("color", color)
    return p


def rect(slide, x, y, w, h, fill=None, line=None, lw=0.75,
         shape=MSO_SHAPE.RECTANGLE, radius=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.shadow.inherit = False
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(lw)
    if radius is not None:
        try:
            s.adjustments[0] = radius
        except Exception:
            pass
    return s


def rrect(slide, x, y, w, h, fill=None, line=None, lw=0.75, radius=0.06):
    return rect(slide, x, y, w, h, fill=fill, line=line, lw=lw,
                shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=radius)


def line_h(slide, x, y, w, color=RULE, weight=0.014):
    return rect(slide, x, y, w, weight, fill=color)


def arrow(slide, x, y, w, h, color=STEEL):
    return rect(slide, x, y, w, h, fill=color, shape=MSO_SHAPE.RIGHT_ARROW)


def header(slide, kicker, title, sub=None, accent=NAVY):
    tf = tb(slide, L, 0.40, CW, 0.22)
    para(tf, kicker.upper(), size=10, color=accent, bold=True, space_after=0)
    tf = tb(slide, L, 0.64, CW, 0.52)
    para(tf, title, size=25, color=INK, bold=True, space_after=0, line=1.0)
    if sub:
        tf = tb(slide, L, 1.17, CW - 0.4, 0.34)
        para(tf, sub, size=12, color=SLATE, space_after=0, line=1.15)
        rule_y = 1.56
    else:
        rule_y = 1.26
    line_h(slide, L, rule_y, CW)
    return rule_y + 0.22


def footer(slide, n):
    tf = tb(slide, L, 7.03, 8.0, 0.22)
    para(tf, FOOT, size=8.5, color=FAINT, space_after=0)
    tf = tb(slide, 11.4, 7.03, 1.32, 0.22)
    para(tf, str(n), size=8.5, color=FAINT, align=PP_ALIGN.RIGHT, space_after=0)


def new_slide(prs, kicker, title, sub=None, accent=NAVY):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    top = header(s, kicker, title, sub, accent)
    return s, top


def note(slide, text):
    slide.notes_slide.notes_text_frame.text = text.strip()


# --------------------------------------------------------------------------
# composite helpers
# --------------------------------------------------------------------------
NO_STYLE = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"   # No Style, No Grid


def make_table(slide, x, y, w, h, rows, cols, widths=None, row_h=None):
    gf = slide.shapes.add_table(rows, cols, Inches(x), Inches(y),
                                Inches(w), Inches(h))
    table = gf.table
    tbl = table._tbl
    tblPr = tbl.find(qn("a:tblPr"))
    if tblPr is not None:
        tblPr.set("firstRow", "0")
        tblPr.set("bandRow", "0")
        for e in tblPr.findall(qn("a:tableStyleId")):
            tblPr.remove(e)
        el = tblPr.makeelement(qn("a:tableStyleId"), {})
        el.text = NO_STYLE
        tblPr.append(el)
    if widths:
        for i, cw in enumerate(widths):
            table.columns[i].width = Inches(cw)
    if row_h:
        for i in range(rows):
            table.rows[i].height = Inches(row_h)
    return table


def cell(tbl, r, c, content, size=9, color=INK, bold=False, fill=WHITE,
         font=BODY, align=PP_ALIGN.LEFT, pad=0.07, anchor=MSO_ANCHOR.MIDDLE,
         line=1.05, space_after=0):
    cl = tbl.cell(r, c)
    cl.margin_left = Inches(pad)
    cl.margin_right = Inches(pad)
    cl.margin_top = Inches(0.04)
    cl.margin_bottom = Inches(0.04)
    cl.vertical_anchor = anchor
    cl.fill.solid()
    cl.fill.fore_color.rgb = fill
    tf = cl.text_frame
    tf.word_wrap = True
    if isinstance(content, str):
        parts = [(content, {})]
    else:
        parts = content
    p = _next_p(tf)
    p.alignment = align
    p.space_after = Pt(space_after)
    p.line_spacing = line
    for txt, ov in parts:
        run = p.add_run()
        run.text = txt
        f = run.font
        f.size = Pt(ov.get("size", size))
        f.bold = ov.get("bold", bold)
        f.italic = ov.get("italic", False)
        f.name = ov.get("font", font)
        f.color.rgb = ov.get("color", color)
    return cl


def bullets(slide, x, y, w, h, items, size=12.5, color=INK, gap=8,
            glyph="▪", gcolor=NAVY, lead_color=NAVY, line=1.15, gsize=None):
    """items: str, or (lead, rest) tuple where lead is bolded."""
    tf = tb(slide, x, y, w, h)
    for it in items:
        if isinstance(it, tuple):
            parts = [(glyph + "   ", {"color": gcolor, "size": gsize or size,
                                       "bold": True}),
                     (it[0], {"bold": True, "color": lead_color}),
                     (it[1], {})]
        else:
            parts = [(glyph + "   ", {"color": gcolor, "size": gsize or size,
                                       "bold": True}),
                     (it, {})]
        para(tf, parts, size=size, color=color, space_after=gap, line=line)
    return tf


def panel(slide, x, y, w, h, fill=PANEL, line=None, lw=0.75, radius=0.05):
    return rrect(slide, x, y, w, h, fill=fill, line=line, lw=lw, radius=radius)


def stat(slide, x, y, w, value, label, vsize=30, lsize=9.5, vcolor=NAVY,
         lcolor=SLATE, align=PP_ALIGN.LEFT, sub=None):
    tf = tb(slide, x, y, w, 0.55)
    para(tf, value, size=vsize, color=vcolor, bold=True, space_after=0,
         line=1.0, align=align)
    tf = tb(slide, x, y + vsize / 72.0 * 1.16, w, 0.6)
    para(tf, label, size=lsize, color=lcolor, space_after=0, line=1.15,
         align=align)
    if sub:
        para(tf, sub, size=lsize - 0.5, color=FAINT, space_after=0, line=1.15,
             align=align)


def tag(slide, x, y, w, h, text, fill=NAVY, color=WHITE, size=9.5, radius=0.35):
    s = rrect(slide, x, y, w, h, fill=fill, radius=radius)
    tf = s.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = _next_p(tf)
    p.alignment = PP_ALIGN.CENTER
    p.space_after = Pt(0)
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.name = BODY
    r.font.color.rgb = color
    return s


def dot(slide, x, y, d, color):
    return rect(slide, x, y, d, d, fill=color, shape=MSO_SHAPE.OVAL)


# --------------------------------------------------------------------------
# slide 1 -- title
# --------------------------------------------------------------------------
def slide_title(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, SLIDE_W, SLIDE_H, fill=NAVY)
    rect(s, 0, 0, SLIDE_W, 0.10, fill=SIGNAL)

    tf = tb(s, L, 0.72, CW, 0.26)
    para(tf, "TESTMU AI  ·  GTM ENGINEER ASSIGNMENT  ·  8 DECEMBER 2026",
         size=10.5, color=RGBColor(0xA9, 0xC2, 0xD6), bold=True, space_after=0)

    tf = tb(s, L, 1.18, CW, 1.5)
    para(tf, "Kane CLI", size=54, color=WHITE, bold=True, space_after=0, line=1.0)
    para(tf, "Activation, adoption, and the campaign that follows",
         size=25, color=RGBColor(0xC9, 0xDA, 0xE7), space_after=0, line=1.15,
         space_before=6)

    line_h(s, L, 3.30, CW, color=RGBColor(0x3C, 0x5A, 0x76))

    tf = tb(s, L, 3.56, 8.4, 1.0)
    para(tf, [("Question 1", {"bold": True, "color": WHITE}),
              ("  — where people get stuck on Kane CLI, and the five changes "
               "I would make first.", {})],
         size=14, color=RGBColor(0xC9, 0xDA, 0xE7), space_after=7, line=1.2)
    para(tf, [("Question 2", {"bold": True, "color": WHITE}),
              ("  — who I would go after, the message, the two programmes, "
               "the first 30 days, and a demo I ran myself.", {})],
         size=14, color=RGBColor(0xC9, 0xDA, 0xE7), space_after=0, line=1.2)

    items = [("question-1/", "the plan, 3 recordings, the raw event streams, 15 measurement scripts"),
             ("question-2/", "the plan, the demo repo, the 157-second recording"),
             ("Every number", "in this deck has a file behind it — and a path to open")]
    x = L
    for label, sub in items:
        rect(s, x, 5.10, 0.035, 0.86, fill=SIGNAL)
        tf = tb(s, x + 0.20, 5.10, 3.75, 0.3)
        para(tf, label, size=12.5, color=WHITE, bold=True, space_after=0)
        tf = tb(s, x + 0.20, 5.38, 3.75, 0.6)
        para(tf, sub, size=10.5, color=RGBColor(0xA9, 0xC2, 0xD6), space_after=0,
             line=1.18)
        x += 4.03

    tf = tb(s, L, 6.42, CW, 0.6)
    para(tf, "A demo, not a pitch. I am going to walk the two answers, "
             "play the recordings, and end with the three things I would "
             "need from you.",
         size=13, color=RGBColor(0xC9, 0xDA, 0xE7), space_after=0, line=1.2)

    note(s, """
OPEN ON THIS SLIDE. Say:
"Hi -- this is my answer to the Kane CLI activation and adoption assignment.
It is two answers: Question 1 is the activation plan, Question 2 is the
go-to-market plan. I have built this deck so you can follow it while I talk,
and every number in it has a file behind it -- I will show you the file."

Then click to slide 2. Do not linger here.
""")
    return s


# --------------------------------------------------------------------------
# slide 2 -- the brief in one slide
# --------------------------------------------------------------------------
def slide_brief(prs, n):
    s, top = new_slide(prs, "the assignment", "The brief, in one slide",
                       "Two questions. Ten deliverables between them. "
                       "Here is where each one is answered.")
    cols = [
        (L, 5.86, "QUESTION 1  ·  ACTIVATION", NAVY, [
            ("A journey map ", "covering every journey I found — the steps, "
             "where users drop off or get stuck, what I would improve, and "
             "how common and how broken it is."),
            ("A funnel ", "with a definition for each stage, the event I "
             "would log for it, and where I expect the biggest drop."),
            ("My own timed numbers ", "for one human journey and one agent "
             "journey, with the screen recording."),
            ("My ranking of the journeys, and my top five changes ", "across "
             "all of them. At least one must be about learning. For each: the "
             "stage it fixes, the metric it moves, and how I would test it."),
            ("My definition of an activated user and a proficient user, ",
             "and the one number I would have the team watch."),
        ]),
        (L + 6.24, 5.86, "QUESTION 2  ·  GO TO MARKET", SIGNAL, [
            ("One page on the target audience, ", "with the evidence linked."),
            ("One page showing where Kane CLI plugs into the workflow, ",
             "diagram welcome."),
            ("The action plan, ", "three pages at most, with the 30-day "
             "timeline and my targets."),
            ("The blog post, the X thread, the Reddit post and the two "
             "replies ", "to real threads."),
            ("One working piece, ", "such as a demo repo or a small script, "
             "with a short recording."),
        ]),
    ]
    for x, w, title, accent, items in cols:
        rect(s, x, top, 0.05, 0.30, fill=accent)
        tf = tb(s, x + 0.18, top + 0.02, w - 0.2, 0.3)
        para(tf, title, size=10.5, color=accent, bold=True, space_after=0)
        bullets(s, x, top + 0.48, w, 3.9, items, size=12, gcolor=accent,
                gap=11, lead_color=INK, line=1.2)

    panel(s, L, 5.98, CW, 0.72, fill=PANEL)
    tf = tb(s, L + 0.28, 6.14, CW - 0.56, 0.45)
    para(tf, [("Everything in this deck exists as a file in the two "
               "answer folders. ", {"bold": True}),
              ("Nothing here is only in the deck. If I say a number, I open "
               "the file that number came from.", {})],
         size=12, color=INK, space_after=0, line=1.2)
    footer(s, n)
    note(s, """
Say:
"Before I go further -- here is the brief, so you know exactly what I am
answering. Left column is Question 1: the activation plan. Right column is
Question 2: the go-to-market plan. Every one of those ten bullets is answered
in the folders, and I will show you where as I go."

Point at the panel at the bottom:
"And the rule for this whole deck: every number has a file behind it. When I
say a number, I open the file."
""")
    return s


# --------------------------------------------------------------------------
# slide 3 -- the tour
# --------------------------------------------------------------------------
def slide_tour(prs, n):
    s, top = new_slide(prs, "how to follow this", "The running order",
                       "Six stops, twenty-six slides. About 25 minutes if you "
                       "let the recordings play in full.")
    panel(s, L, top, 7.35, 4.55, fill=PANEL)
    tf = tb(s, L + 0.32, top + 0.26, 6.7, 0.3)
    para(tf, "THE RUNNING ORDER", size=10, color=NAVY, bold=True, space_after=0)

    stops = [
        ("Q1", "The funnel, the journey map, the learning curve", "5–8"),
        ("Q1", "My timed numbers — human journey, then agent journey", "9–11"),
        ("Q1", "The price gap, the top five changes, the one number", "12–13"),
        ("Q2", "The audience, and where Kane CLI plugs in", "15–17"),
        ("Q2", "The message, the two programmes, the 30 days", "18–21"),
        ("Q2", "The copy, my own run, and the things I found", "22–25"),
    ]
    y = top + 0.66
    for tagtxt, desc, pages in stops:
        rect(s, L + 0.32, y, 0.44, 0.24, fill=NAVY if tagtxt == "Q1" else SIGNAL)
        tf = tb(s, L + 0.32, y + 0.035, 0.44, 0.22)
        para(tf, tagtxt, size=9, color=WHITE, bold=True, align=PP_ALIGN.CENTER,
             space_after=0)
        tf = tb(s, L + 0.90, y + 0.02, 4.55, 0.5)
        para(tf, desc, size=12.5, color=INK, space_after=0, line=1.15)
        tf = tb(s, L + 5.55, y + 0.04, 1.0, 0.25)
        para(tf, "slides " + pages, size=10, color=FAINT, space_after=0,
             align=PP_ALIGN.RIGHT)
        y += 0.63

    x2 = L + 7.75
    tf = tb(s, x2, top + 0.02, 4.35, 0.3)
    para(tf, "WHAT I WILL OPEN ON SCREEN", size=10, color=SIGNAL, bold=True,
         space_after=0)
    opens = [
        ("question-1/q1-activation-plan.md",
         "the Question 1 answer — 9 funnel stages, 12 journeys, 5 changes"),
        ("question-1/evidence/recordings/",
         "human-first-run.mp4  ·  agent-first-run.mp4  ·  agent-ready-check.mp4"),
        ("question-2/README.md",
         "the Question 2 answer — maps every bullet of the brief to a file"),
        ("question-2/evidence/recordings/",
         "cursor-aurora-run.mp4  ·  my own run, 157 seconds"),
    ]
    y = top + 0.42
    for path, desc in opens:
        tf = tb(s, x2, y, 4.35, 0.3)
        para(tf, path, size=9.5, color=NAVY, bold=True, font=MONO, space_after=0,
             line=1.1)
        tf = tb(s, x2, y + 0.30, 4.35, 0.5)
        para(tf, desc, size=10.5, color=SLATE, space_after=0, line=1.15)
        y += 0.98

    footer(s, n)
    note(s, """
Say:
"Here is how to follow this. Six stops, twenty-six slides. I am going to be
strict about
one thing: I am not going to assert anything I cannot open on screen. On the
right are the four things I will actually open during the demo -- the two
answers, and the recordings."

Point at the right column:
"The recordings are the important bit. There are three in Question 1 and one
in Question 2. When I say 'this is the human journey', I will play it."
""")
    return s


# --------------------------------------------------------------------------
# slide 4 -- divider
# --------------------------------------------------------------------------
def slide_divider(prs, num, title, sub, chips, script, accent=NAVY):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, SLIDE_W, SLIDE_H, fill=NAVY)
    rect(s, 0, 0, 0.22, SLIDE_H, fill=accent)

    tf = tb(s, 1.30, 2.22, 10.5, 0.3)
    para(tf, num, size=12, color=RGBColor(0xA9, 0xC2, 0xD6), bold=True,
         space_after=0)
    tf = tb(s, 1.30, 2.58, 10.5, 1.2)
    para(tf, title, size=40, color=WHITE, bold=True, space_after=0, line=1.05)
    tf = tb(s, 1.30, 3.86, 9.6, 0.6)
    para(tf, sub, size=15, color=RGBColor(0xC9, 0xDA, 0xE7), space_after=0,
         line=1.2)

    x = 1.30
    for c in chips:
        w = 0.34 + 0.088 * len(c)
        tag(s, x, 4.86, w, 0.34, c, fill=RGBColor(0x2E, 0x50, 0x70),
            color=RGBColor(0xC9, 0xDA, 0xE7), size=10)
        x += w + 0.16

    note(s, script)
    return s


# --------------------------------------------------------------------------
# slide 5 -- the funnel
# --------------------------------------------------------------------------
FUNNEL = [
    ("1", "Registered", "Signup", "kane_signup_completed", "", None),
    ("2", "CLI on the machine", "TTI", "kane_cli_installed",
     "12% install it four or more times", SIGNAL),
    ("3", "Signed in", "TTA", "kane_auth_succeeded",
     "OAuth needs a human and a browser", SIGNAL),
    ("4", "Agent ready", "Skill rate", "kane_skill_installed",
     "humans never install it — there is nothing to install", SIGNAL),
    ("5", "First run started", "TTFR", "kane_run_started",
     "12 run starts before my own first verdict", SIGNAL),
    ("6", "First verdict", "FTR", "kane_verdict",
     "the activation event — pass or fail counts", None),
    ("7", "First try worked", "FRSR", "kane_first_try_ok",
     "the worst drop — and it is unmeasurable today", RED),
    ("8", "Came back", "D1 / D7", "kane_session_started",
     "token expiry at day 9 breaks the streak", SIGNAL),
    ("9", "Habit", "Saved test rate", "kane_test_saved / kane_ci_run",
     "curious → kept", None),
]


def slide_funnel(prs, n):
    s, top = new_slide(prs, "question 1  ·  §1", "The funnel",
                       "Nine stages. For each one: what I mean by it, the "
                       "event I would log, and where I think the drop is.")
    y0 = top + 0.30
    hdrs = [(4.62, 2.55, "STAGE"), (7.40, 2.55, "THE EVENT I WOULD LOG"),
            (10.15, 2.55, "WHERE THE DROP IS")]
    for hx, hw, ht in hdrs:
        tf = tb(s, hx, top, hw, 0.24)
        para(tf, ht, size=8.5, color=FAINT, bold=True, space_after=0)

    y = y0
    for num, name, term, event, drop, dcol in FUNNEL:
        w = 3.60 - 0.26 * (int(num) - 1)
        fill = NAVY if dcol is None else (RED if dcol == RED else STEEL)
        rect(s, L, y, w, 0.36, fill=fill)
        tf = tb(s, L + 0.14, y + 0.075, 0.3, 0.25)
        para(tf, num, size=11, color=WHITE, bold=True, space_after=0)
        tf = tb(s, L + 0.42, y + 0.07, w - 0.5, 0.25)
        para(tf, name, size=11, color=WHITE, bold=True, space_after=0)
        tf = tb(s, 4.62, y + 0.05, 2.55, 0.3)
        para(tf, [(name + "  ", {"bold": True, "color": INK, "size": 10.5}),
                  (term, {"color": FAINT, "size": 9.5})], space_after=0)
        tf = tb(s, 7.40, y + 0.075, 2.55, 0.3)
        para(tf, event, size=8.5, color=NAVY, font=MONO, space_after=0)
        tf = tb(s, 10.15, y + 0.05, 2.57, 0.35)
        if drop:
            para(tf, [("▸ ", {"color": dcol or SIGNAL, "bold": True}),
                      (drop, {"color": dcol or SLATE})],
                 size=9.5, space_after=0, line=1.1)
        else:
            para(tf, "—", size=9.5, color=FAINT, space_after=0)
        y += 0.44

    panel(s, L, 6.16, CW, 0.72, fill=ROSE)
    tf = tb(s, L + 0.28, 6.31, CW - 0.56, 0.45)
    para(tf, [("The biggest drop is stage 7 — and I cannot measure it today. ",
               {"bold": True, "color": RED}),
              ("It is measurable from `run_end.one_liner`: the share of first "
               "runs that end in a real verdict rather than an error. That is "
               "the one number I want the team watching.", {})],
         size=11.5, color=INK, space_after=0, line=1.2)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 6 -- the journey map
# --------------------------------------------------------------------------
JOURNEYS = [
    ("J1", "Docs → npm → a person at a terminal",
     "read quickstart · npm i -g · login --oauth · run · read the verdict",
     "no readiness check a human can find; the process does not exit on its own",
     "Very common", "Broken", RED),
    ("J2", "Product page → signup → first run",
     "sign up · land on install · copy the command · sign in · run",
     "signup and install split by a page teaching an auth model; default project named “KaneAI Generated”",
     "Common", "Friction", SIGNAL),
    ("J3", "GitHub repo → clone → install → run",
     "find the repo · read the README · clone · npm i -g · run",
     "the README is a developer README; a visitor never sees the quickstart",
     "Very common", "Friction", SIGNAL),
    ("J4", "npm → npx kane-setup --ref <code>",
     "npm view · copy the one-liner · it installs, signs in, prints the next command",
     "the only route that carries a --ref — and the code is opt-in",
     "Rarely used", "Friction", SIGNAL),
    ("J5", "Skill directory → install → the agent drives",
     "find the skill · install · restart the agent · ask for a test",
     "the skill exists for three hosts only; Cursor and Copilot need a hand-written agents.md",
     "Fastest-growing", "Friction", SIGNAL),
    ("J6", "“My coding agent mentioned Kane CLI”",
     "the agent searches · installs · installs the skill · runs it",
     "no machine-readable manifest; my own transcript needed 11 preflight runs and a hand-rolled NDJSON parser",
     "Very common, rising", "Broken", RED),
    ("J7", "Teammate's repo has a .testmuai/ folder",
     "clone · install the CLI · run their saved test · read the verdict",
     "the evidence pack layout is undocumented; a designed test fails silently when the UI is renamed",
     "Common", "Friction", SIGNAL),
    ("J8", "KaneAI dashboard → “use it from your terminal”",
     "open the dashboard · find the CLI · install · sign in · pick the same project",
     "two orgs, two sets of ids, no printed bridge; a stale default_url sits in the config",
     "Common, pays", "Friction", SIGNAL),
    ("J9", "Social post → blog → Reddit reply → quickstart",
     "see a post · click · land somewhere · copy a command · install · run",
     "attribution dies here — unless the reader copies a --ref they have no way to know exists",
     "Highest volume", "Broken", RED),
    ("J10", "Hackathon → build something → submit",
     "see the hackathon · install CLI + skill · build · produce runs · submit",
     "the credit wall stopped my own entry at the last mile — the demo stopped being current",
     "Small, loud", "Broken", RED),
    ("J11", "CI · cloud dev environment · container",
     "put the CLI in CI · sign in without a browser · run · gate the pipeline",
     "login --oauth opens a browser; exit code 3 means both pause and timeout",
     "The destination", "Broken", RED),
    ("J12", "Mobile app target — emulator, simulator, cloud",
     "install · kane-cli devices · pick a device · run against a build",
     "doctor answers a mobile question to a desktop install; the preflight only prints if you know the flag",
     "Narrow, valuable", "Friction", SIGNAL),
]


def slide_journeys(prs, n):
    s, top = new_slide(prs, "question 1  ·  §2", "The journey map",
                       "Twelve journeys. The axes of the brief multiply to "
                       "thousands of combinations — what matters is the shape "
                       "of the path and where it breaks.")
    widths = [2.45, 2.85, 3.35, 1.65, 1.80]
    tbl = make_table(s, L, top + 0.10, CW, 4.05, 13, 5, widths,
                     row_h=0.30)
    heads = ["Journey", "The path", "Where it breaks", "How common",
             "How broken"]
    for c, h in enumerate(heads):
        cell(tbl, 0, c, h, size=8.5, color=WHITE, bold=True, fill=NAVY,
             pad=0.07)
    for r, (jn, name, path, brk, common, verdict, vcol) in enumerate(JOURNEYS):
        band = WHITE if r % 2 == 0 else PANEL
        cell(tbl, r + 1, 0, [(jn + "  ", {"bold": True, "color": SIGNAL,
                                        "size": 8.5}),
                             (name, {"bold": True, "size": 8})],
             size=8, fill=band, anchor=MSO_ANCHOR.TOP, pad=0.055, line=1.0)
        cell(tbl, r + 1, 1, path, size=8, color=SLATE, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.055, line=1.0)
        cell(tbl, r + 1, 2, brk, size=8, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.055, line=1.0)
        cell(tbl, r + 1, 3, common, size=8, color=SLATE, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.055, line=1.0)
        cell(tbl, r + 1, 4, [("● ", {"color": vcol, "size": 9}),
                             (verdict, {"color": vcol, "bold": True,
                                        "size": 8})],
             size=8, fill=band, anchor=MSO_ANCHOR.TOP, pad=0.055)

    panel(s, L, 6.30, CW, 0.60, fill=PANEL)
    tf = tb(s, L + 0.28, 6.40, CW - 0.56, 0.44)
    para(tf, [("Four are broken, and they are not random. ", {"bold": True}),
              ("J6 and J11 are the paths this audience uses by default. J9 is "
               "broken for attribution, which means the go-to-market engine in "
               "Question 2 cannot be measured. J10 is broken by the billing "
               "model at exactly the wrong moment. Every fix in the next "
               "slide is drawn from this table.", {})],
         size=11, color=INK, space_after=0, line=1.2)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 7 -- ranking
# --------------------------------------------------------------------------
def slide_ranking(prs, n):
    s, top = new_slide(prs, "question 1  ·  §3", "The three to fix first",
                       "My ranking of the twelve journeys — and the reason "
                       "each one beats the others.")
    cards = [
        ("1", "J6 — the agent without the skill",
         "The entry point this audience uses by default, the least supported "
         "path in the product, and the largest multiplier: every fix here also "
         "improves J5, J7, J9 and J11, because they all end with an agent "
         "driving the CLI.",
         "One machine-readable manifest fixes the whole class of "
         "“the agent guessed the flag” failures."),
        ("2", "J11 — CI, cloud, container",
         "Where adoption actually lives — a team, not a person. Blocked by two "
         "concrete defects: browser-only auth, and an exit code that means two "
         "different things. Both are small, well-specified fixes with an "
         "obvious metric. It also gates J10.",
         "Adoption is a team behaviour. A person who adopts is a user; a "
         "pipeline that runs is adoption."),
        ("3", "J1 — the human quickstart",
         "The path the product's own help and README teach, so the path most "
         "new users take. On the version I could measure it is broken at the "
         "last step, in a way every single person hits: the process does not "
         "exit on its own.",
         "A day of work. It is the difference between a first run that feels "
         "like a tool and a first run that feels like a crash."),
    ]
    x = L
    accents = [NAVY, SIGNAL, STEEL]
    for i, (rank, name, why, kicker) in enumerate(cards):
        accent = accents[i]
        w = 3.86
        panel(s, x, top, w, 3.62, fill=PANEL)
        rect(s, x, top, w, 0.055, fill=accent)
        tf = tb(s, x + 0.28, top + 0.30, 1.0, 0.5)
        para(tf, rank, size=30, color=accent, bold=True, space_after=0, line=1.0)
        tf = tb(s, x + 0.28, top + 0.82, w - 0.56, 0.6)
        para(tf, name, size=14, color=INK, bold=True, space_after=0, line=1.12)
        tf = tb(s, x + 0.28, top + 1.48, w - 0.56, 1.4)
        para(tf, why, size=11.5, color=SLATE, space_after=0, line=1.2)
        line_h(s, x + 0.28, top + 2.86, w - 0.56)
        tf = tb(s, x + 0.28, top + 3.00, w - 0.56, 0.60)
        para(tf, kicker, size=10, color=accent, bold=True, space_after=0,
             line=1.12)
        x += 4.12

    panel(s, L, 6.02, CW, 0.84, fill=CREAM)
    tf = tb(s, L + 0.30, 6.16, CW - 0.60, 0.6)
    para(tf, [("Runner-up: J9. ", {"bold": True, "color": SIGNAL}),
              ("Not because it is a product bug — because it is a "
               "measurement bug. Until attribution works, nobody can tell "
               "whether any of the other three fixes moved adoption. "
               "That is the bridge into Question 2.", {})],
         size=12, color=INK, space_after=0, line=1.2)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 8 -- the learning curve
# --------------------------------------------------------------------------
def slide_learning(prs, n):
    s, top = new_slide(prs, "question 1  ·  §4", "The learning curve",
                       "Nine things a user has to learn, in the order they "
                       "actually learn them. Three of them are taught nowhere.")
    tf = tb(s, L, top, 6.0, 0.28)
    para(tf, "THE THREE REAL GAPS", size=10, color=RED, bold=True, space_after=0)
    gaps = [
        ("Gap 1 — the objective language is undocumented.",
         "“Search for the word light using the search box” is the entire "
         "interface. How specific must it be? My own first two attempts "
         "failed because I assumed the page had a search box it did not "
         "have. The CLI diagnosed that precisely — and I still burned 44 "
         "credits, because nobody told me the language has rules."),
        ("Gap 2 — the cost model is invisible.",
         "A run is charged per service call. My first run cost 74 credits "
         "and failed; my second cost 9.95 and passed. A user cannot budget "
         "a cost they cannot predict, and the one figure the CLI does emit "
         "is wrong by up to 43%."),
        ("Gap 3 — the maintenance loop is not taught.",
         "The first run proves the tool works. The second value — “I changed "
         "the UI and my saved test caught it” — is where retention lives, "
         "and it is a footnote in a reference document."),
    ]
    y = top + 0.36
    for lead, body in gaps:
        panel(s, L, y, 6.0, 1.32, fill=ROSE)
        tf = tb(s, L + 0.26, y + 0.16, 5.5, 1.05)
        para(tf, lead, size=11.5, color=RED, bold=True, space_after=3, line=1.12)
        para(tf, body, size=10.5, color=INK, space_after=0, line=1.16)
        y += 1.44

    x2 = L + 6.42
    tf = tb(s, x2, top, 5.7, 0.28)
    para(tf, "THE PATH I WOULD BUILD", size=10, color=GREEN, bold=True,
         space_after=0)
    tf = tb(s, x2, top + 0.28, 5.7, 0.5)
    para(tf, [("One path, two audiences. ", {"bold": True}),
              ("The agent's skill already is a learning path — it just is not "
               "published as one, and the human has no equivalent. Every "
               "stage ends in a checkpoint the user can see pass. No stage is "
               "allowed to be “read the docs”.", {})],
         size=11, color=SLATE, space_after=0, line=1.18)

    stages = [
        ("Stage 1", "Say what you want to check",
         "one worked objective, graded from vague to specific"),
        ("Stage 2", "Break your own app on purpose",
         "the CLI saves the test, you break the page, it re-runs — and the "
         "tripwire fires"),
        ("Stage 3", "Read a verdict you can trust",
         "pass, fail, or error — and whose fault it is"),
        ("Stage 4", "Make it a habit",
         "replay it, put it in CI, let it catch the next change"),
    ]
    y = top + 0.92
    for i, (num, name, sub) in enumerate(stages):
        rect(s, x2, y, 0.34, 0.34, fill=GREEN)
        tf = tb(s, x2, y + 0.07, 0.34, 0.25)
        para(tf, str(i + 1), size=11, color=WHITE, bold=True,
             align=PP_ALIGN.CENTER, space_after=0)
        if i < len(stages) - 1:
            rect(s, x2 + 0.165, y + 0.34, 0.012, 0.30, fill=RULE)
        tf = tb(s, x2 + 0.52, y + 0.02, 5.1, 0.28)
        para(tf, [(num + " — ", {"color": GREEN, "bold": True}),
                  (name, {"bold": True})], size=12, color=INK, space_after=0)
        tf = tb(s, x2 + 0.52, y + 0.30, 5.1, 0.5)
        para(tf, sub, size=10.5, color=SLATE, space_after=0, line=1.15)
        y += 0.64

    panel(s, x2, y + 0.06, 5.7, 1.06, fill=MINT)
    tf = tb(s, x2 + 0.26, y + 0.20, 5.2, 0.78)
    para(tf, [("Change 4 in my top five is this path. ",
               {"bold": True, "color": GREEN}),
              ("The brief asked for at least one change about learning — this "
               "is it, and it is more than documentation: stage 2 makes the "
               "saved test fail on purpose, and the rule “if a run fails "
               "twice, ask the human” is a learning-curve rule that also "
               "protects the credit balance.", {})],
         size=10.5, color=INK, space_after=0, line=1.18)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 9 -- the human journey, timed
# --------------------------------------------------------------------------
def slide_human(prs, n):
    s, top = new_slide(prs, "question 1  ·  §5.2", "One human journey, timed",
                       "My own run, on 0.10.14, against a public sandbox site. "
                       "Measured on a wall clock, not read off the tool.")
    panel(s, L, top, 5.3, 2.05, fill=PANEL)
    tf = tb(s, L + 0.28, top + 0.20, 4.8, 0.26)
    para(tf, "THE OBJECTIVE I GAVE IT", size=9, color=FAINT, bold=True,
         space_after=0)
    tf = tb(s, L + 0.28, top + 0.50, 4.8, 0.8)
    para(tf, "“Go to books.toscrape.com and report the title and price of "
             "the first three books”",
         size=13, color=INK, bold=True, space_after=0, line=1.2)
    tf = tb(s, L + 0.28, top + 1.34, 4.8, 0.3)
    para(tf, [("Verdict ", {"color": SLATE}),
              ("passed", {"bold": True, "color": GREEN}),
              ("   ·   run E   ·   0.10.14   ·   exit 0", {"color": SLATE})],
         size=11, space_after=0)
    tf = tb(s, L + 0.28, top + 1.64, 4.8, 0.3)
    para(tf, "source: evidence/runs/  ·  run_end, 30 events",
         size=9, color=FAINT, font=MONO, space_after=0)

    x2 = L + 5.62
    tf = tb(s, x2, top, 6.5, 0.26)
    para(tf, "WHERE THE 75.9 SECONDS WENT", size=9, color=FAINT, bold=True,
         space_after=0)
    phases = [("Planning  —  the CLI turns one sentence into a plan", 23.0,
               "nothing on screen"),
              ("Browser start + steps", 36.6, "Chrome starts; 19.3 s of it "
                                               "reading six title/price pairs"),
              ("Evidence seal + coverage", 16.3, "nothing on screen after the "
                                                   "last step")]
    y = top + 0.36
    scale = 3.55 / 36.6
    for name, secs, sub in phases:
        tf = tb(s, x2, y, 2.85, 0.24)
        para(tf, name.split("  —")[0], size=11, color=INK, bold=True,
             space_after=0)
        tf = tb(s, x2 + 2.9, y, 0.6, 0.24)
        para(tf, "%.1f s" % secs, size=11, color=NAVY, bold=True,
             align=PP_ALIGN.RIGHT, space_after=0)
        rect(s, x2, y + 0.30, 3.55, 0.17, fill=PANEL)
        rect(s, x2, y + 0.30, secs * scale, 0.17, fill=NAVY)
        tf = tb(s, x2, y + 0.54, 3.55, 0.3)
        para(tf, sub, size=9.5, color=FAINT, space_after=0, line=1.1)
        y += 0.94

    panel(s, L, 5.16, 5.3, 1.62, fill=ROSE)
    tf = tb(s, L + 0.28, 5.32, 4.8, 1.3)
    para(tf, "Two things the tool told me were wrong", size=11.5, color=RED,
         bold=True, space_after=7, line=1.1)
    para(tf, [("Duration. ", {"bold": True}),
              ("The CLI reported 44.8 s. The wall clock says 75.9 s — it "
               "under-reports by 31.1 seconds, a factor of 1.69.",
               {})],
         size=11, color=INK, space_after=6, line=1.18)
    para(tf, [("Credits. ", {"bold": True}),
              ("The CLI reported 9.41. The account was charged 16.41 — 43% "
               "more, in the same direction every time.", {})],
         size=11, color=INK, space_after=0, line=1.18)

    panel(s, L + 5.62, 5.16, 6.48, 1.62, fill=CREAM)
    tf = tb(s, L + 5.90, 5.32, 5.95, 0.3)
    para(tf, "PLAY  ·  evidence/recordings/human-first-run.mp4", size=10.5,
         color=SIGNAL, bold=True, font=MONO, space_after=0)
    tf = tb(s, L + 5.90, 5.68, 5.95, 1.0)
    para(tf, "The same run, replayed at its true pace from the CLI's own "
             "event stream — every line carries the timestamp it was produced "
             "at, so the 75.9 seconds of the run are 75.9 seconds in the "
             "video. It is not a screen grab of a live terminal.",
         size=11, color=INK, space_after=0, line=1.2)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 10 -- the agent journey, timed
# --------------------------------------------------------------------------
def slide_agent(prs, n):
    s, top = new_slide(prs, "question 1  ·  §5.3", "One agent journey, timed",
                       "The same product, driven by a coding agent instead of "
                       "a person. This one took 35 days.")
    tf = tb(s, L, top, CW, 0.26)
    para(tf, "MY OWN BUILD, 4 NOVEMBER – 9 DECEMBER 2026", size=9, color=FAINT,
         bold=True, space_after=0)

    miles = [("4 Nov", "first kane-cli command", "t0", "1 invocation", PANEL),
             ("13 Nov", "first ready check", "9.1 days", "29 invocations", STEEL),
             ("13 Nov", "first verdict of any kind", "9.1 days", "29", NAVY),
             ("13 Nov", "first PASSING verdict", "9.5 days", "74 invocations",
              GREEN)]
    x = L
    w = 2.72
    for i, (date, what, gap, inv, col) in enumerate(miles):
        fill = col if i >= 2 else PANEL
        fg = WHITE if i >= 2 else INK
        sub = WHITE if i >= 2 else SLATE
        rect(s, x, top + 0.36, w, 1.42, fill=fill)
        tf = tb(s, x + 0.20, top + 0.50, w - 0.4, 0.26)
        para(tf, date, size=10, color=fg, bold=True, space_after=0)
        tf = tb(s, x + 0.20, top + 0.78, w - 0.4, 0.5)
        para(tf, what, size=12, color=fg, bold=True, space_after=0, line=1.12)
        tf = tb(s, x + 0.20, top + 1.34, w - 0.4, 0.3)
        para(tf, [(gap, {"bold": True, "color": fg, "size": 11}),
                  ("   ·   " + inv, {"color": sub, "size": 10})],
             space_after=0)
        if i < 3:
            arrow(s, x + w + 0.06, top + 0.95, 0.26, 0.22, color=RULE)
        x += w + 0.38

    stats = [("9.1 days", "to the first verdict at all", NAVY),
             ("74", "invocations before the first pass", RED),
             ("6", "times the human had to step in", SIGNAL),
             ("18 of 82", "invocations were a “stop” press", RED),
             ("day 9", "the skill finally reached the agent's context", RED)]
    x = L
    for v, lab, col in stats:
        panel(s, x, 4.16, 2.28, 1.06, fill=PANEL)
        tf = tb(s, x + 0.18, 4.30, 2.0, 0.4)
        para(tf, v, size=21, color=col, bold=True, space_after=0, line=1.0)
        tf = tb(s, x + 0.18, 4.72, 2.0, 0.42)
        para(tf, lab, size=9.5, color=SLATE, space_after=0, line=1.12)
        x += 2.42

    panel(s, L, 5.44, 7.2, 1.34, fill=ROSE)
    tf = tb(s, L + 0.28, 5.58, 6.6, 1.05)
    para(tf, "What actually happened", size=11.5, color=RED, bold=True,
         space_after=5, line=1.1)
    para(tf, "The skill was installed on day one. The agent did not load it "
             "into its context until day nine, and the human had to intervene "
             "six times to get it there — twice to interrupt the agent "
             "mid-call, once to paste a screenshot the agent could not see, "
             "once to re-supply a link it had already been given. Then it "
             "stalled: 74 invocations before the first pass, 18 of them the "
             "human pressing stop. The first verdict failed at 209.4 s "
             "having burned 74.2 credits.",
         size=10.5, color=INK, space_after=0, line=1.16)

    panel(s, L + 7.52, 5.44, 4.58, 1.34, fill=CREAM)
    tf = tb(s, L + 7.80, 5.58, 4.05, 0.3)
    para(tf, "PLAY  ·  evidence/recordings/", size=9.5, color=SIGNAL,
         bold=True, font=MONO, space_after=0)
    tf = tb(s, L + 7.80, 5.86, 4.05, 0.85)
    para(tf, [("agent-ready-check.mp4", {"bold": True, "color": INK}),
              ("  — 8 seconds, ten checks, all green.  ", {}),
              ("agent-first-run.mp4", {"bold": True, "color": INK}),
              ("  — the run itself.", {})],
         size=10.5, color=SLATE, space_after=0, line=1.18)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 11 -- the price gap
# --------------------------------------------------------------------------
def slide_price(prs, n):
    s, top = new_slide(prs, "question 1  ·  §5.2b–c", "The price on the screen "
                       "is not the price on the invoice",
                       "Three runs, two versions, and a gap that always "
                       "points the same way.")
    stat(s, L, top + 0.06, 3.0, "43%", "how far the reported credit figure "
         "was short on a passing run", vsize=52, vcolor=RED)
    tf = tb(s, L, top + 1.55, 3.5, 0.9)
    para(tf, "9.41 reported · 16.41 charged", size=11.5, color=INK,
         bold=True, space_after=2)
    para(tf, "the human journey, 0.10.14", size=9.5, color=FAINT, space_after=0)
    para(tf, "25.83 reported · 29.33 charged", size=11.5, color=INK,
         bold=True, space_after=2, space_before=4)
    para(tf, "my Question 2 run, 8 December", size=9.5, color=FAINT,
         space_after=0)
    para(tf, "44.8 s reported · 75.9 s actual — short by 1.69×", size=10.5,
         color=INK, bold=True, space_after=2, space_before=5)

    x2 = L + 4.10
    tf = tb(s, x2, top, 8.0, 0.26)
    para(tf, "EVERY RUN I MEASURED, ON BOTH RELEASES", size=9, color=FAINT,
         bold=True, space_after=0)
    widths = [0.62, 0.95, 3.30, 1.35, 1.78]
    tbl = make_table(s, x2, top + 0.32, 8.0, 2.35, 6, 5, widths, row_h=0.35)
    for c, h in enumerate(["Run", "Release", "Verdict", "Wall clock",
                           "Credits"]):
        cell(tbl, 0, c, h, size=9, color=WHITE, bold=True, fill=NAVY)
    runs = [("A", "0.10.0", "FAILED — stuck.ap_stuck", "108.4 s", "23.23",
             RED),
            ("B", "0.10.0", "FAILED — stuck.ap_stuck", "76.0 s", "21.14",
             RED),
            ("C", "0.10.0", "PASSED", "70.7 s", "11.62", GREEN),
            ("D", "0.10.14", "FAILED — infra_error.screenshot_failed", "85.2 s",
             "9.24", RED),
            ("E", "0.10.14", "PASSED", "75.9 s", "9.41 → 16.41", GREEN)]
    for r, (rn, ver, verdict, clock, cred, col) in enumerate(runs):
        band = WHITE if r % 2 == 0 else PANEL
        cell(tbl, r + 1, 0, rn, size=9, bold=True, fill=band)
        cell(tbl, r + 1, 1, ver, size=9, color=SLATE, fill=band)
        cell(tbl, r + 1, 2, verdict, size=9, color=col, fill=band)
        cell(tbl, r + 1, 3, clock, size=9, fill=band)
        cell(tbl, r + 1, 4, cred, size=9, bold=(r == 4), fill=band)

    panel(s, L, 4.56, 5.3, 2.34, fill=CREAM)
    tf = tb(s, L + 0.28, 4.72, 4.75, 2.05)
    para(tf, "There is no price of failure — there is a price of retrying",
         size=12.5, color=SIGNAL, bold=True, space_after=7, line=1.12)
    para(tf, [("Runs A and B failed because my objective was wrong — the page "
               "had no search box — and they cost 23.23 and 21.14 credits "
               "against a success's 11.62. ", {}),
              ("1.9× — because the agent kept retrying until the step budget "
               "was gone.", {"bold": True})],
         size=11, color=INK, space_after=7, line=1.18)
    para(tf, [("Run D is the other kind of failure: the platform's own "
               "screenshot step timed out after 60 seconds. It cost 9.24 — "
               "less than the passing run — because it aborted early. ", {}),
              ("The user cannot tell which bill they are about to pay.",
               {"bold": True})],
         size=11, color=INK, space_after=0, line=1.18)

    panel(s, L + 5.62, 4.56, 6.48, 2.34, fill=ROSE)
    tf = tb(s, L + 5.90, 4.72, 5.95, 2.05)
    para(tf, "Why this is a GTM problem, not a billing bug", size=12.5,
         color=RED, bold=True, space_after=7, line=1.12)
    para(tf, "A user who budgets from the number on screen runs out of money "
             "sooner than the screen promised. Every price a launch page "
             "publishes is a promise the product is not keeping.",
         size=11, color=INK, space_after=7, line=1.18)
    para(tf, [("So the ask is small and specific: make the number on the card "
               "equal the number on the invoice. ", {}),
              ("My target is a 0% gap in 90 days, with the reported-vs-charged "
               "gap as a metric in its own right.", {"bold": True})],
         size=11, color=INK, space_after=7, line=1.18)
    para(tf, "Change 2 in my top five is this: show the price before the run, "
             "not after it.", size=11, color=RED, bold=True, space_after=0,
         line=1.18)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 12 -- the top five changes
# --------------------------------------------------------------------------
CHANGES = [
    ("1", "Make kane-cli doctor the human's first command",
     "2 → 3  and  4",
     "TTA — and the share of first runs whose first error is auth (today "
     "indistinguishable from every other failure)",
     "List doctor in --help; make it run on desktop and Windows (today it "
     "exits 2 with “mobile runs are supported on macOS (Apple Silicon) "
     "only” and prints nothing); give it the skill's ready check — signed in, "
     "credits, Chrome, target reachable, skill installed for my host. Exit 0 "
     "or 1. Then A/B the install→first-verdict cohort.", NAVY),
    ("2", "Put the price on the table before the run, not after",
     "5 → 6 → 7",
     "FRSR — plus a credit-aware completion rate",
     "Print the balance and the estimated cost before the run and the exact "
     "amount on the card; make reported credits equal charged credits; "
     "instrument insufficient_credits as its own reason_code. Then run a 10% "
     "holdout with the pre-run warning suppressed, and read FRSR against it.",
     NAVY),
    ("3", "Put the verdict where the user is looking, and build the funnel on "
     "the reason_code you already emit",
     "6 → 7",
     "FRSR as the user perceives it, and the second-attempt rate",
     "Render the existing verdict object — bug_title, family, severity, "
     "root_cause, agent_fault_assessment, confidence, suggestion — as the "
     "headline of the failure card; build the first-run funnel on reason_code; "
     "emit the verdict as its own kane_verdict event. No new taxonomy needed.",
     NAVY),
    ("4", "Teach the objective language, and make the saved test a tripwire",
     "5  and  7 → 8 → 9",
     "Learning-path completion, time to second feature, saved-test rate, D7 "
     "return",
     "Populate expected_value from the first successful run — today it is '' "
     "so the saved test cannot fail; publish the objective guide with graded "
     "examples; ship kane-cli learn as the four-stage path, with stage 2 the "
     "deliberate break. This is the learning change the brief asked for.",
     GREEN),
    ("5", "Make the CLI describe itself to an agent, and split the exit codes",
     "4  and the run path  ·  also 9",
     "Invocations to first verdict (today 29) and the usage-error rate",
     "Ship kane-cli manifest --json — every command, flag, output mode and "
     "exit code in one file, generated from the same source as --help so it "
     "cannot drift; split exit code 3 into pause and timeout with a "
     "deprecation window; install agents.md for Cursor and Copilot.",
     NAVY),
]


def slide_changes(prs, n):
    s, top = new_slide(prs, "question 1  ·  §6", "The top five changes",
                       "Each one: the stage it fixes, the metric it moves, "
                       "and how I would test it.")
    widths = [0.42, 2.62, 1.42, 2.42, 5.22]
    tbl = make_table(s, L, top + 0.06, CW, 3.60, 6, 5, widths, row_h=0.60)
    for c, h in enumerate(["", "The change", "Stage it fixes",
                           "The metric it moves", "How I would test it"]):
        cell(tbl, 0, c, h, size=9, color=WHITE, bold=True, fill=NAVY,
             pad=0.09, align=PP_ALIGN.CENTER if c == 0 else PP_ALIGN.LEFT)
    for r, (num, name, stage, metric, test, accent) in enumerate(CHANGES):
        band = MINT if accent == GREEN else (WHITE if r % 2 == 0 else PANEL)
        cell(tbl, r + 1, 0, num, size=17, bold=True, color=accent, fill=band,
             align=PP_ALIGN.CENTER)
        cell(tbl, r + 1, 1, name, size=9.5, bold=True, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.09, line=1.1)
        cell(tbl, r + 1, 2, stage, size=9, color=accent, bold=True, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.09)
        cell(tbl, r + 1, 3, metric, size=8.5, color=SLATE, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.08, line=1.08)
        cell(tbl, r + 1, 4, test, size=8.5, color=INK, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.08, line=1.08)

    notes_row = [
        ("Change 1 is a port, not a feature.",
         "The readiness logic already exists — the skill's preflight checks "
         "ten things in 4.8 s and tells you what is wrong. It ships inside the "
         "skill, so the humans who need it never see it, while the CLI has a "
         "doctor command hidden from --help that answers a mobile question."),
        ("Change 4 is the learning change.",
         "It is more than documentation, because stage 2 of the path makes "
         "the saved test fail on purpose — and because the saved test cannot "
         "fail today: expected_value is an empty string. The file is "
         "byte-for-byte the same 198 bytes on 0.10.0 and on both 0.10.14 "
         "runs."),
        ("Change 5 is the widest blast radius.",
         "kane-cli --help lists 25 commands; the bundle registers roughly 60 "
         "— and doctor, one of them, is not on the list at all."),
    ]
    x = L
    w = 3.86
    for lead, body in notes_row:
        panel(s, x, 5.74, w, 1.18, fill=PANEL)
        tf = tb(s, x + 0.24, 5.86, w - 0.48, 0.26)
        para(tf, lead, size=10.5, color=NAVY, bold=True, space_after=0,
             line=1.1)
        tf = tb(s, x + 0.24, 6.12, w - 0.48, 0.74)
        para(tf, body, size=8.5, color=SLATE, space_after=0, line=1.12)
        x += 4.12
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 13 -- activated, proficient, FRSR
# --------------------------------------------------------------------------
def slide_definitions(prs, n):
    s, top = new_slide(prs, "question 1  ·  §7", "Activated, proficient, and "
                       "the one number",
                       "Two definitions, and the single number I would ask "
                       "the team to watch every week.")
    panel(s, L, top, 5.62, 2.30, fill=MINT)
    tf = tb(s, L + 0.28, top + 0.18, 5.05, 0.3)
    para(tf, "ACTIVATED USER", size=9.5, color=GREEN, bold=True, space_after=0)
    tf = tb(s, L + 0.28, top + 0.48, 5.05, 1.0)
    para(tf, "Within 24 hours of authenticating, produced a real verdict on "
             "a run they initiated — a verdict about their app, not about the "
             "billing system.",
         size=12.5, color=INK, bold=True, space_after=0, line=1.18)
    tf = tb(s, L + 0.28, top + 1.44, 5.05, 0.8)
    para(tf, [("Not ", {"bold": True}), ("installed", {"bold": True,
                                                       "color": GREEN}),
              (", ", {}), ("not ", {"bold": True}),
              ("signed in", {"bold": True, "color": GREEN}),
              (", not ", {}), ("a run started", {"bold": True,
                                                 "color": GREEN}),
              (" — all three happen to people who never got anything. "
               "A failed verdict counts as activation: the point is that the "
               "user reached the moment of truth, not that it went well.",
               {})],
         size=10.5, color=INK, space_after=0, line=1.18)

    panel(s, L, top + 2.48, 5.62, 2.42, fill=PANEL)
    tf = tb(s, L + 0.28, top + 2.66, 5.05, 0.3)
    para(tf, "PROFICIENT USER", size=9.5, color=NAVY, bold=True, space_after=0)
    tf = tb(s, L + 0.28, top + 2.96, 5.05, 0.4)
    para(tf, "An activated user who, within 14 days:", size=12, color=INK,
         bold=True, space_after=0)
    clauses = [
        ("a", "completes at least 3 of the 4 learning-path stages"),
        ("b", "reaches a feature depth of at least 2 distinct capabilities"),
        ("c", "triggers the tripwire — a saved test that failed after their "
              "app changed"),
        ("d", "runs a test from a second context: CI, or a teammate's repo"),
    ]
    y = top + 3.36
    for lab, txt in clauses:
        rect(s, L + 0.30, y + 0.02, 0.22, 0.22, fill=NAVY)
        tf = tb(s, L + 0.30, y + 0.04, 0.22, 0.2)
        para(tf, lab, size=9, color=WHITE, bold=True, align=PP_ALIGN.CENTER,
             space_after=0)
        tf = tb(s, L + 0.62, y, 4.7, 0.4)
        para(tf, txt, size=10.5, color=INK, space_after=0, line=1.15)
        y += 0.38

    x2 = L + 5.94
    rect(s, x2, top, 6.16, 1.72, fill=NAVY)
    tf = tb(s, x2 + 0.32, top + 0.22, 5.5, 0.3)
    para(tf, "THE ONE NUMBER THE TEAM SHOULD WATCH", size=9.5,
         color=RGBColor(0xA9, 0xC2, 0xD6), bold=True, space_after=0)
    tf = tb(s, x2 + 0.32, top + 0.52, 5.5, 0.5)
    para(tf, "FRSR — first-run success rate", size=21, color=WHITE, bold=True,
         space_after=0, line=1.05)
    tf = tb(s, x2 + 0.32, top + 1.02, 5.5, 0.6)
    para(tf, "The share of first runs that end in a real verdict rather than "
             "an error. Measured per journey — human, agent, CI — never "
             "averaged together.",
         size=11.5, color=RGBColor(0xC9, 0xDA, 0xE7), space_after=0, line=1.18)

    tf = tb(s, x2, top + 1.94, 6.16, 0.28)
    para(tf, "WHY THIS ONE, AND NOT ANOTHER", size=9, color=FAINT, bold=True,
         space_after=0)
    reasons = [
        ("It is the only number downstream of everything.",
         "Every other stage can improve while FRSR stays flat — and if FRSR "
         "is flat, none of that improvement mattered."),
        ("It cannot be gamed.",
         "You cannot raise it by advertising harder, by adding a button, or by "
         "making the install easier. Only by making the first run work."),
        ("It is computable today.",
         "From run_end.one_liner, in the NDJSON you already emit — no product "
         "change, no new event."),
    ]
    y = top + 2.26
    for lead, body in reasons:
        tf = tb(s, x2, y, 6.16, 0.48)
        para(tf, [("▪   ", {"color": NAVY, "bold": True}),
                  (lead, {"bold": True}),
                  ("  " + body, {"color": SLATE})],
             size=10.5, color=INK, space_after=0, line=1.16)
        y += 0.54

    tf = tb(s, x2, top + 3.90, 6.16, 0.26)
    para(tf, "THE TARGETS I WOULD SET", size=9, color=FAINT, bold=True,
         space_after=0)
    widths = [2.95, 1.30, 1.91]
    tbl = make_table(s, x2, top + 4.16, 6.16, 0.96, 4, 3, widths, row_h=0.24)
    for c, h in enumerate(["", "Now", "90 days"]):
        cell(tbl, 0, c, h, size=8.5, color=WHITE, bold=True, fill=NAVY,
             pad=0.045)
    targets = [("FRSR", "unknown", "≥ 70%"),
               ("credits / auth / usage share of first runs", "unknown",
                "< 5%"),
               ("reported vs charged credits", "up to 43% short", "0% gap")]
    for r, (a, b, c) in enumerate(targets):
        band = WHITE if r % 2 == 0 else PANEL
        cell(tbl, r + 1, 0, a, size=8.5, fill=band, pad=0.045)
        cell(tbl, r + 1, 1, b, size=8.5, color=SLATE, fill=band, pad=0.045)
        cell(tbl, r + 1, 2, c, size=8.5, bold=True, color=GREEN, fill=band,
             pad=0.045)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 15 -- the audience
# --------------------------------------------------------------------------
def slide_audience(prs, n):
    s, top = new_slide(prs, "question 2  ·  part A", "Who I would go after "
                       "first",
                       "The brief offers four starting points. The only thing "
                       "that matters for a first campaign: can a stranger's "
                       "post turn this person into a running user, without "
                       "anyone's permission?")
    widths = [2.72, 2.42, 4.30, 2.66]
    tbl = make_table(s, L, top + 0.04, CW, 2.20, 5, 4, widths, row_h=0.42)
    for c, h in enumerate(["Segment", "Who they are",
                           "What stands between them and a first run",
                           "My order"]):
        cell(tbl, 0, c, h, size=9, color=WHITE, bold=True, fill=NAVY)
    segs = [
        ("A. Solo builders shipping with a coding agent",
         "One person, no team. The agent writes most of the code.",
         "Nothing. No approval, no procurement, no security review, no CI to "
         "integrate with.", "FIRST", GREEN),
        ("B. Product engineers on teams",
         "Agents write much of the code on a real team.",
         "Their manager's roadmap; the team's existing test framework.",
         "Second", SLATE),
        ("C. Testers / SDETs moving to agent-driven testing",
         "Testing is their job. They have a framework and a budget.",
         "A tool decision with a procurement tail — they need to replace "
         "something, not add to it.", "Third", SLATE),
        ("D. Engineering leads who decide what agents may use",
         "One person, many agents, real blast radius.",
         "Security review, legal, a quarterly budget cycle.", "Fourth",
         SLATE),
    ]
    for r, (a, b, c, d, col) in enumerate(segs):
        band = WHITE if r % 2 == 0 else PANEL
        cell(tbl, r + 1, 0, a, size=9.5, bold=True, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.09, line=1.1)
        cell(tbl, r + 1, 1, b, size=9, color=SLATE, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.09, line=1.1)
        cell(tbl, r + 1, 2, c, size=9, fill=band, anchor=MSO_ANCHOR.TOP,
             pad=0.09, line=1.1)
        cell(tbl, r + 1, 3, d, size=11, bold=True, color=col, fill=band,
             align=PP_ALIGN.CENTER)

    y = top + 2.44
    reasons = [
        ("There is no gatekeeper.",
         "The buyer, the user and the person who decides to try are the same "
         "person, at 11pm, with an app that is almost working."),
        ("Their pain is total, and their tooling is zero.",
         "A solo builder whose agent writes 90% of their code has 100% of "
         "the verification burden and 0% of the verification infrastructure."),
        ("They build in public.",
         "They post what they built, what broke and what they paid for. They "
         "are the distribution channel — which is exactly what --ref assumes."),
        ("They are the top of the funnel for B and D.",
         "A solo builder who adopts with a committed _test.md and a CI step "
         "is already halfway to being the team's champion."),
    ]
    x = L
    for i, (lead, body) in enumerate(reasons):
        panel(s, x, y, 2.86, 1.62, fill=PANEL)
        tf = tb(s, x + 0.22, y + 0.16, 2.45, 0.5)
        para(tf, lead, size=11, color=NAVY, bold=True, space_after=0, line=1.12)
        tf = tb(s, x + 0.22, y + 0.68, 2.45, 0.9)
        para(tf, body, size=9.5, color=SLATE, space_after=0, line=1.16)
        x += 3.08

    panel(s, L, 6.10, CW, 0.78, fill=CREAM)
    tf = tb(s, L + 0.28, 6.24, CW - 0.56, 0.55)
    para(tf, [("The objection, answered. ", {"bold": True, "color": SIGNAL}),
              ("Solo builders churn and do not pay — so I would not start "
               "with a paid plan. I would start with the trial (10,000 "
               "credits / 7 days, no card) and treat the segment as the "
               "acquisition channel for teams, not as the revenue segment. "
               "The creator programme is that mechanism.", {})],
         size=11, color=INK, space_after=0, line=1.18)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 16 -- where Kane CLI plugs in
# --------------------------------------------------------------------------
# (stage number, name, body, [(fit point, trigger), ...], height)
FLOW_L = [
    ("1", "PROMPT", "“add a checkout flow to my shop”", [], 0.85),
    ("2", "THE AGENT WRITES THE CODE", "the app is running locally", [],
     0.85),
    ("3", "THE AGENT SAYS “DONE.”",
     "the agent runs the objective against the real app before it can call "
     "the task complete",
     [("FIT POINT 1", "the agent is about to report success")], 1.25),
    ("4", "THE CHANGE IS REVIEWED",
     "a reviewer asks “does this actually work?”",
     [("FIT POINT 2", "a human types “can you verify”")], 1.05),
]
FLOW_R = [
    ("5", "A PULL REQUEST OPENS",
     "the PR gets a “Tested” section and the committed _test.md",
     [("FIT POINT 3", "the PR is opened"),
      ("FIT POINT 4", "a diff touches code a saved test covers")], 1.15),
    ("6", "CI RUNS", "the GitHub Action runs the committed suite in CI",
     [("FIT POINT 5", "the PR is pushed")], 0.95),
    ("7", "IT SHIPS", "the same objective against staging, before promotion",
     [("FIT POINT 6", "the pipeline is green, the release is one click away")],
     0.95),
    ("8", "IT IS LIVE",
     "production, nightly · reproduce a reported bug · the same on a phone",
     [("FIT POINTS 7–9", "a deploy lands · someone files an issue · it "
       "ships to Android or iOS")], 0.95),
]


def _flow_box(s, x, y, w, h, num, name, body, fps):
    panel(s, x, y, w, h, fill=PANEL)
    rect(s, x, y, 0.05, h, fill=NAVY)
    tf = tb(s, x + 0.22, y + 0.13, 0.3, 0.3)
    para(tf, num, size=13, color=NAVY, bold=True, space_after=0)
    tf = tb(s, x + 0.52, y + 0.15, w - 0.76, 0.26)
    para(tf, name, size=10, color=INK, bold=True, space_after=0)
    lines = max(1, (len(body) + 74) // 75)
    tf = tb(s, x + 0.52, y + 0.44, w - 0.76, 0.20 * lines + 0.05)
    para(tf, body, size=9.5, color=SLATE, space_after=0, line=1.14)
    fy = y + 0.44 + 0.20 * lines + 0.04
    for lab, trig in fps:
        tf = tb(s, x + 0.52, fy, w - 0.76, 0.22)
        para(tf, [("★ " + lab + "   ", {"bold": True, "color": GREEN,
                                        "size": 9}),
                  ("[T] " + trig, {"color": FAINT, "size": 8.5})],
             space_after=0)
        fy += 0.21


def slide_plugin(prs, n):
    s, top = new_slide(prs, "question 2  ·  part B",
                       "Where Kane CLI plugs into the way they already build")
    tf = tb(s, L, top, CW, 0.30)
    para(tf, "The brief's workflow, with the fit points marked.  [T] is the "
             "trigger — the event that should make the agent reach for Kane "
             "CLI on its own.",
         size=11.5, color=SLATE, space_after=0, line=1.15)

    colw = 5.92
    for x, col in ((L, FLOW_L), (L + 6.18, FLOW_R)):
        yy = top + 0.38
        for num, name, body, fps, h in col:
            _flow_box(s, x, yy, colw, h, num, name, body, fps)
            yy += h + 0.09

    panel(s, L, 6.26, CW, 0.58, fill=CREAM)
    tf = tb(s, L + 0.28, 6.36, CW - 0.56, 0.42)
    para(tf, [("Fit point 1 is the whole pitch; fit point 8 is where they "
               "already lose money. ", {"bold": True, "color": SIGNAL}),
              ("Fit point 1 is the moment the segment already has a stake in: "
               "the agent is about to say the work is finished and they have "
               "no way to check. Fit point 8 is a user reporting a bug, and "
               "the agent reproducing it with a sealed evidence pack.", {})],
         size=10.5, color=INK, space_after=0, line=1.18)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 17 -- the install surface
# --------------------------------------------------------------------------
ROUTES = [
    ("npm  ·  npm i -g @testmuai/kane-cli",
     "The CLI itself. v0.10.15, published 8 Dec 2026, 85 published versions.",
     "No", RED),
    ("brew  ·  install.sh",
     "The CLI itself, by the other two routes.", "No", RED),
    ("Skill  ·  kane-cli install skill",
     "Writes SKILL.md for exactly three hosts: Claude Code, Codex CLI, "
     "Gemini CLI.", "No", RED),
    ("Skill  ·  npx @testmuai/kane-cli-skill",
     "The same three directories, via npm.", "No", RED),
    ("Rule  ·  curl …/AGENTS.md >> AGENTS.md",
     "21,427 bytes. The only route for Cursor, Copilot and Kiro. No "
     "installer.", "No", RED),
    ("Setup  ·  npx -y @testmuai/kane-setup --ref <code>",
     "The CLI, the skill, the sign-in and the ready check — in one command.",
     "Yes", GREEN),
]


def slide_surface(prs, n):
    s, top = new_slide(prs, "question 2  ·  part B §B2b",
                       "The install surface, audited",
                       "Every way a person can end up with Kane CLI — and the "
                       "one number that changes the plan.")
    nums = [("4,726", "weekly npm downloads of the CLI\n1–7 December 2026",
             NAVY),
            ("133", "weekly npm downloads of the skill package\n— and that is "
             "a floor", SIGNAL),
            ("57", "weekly npm downloads of kane-setup\nthe only route that "
             "carries a --ref", SIGNAL)]
    x = L
    for v, lab, col in nums:
        panel(s, x, top, 3.86, 1.42, fill=PANEL)
        rect(s, x, top, 3.86, 0.05, fill=col)
        tf = tb(s, x + 0.26, top + 0.22, 3.4, 0.55)
        para(tf, v, size=36, color=col, bold=True, space_after=0, line=1.0)
        tf = tb(s, x + 0.26, top + 0.82, 3.4, 0.5)
        para(tf, lab, size=10, color=SLATE, space_after=0, line=1.18)
        x += 4.12

    widths = [3.95, 6.05, 2.10]
    tbl = make_table(s, L, top + 1.68, CW, 2.60, 7, 3, widths, row_h=0.36)
    for c, h in enumerate(["The route", "What it actually gives you",
                           "Carries a --ref?"]):
        cell(tbl, 0, c, h, size=9, color=WHITE, bold=True, fill=NAVY)
    for r, (a, b, c, col) in enumerate(ROUTES):
        band = WHITE if r % 2 == 0 else PANEL
        cell(tbl, r + 1, 0, a, size=8.5, bold=True, font=MONO, color=NAVY,
             fill=band, anchor=MSO_ANCHOR.TOP, pad=0.09, line=1.1)
        cell(tbl, r + 1, 1, b, size=9, color=SLATE, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.09, line=1.12)
        cell(tbl, r + 1, 2, c, size=10, bold=True, color=col, fill=band,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    panel(s, L, 6.02, CW, 0.86, fill=ROSE)
    tf = tb(s, L + 0.28, 6.16, CW - 0.56, 0.62)
    para(tf, [("Installing the CLI does not install the skill. ",
               {"bold": True, "color": RED}),
              ("A developer who installs the product the documented way ends "
               "up with a working tool and an agent that has never heard of "
               "it — and the campaign would count them as a try. Two of the "
               "three things I need from you come out of this one row of "
               "the table.", {})],
         size=11.5, color=INK, space_after=0, line=1.18)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 18 -- the message
# --------------------------------------------------------------------------
def slide_message(prs, n):
    s, top = new_slide(prs, "question 2  ·  part C §C1", "The message",
                       "One line, one proof, and four claims I would refuse "
                       "to make.")
    rect(s, L, top, 7.42, 1.32, fill=NAVY)
    tf = tb(s, L + 0.34, top + 0.22, 6.75, 0.95)
    para(tf, "“Your agent says it’s done. Kane CLI opens the app and checks "
             "it — with a judge that isn’t the agent that wrote the code.”",
         size=16, color=WHITE, bold=True, space_after=0, line=1.18)

    tf = tb(s, L, top + 1.54, 7.42, 0.28)
    para(tf, "THE PROOF I WOULD SHOW — NOT A FEATURE LIST, A RUN",
         size=9, color=FAINT, bold=True, space_after=0)
    rect(s, L, top + 1.86, 7.42, 0.72, fill=PANEL)
    tf = tb(s, L + 0.22, top + 1.98, 7.0, 0.55)
    para(tf, "KANE_CLI_USER_AGENT=cursor kane-cli run “Go to "
             "http://127.0.0.1:8787/ and add the Alpine Lamp to the cart, "
             "then go to checkout … place the order, and confirm the order "
             "id and the total charged” --agent --name aurora-checkout "
             "--max-steps 12",
         size=8.5, color=NAVY, font=MONO, space_after=0, line=1.16)
    tf = tb(s, L, top + 2.64, 7.42, 0.5)
    para(tf, [("→  passed", {"bold": True, "color": GREEN, "size": 12}),
              ("   ·   result_code 100   ·   94.3 s   ·   order id ", {}),
              ("AUR-8312", {"bold": True, "color": INK}),
              (" read off the page   ·   exit 0   ·   a committed Playwright "
               "test with the live assertion ", {}),
              ("/AUR-\d+/", {"font": MONO, "size": 10, "color": INK})],
         size=11, color=SLATE, space_after=0, line=1.2)

    x2 = L + 7.74
    tf = tb(s, x2, top, 4.36, 0.28)
    para(tf, "FOUR THINGS A BUILDER CAN CHECK FOR THEMSELVES", size=9,
         color=NAVY, bold=True, space_after=0)
    checks = [
        ("The judge is not the coder.",
         "Kane CLI runs its own separate testing agent against the app. That "
         "is the whole answer to “who decides that it’s done?” — not the "
         "thing that wrote the code."),
        ("TestMu’s own numbers.",
         "On the Verification Bench (25 workflows, ~188 stages, ~270 checks a "
         "night): Kane authored 75% of workflows vs 66% and 50%; incorrectly "
         "reported successes 0.8% vs 16.8% and 13%."),
        ("The price, next to the alternative.",
         "Momentic (YC W24) prices itself in its own HN thread at “$2.67 per "
         "bug” — one price per finding. Kane charges per run, and a run "
         "returns a verdict for every flow you asked about."),
        ("What a run costs in money, not credits.",
         "At published prices a credit is $0.0072–$0.0085. My 29.33-credit "
         "run was about $0.21–$0.25 — a quarter of a dollar, not 29 "
         "credits."),
    ]
    y = top + 0.30
    for lead, body in checks:
        tf = tb(s, x2, y, 4.36, 0.7)
        para(tf, [("▪  ", {"color": NAVY, "bold": True}),
                  (lead + "  ", {"bold": True}), (body, {"color": SLATE})],
             size=10, color=INK, space_after=0, line=1.15)
        y += 0.72

    panel(s, L, 4.92, CW, 1.92, fill=ROSE)
    tf = tb(s, L + 0.30, 5.06, CW - 0.60, 0.3)
    para(tf, "THE CLAIMS I WOULD REFUSE — AND WHY", size=9, color=RED,
         bold=True, space_after=0)
    refusals = [
        ("“Kane CLI replaces your test suite.”",
         "Not because it is weak — because it is false and this segment will "
         "check. Your own comparison material says “not for flows you already "
         "cover in code”. The honest line: “Kane CLI judges the flow you’re "
         "about to call done. For flows you already cover in code, keep "
         "Playwright.”"),
        ("“Kane CLI gives your coding agent a browser.”",
         "Already taken. Playwright owns the browser position, Anthropic "
         "ships browser control natively for Claude Code (795k views), "
         "Stagehand v4 sells itself against Playwright. The browser is the "
         "commodity. The judge is the product."),
        ("“Kane CLI never gives a false pass.”",
         "Your own bench puts it at 0.8%, not zero, and there are two open "
         "false-pass bugs in the tracker right now. A claim of zero is "
         "falsifiable in an afternoon. The auditable claim instead: “one "
         "verdict in 125 is wrong — here is the benchmark, here are the two "
         "open bugs, here is how to file one.”"),
        ("“AI writes your tests.”",
         "The authoring is the interesting part to engineers; the verdict is "
         "the interesting part to builders. Lead with the verdict."),
    ]
    x = L + 0.30
    w = 2.86
    for lead, body in refusals:
        tf = tb(s, x, 5.36, w, 0.3)
        para(tf, lead, size=10.5, color=RED, bold=True, space_after=0,
             line=1.1)
        tf = tb(s, x, 5.66, w, 1.1)
        para(tf, body, size=9, color=INK, space_after=0, line=1.14)
        x += 3.04
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 19 -- the two programmes
# --------------------------------------------------------------------------
def slide_programmes(prs, n):
    s, top = new_slide(prs, "question 2  ·  part C §C3",
                       "Two programmes, and how one adopter brings the next",
                       "Both are built around the brief's own --ref "
                       "attribution code, so both are measurable from day one.")
    cards = [
        (L, "THE AMBASSADOR PROGRAMME", "the people the segment already "
         "trusts", NAVY,
         [("Who", "15 people, one per community in the table. Not "
           "influencers — people who are already answering the verification "
           "questions where the segment gathers."),
          ("What they get", "25,000 credits each — about 2.5× the 10,000-credit "
           "trial, enough to build with, not a token gesture · early access · "
           "a public “Kane CLI Ambassador” badge · a private channel with the "
           "product team · co-authorship on the docs."),
          ("What they do", "Answer the verification questions where the "
           "segment already gathers · run the ready check for people who "
           "cannot install · file and reproduce issues — a reproduction is a "
           "run plus the evidence pack · and write the posts I will not "
           "write."),
          ("30-day target", "15 ambassadors · ≥3 referred installs each · "
           "≥40 referred installs · ≥20 issues filed and reproduced."),
          ("What it costs", "375,000 credits, a badge, a channel, and one "
           "engineer’s half-day a week.")]),
        (L + 6.18, "THE CREATOR PROGRAMME", "ship something proven", SIGNAL,
         [("Who", "25 builders — solo founders and indie hackers."),
          ("The deliverable", "Not a post about Kane CLI. A real app, "
           "shipped, with a Kane CLI test committed to the repo and a CI step "
           "that runs it. The artifact is the proof: a reader can clone it "
           "and re-run it."),
          ("Why now", "The demand already exists and is unpaid — one "
           "r/SideProject thread offering to click through strangers’ apps "
           "has 179 comments. Humans-as-QA has become a hiring problem, and "
           "its hiring market is a comment thread."),
          ("The category that is missing", "The showcase lists 195 projects, "
           "130 with a live demo — and 146 of the 195 are software-checking "
           "tools, not end-user apps. The creator programme is the missing "
           "category: shipped apps, each with a committed test."),
          ("30-day target", "25 creators enrolled · 10 repos shipped · "
           "≥60 referred installs · 1 showcase published. 625,000 credits.")]),
    ]
    for x, title, sub, accent, rows in cards:
        panel(s, x, top, 5.92, 4.52, fill=PANEL)
        rect(s, x, top, 5.92, 0.05, fill=accent)
        tf = tb(s, x + 0.28, top + 0.20, 5.4, 0.3)
        para(tf, title, size=11.5, color=accent, bold=True, space_after=0)
        tf = tb(s, x + 0.28, top + 0.48, 5.4, 0.3)
        para(tf, sub, size=11, color=INK, italic=True, space_after=0)
        y = top + 0.82
        for i, (lab, body) in enumerate(rows):
            tf = tb(s, x + 0.28, y, 5.4, 0.24)
            para(tf, lab.upper(), size=8.5, color=accent, bold=True,
                 space_after=0)
            lines = max(1, (len(body) + 79) // 80)
            tf = tb(s, x + 0.28, y + 0.21, 5.4, 0.18 * lines + 0.06)
            para(tf, body, size=9, color=INK, space_after=0, line=1.15)
            y += 0.21 + 0.165 * lines + 0.13

    panel(s, L, 6.38, CW, 0.50, fill=CREAM)
    tf = tb(s, L + 0.28, 6.44, CW - 0.56, 0.42)
    para(tf, [("The anti-pattern, named. ", {"bold": True, "color": SIGNAL}),
              ("Do not run the creator programme as a “post about a tool” "
               "programme. Thirty posts about Kane CLI will all die, they "
               "will all sound the same, and they will spend the segment’s "
               "patience. Thirty repos with a committed test will each keep "
               "working for months — and every future clone of one is a "
               "demo.", {})],
         size=10.5, color=INK, space_after=0, line=1.18)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 20 -- the 30-day timeline
# --------------------------------------------------------------------------
def slide_timeline(prs, n):
    s, top = new_slide(prs, "question 2  ·  part C §C6", "The first 30 days",
                       "Weeks 1–2 build the machine, not the posts. Weeks 3–4 "
                       "put it in front of people.")
    phases = [
        (L, "DAYS 1–14", "build the machine, not the posts", NAVY, [
            ("1–2", "The --ref fix in the AGENTS.md install path",
             "BLOCKING — nothing below is measurable without it"),
            ("1–3", "The skill-install fix — one line of code",
             "closes the largest silent leak in the funnel"),
            ("2–4", "The landing page and the one command",
             "testmuai.com/kane-cli/start"),
            ("3–6", "The demo repo — storefront, _test.md, badge",
             "the working piece I already built"),
            ("5–8", "The starter template repo for creators",
             "the official skills repo is a 1-star placeholder today"),
            ("7–10", "Recruit the 15 ambassadors", ""),
            ("8–12", "The five samples drafted and human-reviewed",
             "every quoted line re-read against the live thread"),
            ("12–14", "First creator cohort — 25 enrolled, --ref codes",
             "handed out on day 12"),
        ]),
        (L + 4.12, "DAYS 15–30", "the first posts, and the first loop",
         SIGNAL, [
            ("15", "The blog post — from my own account, as me", ""),
            ("16", "The X thread", ""),
            ("17", "Reddit: the two replies, posted as replies in the live "
             "threads", "never as new posts"),
            ("18", "The Reddit post to r/SideProject — the QA thread", ""),
            ("19", "Show HN — the demo repo, with the test and the recording "
             "in the repo", ""),
            ("20–24", "The creators ship; I reproduce each repo and confirm "
             "the test fails when it should", ""),
            ("25", "The first showcase — three repos", ""),
            ("26–30", "The first review against the seven metrics", "kill "
             "what is not working at day 30, not day 60"),
        ]),
        (L + 8.24, "DAYS 31–90", "the outline", STEEL, [
            ("Month 2", "The creator programme goes to 100; the second "
             "showcase; a 6-minute video of the run with a --ref per video",
             "office hours in the Discord, run by an ambassador, not by me"),
            ("Months 2–3", "The team playbook aimed at segment B: the skills "
             "repo as the entry point, the GitHub Action, the “Tested” PR "
             "section", "by day 90, a solo builder who adopted is the reason "
             "a team tries"),
            ("Month 3", "The ambassador cohort becomes a customer council; "
             "the first creators ship their second project", "that is the "
             "retention test"),
        ]),
    ]
    for x, days, sub, accent, items in phases:
        panel(s, x, top, 3.86, 4.30, fill=PANEL)
        rect(s, x, top, 3.86, 0.05, fill=accent)
        tf = tb(s, x + 0.26, top + 0.18, 3.35, 0.26)
        para(tf, days, size=11, color=accent, bold=True, space_after=0)
        tf = tb(s, x + 0.26, top + 0.44, 3.35, 0.26)
        para(tf, sub, size=10, color=INK, italic=True, space_after=0)
        y = top + 0.80
        for day, body, subnote in items:
            tf = tb(s, x + 0.26, y, 0.68, 0.24)
            para(tf, day, size=8, color=accent, bold=True, space_after=0)
            lines = max(1, (len(body) + 49) // 50)
            tf = tb(s, x + 0.94, y - 0.01, 2.66, 0.18 * lines + 0.05)
            para(tf, body, size=8.5, color=INK, space_after=0, line=1.12)
            h = 0.185 * lines
            if subnote:
                nl = max(1, (len(subnote) + 56) // 57)
                tf = tb(s, x + 0.94, y - 0.01 + 0.185 * lines, 2.66,
                        0.16 * nl + 0.05)
                para(tf, subnote, size=8, color=FAINT, italic=True,
                     space_after=0, line=1.1)
                h += 0.16 * nl
            y += h + 0.10

    panel(s, L, 6.22, CW, 0.62, fill=CREAM)
    tf = tb(s, L + 0.28, 6.34, CW - 0.56, 0.44)
    para(tf, [("Day 1 is not a post. ", {"bold": True, "color": SIGNAL}),
              ("It is the --ref fix. If the campaign launches without "
               "attribution on the AGENTS.md path, every install that arrives "
               "through Cursor, Copilot or Kiro is invisible to the funnel — "
               "and the whole 30-day plan is unmeasurable.", {})],
         size=10.5, color=INK, space_after=0, line=1.18)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 21 -- the seven metrics
# --------------------------------------------------------------------------
METRICS = [
    ("Qualified reach", "Views from the target segment, not impressions",
     "25,000", "UTM on every link plus the --ref per post; Reddit/HN referrer "
     "breakdown. Where a tracker is not allowed, the --ref in the command is "
     "the measurement."),
    ("Click to install", "Share of tracked link clicks that end in an "
     "install, by source", "30% overall\n≥40% for creator-* and amb-*",
     "Landing-page click → install, per --ref."),
    ("Try rate", "Installs that reach a first test run", "70%",
     "A first run_end within 7 days of the install, keyed on the --ref."),
    ("Agent share", "Share of first runs started by a coding agent", "95%",
     "KANE_CLI_USER_AGENT on the first run. A sanity metric, not a growth "
     "metric: below 80% and the rule file is not being read."),
    ("Adoption rate", "Activated users meeting the adoption definition within "
     "30 days", "25%",
     "Three conditions checked in the repo: a committed _test.md, a CI run "
     "that has gone red for a real reason, and a second passing run."),
    ("Organic mentions", "Unprompted Kane CLI mentions on X and Reddit, per "
     "week", "15 / week\nby week 8",
     "A daily sweep of the named subreddits and X search. Unprompted only — "
     "a mention inside a thread replying to our own post does not count."),
    ("Referred installs", "Installs that came from another user’s link, repo "
     "or post", "120 of 300\n(40%)",
     "--ref codes, split amb-* (40) / creator-* (60) / post (20)."),
]


def slide_metrics(prs, n):
    s, top = new_slide(prs, "question 2  ·  part C §C7",
                       "The seven metrics, and how each one is tracked",
                       "Not a dashboard of vanity numbers. Every one of these "
                       "is keyed on something the product already emits or on "
                       "the --ref code.")
    widths = [2.10, 3.45, 2.05, 4.50]
    tbl = make_table(s, L, top + 0.04, CW, 3.70, 8, 4, widths, row_h=0.46)
    for c, h in enumerate(["Metric", "What it measures", "30-day target",
                           "How it is tracked"]):
        cell(tbl, 0, c, h, size=9, color=WHITE, bold=True, fill=NAVY)
    for r, (m, what, target, how) in enumerate(METRICS):
        band = WHITE if r % 2 == 0 else PANEL
        cell(tbl, r + 1, 0, m, size=9.5, bold=True, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.09, line=1.1)
        cell(tbl, r + 1, 1, what, size=9, color=SLATE, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.09, line=1.12)
        cell(tbl, r + 1, 2, target, size=10, bold=True, color=SIGNAL, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.09, line=1.15)
        cell(tbl, r + 1, 3, how, size=8.5, color=INK, fill=band,
             anchor=MSO_ANCHOR.TOP, pad=0.09, line=1.12)

    panel(s, L, 5.92, CW, 0.94, fill=PANEL)
    tf = tb(s, L + 0.30, 6.06, CW - 0.60, 0.7)
    para(tf, [("The two I would actually be judged on. ", {"bold": True}),
              ("Try rate (70%) and adoption rate (25%) — because reach and "
               "clicks are inputs the team controls, and try rate and "
               "adoption are the only two that tell you whether the "
               "product kept them. The adoption definition is deliberately "
               "checked in the repo, not in a dashboard: a committed "
               "_test.md, a CI run that has gone red for a real reason, and "
               "a second passing run. If those three are there, they depend "
               "on the tool.", {})],
         size=11, color=INK, space_after=0, line=1.18)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 22 -- the four pieces of copy
# --------------------------------------------------------------------------
def slide_samples(prs, n):
    s, top = new_slide(prs, "question 2  ·  part C", "The four pieces of copy",
                       "A blog post, an X thread, a Reddit post, and two "
                       "replies to real threads. All held as drafts.")
    items = [
        (L, "1", "THE BLOG POST", "795 words",
         "“My coding agent said the checkout worked. It hadn't. So I made it "
         "open the app.”",
         "The hook is a failure I caused, not a feature I found. The honest "
         "bit is the part I keep coming back to: I am not a bad engineer. The "
         "code was fine. What was missing was an instrument.", NAVY),
        (L + 3.04, "2", "THE X THREAD", "6 posts",
         "“My agent said the checkout worked. It hadn't. Nobody had actually "
         "clicked ‘Place order’.”",
         "Post 2 is the one that earns the thread: the gap was not the code, "
         "it was that the agent’s report was the only source of truth about "
         "whether the app worked.", NAVY),
        (L + 6.08, "3", "THE REDDIT POST", "r/SideProject",
         "“Show r/SideProject: I made my coding agent actually open the app "
         "before it could tell me it was done”",
         "It answers the QA thread that was already floating around that "
         "subreddit — 179 comments of people looking for exactly this. The "
         "first line is a full disclosure.", SIGNAL),
        (L + 9.12, "4", "THE TWO REPLIES", "r/ClaudeCode",
         "“How do you know Claude Code actually fixed the bug instead of "
         "just making the test pass?”",
         "“Making the test pass” and “actually fixed” are different claims, "
         "and only one of them can be checked by reading a test result. "
         "Answers a real thread, with a real run as the example.", SIGNAL),
    ]
    for x, num, title, meta, quote, body, accent in items:
        panel(s, x, top, 2.86, 3.66, fill=PANEL)
        rect(s, x, top, 2.86, 0.05, fill=accent)
        tf = tb(s, x + 0.24, top + 0.20, 2.4, 0.26)
        para(tf, title, size=9.5, color=accent, bold=True, space_after=0)
        tf = tb(s, x + 0.24, top + 0.46, 2.4, 0.26)
        para(tf, meta, size=10.5, color=INK, bold=True, space_after=0)
        tf = tb(s, x + 0.24, top + 0.82, 2.4, 1.1)
        para(tf, quote, size=11, color=INK, italic=True, space_after=0,
             line=1.18)
        line_h(s, x + 0.24, top + 2.06, 2.4)
        tf = tb(s, x + 0.24, top + 2.20, 2.4, 1.3)
        para(tf, body, size=9.5, color=SLATE, space_after=0, line=1.16)

    panel(s, L, 5.98, CW, 0.88, fill=CREAM)
    tf = tb(s, L + 0.30, 6.12, CW - 0.60, 0.64)
    para(tf, [("These are drafts, and they are drafts that say who I am. ",
               {"bold": True, "color": SIGNAL}),
              ("The brief allows drafts, and if any of them go out they go "
               "out as me and not on behalf of TestMu AI — a post from a job "
               "applicant about their prospective employer’s product, "
               "without saying so, is the fastest way to lose the segment "
               "this plan targets. One caveat I want on the record: I could "
               "not read Reddit in full from my environment, so both replies "
               "need a human re-read against the live thread before they "
               "go out. Everything else was read in full.", {})],
         size=10.5, color=INK, space_after=0, line=1.18)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 23 -- the working piece
# --------------------------------------------------------------------------
def slide_demo(prs, n):
    s, top = new_slide(prs, "question 2  ·  the working piece",
                       "The demo I ran myself",
                       "A small storefront, a coding agent, and one "
                       "instruction: click through the whole flow and tell me "
                       "the order id.")
    panel(s, L, top, 7.42, 2.46, fill=PANEL)
    tf = tb(s, L + 0.28, top + 0.18, 6.9, 0.28)
    para(tf, "WHAT IT IS", size=9, color=FAINT, bold=True, space_after=0)
    tf = tb(s, L + 0.28, top + 0.46, 6.9, 0.8)
    para(tf, [("demo/aurora-shop/index.html", {"font": MONO, "size": 9.5,
                                              "color": NAVY, "bold": True}),
              ("  — a storefront I wrote, with no network dependencies, "
               "served on 127.0.0.1:8787. Two tools are set up for it: a "
               "Cursor rule (", {}),
              (".cursor/rules/kane-cli.mdc", {"font": MONO, "size": 9.5,
                                              "color": NAVY}),
              (", 21,427 bytes) and the Claude Code skill (a 39,735-byte "
               "SKILL.md, 24 reference documents, 2 preflight scripts — its "
               "ready check ran green across all ten sections before any "
               "command).", {})],
         size=10.5, color=INK, space_after=0, line=1.18)
    tf = tb(s, L + 0.28, top + 1.42, 6.9, 0.28)
    para(tf, "THE COMMAND", size=9, color=FAINT, bold=True, space_after=0)
    rect(s, L + 0.28, top + 1.68, 6.9, 0.66, fill=WHITE)
    tf = tb(s, L + 0.42, top + 1.76, 6.7, 0.56)
    para(tf, "KANE_CLI_USER_AGENT=cursor kane-cli run “Go to "
             "http://127.0.0.1:8787/ and add the Alpine Lamp to the cart, "
             "then go to checkout, enter email sam@example.com and address 1 "
             "Harbour Road Bristol, place the order, and confirm the order "
             "id and the total charged” --agent --name aurora-checkout "
             "--max-steps 12",
         size=7.5, color=NAVY, font=MONO, space_after=0, line=1.16)

    x2 = L + 7.74
    tf = tb(s, x2, top, 4.36, 0.28)
    para(tf, "WHAT CAME BACK", size=9, color=FAINT, bold=True, space_after=0)
    facts = [("verdict", "passed", GREEN), ("result_code", "100", INK),
             ("reason_code", "success.complete", INK),
             ("one-liner", "placed an Alpine Lamp order on the store site",
              INK),
             ("duration", "94.3 s", INK),
             ("read off the page", "order id AUR-8312, total confirmed", GREEN),
             ("exit code", "0", INK),
             ("credits", "25.83 reported · 29.33 charged", RED),
             ("left behind", "a committed Playwright test with live "
              "assertions", INK)]
    y = top + 0.32
    for lab, val, col in facts:
        tf = tb(s, x2, y, 1.35, 0.24)
        para(tf, lab, size=9, color=FAINT, space_after=0)
        tf = tb(s, x2 + 1.38, y, 2.98, 0.34)
        para(tf, val, size=9.5, color=col, bold=(col != INK), space_after=0,
             line=1.12)
        y += 0.315

    panel(s, L, 4.62, 7.42, 1.10, fill=MINT)
    tf = tb(s, L + 0.28, 4.76, 6.9, 0.85)
    para(tf, [("Why it is worth watching. ", {"bold": True, "color": GREEN}),
              ("The agent did not report that it had placed an order. It "
               "placed an order and then read the order id and the total "
               "charged back off the page — and the assertion it left behind "
               "is a live regex, /AUR-\d+/, not a screenshot. That is the "
               "difference between a demo and a test, and it is the same "
               "judge-versus-coder point from the message slide.", {})],
         size=10.5, color=INK, space_after=0, line=1.18)

    panel(s, L + 7.74, 4.62, 4.36, 1.10, fill=CREAM)
    tf = tb(s, L + 8.02, 4.76, 3.85, 0.3)
    para(tf, "PLAY  ·  evidence/recordings/cursor-aurora-run.mp4", size=9,
         color=SIGNAL, bold=True, font=MONO, space_after=0)
    tf = tb(s, L + 8.02, 5.06, 3.85, 0.6)
    para(tf, "157 seconds — a faithful replay of the CLI’s own event stream "
             "at its true pace. Every line carries the timestamp it was "
             "produced at. It is not a screen grab of a live TTY.",
         size=9.5, color=INK, space_after=0, line=1.16)

    panel(s, L, 5.90, CW, 0.94, fill=PANEL)
    tf = tb(s, L + 0.30, 6.04, CW - 0.60, 0.7)
    para(tf, [("What I left behind, and the one defect I found doing it. ",
               {"bold": True}),
              ("The committed _test.md is a 305-byte stub — and the tool’s "
               "own log says it is 15,523 bytes. The assertions live in the "
               "generated Playwright file, which is in the folder as "
               "evidence/cursor-run/aurora-checkout_test.py. A reviewer who "
               "opens the committed file sees a sentence, not a test. This is "
               "the same class of defect Question 1 found independently on a "
               "different flow — the saved test is a recipe, not a tripwire.",
               {})],
         size=10.5, color=INK, space_after=0, line=1.18)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 24 -- the uncomfortable part
# --------------------------------------------------------------------------
def slide_uncomfortable(prs, n):
    s, top = new_slide(prs, "honesty", "The things I found that I would "
                       "rather say out loud",
                       "I read the issue tracker and the benchmark, and I "
                       "would rather raise these than have you find them.")
    issues = [
        ("#239", "Assert marked passed although Kane’s stored value and "
         "summary contradict it",
         "A confirmation screen showing “You pay 0.5 ETH” was judged equal "
         "to “You pay 0.05 ETH” — because both parsed to 0.",
         "OPEN"),
        ("#250", "testmd: heading-only step is never executed, yet run "
         "reports passed (0 skipped)",
         "A step that never ran is reported as a pass. The run reports zero "
         "skipped and a green verdict.",
         "OPEN"),
        ("#247", "Evidence pack HAR has no request or response bodies, but "
         "keeps bearer tokens in headers",
         "The bodies are missing and the credentials are not. This one "
         "constrains the plan rather than the product.",
         "OPEN"),
    ]
    x = L
    for num, title, body, status in issues:
        panel(s, x, top, 3.86, 2.62, fill=ROSE)
        rect(s, x, top, 3.86, 0.05, fill=RED)
        tf = tb(s, x + 0.26, top + 0.20, 2.0, 0.36)
        para(tf, num, size=19, color=RED, bold=True, space_after=0)
        tag(s, x + 3.86 - 0.92, top + 0.26, 0.66, 0.24, status,
            fill=RGBColor(0xF0, 0xD5, 0xD3), color=RED, size=8)
        tf = tb(s, x + 0.26, top + 0.66, 3.34, 0.8)
        para(tf, title, size=10.5, color=INK, bold=True, space_after=0,
             line=1.15)
        tf = tb(s, x + 0.26, top + 1.46, 3.34, 1.0)
        para(tf, body, size=10, color=SLATE, space_after=0, line=1.18)
        x += 4.12

    panel(s, L, 4.66, 7.42, 2.18, fill=CREAM)
    tf = tb(s, L + 0.30, 4.82, 6.85, 1.9)
    para(tf, "Two of the three are false passes — so the plan does not claim "
             "“Kane CLI never gives a false pass.”",
         size=12, color=SIGNAL, bold=True, space_after=7, line=1.14)
    para(tf, "TestMu’s own bench puts it at 0.8%, not zero. The auditable "
             "claim is the one I would make instead: one verdict in 125 is "
             "wrong — here is the benchmark, here are the two open bugs, here "
             "is how to file one. A claim of zero is falsifiable in an "
             "afternoon, and a builder who finds the counterexample stops "
             "believing the 0.8%.",
         size=10.5, color=INK, space_after=7, line=1.18)
    para(tf, [("And #247 constrains the plan: ", {"bold": True}),
              ("the “attach the evidence pack to your pull request” story "
               "should not ship until the HAR keeps bearer tokens out of "
               "headers. The sharing story is the referral story, and it "
               "cannot be built on a file that leaks credentials.", {})],
         size=10.5, color=INK, space_after=0, line=1.18)

    panel(s, L + 7.74, 4.66, 4.36, 2.18, fill=PANEL)
    tf = tb(s, L + 8.02, 4.82, 3.85, 0.3)
    para(tf, "AND TWO THINGS THAT ARE NOT INDEPENDENT", size=9, color=NAVY,
         bold=True, space_after=0)
    tf = tb(s, L + 8.02, 5.14, 3.85, 1.6)
    para(tf, [("The Verification Bench is first-party. ",
               {"bold": True}),
              ("The 0.8% against 16.8% is TestMu AI’s own benchmark of its "
               "own product against other agents. It is published, it is the "
               "best numbers I have, and it is not independent.", {})],
         size=10, color=INK, space_after=7, line=1.16)
    para(tf, [("The npm counts are a floor, not a census. ",
               {"bold": True}),
              ("There are two skill routes and one of them never touches npm. "
               "133 counts only the npx route. The CLI (4,726) and kane-setup "
               "(57) are true counts.", {})],
         size=10, color=INK, space_after=0, line=1.16)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 25 -- what I would need from you
# --------------------------------------------------------------------------
def slide_ask(prs, n):
    s, top = new_slide(prs, "the ask", "What I would need from you",
                       "Three things. Two of them are one line each, and "
                       "one of those two is blocking.")
    asks = [
        ("1", "A --ref on every install path", "ONE LINE  ·  BLOCKING",
         "Add the ref code to the AGENTS.md install path and to the skill’s "
         "install script. Today only `npx -y @testmuai/kane-setup --ref "
         "<code>` carries attribution — the route with 57 downloads a week, "
         "against 4,726 for the CLI.",
         "Without it, every install that arrives through Cursor, Copilot or "
         "Kiro is invisible, and the whole campaign is unmeasurable.", RED),
        ("2", "Installing the CLI installs the skill", "ONE LINE",
         "`npm i -g @testmuai/kane-cli` should print — or perform — "
         "`kane-cli install skill`. Today it does neither, so a developer who "
         "installs the product the documented way gets a working tool and an "
         "agent that has never heard of it.",
         "Fixes the largest silent leak in the funnel, and closes the gap "
         "between 4,726 CLI downloads a week and a skill 133 people a week "
         "install by hand.", RED),
        ("3", "A real `kane-cli doctor` for humans", "A PORT, NOT A FEATURE",
         "List doctor in --help, make it run on desktop and on Windows, and "
         "give it the contents of the agent skill’s ready check: signed in, "
         "credits, Chrome, target reachable, skill installed for the host I "
         "am actually using. Exit 0 if ready, 1 if not.",
         "The logic already exists and it is excellent. It is hidden inside "
         "the skill, so the humans who need it never see it — while the CLI "
         "has a command named doctor that answers a mobile question to a "
         "Windows desktop user.", NAVY),
    ]
    x = L
    for num, title, meta, body, why, accent in asks:
        panel(s, x, top, 3.86, 3.90, fill=PANEL)
        rect(s, x, top, 3.86, 0.05, fill=accent)
        tf = tb(s, x + 0.26, top + 0.22, 0.5, 0.4)
        para(tf, num, size=22, color=accent, bold=True, space_after=0)
        tf = tb(s, x + 0.72, top + 0.24, 2.9, 0.3)
        para(tf, meta, size=8.5, color=accent, bold=True, space_after=0)
        tf = tb(s, x + 0.26, top + 0.72, 3.34, 0.6)
        para(tf, title, size=13, color=INK, bold=True, space_after=0, line=1.12)
        tf = tb(s, x + 0.26, top + 1.36, 3.34, 1.3)
        para(tf, body, size=10, color=SLATE, space_after=0, line=1.18)
        line_h(s, x + 0.26, top + 2.86, 3.34)
        tf = tb(s, x + 0.26, top + 3.00, 3.34, 0.8)
        para(tf, why, size=9.5, color=accent, space_after=0, line=1.16)
        x += 4.12

    panel(s, L, 6.02, CW, 0.84, fill=CREAM)
    tf = tb(s, L + 0.30, 6.16, CW - 0.60, 0.6)
    para(tf, [("What I would start on day one, if it were mine to decide: ",
               {"bold": True, "color": SIGNAL}),
              ("the --ref fix and the doctor port, in that order. They are "
               "the cheapest items on either answer, they are one line and "
               "one port, and between them they make the funnel measurable "
               "and the human path survivable. Everything else in this deck "
               "depends on those two.", {})],
         size=11, color=INK, space_after=0, line=1.18)
    footer(s, n)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# slide 26 -- close
# --------------------------------------------------------------------------
def slide_close(prs, n):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, SLIDE_W, SLIDE_H, fill=NAVY)
    rect(s, 0, 0, SLIDE_W, 0.10, fill=SIGNAL)

    tf = tb(s, L, 0.72, CW, 0.28)
    para(tf, "IN ONE SENTENCE", size=10.5, color=RGBColor(0xA9, 0xC2, 0xD6),
         bold=True, space_after=0)
    tf = tb(s, L, 1.06, 11.2, 1.2)
    para(tf, "Kane CLI already knows whether a run failed because the app is "
             "broken, the objective was wrong, the credits ran out, or the "
             "platform’s screenshot step timed out — and nothing is built on "
             "top of that.",
         size=22, color=WHITE, bold=True, space_after=0, line=1.18)
    tf = tb(s, L, 2.40, 11.2, 0.5)
    para(tf, "So the ask is smaller than it looks: a funnel built on the "
             "reason_code you already emit, a doctor humans can find, and a "
             "price that matches the invoice.",
         size=14, color=RGBColor(0xC9, 0xDA, 0xE7), space_after=0, line=1.2)

    line_h(s, L, 3.24, CW, color=RGBColor(0x3C, 0x5A, 0x76))

    tf = tb(s, L, 3.52, 5.6, 0.3)
    para(tf, "THE ONE NUMBER I WOULD ASK THE TEAM TO WATCH", size=9.5,
         color=RGBColor(0xA9, 0xC2, 0xD6), bold=True, space_after=0)
    tf = tb(s, L, 3.82, 5.6, 0.8)
    para(tf, "FRSR", size=44, color=WHITE, bold=True, space_after=0, line=1.0)
    tf = tb(s, L, 4.56, 5.6, 1.2)
    para(tf, "First-run success rate — the share of first runs that end in a "
             "real verdict rather than an error. Measurable today, from a "
             "field the CLI already emits. Target: 70% in 90 days.",
         size=12, color=RGBColor(0xC9, 0xDA, 0xE7), space_after=0, line=1.2)

    x2 = L + 6.30
    tf = tb(s, x2, 3.52, 5.8, 0.3)
    para(tf, "WHERE EVERYTHING IS", size=9.5,
         color=RGBColor(0xA9, 0xC2, 0xD6), bold=True, space_after=0)
    paths = [
        ("question-1/",
         "q1-activation-plan.md · README.md · 3 recordings · raw NDJSON · 15 "
         "measurement scripts"),
        ("question-2/",
         "q2-audience.md · q2-plug-in.md · q2-action-plan.md · q2-samples.md "
         "· README.md · demo/ · the 157 s recording"),
    ]
    y = 3.86
    for pth, desc in paths:
        rect(s, x2, y + 0.02, 0.035, 0.72, fill=SIGNAL)
        tf = tb(s, x2 + 0.20, y, 5.6, 0.28)
        para(tf, pth, size=11.5, color=WHITE, bold=True, font=MONO,
             space_after=0)
        tf = tb(s, x2 + 0.20, y + 0.28, 5.6, 0.6)
        para(tf, desc, size=10, color=RGBColor(0xA9, 0xC2, 0xD6), space_after=0,
             line=1.18)
        y += 0.92

    panel(s, L, 5.98, CW, 0.86, fill=RGBColor(0x2E, 0x50, 0x70))
    tf = tb(s, L + 0.30, 6.12, CW - 0.60, 0.62)
    para(tf, [("And what I would want you to hold me to: ",
               {"bold": True, "color": WHITE}),
              ("the benchmark I quoted is first-party, the npm counts are a "
               "floor rather than a census, the Reddit replies need a human "
               "re-read before they go out, the copy is drafts, and the "
               "order id is from one run. Every number in here has a file "
               "behind it — please check them.", {})],
         size=11, color=RGBColor(0xC9, 0xDA, 0xE7), space_after=0, line=1.18)
    note(s, """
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
""")
    return s


# --------------------------------------------------------------------------
# assemble
# --------------------------------------------------------------------------
def build():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)

    slides = []

    s = slide_title(prs, 1)
    slides.append((1, "Title — Kane CLI: activation, adoption, and the "
                  "campaign that follows", s))

    s = slide_brief(prs, 2)
    slides.append((2, "The brief, in one slide", s))

    s = slide_tour(prs, 3)
    slides.append((3, "The running order — how to follow this demo", s))

    s = slide_divider(prs, "QUESTION 1  ·  ACTIVATION",
                      "Where people get stuck on Kane CLI",
                      "The funnel, the journey map, the learning curve, my "
                      "own timed numbers, and the five changes I would make "
                      "first.",
                      ["9 funnel stages", "12 journeys", "5 changes",
                       "1 number to watch"],
                      """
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
""")
    slides.append((4, "Divider — Question 1: activation", s))

    s = slide_funnel(prs, 5)
    slides.append((5, "The funnel — nine stages, the event for each, and the "
                  "biggest drop", s))

    s = slide_journeys(prs, 6)
    slides.append((6, "The journey map — twelve journeys, where each breaks",
                  s))

    s = slide_ranking(prs, 7)
    slides.append((7, "The three journeys to fix first", s))

    s = slide_learning(prs, 8)
    slides.append((8, "The learning curve — three gaps and a four-stage path",
                  s))

    s = slide_human(prs, 9)
    slides.append((9, "One human journey, timed — 75.9 seconds", s))

    s = slide_agent(prs, 10)
    slides.append((10, "One agent journey, timed — 35 days", s))

    s = slide_price(prs, 11)
    slides.append((11, "The price on the screen is not the price on the "
                  "invoice", s))

    s = slide_changes(prs, 12)
    slides.append((12, "The top five changes — stage, metric, test", s))

    s = slide_definitions(prs, 13)
    slides.append((13, "Activated, proficient, and the one number: FRSR", s))

    s = slide_divider(prs, "QUESTION 2  ·  GO TO MARKET",
                      "Who to go after, and what to say",
                      "The audience, where Kane CLI plugs in, the message, "
                      "the two programmes, the first 30 days — and a demo I "
                      "ran myself.",
                      ["4 segments", "the install surface", "2 programmes",
                       "30 days", "7 metrics"],
                      """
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
""", accent=SIGNAL)
    slides.append((14, "Divider — Question 2: go to market", s))

    s = slide_audience(prs, 15)
    slides.append((15, "Who I would go after first — solo builders", s))

    s = slide_plugin(prs, 16)
    slides.append((16, "Where Kane CLI plugs into the workflow", s))

    s = slide_surface(prs, 17)
    slides.append((17, "The install surface, audited — 4,726 / 133 / 57", s))

    s = slide_message(prs, 18)
    slides.append((18, "The message — one line, one proof, four refusals",
                  s))

    s = slide_programmes(prs, 19)
    slides.append((19, "Two programmes — ambassador and creator", s))

    s = slide_timeline(prs, 20)
    slides.append((20, "The first 30 days", s))

    s = slide_metrics(prs, 21)
    slides.append((21, "The seven metrics, and how each one is tracked", s))

    s = slide_samples(prs, 22)
    slides.append((22, "The four pieces of copy — all drafts", s))

    s = slide_demo(prs, 23)
    slides.append((23, "The demo I ran myself — passed, 94.3 s, AUR-8312",
                  s))

    s = slide_uncomfortable(prs, 24)
    slides.append((24, "The things I found that I would rather say out loud",
                  s))

    s = slide_ask(prs, 25)
    slides.append((25, "What I would need from you — three things", s))

    s = slide_close(prs, 26)
    slides.append((26, "Close — FRSR, and where everything is", s))

    prs.save(OUT)

    lines = ["# Speaker notes — Kane CLI demo deck",
             "",
             "The same text is in the PowerPoint's Notes pane for every slide. "
             "Use whichever you prefer while recording.",
             "",
             "Deck: `Kane-CLI-Activation-Adoption-Demo-Deck.pptx`  ·  26 "
             "slides  ·  roughly 25 minutes with the recordings played in "
             "full.",
             "",
             "All paths below are relative to the repository root -- on my machine that is `F:\Testmu\submission\`.",
             "",
             "**How to record:** open the deck in PowerPoint, press "
             "`Alt+F5` for Presenter View (the notes appear on your screen "
             "only, the slides on the projector), and press the Windows key "
             "+ `P` twice to start a screen recording of the second display. "
             "Advance with the arrow keys or `Space`. When a slide says "
             "`NOW PLAY`, switch to your file manager, open the recording it "
             "names, and press play -- then switch back.",
             "",
             "**The three recordings to play:**",
             "",
             "| Slide | File | Length |",
             "|---|---|---|",
             "| 9 | `question-1/evidence/recordings/"
             "human-first-run.mp4` | 75 s |",
             "| 10 | `question-1/evidence/recordings/"
             "agent-ready-check.mp4` | 8 s |",
             "| 10 | `question-1/evidence/recordings/"
             "agent-first-run.mp4` | 83 s |",
             "| 23 | `question-2/evidence/recordings/"
             "cursor-aurora-run.mp4` | 157 s |",
             "",
             "---",
             ""]
    for num, title, sl in slides:
        txt = sl.notes_slide.notes_text_frame.text.strip()
        lines.append("## Slide %d — %s" % (num, title))
        lines.append("")
        lines.append(txt)
        lines.append("")
    with open(NOTES, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("wrote", OUT)
    print("slides:", len(prs.slides.__iter__.__self__._sldIdLst))
    print("wrote", NOTES)


if __name__ == "__main__":
    build()
