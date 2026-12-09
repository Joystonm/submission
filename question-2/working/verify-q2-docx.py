#!/usr/bin/env python
"""Read the generated DOCX back and report its structure, so the build is verified
rather than assumed. Prints headings, table shapes and a word count."""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from docx import Document

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "Q2-Marketing-Plan-Plain-English.docx")

d = Document(PATH)

words = 0
print("=== HEADINGS ===")
for p in d.paragraphs:
    words += len(p.text.split())
    if p.style.name.startswith("Heading"):
        print(f"  [{p.style.name}] {p.text}")

shapes = []
for t in d.tables:
    for row in t.rows:
        for c in row.cells:
            words += len(c.text.split())
    shapes.append((len(t.rows) - 1, len(t.columns)))

print()
print("=== TABLES ===")
for i, t in enumerate(d.tables):
    hdr = " | ".join(c.text[:28] for c in t.rows[0].cells)
    print(f"  {i+1}. {len(t.rows)-1} data rows x {len(t.columns)} cols  ::  {hdr[:100]}")

print()
print("total paragraphs:", len(d.paragraphs))
print("total tables    :", len(d.tables))
print("approx words    :", words)
print("file size       :", os.path.getsize(PATH), "bytes")

# Every table must be rectangular: a row with the wrong cell count means the
# header list and the rows drifted apart, which renders as a broken table.
print()
print("=== TABLE SHAPE CHECK ===")
bad = 0
for i, t in enumerate(d.tables):
    counts = {len(r.cells) for r in t.rows}
    if len(counts) != 1 or len(counts) == 0:
        bad += 1
        print(f"  BAD  table {i+1}: row cell counts = {sorted(counts)}")
    else:
        print(f"  ok   table {i+1}: {t.rows[0].cells.__len__()} cols x {len(t.rows)-1} rows")
print("  ragged tables:", bad)

alltext = "\n".join(p.text for p in d.paragraphs)
for t in d.tables:
    for row in t.rows:
        for c in row.cells:
            alltext += "\n" + c.text

print()
print("=== KEY FIGURES PRESENT? ===")
for needle in ["AUR-8312", "result_code", "94.3", "25.83", "29.33", "305", "15523", "795,109",
               "Ambassador", "Creator", "--ref", "179 comments", "0.8%", "16.8%",
               "Momentic", "Ghostship", "375,000", "625,000", "157",
               "disclosure", "kane-setup --ref",
               # the install-surface audit
               "4,726", "133", "57", "195", "130", "146 of the 195", "271 stars", "404 stars",
               "92 open issues", "0.10.6", "0.10.15", "#239", "#250", "#247",
               "far fewer credits", "no LLM cost", "$0.21", "twenty-four reference",
               "Product of the Day", "kane-cli install skill",
               # programmes
               "showcase", "inventory already exists", "recruitment list"]:
    print(f"  {'OK ' if needle in alltext else 'MISSING'}  {needle}")
