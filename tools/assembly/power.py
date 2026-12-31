"""Revision B motor stacks and indicative controller fit, in millimetres.

Motor, bracket, coupler and hub envelopes follow the side section in
build_cutaway.py.  Driver and Pi positions follow its front view.  Connector
details, fasteners, cable routes, cleats and standoffs are illustrative.
"""

from math import cos, pi, sin

import numpy as np
import trimesh as tm
from shapely.geometry import Point, box as rect

from case import label, plate, screw
from geometry import add, ball, box, cyl, extrude, outline, ring, rounded, stl, tube
from shell import UPPER_IN


def _cut(solid, *tools):
    return tm.boolean.difference([solid, *tools], engine="manifold")


def _screws(group, label, points, r=2.6, axis="y", direction=-1):
    """Recessed hex heads. Points lie on the clamped face."""
    normal = np.eye(3)["xyz".index(axis)] * direction
    head = _cut(cyl(normal * r * .32, r, .64*r, axis, 20),
                cyl(normal * r * .61, r * .49, .42*r, axis, 6))
    add(group, label, "steel", [head.copy().apply_translation(p) for p in points])
    add(group, label + " · sockets", "black",
        [cyl(p + normal * r * .41, r * .48, .019*r, axis, 6) for p in points])


def _motor(tag, x, front, z):
    """The bracket front face is 3 mm forward of the NEMA 17 face."""
    def put(name, mat, *meshes):
        add("motors", tag + " · " + name, mat, list(meshes))

    floor = z - 30.25
    face = front + 3
    # Matching through-slots in the L foot and printed shim.
    foot = _cut(rounded((x, front+26.75, floor+1.5), (50, 53.5, 3), 3),
                *(rounded((x+dx, front+27, floor+1.5), (4.2, 35.2, 5), 2.1)
                  for dx in (-15, 15)))
    corners = [(x+dx, front, z+dz)
               for dx in (-15.5, 15.5) for dz in (-15.5, 15.5)]
    plate = _cut(rounded((x, front+1.5, floor+27.125), (50, 3, 48.25), 2.8, "y"),
                 cyl((x, front+1.5, z), 11.6, 5),
                 *(cyl((u, front+1.5, w), 1.8, 5, n=16) for u, _, w in corners))
    put("Slotted motor bracket", "#48515a", plate, foot)
    _screws("motors", tag + " · bracket screws",
            [(x+dx, front+dy, floor+3) for dx in (-15, 15) for dy in (12, 42)],
            3.15, "z", 1)
    _screws("motors", tag + " · motor face screws", corners)

    slices = [face+7, *(face+8+3*i+d for i in range(9) for d in (-.175, .175)),
              face+33]
    put("NEMA 17 stepper", "#28313b",
        *(rounded((x, (lo+hi)/2, z), (41.7, hi-lo, 41.7), 5, "y")
          for lo, hi in zip(slices[::2], slices[1::2])))
    put("Motor end caps", "aluminum",
        *(rounded((x, face+d, z), (42, 7, 42), 4, "y") for d in (3.5, 36.5)),
        ring((x, face-1, z), 11, 2.65, 2))
    put("Motor laminations", "#38434d",
        *(rounded((x, face+8+3*i, z), (41.82, .35, 41.82), 5.1, "y")
          for i in range(9)))
    put("Bearing cap", "steel", ring((x, face-2.15, z), 6, 2.65, .3),
        cyl((x, face+40.18, z), 8, .36))
    put("5 mm motor shaft", "chrome", cyl((x, face-12, z), 2.5, 24),
        cyl((x, face+40.45, z), 2.5, .18))
    _screws("motors", tag + " · motor casing bolts",
            [(u, face+40, w) for u, _, w in corners], 2.25, "y", 1)
    put("Winding connector", "cream",
        rounded((x, face+36, z+22.5), (12, 5, 3), .8))
    put("Connector collar", "black", box((x, face+36, z+24.5), (10, 4, 1)))


def _reel(tag, x, phase):
    # Shelf dimensions and elevation use the section through the left motor.
    add("motors", tag + " · motor shelf", "ply",
        box((x, 141.5, 155.875), (62, 57, 9.75)))
    add("motors", tag + " · shelf cleat", "wood",
        box((x, UPPER_IN-6.35, 144.65), (62, 12.7, 12.7)))
    _screws("motors", tag + " · cleat fixings",
            [(x+dx, UPPER_IN-12.7, 144.65) for dx in (-23, 23)], 3.25)
    _motor(tag, x, 116, 191)

    bolts = [(x+6.35*cos(phase+i*pi/2), 102, 191+6.35*sin(phase+i*pi/2))
             for i in range(4)]
    flange = _cut(ring((x, 107.7, 191), 9.5, 2.55, 5),
                  *(cyl((u, 107.7, w), 1.51, 6, n=20) for u, _, w in bolts))
    add("motors", tag + " · aluminium reel hub", "aluminum",
        [flange, ring((x, 112.7, 191), 7, 2.55, 5)])
    add("motors", tag + " · radial set screw", "black",
        cyl((x, 112.7, 198.24), 1.55, .48, "z", 12))
    add("motors", tag + " · M3 × 8 shanks", "steel",
        [cyl((u, 106, w), 1.48, 8, n=16) for u, _, w in bolts])
    _screws("motors", tag + " · reel hub screws", bolts, 2.65)


def _feed():
    add("motors", "Feed · 1.75 mm alignment shim", "pla",
        stl("feed/shim-1.75", origin=(164, 155, 13)))
    _motor("Feed", 164, 155, 45)
    # Shaft ends at y=132 and y=134 leave the specified 2 mm gap.
    turns = np.linspace(0, 6*pi, 144)
    slit = tube([(164+8.75*cos(t), 127.5+11*t/(6*pi), 45+8.75*sin(t))
                 for t in turns], .49, 8)
    add("motors", "Feed · 5 to 8 mm flex coupling", "aluminum",
        _cut(cyl((164, 133, 45), 9, 25), slit,
             cyl((164, 126.5, 45), 4.01, 13), cyl((164, 139, 45), 2.51, 14)))
    add("motors", "Feed · coupling set screws", "black",
        [cyl((164, y, 54.18), 1.7, .36, "z", 12) for y in (124, 142)])


def _board(tag, center, size, mounts, *, stacked=()):
    """Keep the board face at depth 160 and size standoffs to the upper back."""
    x, z = center
    w, h = size
    board_back = 161.6
    add("electronics", tag + " · board", "pcb",
        rounded((x, 160.8, z), (w, 1.6, h), 2, "y"))
    add("electronics", tag + " · standoffs", "brass",
        [cyl((u, (board_back+UPPER_IN)/2, v), 2.4, UPPER_IN-board_back, n=6)
         for u, v in mounts])
    _screws("electronics", tag + " · board screws",
            [(u, 160, v) for u, v in mounts if u not in stacked], 2.15)


def _pi():
    _board("Raspberry Pi 4B", (245, 221), (85, 56),
           [(x, z) for x in (206, 264) for z in (196.5, 245.5)], stacked=(206,))
    add("electronics", "Pi · GPIO insulator", "black",
        box((235, 158.5, 245.5), (51, 3, 5.2)))
    pins = [(235+2.54*(i-9.5), 245.5+d) for i in range(20) for d in (-1.27, 1.27)]
    add("electronics", "Pi · 40 GPIO contacts", "gold",
        [box((x, 154.4, z), (.64, 5.2, .64)) for x, z in pins])
    add("electronics", "Pi · through-hole pads", "brass",
        [cyl((x, 161.7, z), .88, .2, n=10) for x, z in pins])

    add("electronics", "Pi · processor and memory", "black",
        [rounded((x, 159, z), (w, 2, h), .4, "y")
         for x, z, w, h in ((240, 221, 16, 16), (215, 221, 10, 10),
                            (259, 216, 10, 11), (237, 208, 11, 6), (257, 234, 9, 9))])
    add("electronics", "Pi · heat spreader", "aluminum",
        rounded((240, 157.75, 221), (13, .5, 13), .7, "y"))
    add("electronics", "Pi · surface components", "#dbc498",
        [box((x, 159.55, z), (2, .9, 1))
         for x in (208, 222, 251, 266) for z in range(208, 239, 8)])
    add("electronics", "Pi · rear socket", "steel",
        rounded((210, 162.45, 221), (15, 1.7, 13), .6, "y"))
    add("electronics", "Pi · USB and Ethernet shields", "aluminum",
        [rounded((280, 152, z), (17.5, 16, 13.8), .65, "x")
         for z in (203, 220, 237)])
    add("electronics", "Pi · port openings", "black",
        [box((288.81, 152, 203), (.12, 11, 11))] +
        [box((288.81, y, z), (.12, 5.6, 12)) for y in (148.5, 155.5)
         for z in (220, 237)])
    add("electronics", "Pi · USB inserts", "#3565a3",
        [box((288.93, y, 237), (.12, 1.75, 10)) for y in (150, 157)])
    add("electronics", "Pi · power and display ports", "aluminum",
        [rounded((x, 157.7, 195), (10, 4.6, 6), .8, "z") for x in (216, 230, 245)])


def _powerblock():
    """USB-C PowerBlock over physical pins 1–12. Connector offsets are approximate."""
    def put(name, mat, meshes):
        add("power", "PowerBlock · " + name, mat, meshes)

    put("22 × 56 mm controller", "#125388",
        rounded((213.5,147.8,221),(22,1.6,56),2.8,"y"))
    put("Insulated spacers", "cream",
        [cyl((206,154.3,z),2.35,11.4,n=6) for z in (196.5,245.5)])
    _screws("power","PowerBlock · mounting screws",
            [(206,147,z) for z in (196.5,245.5)],2)
    # The female connector straddles both rows of the Pi header.
    put("2 × 6 socket · Pi pins 1–12", "black",
        box((217.22,150.2,245.5),(14.56,3.2,5.08)))
    put("Solder joints", "steel",
        [cyl((210.87+i*2.54,146.75,245.5+d),.81,.5,n=12)
         for i in range(6) for d in (-1.27,1.27)])
    put("5 V input · USB-C", "aluminum",
        rounded((205.8,145,208),(7.6,4,9.6),1,"x"))
    put("Power switch IC and controller", "ink",
        [box((x,146.2,z),(w,1.6,h)) for x,z,w,h in
         ((219.8,201,5.3,5.6),(212,231,4,3.3),(208,224,3,2.4))])
    put("Auxiliary contacts · 5 V IN, S1/S2, switched OUT", "gold",
        [ring((x,146.91,z),.99,.57,.18,n=16)
         for z,cols in ((239,(205,207.54,212,214.54,219,221.54)),
                        (196,(212,214.54,217))) for x in cols])
    put("Surface components", "#debd86",
        [box((x,146.55,z),(1,.9,1.9)) for x in (205,207,209,215) for z in (228,234)])
    put("Status LED and switch plugs", "black",
        [box((220.27,142,z),(5.1,10,2.54)) for z in (230.5,233.4)])
    put("Silkscreen", "white",
        label("PowerBlock",212.1,217,2.08,147) + label("USB-C",215,208,1.65,147,True)
        + label("LED",220.2,236.2,1.4,147,True) + label("SW",217,227.6,1.4,147,True)
        + label("IN",206.3,241.2,1.35,147,True) + label("S1 S2",213.3,241.2,1.28,147,True)
        + label("OUT",220.2,241.2,1.35,147,True))


def _driver(tag, x):
    z = 266.5
    _board(tag + " · 54 × 19 mm carrier", (x, z), (54, 19),
           [(x-23, z-5.75), (x+23, z+5.75)])
    add("electronics", tag + " · A4988", "#5dab85",
        rounded((x+2, 155.8, z), (20.4, 1.6, 15.2), .6, "y"))
    add("electronics", tag + " · driver chip and headers", "black",
        [box((x+2, 154.4, z), (5.2, 1.2, 5.2))] +
        [box((x+2, 158.3, z+d), (20.3, 3.4, 2.4)) for d in (-6.35, 6.35)])
    pads = [(x+2+2.54*(i-3.5), z+d) for i in range(8) for d in (-6.35, 6.35)]
    add("electronics", tag + " · contact pads", "gold",
        [cyl((u, y, w), .79, .3, n=10) for u, w in pads for y in (154.85, 161.75)])
    add("electronics", tag + " · trimmer", "steel",
        cyl((x-4, 153.95, z), 1.95, 2.1, n=16))
    add("electronics", tag + " · current adjustment", "black",
        box((x-4, 152.87, z), (2.9, .06, .6)))
    add("electronics", tag + " · capacitor", "#26374a",
        cyl((x+18, 154.5, z), 3.15, 11, n=24))
    add("electronics", tag + " · capacitor top", "aluminum",
        cyl((x+18, 148.91, z), 2.8, .18, n=24))
    add("electronics", tag + " · capacitor vents", "#4e5357",
        [box((x+18, 148.795, z), size) for size in ((3, .05, .25), (.25, .05, 3))])
    add("electronics", tag + " · connector block", "black",
        box((x-16, 157.5, z+4), (10.4, 5, 3)))
    add("electronics", tag + " · signal resistors", "#648ba1",
        [cyl((x-16, 159, z-d), .95, 6, "x", 12) for d in (1, 4.5)])
    add("electronics", tag + " · resistor bands", "ink",
        [ring((x-i, 159, z-d), 1, .95, .52, "x", 12)
         for d in (1, 4.5) for i in (14, 15, 16, 18)])


def _lead(points, r, bend=7, *, available=None):
    """Round harness bends while keeping the straight runs parallel."""
    route = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        b = np.array(b, float)
        u, v = (q - b for q in (a, c))
        p, q = (b + d*min(.45, bend/np.linalg.norm(d)) for d in (u, v))
        route.extend((1-t)**2*p + 2*t*(1-t)*b + t*t*q for t in np.linspace(0, 1, 6))
    route.append(points[-1])
    if available is not None:
        length = np.linalg.norm(np.diff(route, axis=0), axis=1).sum()
        assert length <= available, f"Route requires {length:.1f} mm of a {available} mm lead"
    return tube(route, r, 8)


def _leads():
    for driver, motor, d, h, label in ((63, 133, 155, 216, "Supply"),
                                        (245, 164, 194, 70, "Feed"),
                                        (427, 357, 155, 216, "Take-up")):
        for i, shade in enumerate(("#2b8e89", "#eab343", "#c5422e", "black")):
            start = driver-12.19-2.54*i
            end = motor+2*(i-1.5)
            # Keep the centre loom ahead of the rear step and beside the shelf.
            column = end+13 if motor == 164 else end
            arc = 282+(i if driver < motor else 3-i)*1.75
            path = [(start, 157, 272), (start, 157, arc), (column, 157, arc)]
            if motor == 164:
                path += [(column, 157, 80.4-1.8*i), (end, 164, 80.4-1.8*i),
                         (end, d, 80.4-1.8*i)]
            else:
                path += [(column, d, h+7)]
            path += [(end, d, h)]
            add("electronics", label + " · motor leads", shade, _lead(path, .68))
    add("electronics", "Camera · USB plug", "black",
        rounded((296.935, 148.5, 220), (16.13, 7, 14), 1.5, "x"))
    add("electronics", "Camera · USB cable", "#33383b",
        _lead([(305, 148.5, 220), (316, 148.5, 220), (316, 142, 146),
               (245, 142, 146), (245, 120, 133), (245, 107, 133)], 1.85, 12))
    add("electronics", "Byte display · loom", "#393434",
        _lead([(262, 44.75, 167.5), (262, 121, 167.5), (253, 134, 167.5),
               (253, 134, 245.5), (253, 147.8, 245.5)], 2.05, 11))
    add("electronics", "Pi · harness connectors", "black",
        [box((x, 149.8, 245.5), (w, 4, 5)) for x,w in
         ((227.4,4.8),(232.5,4.8),(238.8,7.4),(252.8,15))])
    for i, (pin, driver, shade) in enumerate(((227.4, 63, "#c79654"),
                                              (232.5, 245, "#ce6535"),
                                              (238.8, 427, "#467d7c")), 1):
        add("electronics", f"M{i} · control loom", shade,
            _lead([(pin, 147.8, 245.5), (pin, 143, 245.5), (pin, 143, 253),
                   (driver-14, 143, 253), (driver-14, 154, 259), (driver-14, 160, 259)], 1.2))


def _rear_plate():
    """Power subassembly carried by the removable lower cover.

    The jack accepts the 0.080 inch acrylic. Shim the rocker to 2.5 mm.
    """
    jack = Point(304, 48).buffer(6.95, quad_segs=32).intersection(rect(290,41.6,318,54.4))
    rocker = Point(362,48).buffer(10.1, quad_segs=32).union(rect(360.9,37,363.1,39))
    led = Point(333,48).buffer(2.6, quad_segs=24)
    panel = outline(130,54,4,333,48).difference(jack).difference(rocker).difference(led)
    add("power", "Rear power plate · 130 × 54 × 2.03", "#263537",
        plate(panel, 221.015, 2.03))
    for x in (276,390):
        for z in (29,67):
            screw("power", x,222.03,z,-1)

    # Rotate the lettering to read from the back of the machine.
    def legend(s, x, z, height, mono=False):
        return [m.apply_transform(tm.transformations.rotation_matrix(pi,[0,0,1]))
                 .apply_translation((x,222.03,0)) for m in label(s,0,z,height,0,mono)]

    add("power", "Rear legends · one switch and status LED", "cream",
        legend("12 V DC   5 A",304,66.5,3.75) + legend("CENTER +",295,29.8,2.7,True)
        + legend("POWER",362,66.5,3.75) + legend("STATUS",333,57,2.6,True)
        + legend("UNPLUG WHEN DARK",348,29.8,2.7,True))
    add("power", "Rear plate · status marks", "gold",
        [box((333,222.07,z),(12,.08,.65)) for z in (40,63)])

    # A ninth yellow indicator, independent of the eight byte display outputs.
    add("power", "PowerBlock · yellow 5 mm status LED", "lit",
        [cyl((333,221.75,48),2.5,3.5), ball((333,223.5,48),2.5),
         cyl((333,219.5,48),2.95,1)])
    add("power", "STATUS · anode and cathode", "steel",
        [cyl((333+dx,216,48),.25,6,n=12) for dx in (-1.27,1.27)])
    add("power", "STATUS · 1 kΩ series resistor", "#8bc2cb",
        cyl((331.73,210,48),1.05,6,n=16))
    add("power", "STATUS · resistor bands", "ink",
        [ring((331.73,y,48),1.1,1.05,.44,n=16) for y in (208,209,210,212)])

    # 17.6 mm jack with a 20 mm flange, compressed seal and double-flat shank.
    body = Point(304,48).buffer(6.88, quad_segs=32).intersection(rect(290,41.7,318,54.3))
    add("power", "Tensility 54-00526 · 12 V input jack", "black", [
        plate(body,216.65,10.92), ring((304,222.86,48),6.85,2.8,1.5),
        ring((304,224.86,48),10,2.8,2.5)])
    add("power", "Inlet · center pin", "brass", cyl((304,224.11,48),1.04,4))
    add("power", "Inlet · seal", "rubber", ring((304,222.82,48),8.3,7,1.58))
    add("power", "Inlet · lock washer", "steel", ring((304,219.25,48),9.05,7.05,1.5))
    add("power", "Inlet · M14 nut", "steel",
        _cut(cyl((304,216.75,48),20/np.sqrt(3),3.5,"y",6),
             cyl((304,216.75,48),7.05,4)))
    add("power", "Inlet · solder tabs", "brass",
        [box((304,209.85,z),(3,2.68,.55)) for z in (48,53)])

    # The external supply group continues the DC lead at (240,294,12).
    add("power", "12 V · 5.5 × 2.1 mm center-positive plug", "steel",
        ring((304,225.1,48),2.74,1.07,5.9))
    add("power", "12 V · plug grip", "rubber",
        [cyl((304,237.05,48),5.5,18), cyl((304,250.05,48),3.6,8)])
    add("power", "12 V · molded strain relief", "black",
        [ring((304,247.05+1.9*i,48),4.45-.15*i,3.6,1) for i in range(4)])
    add("power", "Single external cable · 12 V DC, 5 A", "rubber",
        _lead([(304,254.05,48),(304,275,48),(276,294,22),(240,294,12)],2.45,17))

    # Würth 471017268143, sheet 1. Two isolated contact pairs.
    add("power", "DPST · backing shim to 2.5 mm", "black",
        plate(Point(362,48).buffer(13).difference(rocker),219.765,.47))
    add("power", "Würth 471017268143 · DPST power switch", "black",
        [cyl((362,214.13,48),9.9,15.8),cyl((362,223.03,48),11.75,2),
         box((362,220.78,37.6),(2,2.5,.9))])
    for x, name in ((358.1,"A · 12 V"), (365.9,"B · PowerBlock dry contact")):
        add("power", "DPST · pole " + name, "brass",
            [box((x,201.98,z),(4.8,8.5,.8)) for z in (43,48)])
        # Example insulated quick-disconnect envelopes. Leave a slot for the
        # 4.8 × 0.8 tab and a bore for the corresponding lead in each ferrule.
        for z in (43,48):
            sleeve = outline(6.4,3.9,.85,x,z).difference(rect(x-2.45,z-.46,x+2.45,z+.46))
            add("power", f"Insulated socket · {name} · z{z}", "#435469" if x<362 else "#6c5489", [
                plate(sleeve,201.73,8),
                ring((x,195.48,z),1.87,1.05,4.5)])
    pose = tm.transformations.rotation_matrix(.14,[1,0,0])
    def tilt(m):
        return m.apply_transform(pose).apply_translation((362,225.8,48))
    add("power", "DPST · maintained rocker", "#434a4e",
        tilt(rounded((0,0,0),(14.2,1.3,16),5,"y")))
    add("power", "DPST · I / O", "cream",
        [tilt(box((0,.7,3.6),(.85,.1,4))),tilt(ring((0,.7,-3.6),1.88,1.25,.1))])


def _adapter():
    """External 12 V supply. Representative casing and shortened cable runs."""
    def put(name, mat, meshes):
        add("adapter", "Adafruit 352 · "+name, mat, meshes)
    for z, height, name in [(6.85,11.7,"lower shell"),(19.75,12.5,"upper shell")]:
        put(name, "#292e33", rounded((135.5,294,z),(115,50,height),5))
    put("case seam", "rubber", rounded((135.5,294,13.1),(114,49,.8),4.6))
    put("feet","rubber",[cyl((x,y,.5),3,1,"z") for x in (87,184) for y in (276,312)])
    put("DC lead","rubber",_lead([(240,294,12),(225.24,294,7.9),(213,294,7.9)],2.45))
    put("output strain relief","black",[
        cyl((203,294,7.9),3.26,20,"x"),
        *[ring((194.7+i*2.7,294,7.9),5.25-.27*i,3.27,1.55,"x") for i in range(7)]])
    put("line cord connector","black",[
        rounded((68,294,13),(20,19,12),3,"x"),cyl((51,294,13),4.7,14,"x")])
    put("AC cord · shortened","rubber",
        _lead([(44,294,13),(28,294,13),(9,294,3.3),(-56,294,3.3),(-172,324,3.3)],3.2,8))
    put("rating label","ink",rounded((135.5,294,26.06),(83,34,.12),2))
    def mark(text, y, h, mono=False):
        return [m.apply_transform(tm.transformations.euler_matrix(-pi/2,0,pi))
                 .apply_translation((135.5,y,26.12)) for m in label(text,0,0,h,0,mono)]
    put("12 V DC · 5 A", "white", mark("AC / DC",284,3,True)+
        mark("12 V   5 A",294,6.3)+mark("60 W    /    DC OUT",304,2.8,True))
    put("output stripe","gold",box((174,294,26.18),(.72,29,.12)))
    put("moulded grip","pla",
        [rounded((x,294,26.2),(1.1,36,.4),.5) for x in (84,87,90,93,178,181,184,187)])


def _converter():
    """Konnected USB-C version. Body 46 × 27 × 14, holes 52 mm apart."""
    add("power", "Konnected · 12 V to 5 V, 3 A USB-C converter", "#30383c",
        rounded((250,178,20),(46,27,14),2.4))
    ears = []
    for x in (224,276):
        tab = outline(8,12,3,x,178).difference(Point(x,178).buffer(1.75))
        # Trim the inner edge of each tab at the side of the housing.
        tab = tab.difference(rect(227,160,273,196))
        ears.append(extrude(tab,(0,0,14.2),2.4))
    add("power", "Converter · mounting ears", "black", ears)
    _screws("power","Converter · fixings",[(x,178,15.4) for x in (224,276)],2.7,"z",1)
    add("power", "Converter · label", "cream", rounded((250,178,27.07),(40,22,.14),1.25))
    def marking(s, y, h, mono=False):
        return [m.apply_transform(tm.transformations.euler_matrix(-pi/2,0,pi))
                 .apply_translation((250,y,27.14)) for m in label(s,0,0,h,0,mono)]
    add("power", "Converter · ratings", "ink",
        marking("DC / DC",171.8,3.4) + marking("12 V IN",178.3,2.7,True)
        + marking("5 V   3 A   USB-C",184,2.5,True))
    add("power", "Converter · stripe", "orange", box((250,175,27.18),(36,.62,.08)))
    add("power", "PowerBlock · right-angle USB-C power plug", "rubber",
        [rounded((196,145,206),(12,6,15),2,"y"),cyl((195,145,196),2.65,5,"z")])
    add("power", "PowerBlock · captive 5 V cable", "#33383b",
        _lead([(227,178,21),(195,178,21),(195,145,21),(195,145,193.5)],
              1.85,11,available=350))


def _power():
    """Red is unswitched 12 V, orange is switched 12 V, black is return."""
    _rear_plate()
    _converter()
    _powerblock()

    def wire(name, color, points, r=1, *, available=None):
        add("power",name,color,_lead(points,r,6,available=available))

    for i, mat in enumerate(("red","black")):
        pole = "positive" if not i else "return"
        h = 48+5*i
        add("power", "Input split · "+pole, "#603735" if not i else "rubber",
            cyl((304,192,h),2.45,10))
        wire("Inlet · "+pole,mat,[(304,208.51,h),(304,197,h)])
        wire("Unswitched converter · "+pole,mat,
             [(273,176+5*i,20),(288-5*i,176+5*i,20),(288-5*i,176+5*i,h),
              (302.8,176+5*i,h),(302.8,187,h)],.86,available=120)
    wire("DPST · pole A input","red",
         [(305.2,187,48),(305.2,172,48),(358.1,172,48),(358.1,197.73,48)])
    wire("Switched 12 V · motors and reader lights","orange",
         [(358.1,197.73,43),(358.1,185,43),(319.5,185,42.75),(319.5,174,42.75)])
    wire("Common return · motors and reader lights","black",
         [(304,187,54.5),(304,183,54.5),(304,176,62),(324.5,176,62),(324.5,176,42.75),(324.5,174,42.75)],.93)

    # Separate pairs terminate on the PowerBlock. Neither shares a 12 V splice.
    for i in range(2):
        u = 219 + 2.54*i
        x = 331.73 + 2.54*i
        y = 123 + 2*i
        z = 142 + 2*i
        wire("STATUS · LED " + ("−" if i else "+ via 1 kΩ"), "#397d80" if i else "#ebad21",
             [(x,207+6*i,48),(x,193,48),(x,193,69),(x,y,69),(x,y,z),
              (u,y,z),(u,y,233.4),(u,137,233.4)],.64)
        x = 343 + 2*i
        y = 129 + 2*i
        z = 147 + 2*i
        wire("PowerBlock · SWITCH " + str(i+1), "#795595" if i else "#ac88b5",
             [(365.9,197.73,43+5*i),(365.9,189+2*i,43+5*i),(365.9,189+2*i,72+2*i),
              (x,189+2*i,72+2*i),(x,y,72+2*i),(x,y,z),(u,y,z),(u,y,230.5),(u,137,230.5)],.64)

    # Lamp leads in optics.py partner the driver feeds at the two splices.
    for i, mat in enumerate(("orange","black")):
        x = 319.5 + 5*i
        z = 252 + i*1.9
        depth = 164 + i*5
        add("power", "Driver and lamp splice · "+("return" if i else "switched 12 V"),
            "rubber" if i else "#8a3a1b", cyl((x,168,42.75),2.1,12))
        add("power", "A4988 distribution · "+("GND" if i else "switched VMOT"), mat,
            [_lead([(x,162,44),(x,155,44),(x,155,z),(x,depth,z)], .85),
             _lead([(78+2*i,161.6,265),(78+2*i,depth,265),(78+2*i,depth,z),
                    (442+2*i,depth,z),(442+2*i,depth,265),(442+2*i,161.6,265)], .68),
             _lead([(260+2*i,depth,z),(260+2*i,depth,265),
                    (260+2*i,161.6,265)], .68)])


def build():
    _reel("Supply", 133, pi/6)
    _reel("Take-up", 357, pi/6 + .34)
    _feed()
    _pi()
    for i, x in enumerate((63, 245, 427), 1):
        _driver(f"M{i}", x)
    _leads()
    _power()
    _adapter()
