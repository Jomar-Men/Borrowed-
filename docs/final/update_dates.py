"""Makes the deck date-neutral, refreshes Instagram numbers (to Dec 8), and removes the
'Honest part' slide. Edits the deck in place. Usage: python3 update_dates.py deck.pptx notes.json"""
import json, re, sys
from pptx import Presentation
path, notes_path = sys.argv[1], sys.argv[2]
prs = Presentation(path); notes = json.load(open(notes_path))
slides = list(prs.slides)

def swap(slide, old, new):
    for sh in slide.shapes:
        frames = [sh.text_frame] if sh.has_text_frame else ([c.text_frame for r in sh.table.rows for c in r.cells] if sh.has_table else [])
        for tf in frames:
            for p in tf.paragraphs:
                full = ''.join(r.text for r in p.runs)
                if old in full and p.runs:
                    for r in p.runs:
                        if old in r.text: r.text = r.text.replace(old, new); return
                    p.runs[0].text = full.replace(old, new)
                    for r in p.runs[1:]: r._r.getparent().remove(r._r)
                    return
    raise SystemExit(f"not found: {old}")

swap(slides[0], "DECEMBER 3, 2026", "DECEMBER 2026")
swap(slides[8], "New this week: the Chrome Hearts film", "Also on the homepage: the Chrome Hearts film")
swap(slides[11], "NEW THIS WEEK", "NEW ON THE SITE")
swap(slides[12], "the fix for the reach problem Sagar will show you.", "without depending on Instagram’s algorithm.")
swap(slides[16], "25", "30+")
swap(slides[17], "YESTERDAY’S FINALE DROP", "THE DECEMBER 2 FINALE DROP")
swap(slides[22], "23 views", "137 views")
swap(slides[22], "Missed: no audience to reach", "Missed: 114 of them came from one Reel")
swap(slides[22], "Airtable (Nov 12 – Dec 2), Instagram Insights and GA4 via Windsor.ai.", "Airtable and Instagram Insights to Dec 8, GA4 to Dec 2 (via Windsor.ai).")
for k, t in notes.items():
    if k != "19": slides[int(k) - 1].notes_slide.notes_text_frame.text = t

# remove "THE HONEST PART"
honest = slides[18]
assert any(sh.has_text_frame and sh.text_frame.text == "THE HONEST PART" for sh in honest.shapes)
lst = prs.slides._sldIdLst
el = [x for x in lst if prs.part.related_part(x.rId) is honest.part][0]
prs.part.drop_rel(el.rId); lst.remove(el)

for i, s in enumerate(prs.slides, 1):
    for sh in s.shapes:
        if sh.has_text_frame and re.fullmatch(r"\d\d", sh.text_frame.text.strip()) and sh.top > 6000000:
            sh.text_frame.paragraphs[0].runs[0].text = f"{i:02d}"
prs.save(path); print("slides:", len(prs.slides))
