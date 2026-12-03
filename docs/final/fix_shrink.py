"""Stops LibreOffice/PowerPoint from shrinking column body text on the 3- and 4-column slides."""
import sys
from pptx import Presentation
from pptx.util import Emu
path=sys.argv[1]; prs=Presentation(path)
HEADS={"THE PROBLEM","OUR STRATEGY","WHAT THE DATA TAUGHT US","IF WE LAUNCHED TOMORROW","WHAT WE LEARNED AS A TEAM","THE TEAM"}
n=0
for i,s in enumerate(prs.slides,1):
    texts={x.text_frame.text for x in s.shapes if x.has_text_frame}
    if not texts & HEADS: continue
    for x in s.shapes:
        if not x.has_text_frame or not x.text_frame.text.strip(): continue
        r=[r for p in x.text_frame.paragraphs for r in p.runs]
        if r and r[0].font.size==152400 and 2800000<=x.top<=3600000 and x.width<3500000:
            bp=x.text_frame._txBody.bodyPr
            for c in list(bp):
                if c.tag.endswith('}normAutofit'): bp.remove(c)
            x.height=Emu(min(1600000, 5500000-x.top)); n+=1
prs.save(path); print('fixed',n)
