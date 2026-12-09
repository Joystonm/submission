# The demo deck

**This is not part of the answer.** It is the deck I present from if the brief's "45-minute video call" invitation comes, and it is included so that the call can be prepared from the same repository rather than from a folder on my laptop.

| File | What it is |
|---|---|
| `Kane-CLI-Activation-Adoption-Demo-Deck.pptx` | 26 slides, 16:9. Built with `python-pptx`. **Every slide carries speaker notes.** |
| `SPEAKER-NOTES.md` | The same notes, generated from the deck at build time. This is the script: it says what to say, and which file or recording to open on screen at that slide. |
| `build-deck.py` | The single source of truth for the deck. Edit here, never in the `.pptx`. |
| `verify-deck.py` | Reads the `.pptx` back and reports off-canvas shapes, overflowing text and any slide without notes. |
| `render-deck.py` | Drives PowerPoint over COM to export every slide to PNG, so the layout can be read rather than assumed. |

## The promise it makes, and why it is worth keeping

Every number on every slide has a file behind it, and every speaker note names the exact path to open on screen. All the paths in the notes are **relative to this repository's root** — `question-1/evidence/recordings/…`, `question-2/evidence/recordings/…` — so the deck and the answers cannot drift apart.

## Rebuilding it

```bash
python build-deck.py     # writes the .pptx and SPEAKER-NOTES.md
python verify-deck.py    # geometry + notes coverage
python render-deck.py    # PowerPoint COM -> _renders/slide-NN.png
```

`python-pptx` cannot see clipping or overflow, so the deck is only trusted after a render pass and someone reads the PNGs. Nine real layout defects — clipped table rows, panels overlapping the row above, text spilling out of its box — were found that way and not one of them would have been caught by reading the source. The renders are build intermediates and are not in this repository; re-run `render-deck.py` to get them back.

Requirements: `python-pptx`, and PowerPoint installed for the render step.

---

*Prepared for TestMu AI · GTM Engineer assignment · 8–9 December 2026.*
