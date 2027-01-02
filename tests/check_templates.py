"""Verify physical page sizes, calibration, overlaps and local coordinates in the printed PDFs."""
from pathlib import Path
import pymupdf as pdf

MM = 72 / 25.4
DOCS = Path(__file__).resolve().parents[1]/'docs'


def rect(x, y, w, h):
    return (round(x, 2), round(y, 2), round(w, 2), round(h, 2))


def cross_grid(xs, ys):
    return [(x,y) for x in xs for y in ys]


# Nominal dimensions relative to each *finished*, outside lower-left corner in mm.
ends = [11.51, 478.49]
crosses = {
    'front': cross_grid(ends,[9,275]) + cross_grid([75,97,119,141,371],[24])
             + cross_grid([128,362],[178]) + cross_grid([212,278],[54,66]),
    'upper': cross_grid(ends,[17,192]),
    'lower': cross_grid(ends,[9,61]) + cross_grid([100,214],[16,54]) + cross_grid([111,203],[22,48]),
    'plate': cross_grid([8,122],[8,46]) + cross_grid([36,65,94],[27]),
}
cuts = {
    'front': [(63,113,364,130),(209,51,72,18),(367.4,20.4,7.2,7.2)] +
             [(x-8,16,16,16) for x in (75,97,119,141)],
    'upper': [],
    'lower': [(107,18,100,34)],
    'plate': [(0,0,130,54),(25.9,16,20.2,21.1),(62.4,24.4,5.2,5.2),(87.05,20.6,13.9,12.8)],
}
heights = {'front':287,'upper':212,'lower':75}


def measurements(box, origin):
    return rect((box.x0-origin.x0)/MM, (origin.y1-box.y1)/MM, box.width/MM, box.height/MM)


def contour(path):
    # PyMuPDF's bounding box also includes off-curve Bézier control points.
    points = []
    for kind,*p in path['items']:
        if kind=='c':
            a,b,c,d=p
            for i in range(101):
                t=i/100
                u=1-t
                points.append(a*(u**3)+b*(3*t*u*u)+c*(3*t*t*u)+d*(t**3))
        else:
            assert kind=='l'
            points.extend(p)
    xs,ys=zip(*points)
    return pdf.Rect(min(xs),min(ys),max(xs),max(ys))


def check_art(name, origin, paths):
    marks, outlines = [], []
    assert measurements(origin, origin) == ((0,0,130,54) if name=='plate' else (0,0,490,heights[name]))
    for d in paths:
        width = round((d.get('width') or 0)/MM, 3)
        x,y,w,h = measurements(d['rect'],origin)
        if width == .30:
            outlines.append(measurements(contour(d),origin))
        if width in (.14,.18) and d['dashes'].replace(' ','') == '[]0':
            marks.append((round(x+w/2,2),round(y+h/2,2)))
    assert sorted(outlines)==sorted(cuts[name]), (name, outlines)
    assert sorted(marks)==sorted(crosses[name]*2), (name, marks)


# The nominal seams fall at x = 164, 326 (245 on the lower back), y = 90.
# Actual printed coverage must continue 7 mm past each seam.
span = [(-.5,171), (157,333), (319,490.5)]
clips = [('front',rect(a,83,b-a,204.5)) for a,b in span]
for i,(a,b) in enumerate(span):
    clips.append(('front',rect(a,-.5,b-a,97.5)))
    if i<2:
        clips.append(('lower',rect((-.5,238)[i],-.5,252.5,76)))
clips += [('upper',rect(a,-.5,b-a,213)) for a,b in span]

for stock, size in [('Letter',(215.9,279.4)), ('A4',(210,297)), ('24x36',(609.6,914.4))]:
    large = stock=='24x36'
    coverage = []
    with pdf.open(DOCS/f'Panel-Templates-{stock}.pdf') as doc:
        assert len(doc)==(1 if large else 10)
        for key,val in [('PrintScaling','/None'),('Duplex','/Simplex')]:
            assert doc.xref_get_key(doc.pdf_catalog(), 'ViewerPreferences/'+key)[1]==val
        for page in doc:
            paper = size[::-1] if 4<=page.number<=6 else size
            assert measurements(page.rect,page.rect)[2:]==paper
            paths = page.get_drawings(extended=True)
            lines = [d for d in paths if d['type']=='s' and d['level']==0]
            sizes = [measurements(d['rect'],page.rect)[2:] for d in lines]
            assert (50 if page.number else 100,0) in sizes
            if not page.number:
                assert (50,50) in sizes
            for i,d in enumerate(paths):
                if d['type']!='clip':
                    continue
                box=paths[i+1]['rect']
                name = next(k for k,v in heights.items() if v==round(box.height/MM))
                clip=d['scissor']
                assert (page.rect + (12*MM,12*MM,-12*MM,-12*MM)).contains(clip)
                coverage.append((name,measurements(clip,box)))
                j=i+1
                while j<len(paths) and paths[j]['level']==1:
                    j+=1
                check_art(name,box,paths[i+1:j])
            if large or page.number==6:
                panels = ('front','upper','lower','plate') if large else ('plate',)
                for name in panels:
                    want = (130,54) if name=='plate' else (490,heights[name])
                    box = next(d['rect'] for d in lines if measurements(d['rect'],page.rect)[2:]==want)
                    check_art(name,box,[d for d in lines if box.contains(d['rect'])])
        assert coverage==([] if large else clips)
    print(stock, 'page sizes, calibration, printed coverage, profiles and centers passed.')
