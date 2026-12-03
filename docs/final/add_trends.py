"""Adds 3 slides (popular items, sizes, trends) after slide 20 of the final deck,
built from the 12 real Airtable reservations (setup test + blank row removed).
Usage: python3 add_trends.py source.pptx out.pptx"""
import copy, sys
from pptx import Presentation

src, out = sys.argv[1], sys.argv[2]
prs = Presentation(src)

def dup(prs, i):
    s = prs.slides[i]
    new = prs.slides.add_slide(s.slide_layout)
    bg = s._element.cSld.bg
    if bg is not None:
        new._element.cSld.insert(0, copy.deepcopy(bg))
    for shp in list(new.shapes):
        shp._element.getparent().remove(shp._element)
    for el in s.shapes._spTree.iterchildren():
        if el.tag.endswith('}nvGrpSpPr') or el.tag.endswith('}grpSpPr'):
            continue
        new.shapes._spTree.append(copy.deepcopy(el))
    return new

def move(prs, slide, to_index):
    lst = prs.slides._sldIdLst
    ids = list(lst)
    el = [x for x in ids if prs.part.related_part(x.rId) is slide.part][0]
    lst.remove(el); lst.insert(to_index, el)

def sh(slide, name):
    return [x for x in slide.shapes if x.name == name][0]

def runs(slide, name, *texts):
    tf = sh(slide, name).text_frame
    p = tf.paragraphs[0]; rs = p.runs
    for k, t in enumerate(texts):
        rs[k].text = t
    for r in rs[len(texts):]:
        r._r.getparent().remove(r._r)

def bars(slide, rows, maxv):
    # rows of (label, value) mapped onto the 4 bar rows of slide 19's layout
    spec = [("Text 3", "Shape 5", "Text 6"), ("Text 7", "Shape 9", "Text 10"),
            ("Text 11", "Shape 13", "Text 14"), ("Text 15", "Shape 17", "Text 18")]
    for (lab, fill, val), (l, v) in zip(spec, rows):
        runs(slide, lab, l); runs(slide, val, str(v))
        sh(slide, fill).width = int(2895600 * v / maxv)

def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text

# ---- A: popular items (bar layout of slide 19)
a = dup(prs, 18)
runs(a, "Text 0", "POPULAR ITEMS")
runs(a, "Text 1", "Tailoring and watches ", "lead the list.")
runs(a, "Text 2", "PRODUCT LINE, 12 RESERVATIONS")
bars(a, [("Suits & tailoring", 4), ("Watches", 3), ("Streetwear", 3), ("Gowns & dresses", 2)], 4)
runs(a, "Text 19", "TOP PIECES BY RENTAL PRICE")
runs(a, "Text 20", "Vacheron Overseas ", "$325")
runs(a, "Text 21", "Rolex GMT-Master II ", "$225")
runs(a, "Text 22", "Rolex Datejust 31 ", "$150")
notes(a, "LUIS · about 1:15\nNow let’s look at what people actually picked. By product line, suits and tailoring lead with four reservations: the After Hours Suit, the Stone Suit, the Onyx Pantsuit and the All-Black Edit. Watches and streetwear are tied at three each, and gowns and dresses have two. Every one of the twelve reservations was a different piece, so no single item is a runaway hit yet. But look at the right side. The most valuable rentals are all watches: the Vacheron Overseas at three twenty-five, the Rolex GMT-Master at two twenty-five, and the Datejust at one fifty. The priciest clothing rental is the Moto Leather jacket at ninety-five. Tailoring brings the volume; watches bring the value.")

# ---- B: sizes (4-stat layout of slide 20)
b = dup(prs, 19)
runs(b, "Text 0", "SIZES")
runs(b, "Text 1", "Sizes spread wide, ", "so we buy to reservations.")
runs(b, "Text 2", "M"); runs(b, "Text 3", "TOP SIZE: 2 OF 3 TOPS")
runs(b, "Text 4", "2"); runs(b, "Text 5", "SUIT JACKETS: 36S AND 38R")
runs(b, "Text 6", "6–14"); runs(b, "Text 7", "WOMEN’S SIZES RESERVED")
runs(b, "Text 8", "3"); runs(b, "Text 9", "ONE-SIZE WATCHES, NO FIT RISK")
notes(b, "LUIS · about 1:15\nSizes matter because clothing only works if it fits. Here’s what people reserved. For tops, medium came up twice and large once, so medium is our most-requested size. Men’s suit jackets ranged from a 36 short to a 38 regular, with trousers from 28 by 28 to 37 by 34. Women’s sizes ran all the way from 6 to 14. With only twelve reservations, almost every size appeared once, which is exactly why we buy to reservations instead of guessing. And watches are one size fits all, so three of our twelve reservations carry no fit risk at all. That’s another reason watches are a smart first buy.")

# ---- C: trends (bar layout of slide 19)
c = dup(prs, 18)
runs(c, "Text 0", "TRENDS")
runs(c, "Text 1", "January is the ", "first rush.")
runs(c, "Text 2", "WHEN THEY NEED IT, BY EVENT MONTH")
bars(c, [("January 2027", 7), ("February 2027", 3), ("March 2027", 1), ("April 2027", 1)], 7)
runs(c, "Text 19", "WHEN THEY RESERVED")
runs(c, "Text 20", "Nov 17, launch day ", "5")
runs(c, "Text 21", "Dec 1–2, finale drop ", "7")
runs(c, "Text 22", "Nov 18–30 ", "0")
notes(c, "LUIS · about 1:15\nTwo trends stand out. First, timing of the event. Seven of the twelve reservations are for January, three for February, and one each for March and April. So the first rush comes right after the holidays: winter formals, interviews and nights out. That tells us when inventory has to be ready. Second, timing of the reservations. Five came in on November seventeenth, the day we launched on Instagram, and seven came in on December first and second, around our finale drop. Between those two pushes, from November eighteenth to the thirtieth, we got zero. Reservations follow our marketing pushes, so a steady push matters as much as good content.")

# place after slide 20 (index 19) -> new slides at 20, 21, 22
for k, s in enumerate((a, b, c)):
    move(prs, s, 20 + k)

# renumber page-number boxes ("NN" at the footer right)
for i, s in enumerate(prs.slides, 1):
    for x in s.shapes:
        if x.has_text_frame and x.left == 10058400 and x.top == 6235700:
            t = x.text_frame.text.strip()
            if t.isdigit():
                x.text_frame.paragraphs[0].runs[0].text = f"{i:02d}"

prs.save(out)
print("saved", out, len(prs.slides), "slides")
