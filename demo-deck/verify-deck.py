import os
from pptx import Presentation
from pptx.util import Emu

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Kane-CLI-Activation-Adoption-Demo-Deck.pptx")

prs = Presentation(OUT)
SW = prs.slide_width / 914400.0
SH = prs.slide_height / 914400.0
print("slide size: %.3f x %.3f in" % (SW, SH))
print("slides:", len(prs.slides))

problems = []
for i, s in enumerate(prs.slides, 1):
    # notes
    txt = s.notes_slide.notes_text_frame.text.strip() if s.has_notes_slide else ""
    if len(txt) < 60:
        problems.append("slide %d: notes too short (%d chars)" % (i, len(txt)))
    nshapes = len(s.shapes)
    ntext = 0
    nchars = 0
    for sh in s.shapes:
        if sh.has_text_frame:
            t = sh.text_frame.text
            if t.strip():
                ntext += 1
                nchars += len(t)
            # empty text frame check
            if not t.strip() and sh.shape_type is not None and sh.width and sh.width < Emu(1):
                pass
        try:
            l = sh.left / 914400.0
            t_ = sh.top / 914400.0
            w = sh.width / 914400.0
            h = sh.height / 914400.0
        except Exception:
            continue
        if l < -0.02 or t_ < -0.02:
            problems.append("slide %d: %s starts off-canvas at (%.2f, %.2f)" % (i, sh.shape_id, l, t_))
        if l + w > SW + 0.02:
            problems.append("slide %d: %s overflows right edge (%.2f > %.2f)" % (i, sh.shape_id, l + w, SW))
        if t_ + h > SH + 0.02:
            problems.append("slide %d: %s overflows bottom (%.2f > %.2f)" % (i, sh.shape_id, t_ + h, SH))
    print("%2d  shapes=%-4d text=%-4d chars=%-6d notes=%d" % (i, nshapes, ntext, nchars, len(txt)))

print()
if problems:
    print("PROBLEMS (%d):" % len(problems))
    for p in problems:
        print("  -", p)
else:
    print("no geometry / notes problems found")
