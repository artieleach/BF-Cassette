"""Full-size Turing 01 base and riser patterns. All coordinates in mm, front left origin."""
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor

import build_templates as art
from build_templates import (DARK, INK, MUTED, PAPER, RULE, RUST, TEAL, calibration,
                             centered, cross, diamond, fill, line, notes, page, path,
                             scale_bar, start, stripes, stroke, text)
from shell import CLEAT, DECK, DEPTH, SCREW_X, T, W

# Keep every complete mounting pattern on a single sheet, even at the narrow
# gap between the second guide and the drive. The split lines are paper only.
SPLITS = (0, 137.5, 313.5, W)
MARGIN = 4
GUIDES = (38, 128, 362, 452)
RISERS = ((83, 'L'), (407, 'R'))
SHADE = '#F0EADC'
WALL = '#E8ECEA'


def frame(x, y, w, h, color=MUTED, radius=0, shade=None, weight=.16):
    stroke(weight, color)
    if shade:
        art.c.setFillColor(HexColor(shade))
    if radius:
        art.c.roundRect(x, y, w, h, radius, fill=bool(shade))
    else:
        art.c.rect(x, y, w, h, fill=bool(shade))


def mark(x, y, check=False):
    if check:
        stroke(.30, RUST)
        art.c.circle(x, y, 3.2)
    cross(x, y, 2.5, .20)


def shell():
    # The 5.16 mm shadow shows where the shell sits. The datum is the full base.
    for y in (0, DEPTH-T):
        fill(0, y, W, T, WALL)
    for x in (0, W-T):
        fill(x, T, T, DEPTH-2*T, WALL)
    for x in (SCREW_X, W-SCREW_X):
        for y in (SCREW_X, DEPTH-SCREW_X):
            frame(x-CLEAT/2, y-CLEAT/2, CLEAT, CLEAT, shade=SHADE)
            centered(x, y-1.1, 'C', 9, 'Bold')
    frame(0, 0, W, DEPTH, weight=.22)
    centered(245, DEPTH-3.5, 'REAR EDGE    /    SERVICE COVER', 8, 'Mono')
    centered(245, 1.6, 'FRONT EDGE    /    CONTROLS', 8, 'Mono')
    for x in (71, 406):
        centered(x, 9.5, 'FRONT    /    ALIGN TO EDGE OF BASE', 9, 'Mono', TEAL)


def transport():
    # Feet in assembly/transport.py and hardware/feed and hardware/drive.
    for i, x in enumerate(GUIDES, 1):
        for edge, y, label_y in [(20, 27, 36.2), (102, 117, 105.6)]:
            frame(x-9, edge, 18, 22, radius=1.6)
            centered(x, label_y, 'G'+str(i), 9, 'Bold')
        for y in (51, 91):
            centered(x, y, f'X {x}', 8, 'Mono', MUTED)
    for y, side in [(33, 'Front'), (111, 'Rear')]:
        frame(138, y-5, 52, 10)
        centered(164, y-1, side+' feed post', 8.4, 'Bold')
    # Dancer feet sit on the raised blocks. Do not project those pilots down.
    for x, side in RISERS:
        for y, d, which in [(24.5, 16, 'F'), (103.5, 24, 'R')]:
            frame(x-27.5, y, 55, d, radius=1.6, shade=SHADE)
            centered(x, y+d/2+1, side+which+'   /   Riser', 10.5, 'Bold')
            centered(x, y+d/2-4, 'POSITION ONLY', 8, 'Mono', MUTED)
        centered(x, 80, 'Spring roller', 10.5, 'Bold')
        centered(x, 62.5, f'X {x}', 9, 'Mono', MUTED)
    # Reference line in the open gap, not a paper join.
    for a, b in ((16, 131), (145, 186), (322, 474)):
        art.c.setDash(.45, 1.5)
        line(a, 72, b, 72, .18, MUTED)
        art.c.setDash()
    centered(164, 80, 'Feed axis', 10.5, 'Bold')
    centered(164, 62.5, 'X 164', 9, 'Mono', MUTED)
    centered(341, 75, 'Y 72', 8, 'Mono', MUTED)


def optics():
    # Supports and illustrative lamp brackets in assembly/optics.py.
    for x in (187.35, 302.65):
        frame(x-CLEAT/2, 8, CLEAT, CLEAT, shade=SHADE)
        centered(x, 13.25, 'M', 9, 'Bold')
    frame(191, 38, 108, 68, radius=1.5, shade=SHADE)
    centered(245, 84, 'Reader bed', 15, 'Display')
    centered(245, 76, '108 × 68 mm    /    POSITION ONLY', 9, 'Mono', MUTED)
    centered(245, 65, 'Center at X 245, Y 72', 10, 'Bold')
    centered(245, 57, 'Left edge 191    /    Front edge 38', 9, 'Body', MUTED)
    for y, label in [(17, 'Symbol'), (110, 'Code')]:
        frame(218.5, y-4, 53, 8)
        centered(245, y-1, label+' lamp', 8.3, 'Bold')
    centered(245, 26, 'Check both lamp brackets before marking.', 9, 'Body', RUST)


def power():
    # Boundaries of the actual shim and converter ears, not cut lines.
    path([(139,155),(189,155),(189,203.5),(184,208.5),(144,208.5),(139,203.5)],
         MUTED, .16, True)
    centered(164, 186, 'Feed motor', 11, 'Bold')
    centered(164, 180, 'Bracket + shim', 9.5, 'Body')
    centered(164, 174, 'CHECK SLOTS', 8, 'Mono', RUST)
    centered(164, 148.5, 'Front face at Y 155', 9, 'Mono', MUTED)
    frame(227, 164.5, 46, 27, radius=2.4)
    # Each 8 mm ear overlaps the housing by 1 mm.
    for x, sign in [(227, -1), (273, 1)]:
        p = art.c.beginPath()
        p.moveTo(x, 172)
        p.lineTo(x+4*sign, 172)
        p.arcTo(x+7*sign if sign<0 else x+sign, 172,
                x+sign if sign<0 else x+7*sign, 178, -90, sign*90)
        p.lineTo(x+7*sign, 181)
        p.arcTo(x+7*sign if sign<0 else x+sign, 178,
                x+sign if sign<0 else x+7*sign, 184, 180 if sign<0 else 0, sign*90)
        p.lineTo(x, 184)
        stroke(.16, MUTED)
        art.c.drawPath(p)
    centered(250, 181, 'Converter', 11, 'Bold')
    centered(250, 175, '12 V to 5 V', 9.5)
    centered(250, 169, 'CHECK TABS', 8, 'Mono', RUST)
    centered(250, 158, '52 mm between centers', 9, 'Mono', MUTED)
    centered(250, 145, 'Fit the bare brackets first.', 10, 'Bold')
    centered(250, 138, 'Check shaft alignment and cable clearance.', 9.5)
    centered(250, 131, 'Transfer the holes from your actual hardware.', 9.5)


def deck(tile=None):
    shell()
    transport()
    optics()
    power()
    # Do not let a partial cross from an adjacent sheet show in the overlap.
    for x in GUIDES:
        if tile is None or SPLITS[tile] < x < SPLITS[tile+1]:
            for y in (27, 117):
                for dx in (-4.6, 4.6):
                    mark(x+dx, y)
    if tile in (None, 1):
        for a,b,rows,verify in [(144,184,(33,111),False), (149,179,(167,197),True),
                                (224,276,(178,),True), (230,260,(17,110),True)]:
            for x in (a,b):
                for y in rows:
                    mark(x, y, verify)

    text(25, 198, 'Poplar base', 19, 'Display', TEAL)
    text(25, 189, f'{W} × {DEPTH} × {DECK} mm    /    TOP FACE', 10, 'Mono')
    text(25, 176, 'Stand at the front of the machine.', 11, 'Bold')
    notes(25, 168, ['Read X from the left and Y from the front.',
                    'The dotted line follows the paper at Y 72.',
                    'G1 to G4 are the four fixed guides.'], 10, 6.5)
    text(330, 198, 'Drill key', 17, 'Display', TEAL)
    text(330, 187, '20    Plain crosses', 11, 'Bold')
    text(377, 187, 'Guide and feed post pilots', 10.5)
    text(330, 178, '10    Ringed crosses', 11, 'Bold', RUST)
    text(377, 178, 'Check the actual parts before drilling', 10.5)
    text(330, 165, 'Shaded footprints locate the wood blocks. Trace their edges only.', 10.5, 'Bold')
    notes(330, 157, ['C marks a corner cleat. M marks a mirror support.',
                    'Use the separate riser patterns for the spring roller posts.',
                    'Mark centers only. Choose the pilot bit to suit each screw.'], 10, 6.5)
    if tile is not None:
        for seam in SPLITS[1:3]:
            art.c.setDash(3, 1.8)
            line(seam, 0, seam, DEPTH, .18, TEAL)
            art.c.setDash()
            for y in (10, 83, 141, 211):
                diamond(seam, y)
        for x, label in zip((25, 148, 330), ('B1   /   LEFT', 'B2   /   CENTER', 'B3   /   RIGHT')):
            text(x, 132, label, 9, 'Mono', TEAL)


def tile_page(size, i, paper):
    title = ['Left side', 'Drive and reader', 'Right side'][i]
    page(size, f'B{i+1} / {title}')
    pw, ph = art.pw, art.ph
    text(15, ph-19, f'B{i+1}', 18, 'Display', TEAL)
    text(30, ph-19, title, 15, 'Display')
    text(pw-15, ph-18, paper+'    /    100%    /    TOP FACE', 9, 'Mono', MUTED, 'right')
    a = SPLITS[i] - (MARGIN if i else .5)
    b = SPLITS[i+1] + (MARGIN if i<2 else .5)
    left, bottom = (pw-(b-a))/2, (ph-DEPTH-1)/2
    assert min(left,bottom)>=12
    art.c.saveState()
    p = art.c.beginPath()
    p.rect(left, bottom, b-a, DEPTH+1)
    art.c.clipPath(p, stroke=0, fill=0)
    art.c.translate(left-a, bottom+.5)
    deck(i)
    art.c.restoreState()
    text(15, 19, ['Keep the right overlap.', 'Trim the left join. Keep the right overlap.',
                  'Trim the left join.'][i], 10.5, 'Bold')
    text(15, 13.5, 'Match the diamonds. Use dashed lines for paper only.', 9, 'Body', MUTED)
    scale_bar(pw-65, 16)
    art.c.showPage()


def banner(size, name, paper, label):
    page(size, name)
    y=art.ph
    stripes(15, y-20)
    text(40, y-19.6, 'TURING 01   /   REV B', 10, 'Mono', TEAL)
    text(art.pw-15, y-19.6, paper+'   /   1:1   /   mm', 10, 'Mono', MUTED, 'right')
    text(15, y-33, name, 24, 'Display')
    text(art.pw-15, y-32, label, 10, 'Body', MUTED, 'right')
    line(15, y-39, art.pw-15, y-39, .23, RULE)


def overview(x, y, width):
    # Schematic assembly index. The full-size drawing never scales.
    factor = width/W
    h = DEPTH*factor
    for i,(a,b) in enumerate(zip(SPLITS, SPLITS[1:])):
        frame(x+a*factor, y, (b-a)*factor, h, TEAL, shade=PAPER if i!=1 else WALL)
        cx = x+(a+b)*factor/2
        centered(cx, y+h/2+1, 'B'+str(i+1), 13, 'Display', TEAL)
        centered(cx, y+h/2-5, ('LEFT','CENTER','RIGHT')[i], 8, 'Mono')
    centered(x+width/2, y+h+3, 'REAR', 8, 'Mono', MUTED)
    centered(x+width/2, y-5.2, 'FRONT    /    YOU ARE HERE', 8.5, 'Mono', TEAL)


def guide(size, paper):
    banner(size, 'Base template', paper, '490 × 220 mm poplar deck and four riser tops')
    pw, ph = art.pw, art.ph
    calibration(pw-65, ph-96)
    text(15, ph-51, '1    Check the scale', 15, 'Display', TEAL)
    text(15, ph-61, 'Print this page first at Actual size (100%), single-sided.', 11, 'Bold')
    notes(15, ph-68, [
        'Turn off Fit, Shrink, mirroring and borderless expansion.',
        'Check the 50 mm square both ways and the 100 mm rule.',
        'Use the same settings on the other four pages.'
    ], 10, 5.7, 120)
    scale_bar(16, ph-93, 100)
    line(15, ph-103, pw-15, ph-103, .23, RULE)
    text(15, ph-114, '2    Join pages 2, 3 and 4', 15, 'Display', TEAL)
    overview(15, ph-160, 73)
    text(96, ph-125, 'Work from left to right.', 11, 'Bold')
    notes(96, ph-132, [
        'Trim B2 and B3 on the left dashed line.',
        'Overlap each onto the sheet to its left.',
        'Match all four diamonds, then tape the seam.',
        'Check the outer rectangle measures 490 × 220.',
        'Trim to that border. Tape to the top of the base',
        'with the controls edge toward you.'
    ], 10, 5.7, 99)
    diamond(99.5, ph-169.5)
    text(107, ph-170.5, 'Diamonds and dashes are for paper only.', 9.7, 'Bold', TEAL)
    h = (ph-279.4)/2
    line(15, 100+h, pw-15, 100+h, .23, RULE)
    text(15, 89+h, '3    Mark centers on the top face', 15, 'Display', TEAL)
    pitch=16+h/5
    for i,(title,desc) in enumerate([
        ('20 plain crosses   /   Guide and feed posts',
         'Check the printed feet over the marks. Transfer the centers through the paper with an awl.'),
        ('10 ringed crosses   /   Feed motor, converter and lamps',
         'Check the shim, slots, tabs and lamp brackets first. Mark through the real parts if they differ.'),
        ('Shaded areas   /   Placement only',
         'Trace corners for the reader bed, mirror blocks, cleats and risers. Use page 5 on the risers.')
    ]):
        y = 78+h-pitch*i
        if i<2:
            mark(19, y-2, bool(i))
        else:
            frame(15, y-5, 8, 6, shade=SHADE)
        text(29, y, title, 10.5, 'Bold', RUST if i==1 else DARK)
        text(29, y-6, desc, 9.6, limit=pw-44)
    line(15, 32, pw-15, 32, .2, RULE)
    text(15, 25, 'Drill shallow pilots only. The crosses mark centers and the rings flag fit checks.', 10.5, 'Bold')
    notes(15, 19, [
        'Choose the pilot bit and depth for the actual fastener. Test on scrap and use a depth stop.',
        'Keep the tips inside the 13 mm deck. The screw clearances in the printed feet are larger than the pilots.'
    ], 9.5, 5.2, pw-30)
    art.c.showPage()


def riser_patterns(x, y, gap):
    """All four top faces. Lower edges point toward the front controls."""
    for i, (_,side) in enumerate(RISERS):
        a=x+i*(55+gap)
        for b, d, offset, name, edge in [
                (y,16,11,'F','FRONT'), (y+30,24,5,'R','REAR')]:
            frame(a, b, 55, d, weight=.22)
            for u in (7.5, 47.5):
                mark(a+u, b+offset)
            centered(a+27.5, b+offset-1.2, side+name+'    /    TOP', 9.5, 'Bold', TEAL)
            centered(a+27.5, b+(15 if d==24 else 3.4), edge+'   55 × '+str(d), 8.2, 'Mono', MUTED)
        centered(a+27.5, y+20.8, 'LEFT    /    SUPPLY' if i==0 else 'RIGHT    /    TAKE-UP', 9, 'Mono', TEAL)


def coordinates(x, y, width, pt=9.6, step=7.2):
    data = [
        ('Deck part', 'X from left', 'Y from front', 'Qty'),
        ('G1 and G2', '33.4, 42.6, 123.4, 132.6', '27, 117', '8'),
        ('G3 and G4', '357.4, 366.6, 447.4, 456.6', '27, 117', '8'),
        ('Feed posts', '144, 184', '33, 111', '4'),
        ('Feed motor', '149, 179', '167, 197', '4'),
        ('Converter', '224, 276', '178', '2'),
        ('Lamp brackets', '230, 260', '17, 110', '4'),
    ]
    for i, row in enumerate(data):
        v=y-i*step
        if i%2==0:
            fill(x, v-step*.32, width, step, WALL if i==0 else PAPER)
        for j,(s,f) in enumerate(zip(row, (.02,.28,.652,.915))):
            text(x+f*width, v, s, pt, 'Bold' if not i or not j else 'Body',
                 RUST if i>=4 and j==0 else DARK, limit=width*(.25,.36,.26,.08)[j])


def blocks_page(size, paper):
    banner(size, 'Riser templates', paper, 'Page 5    /    Spring roller posts')
    pw, ph = art.pw, art.ph
    text(15, ph-51, 'Keep these eight holes off the base.', 14, 'Display', RUST)
    notes(15, ph-59, [
        'Each block is 27 mm high. Cut out the four paper rectangles. Match each code to its footprint on the base.',
        'Tape to the top faces with the text upright as you face the front. Keep the deeper blocks at the rear.',
    ], 10, 5.7, pw-30)
    riser_patterns((pw-135)/2, ph-128, 25)
    centered(pw/2, ph-136, 'FRONT EDGE    /    CONTROLS', 9, 'Mono', TEAL)
    notes(15, ph-146, [
        'Each pair is 40 mm apart, 7.5 mm from the ends and 5 mm from the edge facing the paper path.',
        'Fit the two inner post faces 63 mm apart. Check roller travel before fixing the blocks to the base.'
    ], 9.7, 5.6, pw-30)
    h=(ph-279.4)/2
    line(15, 120+h, pw-15, 120+h, .23, RULE)
    text(15, 110+h, 'Deck center check', 15, 'Display', TEAL)
    text(15, 102+h, 'Measure in millimeters from the front left corner. Pair each X with every Y in its row.', 10)
    coordinates(15, 92+h, pw-30)
    text(15, 40+h, 'The last three rows are fit checks. Confirm all 30 centers before drilling.', 9.6, 'Bold', RUST)
    notes(15, 30+h, [
        'The reel motors sit on shelves. The Pi, drivers and camera rails attach to the upper back.',
        'The sensor boards sit above the rear risers. These parts have no deck holes.'
    ], 9.6, 5.5, pw-30)
    text(15, 14, 'TURING 01    /    BASE    /    REV B', 8.5, 'Mono', MUTED)
    scale_bar(pw-65, 16)
    art.c.showPage()


def home(name, size):
    paper='US LETTER' if name=='Letter' else name
    start(name, size, 'Base template')
    guide(size, paper)
    for i in range(3):
        tile_page(size, i, paper)
    blocks_page(size, paper)
    art.c.save()


def plotter():
    # ARCH C fits the entire deck and all four independent blocks at full size.
    size=(24*inch, 18*inch)
    start('18x24', size, 'Base template')
    page(size, 'Base and risers / All patterns')
    x=(art.pw-W)/2
    stripes(x, 427)
    text(x+28, 427, 'TURING 01    /    REV B    /    18 × 24 IN', 15, 'Mono', TEAL)
    text(x, 405, 'Base template', 38, 'Display')
    text(x+W, 430, 'ACTUAL SIZE    /    100%    /    MILLIMETERS', 15, 'Mono', TEAL, 'right')
    scale_bar(x+W-100, 417, 100)
    text(x+W, 405, 'Print single-sided. Turn off all scaling and mirroring.', 14, 'Bold', RUST, 'right')
    art.c.saveState()
    art.c.translate(x, 173)
    deck()
    art.c.restoreState()

    calibration(x, 106)
    text(x+65, 150, 'Before drilling', 19, 'Display', TEAL)
    notes(x+65, 140, [
        'Check the square and 100 mm rule. Trim to the 490 × 220 outline and tape to the top face.',
        'Line up all four edges with the front toward you. Mark pilot centers through the paper.',
        'Check printed feet, motor slots, lamp brackets and converter tabs against the actual parts.',
        'Test the pilot size on scrap. Set a depth stop so the bit and screws stay inside the 13 mm deck.'
    ], 13.5, 8.5, 224)
    line(x, 95, x+284, 95, .23, RULE)
    text(x, 84, 'Deck center check', 18, 'Display', TEAL)
    text(x+284, 84, 'Front left origin. Pair each X with every Y in the row.', 12.5, 'Body', MUTED, 'right')
    coordinates(x, 72, 284, 12.5, 8.4)
    text(x, 12.5, 'The last three rows are fit checks. The reel motor shelves, Pi, driver boards and camera rails mount above the deck.',
         12.5, 'Body', MUTED, limit=284)

    u=x+319
    text(u, 150, 'Spring roller risers', 19, 'Display', TEAL)
    text(u, 139, 'These eight holes go in the tops of the 27 mm blocks.', 14, 'Bold', RUST)
    riser_patterns(u+12, 74, 32)
    centered(u+83, 66, 'FRONT EDGE    /    CONTROLS', 10, 'Mono', TEAL)
    notes(u, 53, [
        'Trim the four patterns. Match their codes to the shaded areas above.',
        'Keep the text upright from the front. The deeper blocks go at the rear.',
        'Each pair is 40 mm apart and 5 mm from the edge facing the paper.',
        'Check for 63 mm between the inner faces of each pair of posts.',
        'Check free roller travel before securing the blocks.'
    ], 13, 8.3, 171)
    art.c.showPage()
    art.c.save()


if __name__=='__main__':
    home('Letter', letter)
    home('A4', A4)
    plotter()
