"""Render the model's face artwork at actual size for vinyl and for a paper fit check."""
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.units import inch, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from build import OUT, PALETTE
from case import decals, polygons
from geometry import ROOT

INK = PALETTE['espresso'][0]
RUST = PALETTE['sunRed'][0]


def artwork(c, shapes, x, y):
    """Place the assembled front's lower left corner at (x, y), in mm."""
    c.saveState()
    c.translate(x*mm, y*mm)
    for _, mat, shape, _, _ in shapes:
        path = c.beginPath()
        for poly in polygons(shape):
            for ring in [poly.exterior, *poly.interiors]:
                coords = list(ring.coords)
                u, v = coords[0]
                path.moveTo(u*mm, v*mm)
                for u, v in coords[1:-1]:
                    path.lineTo(u*mm, v*mm)
                path.close()
        c.setFillColor(HexColor(PALETTE[mat][0]))
        c.drawPath(path, fill=1, stroke=0, fillMode=0)
    c.restoreState()


def vinyl():
    # Centre the 490 × 287 mm panel layout on a single white 20 × 12 in sheet.
    # All art is inset from the trim. The shop cuts one rectangle, the builder
    # trims the two graphics and the seven openings against the actual panel.
    w, h = 20*inch, 12*inch
    c = Canvas(str(OUT/'Turing-01-Decals.pdf'), pagesize=(w,h), invariant=True)
    c.setTitle('Turing 01 | Walnut face decals | Actual size on 20 × 12 in')
    c.setAuthor('BF-Casette')
    artwork(c, decals(), (w/mm-490)/2, (h/mm-287)/2-13)
    c.showPage()
    c.save()


def paper():
    for font, name in [('Bold','space-grotesk/SpaceGrotesk_700Bold'),
                       ('Book','ibm-plex-sans/IBMPlexSans_400Regular'),
                       ('Type','dm-mono/DMMono_400Regular')]:
        pdfmetrics.registerFont(TTFont(font, ROOT/'tools/fonts'/(name+'.ttf')))
    c = Canvas(str(OUT/'Turing-01-Control-Strip.pdf'), pagesize=landscape(letter), invariant=True)
    c.setTitle('Turing 01 | Full-size control strip | Revision B')
    c.setAuthor('BF-Casette')

    def write(x, y, s, font, pt, color=INK, align='left'):
        c.setFillColor(HexColor(color))
        c.setFont(font, pt)
        draw = {'right':c.drawRightString,'center':c.drawCentredString,'left':c.drawString}
        draw[align](x*mm, y*mm, s)

    def line(x, y, x2, y2, weight):
        c.setLineWidth(mm*weight)
        c.setStrokeColor(HexColor(INK))
        c.line(x*mm, y*mm, x2*mm, y2*mm)

    lower = [item for item in decals() if item[2].bounds[3] <= 92]

    def part(y, start, end):
        # Split only the quiet space between the reader opening and the dial.
        c.saveState()
        clip = c.beginPath()
        clip.rect(11.2*mm, y*mm, (end-start)*mm, 79*mm)
        c.clipPath(clip, stroke=0, fill=0)
        artwork(c, lower, 11.2-start, y-13)
        c.restoreState()

    for i, mat in enumerate(['sunRed','sunOrange','sunGold']):
        c.setFillColor(HexColor(PALETTE[mat][0]))
        c.rect(11.2*mm,(198.2-i*2.35)*mm,11*mm,2.35*mm,stroke=0,fill=1)
    write(26.5,194.4,'TURING 01','Bold',21)
    write(70,194.5,'Control strip','Book',18)
    write(120,195,'REV B   /   PAPER PROOF   /   1:1','Type',9,RUST)
    line(218.2,196.5,268.2,196.5,.32)
    for i in range(11):
        h = 1.6 if i in (0,10) else .95 if i%2==0 else .55
        line(218.2+i*5,196.5-h,218.2+i*5,196.5+h,.26)
    write(243.2,199.6,'50 mm','Type',8,align='center')
    part(105,32,289)
    part(17,289,458)
    write(268.2,186.1,'LEFT   /   JOIN AT THIS END','Type',7.3,RUST,'right')
    write(11.2,98.1,'RIGHT   /   JOIN AT THIS END','Type',7.3,RUST)
    write(11.2,11.85,'426 × 79 mm assembled     /     Flat graphic for the removable front panel',
          'Type',8,'#514942')
    write(191,91,'Try it on the case','Bold',16)

    def step(y, k, title, lines):
        write(191,y,k,'Type',9,RUST)
        write(199,y,title,'Bold',11.5)
        for i, text in enumerate(lines):
            assert pdfmetrics.stringWidth(text,'Book',9.5) < 69*mm
            write(199,y-5.1-4.2*i,text,'Book',9.5,'#514942')

    step(81,'01','Check the scale', ['Print at actual size (100%). The line at the',
                                     'top should measure exactly 50 mm.'])
    step(61,'02','Join the pieces', ['Cut out both shapes and the white openings.',
                                     'Butt the two straight vertical edges together',
                                     'and tape the seam on the back.'])
    step(37,'03','Line up the bottom edge', ['Set the strip just above the black base,',
                                             '32 mm in from each side. Check the fit',
                                             'against the controls before making a decal.'])
    c.showPage()
    c.save()


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    vinyl()
    paper()
