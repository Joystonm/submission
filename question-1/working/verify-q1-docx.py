#!/usr/bin/env python
"""Read the generated DOCX back and report its structure, so the build is verified
rather than assumed. Prints headings, table shapes and a word count."""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from docx import Document

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "Q1-Activation-Plain-English.docx")

d = Document(PATH)

words = 0
print("=== HEADINGS ===")
for p in d.paragraphs:
    words += len(p.text.split())
    if p.style.name.startswith("Heading"):
        print(f"  [{p.style.name}] {p.text}")

for t in d.tables:
    for row in t.rows:
        for c in row.cells:
            words += len(c.text.split())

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

# Sanity: the key figures must be present.
alltext = "\n".join(p.text for p in d.paragraphs)
for t in d.tables:
    for row in t.rows:
        for c in row.cells:
            alltext += "\n" + c.text

print()
print("=== KEY FIGURES PRESENT? ===")
for needle in ["FRSR", "6 step-ins before the first verdict", "95 times", "43%", "198 bytes",
               "books.toscrape", "0.10.14", "9.41", "16.41", "preflight.sh"]:
    print(f"  {'OK ' if needle in alltext else 'MISSING'}  {needle}")
