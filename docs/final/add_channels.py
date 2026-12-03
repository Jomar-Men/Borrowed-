"""Adds a 'Beyond Instagram' marketing slide after slide 15 and widens the launch
budget on 'If we launched tomorrow' to more channels. Edits the deck in place.
Usage: python3 add_channels.py deck.pptx"""
import copy, sys
from pptx import Presentation
from pptx.util import Emu

path = sys.argv[1]
prs = Presentation(path)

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
    el = [x for x in lst if prs.part.related_part(x.rId) is slide.part][0]
    lst.remove(el); lst.insert(to_index, el)

def sh(slide, name):
    return [x for x in slide.shapes if x.name == name][0]

def runs(slide, name, *texts):
    p = sh(slide, name).text_frame.paragraphs[0]; rs = p.runs
    for k, t in enumerate(texts):
        rs[k].text = t
    for r in rs[len(texts):]:
        r._r.getparent().remove(r._r)

def no_shrink(shape, height):
    bp = shape.text_frame._txBody.bodyPr
    for c in list(bp):
        if c.tag.endswith('}normAutofit'):
            bp.remove(c)
    shape.height = Emu(height)

slides = list(prs.slides)
honest = [s for s in slides if any(x.has_text_frame and x.text_frame.text == "THE HONEST PART" for x in s.shapes)][0]
honest_idx = slides.index(honest)
launch = [s for s in slides if any(x.has_text_frame and x.text_frame.text == "IF WE LAUNCHED TOMORROW" for x in s.shapes)][0]
if any(x.has_text_frame and x.text_frame.text == "BEYOND INSTAGRAM" for s in slides for x in s.shapes):
    sys.exit("already added")

# ---- new slide from the 4-column team layout (slide 2)
n = dup(prs, 1)
runs(n, "Text 0", "BEYOND INSTAGRAM")
runs(n, "Text 1", "Four more places ", "to be seen.")
cols = [
    ("Text 3", "Text 4", "Text 5", "SHORT VIDEO", "TikTok",
     "Post every Reel there too, plus try-on and rent-vs-buy videos. Then $100 of Spark Ads behind the best one, aimed at 18–25s nearby."),
    ("Text 7", "Text 8", "Text 9", "SEARCH", "Google",
     "Search ads for what people type when the night is coming: “rent a Rolex”, “designer suit rental”, “formal dress rental near me”."),
    ("Text 11", "Text 12", "Text 13", "SHORT VIDEO", "YouTube Shorts",
     "The same vertical videos, posted again at no extra cost, to reach people who aren’t on Instagram."),
    ("Text 15", "Text 16", "Text 17", "PLANNING", "Pinterest",
     "Outfit boards for formals, grad photos and Chrome Hearts fits. People plan looks there weeks ahead, just like our 77-day bookings."),
]
for lab, name, desc, l, nm, d in cols:
    runs(n, lab, l); runs(n, name, nm); runs(n, desc, d)
    no_shrink(sh(n, desc), 1900000)
runs(n, "Text 18", "Every channel gets its own tagged link, so Airtable shows which one actually drives reservations.")
runs(n, "Text 19", "SAGAR · MARKETING LEAD")
n.notes_slide.notes_text_frame.text = (
    "SAGAR · about 1:30\n"
    "So distribution is the fix, and Instagram can’t be our only channel. Here are the four we’d add. "
    "One, TikTok. It’s where our age group discovers fashion, and it’s already an option on our reserve form. "
    "We’d post every Reel there too, add try-on and rent-versus-buy videos, and put a hundred dollars of Spark Ads behind the best one, aimed at eighteen-to-twenty-five-year-olds nearby. "
    "Two, Google Search. That catches people at the exact moment they need something, when they type “rent a Rolex” or “designer suit rental near me.” "
    "One of our reservations already came from Google with zero ads. "
    "Three, YouTube Shorts. Same vertical videos, posted again, no extra production. "
    "Four, Pinterest. People plan outfits there weeks ahead, and Luis will show you our customers book seventy-seven days ahead. "
    "And every channel gets its own tagged link, so we’ll know which one actually brings reservations. [Hand off to Luis.]")
move(prs, n, honest_idx + 1)

# honest-part notes: hand-off moves to the new slide
tf = honest.notes_slide.notes_text_frame
tf.text = tf.text.replace(" [Hand off to Luis.]", " That’s why our next step is more channels.")

# ---- launch slide: budget across channels
runs(launch, "Text 9", "$300 test: $100 each on Instagram, TikTok and Google Search, plus three creator collabs.")
lt = launch.notes_slide.notes_text_frame
lt.text = lt.text.replace(
    "So we’d put a hundred dollars behind the Reel as a boosted post aimed at eighteen-to-twenty-five-year-olds nearby, and partner with three creators.",
    "So we’d run a three-hundred-dollar test: a hundred dollars each behind the Reel on Instagram, as TikTok Spark Ads, and on Google Search, all aimed at eighteen-to-twenty-five-year-olds nearby. Then we’d keep spending on whichever channel brings reservations, and partner with three creators.")

# renumber footers
for i, s in enumerate(prs.slides, 1):
    for x in s.shapes:
        if x.has_text_frame and x.left == 10058400 and x.top == 6235700 and x.text_frame.text.strip().isdigit():
            x.text_frame.paragraphs[0].runs[0].text = f"{i:02d}"

prs.save(path)
print("saved", len(prs.slides), "slides; new slide at", honest_idx + 2)
