"""Rev B web, four fixed guides, two spring returns and the pinch drive."""
from math import asin, atan2, ceil, cos, floor, hypot, pi, sin
from runpy import run_path

import numpy as np
import trimesh as tm

from geometry import ROOT, add, box, cyl, orient, ring, rounded, stl, tube

# A positive radius puts the printed surface against the cylinder.
# Wound diameters follow the illustration in build_cutaway.py.
ROLLERS = [(133, 191, 33), (38, 59.35, 6.35), (83, 79, -14), (128, 59.35, 6.35),
           (362, 59.35, 6.35), (407, 79, -14), (452, 59.35, 6.35), (357, 191, 31.6)]
HALF = .05
GUIDE_FACETS = 80
DRIVE_FACETS = 112  # $fn in tape-drive.scad


def web_path():
    """Tabulate distance, center and print-side normal along the web, in XZ.

    Solve tangents to radii offset by half the stock thickness. Preserve true
    arc lengths so the 8 mm row pitch holds even around the tension roller.
    """
    rolls = [(x, z, r + np.sign(r)*HALF) for x, z, r in ROLLERS]
    knots = []
    length = 0.

    def station(x, z, r, angle):
        nx, nz = -sin(angle), cos(angle)
        knots.append((length, x-r*nx, z-r*nz, nx, nz))

    for (x, z, r), (u, v, s) in zip(rolls, rolls[1:]):
        d = hypot(u-x, v-z)
        angle = atan2(v-z, u-x) - asin((s-r)/d)
        if knots:
            turn = (angle-previous+pi) % (2*pi) - pi
            assert 0 < turn*r and abs(turn) < pi
            # Match every crossed vertex of the contact cylinder. An unrelated
            # tessellation would cut tiny chords through the roller surface.
            step = 2*pi/GUIDE_FACETS if r > 0 else -2*pi/DRIVE_FACETS
            end = previous + turn
            first, last = floor(previous/step+1e-9)+1, ceil(end/step-1e-9)
            for t in [k*step for k in range(first, last)] + [end]:
                length += (t-previous)*r
                station(x, z, r, t)
                previous = t
        else:
            station(x, z, r, angle)
        if x == 128:
            origin = length + 245 - x
        length += (d*d - (s-r)**2)**.5
        station(u, v, s, angle)
        previous = angle
    path = np.array(knots)
    path[:, 0] -= origin
    return path


def ribbon(path, y0, y1, bottom, top):
    """Sweep a rectangular section through all the supplied tangent frames."""
    p, n = path[:, 1:3], path[:, 3:5]
    v = np.empty((len(path), 4, 3))
    for i, (y, offset) in enumerate(((y0, top), (y1, top), (y0, bottom), (y1, bottom))):
        v[:, i, 0], v[:, i, 2] = (p+n*offset).T
        v[:, i, 1] = y
    faces = [(0, 1, 3), (0, 3, 2)]
    for i in range(0, 4*(len(path)-1), 4):
        for a, b in [(0, 1), (1, 3), (3, 2), (2, 0)]:
            faces.extend(((i+a, i+a+4, i+b+4), (i+a, i+b+4, i+b)))
    end = 4*(len(path)-1)
    faces.extend(((end, end+3, end+1), (end, end+2, end+3)))
    return tm.Trimesh(v.reshape(-1, 3), faces, process=False)


def paper():
    # Match the 160 facets of each Ø60 barrel and both reel phases in case.py.
    for (x, z, radius), phase in [(ROLLERS[0], pi/6), (ROLLERS[-1], pi/6+.34)]:
        roll = ring((x, 72, z), radius, 30, 58, n=160)
        roll.apply_transform(tm.transformations.rotation_matrix(-phase, (0, 1, 0), (x, 72, z)))
        add('paper', f'Wound paper · Ø{2*radius:g} mm', 'paper', roll)
        add('paper', f'Winding edges · x{x}', '#d3bfa0',
            [ring((x, 42.99, z), r, r-.065, .02, n=96)
             for r in np.arange(30.32, radius-.05, .32)])

    reader = run_path(ROOT / 'software' / 'paper_tape.py')
    path = web_path()
    # Reserve the top 15 µm for the thermal print to avoid overlapping the
    # pinch bearings and keep the full stack within the 52.9–53 mm envelope.
    stock = HALF - .015
    add('paper', '58 mm paper · printed side up', 'paper', ribbon(path, 43, 101, -HALF, stock))

    def mark(start, width, y, height):
        # Split decals at exactly the same bends as the paper below.
        stop = start + width
        ends = np.array([np.interp([start, stop], path[:, 0], col) for col in path.T]).T
        inside = path[(path[:, 0] > start) & (path[:, 0] < stop)]
        return ribbon(np.vstack([ends[0], inside, ends[1]]), y, y+height, stock, HALF)

    dots, symbols = [], []
    for row, ch in enumerate('S' + reader['DEMOS']['bb2'] + 'E'):
        s = (12-row)*8
        for lane, bit in enumerate(reader['marks'](row, ch)):
            if bit == '1':
                dots.append(mark(s-1.45, 2.9, 61+4*lane-1.45, 2.9))
        for j, pixels in enumerate(reader['FONT'][ch]):
            begin = None
            for i, bit in enumerate(f'{pixels:05b}0'):
                if bit == '1' and begin is None:
                    begin = i
                if bit == '0' and begin is not None:
                    # Mirror y + z = 126 puts the nearest row of ink at the top.
                    symbols.append(mark(s+(begin-2.5)*.74, (i-begin)*.74, 53+(j-3.5)*.74, .74))
                    begin = None
    add('paper', 'BB(2) · nine code lanes', 'ink', dots)
    add('paper', 'BB(2) · command 12 under cursor', 'ink', symbols)


def part(name, mat, mesh):
    add('transport', name, mat, mesh)


def bearing(x, y, z, name):
    c = (x, y, z)
    part(name+' · 608 races', 'chrome', [
        ring(c, 11, 9.6, 7), ring(c, 5.9, 4, 7)])
    part(name+' · shield', 'steel', ring(c, 9.6, 5.9, 6.54))


def screws(name, x, y, z, dx, length):
    heads, slots = [], []
    for u in (x-dx, x+dx):
        # Only the portion above the timber is shown.
        heads.extend([cyl((u, y, z-length/2), 1.72, length, 'z', 16),
                      cyl((u, y, z+1), 3.15, 2, 'z', 28)])
        slots.extend([box((u, y, z+2.02), (3.9, .72, .04)),
                      box((u, y, z+2.02), (.72, 3.9, .04))])
    part(name+' · #6 screws', 'steel', heads)
    part(name+' · Phillips recesses', 'ink', slots)


def guides():
    for x in (38, 128, 362, 452):
        name = f'Guide · x{x}'
        part(name+' · acetal rod', 'white', cyl((x, 72, 59.35), 6.35, 68, n=GUIDE_FACETS))
        for side, y in [('front', 42), ('rear', 102)]:
            label = name+' · '+side
            part(label+' socket', 'pla', stl('feed/guide-post', (x, y, 13), (0, 0, 180 if y == 42 else 0)))
            screws(label, x, 27 if y == 42 else 117, 18.2, 4.6, 5.2)


def drive():
    x = 164
    for z, name in [(45, 'Capstan'), (64, 'Pinch')]:
        part(name+' · Ø8 × 120 shaft', 'chrome', cyl((x, 72, z), 4, 120))
        part(name+' · shaft retainers', 'steel',
             [ring((x, y, z), 5.8, 4, 2.4) for y in (26.5, 117.5)])
    part('Drive · grooved capstan', 'pla', stl('drive/capstan', (x, 45, 45), (-90, 0, 0)))
    part('Pinch · center spacer', 'pla', stl('drive/center-spacer', (x, 55.5, 64), (-90, 0, 0)))
    for side, post, tire, spacer, rotation in [('front', 38, 52, 38.5, 0), ('rear', 106, 92, 95.5, 180)]:
        label = 'Drive · '+side
        part(label+' post', 'pla', stl('drive/feed-post', (x, post, 13), (90, 0, rotation)))
        screws(label, x, 33 if post == 38 else 111, 20, 20, 7)
        bearing(x, 31.5 if post == 38 else 112.5, 45, 'Capstan · '+side)
        bearing(x, tire, 64, 'Pinch · '+side)
        part('Pinch · '+side+' spacer', 'pla', stl('drive/side-spacer', (x, spacer, 64), (-90, 0, 0)))
        # 11.5 mm groove root, loaded tire tangent to the web at 52.9 mm.
        torus = tm.creation.torus(6.825, 1.075, major_sections=DRIVE_FACETS, minor_sections=12)
        part(label+' · #9 tire', 'rubber', orient(torus, 'y').apply_translation((x, tire, 45)))


def spring(name, x, side):
    """Light extension spring from stationary axle to upper anchor."""
    y = 72 + side*49
    hook = [(x+4.6*cos(t), y, 79+4.6*sin(t)) for t in np.linspace(.55, -1.5*pi, 26)]
    coil = [(x+2.1*cos(t), y+2.1*sin(t), 87+24*t/(24*pi)) for t in np.linspace(0, 24*pi, 145)]
    eye = [(x+2.1*cos(t), y, 117+2.1*sin(t)) for t in np.linspace(-pi/2, pi*1.16, 17)]
    part(name+' · return spring', 'chrome', tube(hook+coil+eye, .36, 7))
    part(name+' · anchor pin', 'steel', [cyl((x, y-8.75*side, 117), 1.5, 22.5),
                                         cyl((x, y+3.5*side, 117), 3, 2),
                                         ring((x, y-18.75*side, 117), 3.2, 1.8, 2.5, n=6)])
    part(name+' · anchor slot', 'ink', box((x, y+4.52*side, 117), (3.3, .04, .7)))


def limits(name, x):
    """Illustrative flag and slot sensors behind the rear spring post."""
    part(name+' · opaque flag', 'black', [ring((x, 117, 79), 5.75, 4, 2),
                                         box((x+12.75, 117, 79), (15.5, 1.2, 4.2))])
    part(name+' · limit board', 'pcb', rounded((x+18, 123, 71), (16, 1.6, 62), 1.5, 'y'))
    for z, label in [(64, 'tension'), (95, 'slack')]:
        part(name+' · '+label+' sensor', 'black', [
            box((x+23, 118.1, z), (4, 8.2, 7)),
            box((x+16, 114.8, z), (10, 1.6, 7)),
            box((x+16, 120.3, z), (10, 3.8, 7))])
        part(name+' · '+label+' terminals', 'brass', [
            cyl((x+13+i*3, 124.6, z), .74, 1.6, n=10) for i in range(4)])


def tension(x):
    name = 'Supply tension' if x == 83 else 'Take-up tension'
    part(name+' · roller', 'pla', stl('drive/dancer-roller', (x, 41, 79), (-90, 0, 0)))
    part(name+' · Ø8 × 120 axle', 'chrome', cyl((x, 72, 79), 4, 120))
    part(name+' · axle retainers', 'steel',
         [ring((x, y, 79), 5.8, 4, 2) for y in (19.5, 29, 115, 124.5)])
    for side, sign, rotation in [('front', -1, 0), ('rear', 1, 180)]:
        label = name+' · '+side
        post = (x, 72+31.5*sign, 40)
        part(label+' post', 'pla', stl('drive/dancer-post', post, (90, 0, rotation)))
        depth = 16 if side == 'front' else 24
        part(label+' riser', 'wood', rounded((x, post[1]+sign*depth/2, 26.5), (55, depth, 27), 1.6))
        screws(label, x, 72+36.5*sign, 47, 20, 7)
        bearing(x, 72+27.5*sign, 79, label)
        spring(label, x, sign)
    limits(name, x)


def build():
    guides()
    drive()
    for x in (83, 407):
        tension(x)
    paper()
