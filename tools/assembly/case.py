"""Revision B cabinetry, face graphics, optional controls and spool mounting."""
from functools import lru_cache
from math import sin, cos, radians, degrees, pi
import numpy as np
import trimesh as tm
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Point, Polygon, box as rect, LineString
from shapely.ops import unary_union
from shapely.affinity import scale, translate
from geometry import (ROOT, add, box, rounded, cyl, ring, ball, stl,
                      extrude, outline)
from shell import (BAND, BODY, CLEAT, DECK, DEPTH, LOWER_IN, PANELS, SCREW_X,
                   STEP, T, TOP, UPPER_IN, W)


class Outlines(BasePen):
    """Flatten the project's two typefaces for actual solid lettering."""
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.polys = []

    def _moveTo(self, p):
        self.path = [p]

    def _lineTo(self, p):
        self.path.append(p)

    def _qCurveToOne(self, b, c):
        a = np.array(self.path[-1])
        for t in np.arange(1, 7)/6:
            self.path.append((1-t)**2*a+2*t*(1-t)*np.array(b)+t*t*np.array(c))

    def _closePath(self):
        self.polys.append(Polygon(self.path))


@lru_cache(None)
def lettering(s, mono):
    name = 'dm-mono/DMMono_400Regular' if mono else 'space-grotesk/SpaceGrotesk_700Bold'
    font = TTFont(ROOT/'tools/fonts'/(name+'.ttf'))
    glyphs = font.getGlyphSet()
    x, shapes = 0, []
    for char in s:
        glyph = glyphs[font.getBestCmap()[ord(char)]]
        pen = Outlines(glyphs)
        glyph.draw(pen)
        shape = Polygon()
        for p in pen.polys:
            shape = shape.symmetric_difference(p)
        shapes.append(translate(shape, xoff=x))
        x += glyph.width + (0 if mono else 25)
    return unary_union(shapes)


def text_shape(s, x, z, h, mono=False, padding=0):
    shape = lettering(s, mono)
    l, b, r, t = shape.bounds
    k = h/(t-b)
    shape = scale(translate(shape, -(l+r)/2, -(b+t)/2), k, k, origin=(0,0))
    if padding:
        shape = shape.buffer(padding, quad_segs=3)
    return translate(shape, xoff=x, yoff=z)


def polygons(shape):
    return getattr(shape, 'geoms', [shape])


def label(s, x, z, h, y, mono=False):
    return [plate(p,y-.04,.08) for p in polygons(text_shape(s,x,z,h,mono))]


def plate(shape, y, depth):
    return extrude(shape, (0,y,0), depth, 'y')


def screw(group, x, y, z, sign=1):
    """Domed cross-head fastener and escutcheon. y is the wood surface."""
    def head(r, t, p):
        return cyl((x,y-sign*p,z),r,t)
    finish = 'brassScrew' if group=='front' else 'steel'
    add(group,'Panel screw',finish,[head(4.3,.48,.24),head(3.55,.65,.805),
                                   head(3.12,.42,1.34)])
    cross = rect(-.44,-2.22,.44,2.22).union(rect(-2.22,-.44,2.22,.44))
    driver = plate(cross,0,.06).apply_transform(tm.transformations.rotation_matrix(
        cos(x+z)*.55,[0,1,0]))
    add(group,'Cross recess','ink',driver.apply_translation([x,y-sign*1.58,z]))


def panel(key, group, y, z, *cuts, horizontal=False):
    """Place a sawn blank and separate iron-on strips at finished datums.

    Vertical panels start on the bottom at z. Horizontal panels start at
    the front at y. In both cases x=0 and x=W include the two end strips.
    """
    spec = PANELS[key]
    width, cross = spec.blank
    def component(name, material, x, offset, length, span, holes=()):
        shape = rect(x, offset, x+length, offset+span)
        for cut in holes:
            shape = shape.difference(cut)
        solid = (extrude(shape, (0,0,z+T/2), T) if horizontal
                 else plate(shape, y+T/2, T))
        add(group, name, material, solid)

    offset = y if horizontal else z
    component(f'{spec.name} · {width:g} × {cross:g} walnut blank', 'walnutPly',
              BAND, offset, width, cross, cuts)
    for side, x in [('left',0), ('right',W-BAND)]:
        component(f'{spec.name} · {side} walnut edging', 'walnutEdge',
                  x, offset, BAND, cross)
    if spec.bands == 3:
        component(spec.name+' · top walnut edging', 'walnutEdge',
                  0, offset+cross, W, BAND)


def enclosure():
    add('base','Poplar deck · 490 × 220 × 13','blackEdgedDeck',box((W/2,DEPTH/2,DECK/2),(W,DEPTH,DECK)))
    panel('upper', 'back', UPPER_IN, STEP)
    panel('return', 'back', UPPER_IN, STEP-T, horizontal=True)
    # The power plate still seats on the outer service face at depth 220.
    panel('lower', 'back', LOWER_IN, DECK, outline(100,34,4,333,48))
    profile = Polygon([(T,DECK),(LOWER_IN,DECK),(LOWER_IN,STEP-T),
                       (UPPER_IN,STEP-T),(UPPER_IN,TOP-T),(T,TOP-T)])
    for x, key in [(T/2,'left'),(W-T/2,'right')]:
        spec = PANELS[key]
        add('sides', f'{spec.name} · {spec.length:g} × {spec.cross:g} notched',
            'walnutPly', extrude(profile,(x,0,0),T,'x'))
    panel('lid', 'lid', T, TOP-T, horizontal=True)
    for x in [SCREW_X,W-SCREW_X]:
        for y, lo, hi in [(SCREW_X,DECK,71),(SCREW_X,TOP-T-60,TOP-T),
                          (BODY-SCREW_X,TOP-T-52.8,TOP-T),(BODY-SCREW_X,STEP,158),
                          (DEPTH-SCREW_X,DECK,STEP-T)]:
            add('sides','Poplar cleat','ply',box((x,y,(lo+hi)/2),(CLEAT,CLEAT,hi-lo)))
        for z in [22,74]:
            screw('back',x,DEPTH,z,-1)
        for z in [105,280]:
            screw('back',x,BODY,z,-1)
        for z in [22,288]:
            screw('front',x,0,z)


KEYS = [(75,'RUN'), (97,'PAUSE'), (119,'STEP'), (141,'RESET')]
SUNSET = ['sunRed', 'sunOrange', 'sunGold']
APERTURE = outline(364,130,65,245,191,n=48)
SLIT = outline(72,18,3,245,73)


def openings(print_quality=False):
    # Flatten the same arcs more finely for the full-size vinyl artwork.
    segments = 32 if print_quality else 16
    slit = outline(72,18,3,245,73,n=24) if print_quality else SLIT
    return unary_union([slit, Point(371,37).buffer(3.6,quad_segs=segments)] +
                       [Point(x,37).buffer(8,quad_segs=segments) for x,_ in KEYS])


def decals(installed=False):
    """Yield artwork in front elevation, with layer centre and thickness in mm.

    The flat proof extends under the existing trim. Omit the hidden
    areas of the lower decal in the model so the hardware still seats at y=0.
    """
    band = outline(456,180,7,245,191,n=16)
    field = band.difference(APERTURE)
    edge = band.buffer(.65).difference(band if installed else APERTURE)
    yield 'Label outline','faceInk',edge,-.12,.24
    yield 'Ivory label','cream',field,-.14,.28
    for i, mat in enumerate(reversed(SUNSET)):
        strips = field.intersection(rect(0,155+23*i,490,178+23*i))
        yield 'Colour band',mat,strips,-.31,.06
    badge = outline(22.5,22.5,3,41,251)
    logo = unary_union([badge.difference(badge.buffer(-1.55)),rect(135,265.64,423,266.36),
                        text_shape('A',41,251,14.6),text_shape('TURING',93,266.6,11.8),
                        text_shape('01',446,266.6,12.3)])
    yield 'Turing 01 · face graphics','faceInk',logo,-.32,.08

    # The straight bottom of this flat strip rests against the black deck edge.
    strip = Polygon([(32,13),(458,13),(434,92),(56,92)])
    panel = strip.difference(openings(print_quality=not installed))
    if installed:
        panel = panel.difference(SLIT.buffer(2.57))
        for x,_ in KEYS:
            panel = panel.difference(Point(x,37).buffer(9.65,quad_segs=16))
    yield 'Removable face · espresso control strip','espresso',panel,-.045,.09
    border = strip.buffer(-2.1,join_style=2).difference(strip.buffer(-2.85,join_style=2))
    rules = unary_union([rect(66,72.68,199,73.32),rect(291,72.68,424,73.32)])
    yield 'Control strip · inset line','champagne',border,-.11,.04
    yield 'Control strip · slit lines','champagne',rules,-.11,.04
    for x, name in KEYS:
        yield name+' · legend','faceCream',text_shape(name,x,20.8,3.3,True,.055),-.11,.04
    ticks = [text_shape('SPEED',371,19.6,3.3,True,.055)]
    for i in range(21):
        a = radians(-40+13*i)
        line = LineString([(371+r*cos(a),37+r*sin(a)) for r in [14,18 if i%5==0 else 16.5]])
        ticks.append(line.buffer(.31,quad_segs=6))
    yield 'Speed · scale','faceCream',unary_union(ticks),-.11,.04
    signature = text_shape('PAPER TAPE COMPUTER',251,37,4.5,True,.085)
    yield 'Paper tape computer · signature','faceCream',signature,-.11,.04
    left = signature.bounds[0]-13
    for i, mat in enumerate(SUNSET):
        bar = rect(left,38.15-2.1*i,left+9,39.95-2.1*i)
        yield 'Paper tape computer · stripe',mat,bar,-.11,.04


def write_decals(path, palette):
    """Export a 1:1 vector print proof with outlined lettering and open holes."""
    def ring_path(ring):
        # The removable face runs from z=13 to z=300. SVG measures down from its top.
        return 'M'+' '.join(f'{x:.3f},{300-z:.3f}' for x,z in list(ring.coords)[:-1])+'Z'

    with path.open('w',encoding='utf-8') as f:
        print('<svg xmlns="http://www.w3.org/2000/svg" width="490mm" height="287mm" '
              'viewBox="0 0 490 287" fill-rule="evenodd">',file=f)
        print('<title>Turing 01 · Revision B · Walnut face decals</title>',file=f)
        print('<desc>View from the front. Print at 100 percent. Check the fit on the actual '
              'parts before cutting out the two labels and their openings.</desc>',file=f)
        for name, mat, shape, _, _ in decals():
            data = ''.join(ring_path(r) for p in polygons(shape) for r in [p.exterior,*p.interiors])
            # The paper fitting guide starts at this path, after the reel label.
            marker = ' id="Panel"' if mat=='espresso' else ''
            print(f'<path{marker} fill="{palette[mat][0]}" d="{data}"><title>{name}</title></path>',file=f)
        print('</svg>',file=f)


def fascia():
    # Cut all apertures through the front. Keep the acrylic separate.
    panel('front', 'front', 0, DECK, APERTURE, openings())
    add('front','Smoke acrylic · 390 × 150','smoke',rounded((245,T+3.175/2,191),(390,3.175,150),4,'y'))
    add('front','Clear slit cover · 100 × 30','clear',rounded((245,T+2.03/2,73),(100,2.03,30),2,'y'))
    for name, mat, shape, y, depth in decals(installed=True):
        add('front',name,mat,[plate(p,y,depth) for p in polygons(shape)])
    for shape, width, name, y in [(APERTURE,3.1,'Window',-.34),(SLIT,2,'Instruction slit',0)]:
        add('front',name+' · dark bezel','ink',
            plate(shape.buffer(width).difference(shape),y-.72,1.44))
        add('front',name+' · lip','brass',
            plate(shape.buffer(width+.57).difference(shape.buffer(width)),y-.36,.72))
    # Dark sight screen behind the spools, clear of hubs, optical mount and LEDs.
    mask = outline(376,140,62,245,195,n=24)
    for x in [133,357]:
        mask = mask.difference(Point(x,191).buffer(15))
    for x in (200,262,290):
        mask = mask.difference(Point(x,167.5).buffer(2.85))
    mask = mask.difference(rect(214,120,276,142))
    add('mask','Camera shade · optional finish','black',
        rounded((245,44,136.5),(95,.75,41),2,'y'))
    add('mask','Window backing · optional finish','black',plate(mask,109,.75))


def controls():
    # Optional Adafruit 5545 on the inside of the removable face.
    add('front','PCF8574 · 3.3 V I²C controls expander','#182039',
        rounded((166,T+2.8,37),(25.5,1.6,17.7),1.8,'y'))
    add('front','PCF8574 · mounting pads','black',
        [cyl((x,T+1,37),1.85,2) for x in (156,176)])
    add('front','PCF8574 · contact pads','gold',
        [ring((166+2.54*(i-3.5),T+3.67,z),.92,.48,.14,n=16)
         for i in range(8) for z in (30.4,43.6)])
    add('front','PCF8574 · expander IC','black',box((166,T+4.5,37),(6.4,1.8,5)))
    add('front','PCF8574 · I²C sockets','white',
        [box((x,T+5.1,37),(4.5,3,6.5)) for x in (156,176)])
    for x, name in KEYS:
        add('front',name+' · switch barrel','black',cyl((x,7,37),7.9,14))
        add('front',name+' · collar','steel',tm.boolean.difference([
            cyl((x,T+1.9,37),9.75,3.8,n=6), cyl((x,T+1.9,37),8,4)], engine='manifold'))
        add('front',name+' · bezel','ink',cyl((x,-1.45,37),9.65,2.9,n=64))
        add('front',name+' · trim','brass',ring((x,-3.075,37),8.8,8.25,.35,n=64))
        mat = 'red' if x==141 else '#4a3e37'
        add('front',name+' · momentary button',mat,cyl((x,-4.375,37),7.5,2.95,n=64))
        add('front',name+' · spades','brass',
            [box((x+s*3,16.5,37),(.6,5,3)) for s in (-1,1)])
        tri = Polygon([(-2.1,-3),(-2.1,3),(3,0)])
        marks = [[tri], [rect(-2.5,-2.65,-.75,2.65),rect(.75,-2.65,2.5,2.65)],
                 [translate(tri,-.85,0),rect(2.65,-3,3.7,3)],
                 [rect(-2.5,-2.5,2.5,2.5)]]
        add('front',name+' · key symbol','cream',
            [plate(translate(p,x,37),-5.9,.1) for p in marks[(x-75)//22]])
    add('front','Speed · encoder','steel',[box((371,T+6,37),(13,12,13)),cyl((371,T-8.5,37),3,17)])
    add('front','Speed · hub','ink',ring((371,-8,37),9.5,3.05,14,n=64))
    add('front','Speed · transparent grip','knob',[
        ring((371,-8,37),11,9.5,14,n=64),cyl((371,-15.7,37),11,1.4,n=64)]+
        [cyl((371+11*cos(a),-8,37+11*sin(a)),.42,13,n=8) for a in np.arange(36)*pi/18])
    add('front','Speed · pointer','cream',plate(LineString([(371,37),(375.6,45.5)]).buffer(.64),-16.46,.12))


def contents():
    for x, name, phase in [(133,'Left',30),(357,'Right',30+degrees(.34))]:
        # In a front view an increase in phase rotates +X toward +Z.
        for part, y, rx in [('female',38.8,-90), ('male',105.2,90)]:
            m = stl('reels/reel-'+part,(x,y,191),(rx,-phase,0))
            add('reels',name+' reel · '+part+' half','ivory',m)
    # Byte display shows 0000 0001 for command 12, as in the cutaway.
    holes = outline(96,21,3,245,167.5)
    for i in range(8):
        x = 206.5+11*i
        holes = holes.difference(Point(x,167.5).buffer(2.6))
        bit = str(128 >> i)
        add('display','LED '+bit+' · bezel','brass',ring((x,36.9,167.5),3.85,2.55,1.2))
        add('display','LED '+bit,'lit' if i==7 else 'amber',[
            ball((x,34.3,167.5),2.5),cyl((x,37.6,167.5),2.5,6.6)])
        add('display','Bit '+bit,'cream',label(bit,x,160.6,2.45,37.5,True))
        add('display','LED · series resistor','#8bc2cb',cyl((x,42,164.3),1.02,5.5,'x',16))
        add('display','LED · leads','steel',[cyl((x+u,42.075,167.5),.25,2.35,n=8) for u in [-1.27,1.27]])
    add('display','Byte display · face','ink',plate(holes,38.85,2.7))
    add('display','Byte display · back','black',rounded((245,44,167.5),(96,1.5,21),3,'y'))
    for x in [200,290]:
        add('display','Display standoff','black',cyl((x,(UPPER_IN+44.75)/2,167.5),2.2,UPPER_IN-44.75))
        add('display','Display screw','steel',cyl((x,37.1,167.5),1.65,.8))


def build():
    enclosure()
    fascia()
    controls()
    contents()
