"""Print a 1:5 walnut sheet layout on landscape US Letter."""
from pathlib import Path
from math import sin

from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from shell import BAND, BODY, DEPTH, KERF, PANELS, SAW_WIDTH, SHEET, STEP, T, TOP

ROOT = Path(__file__).resolve().parents[1]
for name, face in [('Body','ibm-plex-sans/IBMPlexSans_400Regular'),
                   ('Bold','ibm-plex-sans/IBMPlexSans_700Bold'),
                   ('Title','space-grotesk/SpaceGrotesk_700Bold'),
                   ('Mono','dm-mono/DMMono_400Regular')]:
    pdfmetrics.registerFont(TTFont(name, str(ROOT/'tools/fonts'/(face+'.ttf'))))

paper, ink, sub = '#fcf9ef', '#252727', '#4e5a56'
stock, walnut, teal, rust = '#F1E7D5', '#E4C5A2', '#065f59', '#a73b1c'
width, height = 792, 612
scale = mm/5
dx, dy = (width-SHEET[0]*scale)/2, 140
end = width-dx
c = Canvas(str(ROOT/'docs/Walnut-Layout.pdf'), pagesize=(width, height), invariant=True)
c.setTitle('Turing 01 | Walnut cutting plan | US Letter at 1:5')
c.setAuthor('Paper tape workshop')


def text(x, y, value, size=10, font='Body', color=ink, align='left', limit=None):
    if limit:
        assert pdfmetrics.stringWidth(value,font,size) <= limit, value
    c.setFillColor(HexColor(color))
    c.setFont(font,size)
    {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,y,value)


def box(x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x,y,w,h,stroke=0,fill=1)


def line(x,y,u,v,color=ink,weight=.6):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(weight)
    c.line(x,y,u,v)


def panel(key, p):
    a,b = p.origin
    x,y = dx+a*scale, dy+b*scale
    w,h = [n*scale for n in p.blank]
    box(x,y,w,h,walnut)
    for i in range(1,int(h/3)):
        for j in range(12):
            def grain(k):
                return x+w*k/12, y+3*i+.8*sin(.61*k+.34*i)+.33*sin(k+.1*i)
            line(*grain(j),*grain(j+1),'#d4b28f',.26)
    line(x,y,x+w,y)
    line(x,y+h,x+w,y+h)
    for u in (x, x+w):
        line(u,y,u,y+h)
    mid = x+w/2
    v = y+h/2
    label = f'{p.blank[0]:g} × {p.blank[1]:g}'
    if p.bands:
        for u in [x+1.8,x+w-1.8]:
            line(u,y,u,y+h,rust,3.1)
        if p.bands==3:
            line(x,y+h-1.8,x+w,y+h-1.8,rust,3.1)
        if key in ['lower','return']:
            text(mid-12,v-3.5,p.name,11,'Bold',ink,'right')
            text(mid+8,v-3.5,label,10.5,'Mono',teal)
        else:
            text(mid,v+3,p.name,16,'Title',ink,'center')
            text(mid,v-15,label,12,'Mono',teal,'center')
    else:
        # With both walnut faces up, the notches are on opposite ends.
        left = key=='left'
        cut, drop = (DEPTH-BODY)*scale,(TOP-STEP)*scale
        u = x if left else x+w-cut
        z = y+h-drop
        box(u,z,cut,drop,'#f7eee3')
        for i in range(0,int(drop+cut),5):
            lo,hi = max(0,i-drop),min(cut,i)
            line(u+lo,z+i-lo,u+hi,z+i-hi,'#bf7955',.55)
        inner = u+cut if left else u
        line(inner,z,inner,y+h,rust,1.2)
        line(u,z,u+cut,z,rust,1.2)
        c.saveState()
        c.translate(u+cut/2,z+drop/2)
        c.rotate(90 if left else -90)
        box(-47,-7,94,14,'#f7eee3')
        text(0,-3,'REMOVE  40 × 212',8.6,'Mono',rust,'center')
        c.restoreState()
        mid += cut/2 if left else -cut/2
        text(mid,v+13,p.name,12.5,'Title',ink,'center')
        text(mid,v-3,label,8.7,'Mono',teal,'center',w-cut-1)
        text(mid,v-29,'FRONT  >' if left else '<  FRONT',9,'Mono',sub,'center')
        text(x+w/2,y+13,'NO BANDING',8,'Mono',ink,'center')


box(0,0,width,height,paper)
text(dx,572,'TURING  01',15,'Title')
for i,col in enumerate(['#edac32','#e26120','#ac381e']):
    box(dx+97,572+i*3.6,57,3.6,col)
text(dx+168,573,'PAPER TAPE COMPUTER    /    REVISION B',9,'Mono',sub)
text(end,573,'SHEET LAYOUT    /    1:5',9,'Mono',sub,'right')
line(dx,562,end,562,ink,1)
text(dx,528,'Walnut cutting plan',26,'Title')
text(end,533,f'PUREBOND 1727    /    24 × 48 in    /    {T:g} mm',10.3,'Mono',teal,'right')
text(dx,502,'Walnut face up. All labels give saw sizes in mm, before banding.',11,'Bold')
text(end-128,503,'GRAIN',9.2,'Mono',sub)
line(end-90,506,end,506,teal,1.2)
for sign in [-1,1]:
    line(end-7,506+sign*3,end,506,teal,1.2)
box(dx,dy,SHEET[0]*scale,SHEET[1]*scale,stock)
for key, spec in PANELS.items():
    panel(key, spec)
c.setLineWidth(.8)
c.setStrokeColor(HexColor(ink))
c.rect(dx,dy,SHEET[0]*scale,SHEET[1]*scale,stroke=1,fill=0)
text(dx+SAW_WIDTH*scale/2,dy+548*scale,'OFFCUT',9,'Mono',sub,'center')
mid = end-(SHEET[0]-2*(SAW_WIDTH+KERF))*scale/2
text(mid,335,'OFFCUT',10,'Mono',sub,'center')
text(mid,316,'Try the banding',10,'Body',sub,'center')
text(mid,303,'and finish here.',10,'Body',sub,'center')
text(dx,122,'(0, 0)   /   LOWER LEFT',8,'Mono',sub)
line(dx+175,125,dx+197,125,rust,3)
text(dx+205,122,'Band this edge',9,'Bold')
text(end,122,f'Sheet coordinates allow a {KERF:g} mm saw kerf.',9,'Body',sub,'right')
line(dx,110,end,110,'#bfad94')
notes = [
    ('01   Check the edge thickness', [f'The plan allows {BAND:.2f} mm per banded edge.',
                                       'Measure a bonded sample. Adjust blanks',
                                       'to keep the finished sizes on cutaway p. 4.']),
    ('02   Cut the blanks', [f'Crosscut two {SAW_WIDTH:g} mm lengths. Rip the parts',
                              'shown in each group. Keep the two sides',
                              'face up and cut the hatched notches last.']),
    ('03   Fit the strips', ['Band the ends first, then the top where',
                             'marked. Trim flush. Keep all mating edges',
                             'bare. The deck uses separate poplar stock.'])]
for i,(title, lines) in enumerate(notes):
    x = dx+i*237
    text(x,88,title,12,'Title',teal)
    for j,ln in enumerate(lines):
        text(x,71-j*13,ln,9.8,'Body',ink,limit=216)
strips = [length for p in PANELS.values() for length in p.strips]
text(dx,23,f'{len(strips)} STRIPS    /    {sum(strips):,.2f} mm NET    /    25 ft ROLL',8,'Mono',sub)
text(end,23,'PRINT AT 100%    /    FOLLOW WRITTEN DIMENSIONS',8,'Mono',sub,'right')
c.showPage()
c.save()
