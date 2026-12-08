"""Adds the WIIFM ("what's in it for me?") thread, the new site features (AI stylist,
accounts, email) and live links to the website, the dashboard and Instagram.
Edits the deck in place.
Usage: python3 add_wiifm.py deck.pptx stylist-screenshot.png"""
import copy, re, sys
from lxml import etree
from pptx import Presentation
from pptx.util import Emu

path, shot = sys.argv[1], sys.argv[2]
prs = Presentation(path)

SITE = "https://borrowed-rentals.netlify.app"
IG = "https://www.instagram.com/borrowed.rentals.co/"
DASH = "https://claude.ai/artifact/CvvDQE8v9mr9vuX4DpNf5P"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"

def dup(i):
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

def move(slide, to_index):
    lst = prs.slides._sldIdLst
    el = [x for x in lst if prs.part.related_part(x.rId) is slide.part][0]
    lst.remove(el); lst.insert(to_index, el)

def find(head):
    for s in prs.slides:
        if any(x.has_text_frame and x.text_frame.text == head for x in s.shapes):
            return s
    raise SystemExit("slide not found: " + head)

def sh(slide, name):
    return [x for x in slide.shapes if x.name == name][0]

def runs(slide, name, *texts):
    """Set the first paragraph's runs to texts; extra texts copy the last run's style."""
    p = sh(slide, name).text_frame.paragraphs[0]; rs = p.runs
    while len(rs) < len(texts):
        rs[-1]._r.addnext(copy.deepcopy(rs[-1]._r)); rs = p.runs
    for k, t in enumerate(texts):
        rs[k].text = t
    for r in rs[len(texts):]:
        r._r.getparent().remove(r._r)

ITALIC_RPR = copy.deepcopy(find("THE PROBLEM").shapes[1].text_frame.paragraphs[0].runs[1]._r.find(f"{{{A}}}rPr"))
def title(slide, name, plain, italic):
    """Two-run title: plain + italic accent, styled like the deck's other titles."""
    runs(slide, name, plain)
    r0 = sh(slide, name).text_frame.paragraphs[0].runs[0]._r
    r1 = copy.deepcopy(r0); r0.addnext(r1)
    old = r1.find(f"{{{A}}}rPr"); new = copy.deepcopy(ITALIC_RPR)
    new.set("sz", old.get("sz")); r1.replace(old, new)
    r1.find(f"{{{A}}}t").text = italic

def no_shrink(shape, height=None):
    bp = shape.text_frame._txBody.bodyPr
    for c in list(bp):
        if c.tag.endswith('}normAutofit'):
            bp.remove(c)
    if height: shape.height = Emu(height)

def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text

def link_run(run, url):
    """Hyperlink a run, keep the text's own color (PowerPoint 2019+), underline it."""
    run.hyperlink.address = url
    rPr = run._r.find(f"{{{A}}}rPr")
    rPr.set("u", "sng")
    h = rPr.find(f"{{{A}}}hlinkClick")
    ext = etree.SubElement(etree.SubElement(h, f"{{{A}}}extLst"), f"{{{A}}}ext", uri="{A12FA001-AC4F-418D-AE19-62706E023703}")
    etree.SubElement(ext, "{http://schemas.microsoft.com/office/drawing/2018/hyperlinkcolor}hlinkClr", val="tx")
    # hlinkClick must come after fills/fonts in rPr
    rPr.remove(h); rPr.append(h)

def link_shape(shape, url):
    shape.click_action.hyperlink.address = url

if any(x.has_text_frame and x.text_frame.text == "WIIFM · THE CUSTOMER’S QUESTION" for s in prs.slides for x in s.shapes):
    sys.exit("already added")

problem = find("THE PROBLEM"); lessons = find("WHAT WE LEARNED AS A TEAM"); live = find("THE LIVE SITE")
moves = find("IF WE LAUNCHED TOMORROW"); flow = find("THE RESERVATION FLOW")
idx = lambda s: list(prs.slides).index(s)

# ================================================================ structure first
wiifm = dup(idx(lessons));   move(wiifm, idx(problem) + 1)
who = dup(idx(problem));     move(who, idx(wiifm) + 1)
styl = dup(idx(live));       move(styl, idx(flow) + 1)
feats = dup(idx(moves));     move(feats, idx(styl) + 1)

# ================================================================ WIIFM: four wins for the customer
runs(wiifm, "Text 0", "WIIFM · THE CUSTOMER’S QUESTION")
title(wiifm, "Text 1", "What’s in it for you? ", "Four answers.")
sh(wiifm, "Text 1").width = Emu(10883392)
for (head, body), (h, b) in zip([
    ("Wear it for ~4% of retail", "A $1,400 Chrome Hearts hoodie for $60. A $22,000 Rolex for $225 a weekend. The look, without the bill."),
    ("A new fit every time", "A different look for every formal, interview, shoot and night out, and nothing left in your closet after."),
    ("No risk on the night", "Authenticated and cleaned before it ships, a backup size on clothing, and minor wear covered."),
    ("Nothing to lose today", "Reserving is free: no card, no commitment. You lock in first access and 20% off your first rental."),
], [("Text 3", "Text 4"), ("Text 6", "Text 7"), ("Text 9", "Text 10"), ("Text 12", "Text 13")]):
    runs(wiifm, h, head); runs(wiifm, b, body)
    sh(wiifm, h).height = Emu(685800); sh(wiifm, b).top = Emu(3149600); no_shrink(sh(wiifm, b), 1600000)
runs(wiifm, "Text 14", "JOMAR · PROJECT MANAGER")
notes(wiifm, "JOMAR · about 1:15\n"
    "Before we talk strategy, here’s the question every customer asks before they spend a dollar: what’s in it for me? We built Borrowed around four answers. "
    "One: you wear it for about four percent of retail. A fourteen-hundred-dollar Chrome Hearts hoodie for sixty dollars, a twenty-two-thousand-dollar Rolex for two hundred twenty-five a weekend. "
    "Two: a new fit every time. A different look for every formal, interview, shoot and night out, and nothing sitting in your closet afterwards. "
    "Three: no risk on the night. Every piece is authenticated and cleaned, clothing ships with a backup size, and minor wear is covered. "
    "Four: nothing to lose today. Reserving is free, with no card, and it locks in first access and twenty percent off. "
    "Every decision you’ll hear about today, the site, the content, the new features, was made to deliver one of these four. And it’s a little different for each kind of customer.")

# ================================================================ three customers, three reasons
runs(who, "Text 0", "WHO IT’S FOR")
title(who, "Text 1", "Three customers. ", "Three reasons to rent.")
for (head, body), (h, b) in zip([
    ("The big-night renter", "Formals, galas and interviews. What they get: a $600–$1,250 look for $35–$85, in their size, at the door. 7 of our 12 reservations."),
    ("The creator", "Every video needs a new fit. What they get: a rotating designer closet from $35 a piece, no resale hassle. 2 of 12 reserved for content shoots."),
    ("The watch-curious", "A Rolex for the wedding, or a test drive before buying. What they get: a $14,500 Submariner for $175 a weekend. 3 of 12 reservations, 57% of demand."),
], [("Text 3", "Text 4"), ("Text 6", "Text 7"), ("Text 9", "Text 10")]):
    runs(who, h, head); runs(who, b, body); no_shrink(sh(who, b), 1600000)
runs(who, "Text 11", "Our product rule: if a feature doesn’t answer “what’s in it for me?” for one of these three, we don’t build it.")
notes(who, "JOMAR · about 1:15\n"
    "Our reservations showed three kinds of customer, and each one gets something different. "
    "The big-night renter: formals, galas and interviews. They get a six-hundred to twelve-hundred-fifty-dollar look for thirty-five to eighty-five dollars, in their size, delivered. That’s seven of our twelve reservations. "
    "The creator: someone filming content needs a new fit for every video. They get a rotating designer closet from thirty-five dollars a piece. Two people reserved specifically for content shoots, a segment we didn’t plan for. "
    "The watch-curious: someone who wants a Rolex for a wedding, or wants to wear one before they buy. They get a fourteen-and-a-half-thousand-dollar Submariner for a hundred seventy-five a weekend. Only three reservations, but fifty-seven percent of our rental demand. "
    "That gave us a simple product rule: if a feature doesn’t answer “what’s in it for me” for one of these three, we don’t build it. Which brings me to how we tested all this.")

# ================================================================ AI stylist slide (screenshot)
pic_old = sh(styl, "Image 0")
tmp = styl.shapes.add_picture(shot, pic_old.left, pic_old.top, pic_old.width, pic_old.height)
blip_new = tmp._element.find(f".//{{{A}}}blip")
pic_old._element.find(f".//{{{A}}}blip").set("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed",
    blip_new.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"))
tmp._element.getparent().remove(tmp._element)
pic_old._element.find(".//{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr").set("descr",
    "The Borrowed AI stylist open on the homepage: asked for a concert fit, it suggests the Chrome Hearts Horseshoe Hoodie, Cross Patch Jeans and Rick Owens boots as tappable cards")
src = pic_old._element.find(f".//{{{A}}}srcRect")
if src is not None: src.getparent().remove(src)
link_shape(pic_old, SITE)
runs(styl, "Text 0", "NEW THIS WEEK")
title(styl, "Text 1", "A personal stylist, ", "for everyone.")
runs(styl, "Text 2", "Tell it the event, the vibe and the budget. It builds a full fit from our real catalog, adds up the 4-day price, and every pick opens straight to reserve.")
no_shrink(sh(styl, "Text 2"), 1000000)
runs(styl, "Text 3", "Pictured: an example chat. Runs on Claude, and only suggests pieces we actually carry.")
sh(styl, "Text 3").top = Emu(4648200); no_shrink(sh(styl, "Text 3"), 600000)
notes(styl, "RHYON · about 1:30\n"
    "[If it’s live, open borrowed-rentals.netlify.app and tap “Style me”.] "
    "Remember the customer’s question: what’s in it for me? With a hundred sixteen pieces, the honest answer used to be “a lot of scrolling.” So this week we added an AI stylist to every page. "
    "You tell it where you’re going, the vibe and your budget, and it builds a full outfit from our real catalog, two to four pieces that work together, with the total price for four days. Every suggestion is a card you tap to reserve. "
    "In this example someone asked for a concert fit, and it put together the Chrome Hearts hoodie, the Cross Patch jeans and Rick Owens boots for two hundred twenty dollars. "
    "It runs on Claude, the same AI we built the site with, and it can only recommend pieces we actually carry, with our real prices. "
    "And it helps us too: every conversation tells us what people are looking for, which is more demand data for Luis.")

# ================================================================ every feature answers WIIFM
runs(feats, "Text 0", "BUILT AROUND “WHAT’S IN IT FOR ME?”")
title(feats, "Text 1", "Three new features, ", "and who wins.")
for (num, head, body), (n, h, b) in zip([
    ("01", "The AI stylist", "For you: a complete fit for your event and budget in seconds. For us: every chat shows what people want before we buy it."),
    ("02", "Your account", "For you: sign in with Google or an email code; favorites, sizes and reservations in one place, so the next booking takes seconds. For us: repeat customers we recognize."),
    ("03", "Email", "For you: an instant confirmation, the first look at new drops and your 20% code. For us: an audience we own, the fix for the reach problem Sagar will show you."),
], [("Text 3", "Text 4", "Text 5"), ("Text 7", "Text 8", "Text 9"), ("Text 11", "Text 12", "Text 13")]):
    runs(feats, n, num); runs(feats, h, head); runs(feats, b, body); no_shrink(sh(feats, b), 1700000)
runs(feats, "Text 14", "RHYON · WEBSITE LEAD")
notes(feats, "RHYON · about 1:30\n"
    "Every new feature had to pass the same test: what’s in it for the customer, and what’s in it for us. "
    "One, the AI stylist. For you: a complete fit in seconds. For us: we see what people want before we buy inventory. "
    "Two, accounts. You sign in with Google or a six-digit code we email you, no password to remember. Your favorites, your sizes and your reservations live in one place, so your next booking takes seconds. For us, that’s repeat customers we can recognize. "
    "Three, email. You get an instant confirmation when you reserve, a first look at new drops and your twenty-percent code. For us, it’s an audience we own. Sagar is about to show you that reach was our biggest problem, and an email list is the one channel no algorithm controls. "
    "[Check before presenting: if sign-in and email aren’t switched on yet, say “built, and switching on as soon as our email domain is connected.”]")

# ================================================================ tech stack: add Resend, update rows
stack = find("THE TECH STACK")
runs(stack, "Text 1", "Seven tools, one system.")
tbl = sh(stack, "Table 0").table
def set_cell(cell, text):
    p = cell.text_frame.paragraphs[0]; p.runs[0].text = text
    for r in p.runs[1:]: r._r.getparent().remove(r._r)
rows = {r.cells[0].text: r for r in tbl.rows}
set_cell(rows["Claude (AI)"].cells[1], "Code, copy, creative, automation, the AI stylist")
set_cell(rows["Netlify"].cells[1], "Hosting, form function, sign-in and accounts")
set_cell(rows["Netlify"].cells[2], "Serverless backend with built-in AI access")
last = tbl._tbl.tr_lst[-1]; nr = copy.deepcopy(last); last.addnext(nr)
from pptx.table import _Row
newrow = _Row(nr, tbl)
for c, t in zip(newrow.cells, ["Resend", "Sign-in codes, confirmations, newsletter", "Free up to 3,000 emails a month"]):
    set_cell(c, t)
sh(stack, "Table 0").height = Emu(sh(stack, "Table 0").height + 346670)
notes(stack, "RHYON · about 1:30 Here’s how it all fits together. Claude, the AI, was our accelerator. It wrote the site code, the copy and the ad designs with us, runs our daily Instagram posting, and now powers the stylist. "
    "GitHub stores every file and every change, so the whole team can see the history, and it hosts the images for our Instagram posts. "
    "Netlify hosts the site and runs our serverless functions: the form, and now sign-in and accounts. "
    "Airtable is our database: one table for reservations, one for the email list. Google Analytics tracks visits and conversions. "
    "Windsor.ai connects to Instagram, so posts publish automatically and we can pull performance data back out. "
    "And Resend sends our emails: sign-in codes, reservation confirmations and the newsletter, free up to three thousand emails a month. "
    "That’s the build. Now Sagar will show you how we got the word out. [Hand off to Sagar.]")

# ================================================================ strategy, channels, next moves, lessons, close
strat = find("OUR STRATEGY")
n0 = strat.notes_slide.notes_text_frame.text
notes(strat, n0.replace("That’s real demand data, not a survey.",
    "That’s real demand data, not a survey. And notice it’s a win on both sides: the customer gets a free, no-risk way to lock in twenty percent off, and we get demand data before spending a dollar on stock."))

beyond = find("BEYOND INSTAGRAM")
n0 = beyond.notes_slide.notes_text_frame.text
notes(beyond, n0.replace("And every channel gets its own tagged link",
    "Plus one channel we own outright: email. Every signup now joins our newsletter list, so the people we reach once, we can reach again for free. And every channel gets its own tagged link"))

runs(moves, "Text 9", "$300 test: $100 each on Instagram, TikTok and Google Search, plus three creator collabs. Every visitor we win joins the email list.")
no_shrink(sh(moves, "Text 9"), 1600000)
n0 = moves.notes_slide.notes_text_frame.text
notes(moves, n0.replace("so they’re both our promoters and our customers.",
    "so they’re both our promoters and our customers. And every new visitor joins the email list, so we pay to reach them once, not every time."))

runs(lessons, "Text 9", "Lead with the WIIFM")
sh(lessons, "Text 9").height = Emu(685800)
runs(lessons, "Text 10", "People reserved for what they get, the look for a night at 4% of the price, not for what we built.")
sh(lessons, "Text 10").top = Emu(3149600); no_shrink(sh(lessons, "Text 10"), 1600000)
n0 = lessons.notes_slide.notes_text_frame.text
notes(lessons, re.sub(r"Third, trust the source\..*?Know which number to believe\.",
    "Third, lead with the “what’s in it for me.” Nobody reserved because of our tech stack. They reserved because they get the look for one night at four percent of the price. Every slide, post and feature should start from that.", n0, flags=re.S))

close = find("THANK YOU")
runs(close, "Text 2", "borrowed-rentals.netlify.app", " · ", "@borrowed.rentals.co", " · ", "Dashboard")
no_shrink(sh(close, "Text 2"), 400000)
rs = sh(close, "Text 2").text_frame.paragraphs[0].runs
for r in rs: r.font.size = Emu(203200)
link_run(rs[0], SITE); link_run(rs[2], IG); link_run(rs[4], DASH)
link_shape(sh(close, "Image 0"), IG)
n0 = close.notes_slide.notes_text_frame.text
notes(close, n0.replace("To sum up: we set out to test whether people want to rent designer looks for their big nights.",
    "To sum up: we set out to test whether people want to rent designer looks for their big nights, and we built everything around what’s in it for them: the look for about four percent of the price, no risk, and nothing to pay until launch.")
    .replace("The site is live at borrowed-rentals.netlify.app, and you can see everything we posted at borrowed.rentals.co on Instagram.",
    "Everything here is clickable: the live site, our Instagram, and the dashboard with our results.")
    + " • “Is the AI stylist accurate?” Rhyon: it can only recommend pieces in our catalog with our real prices, and the shopper confirms size and date before reserving. • “What does the AI cost?” Rhyon: a few cents per conversation; we’d cap it if traffic grew.")

# ================================================================ live links on dividers, the live site and the brand slide
for head, url in [("PART 2 · RHYON, WEBSITE LEAD", SITE), ("PART 3 · SAGAR, MARKETING LEAD", IG)]:
    s = find(head); link_run(sh(s, "Text 2").text_frame.paragraphs[0].runs[0], url)
data = find("PART 4 · LUIS, DATABASE & ANALYTICS")
runs(data, "Text 2", "Airtable · GA4 · Instagram Insights · ", "Open the live dashboard")
sh(data, "Text 2").width = Emu(10883392); no_shrink(sh(data, "Text 2"), 400000)
link_run(sh(data, "Text 2").text_frame.paragraphs[0].runs[1], DASH)
score = find("RESULTS VS. OUR GOALS")
r0 = sh(score, "Text 2").text_frame.paragraphs[0].runs[0].text
runs(score, "Text 2", r0 + "  ", "Live dashboard")
link_run(sh(score, "Text 2").text_frame.paragraphs[0].runs[1], DASH)
link_shape(sh(live, "Image 0"), SITE)
brand = find("THE BRAND")
for nm in ("Image 0", "Image 1", "Image 2"): link_shape(sh(brand, nm), IG)

# ================================================================ renumber every slide
for i, s in enumerate(prs.slides, 1):
    for x in s.shapes:
        if x.has_text_frame and re.fullmatch(r"\d\d", x.text_frame.text.strip()) and x.top > 6000000:
            runs(s, x.name, f"{i:02d}")
prs.save(path)
print("slides:", len(prs.slides))
