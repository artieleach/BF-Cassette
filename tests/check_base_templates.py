"""Verify the printed deck and riser geometry independently of the PDF generator."""
from itertools import product
from pathlib import Path

import pymupdf as pdf

DOCS = Path(__file__).resolve().parents[1] / 'docs'
MM = 72 / 25.4
DECK, FRONT, REAR = (490, 220), (55, 16), (55, 24)
RISERS = [FRONT, FRONT, REAR, REAR]
# Millimetres from the front left, looking down onto each separate workpiece.
guides = [x + dx for x in (38, 128, 362, 452) for dx in (-4.6, 4.6)]
centers = {
    DECK: [*product(guides, (27, 117)), *product((144, 184), (33, 111)),
           *product((149, 179), (167, 197)), (224, 178), (276, 178),
           *product((230, 260), (17, 110))],
    FRONT: [(7.5, 11), (47.5, 11)],
    REAR: [(7.5, 5), (47.5, 5)],
}
# Both sides of each paper join extend 4 mm past the trim line.
tiles = [(-.5, 141.5), (133.5, 317.5), (309.5, 490.5)]


def mm(*points):
    return tuple(round(p / MM, 2) for p in points)


def size(box):
    return mm(box.width, box.height)


def check_marks(box, visible, paths):
    strokes = []
    rings = []
    for path in paths:
        if size(path['rect']) == (6.4, 6.4):
            mid = (path['rect'].tl + path['rect'].br) * .5
            if mid in visible:
                rings.append(mm(mid.x - box.x0, box.y1 - mid.y))
        if round(path['width'] / MM, 3) != .20:
            continue
        for kind, *points in path['items']:
            if kind != 'l':
                continue
            a, b = points
            mid = (a + b) * .5
            if mid in visible:
                x, y = mm(mid.x - box.x0, box.y1 - mid.y)
                strokes.append((x, y, *mm(abs(a.x - b.x), abs(a.y - b.y))))
    expected = [(x, y, w, h) for x, y in centers[size(box)]
                if pdf.Point(box.x0 + x*MM, box.y1 - y*MM) in visible
                for w, h in [(5, 0), (0, 5)]]
    assert sorted(strokes) == sorted(expected), (size(box), strokes)
    fit_checks = centers[DECK][20:] if size(box) == DECK else []
    assert sorted(rings) == sorted((x,y) for x,y in fit_checks
                                   if pdf.Point(box.x0 + x*MM, box.y1 - y*MM) in visible)


for stock, paper in [('Letter', (215.9, 279.4)), ('A4', (210, 297)), ('18x24', (609.6, 457.2))]:
    large = stock == '18x24'
    with pdf.open(DOCS / f'Base-Template-{stock}.pdf') as doc:
        assert len(doc) == (1 if large else 5)
        for key, val in [('PrintScaling', '/None'), ('Duplex', '/Simplex')]:
            assert doc.xref_get_key(doc.pdf_catalog(), 'ViewerPreferences/' + key)[1] == val
        for page in doc:
            assert size(page.rect) == paper
            paths = page.get_drawings(extended=True)
            lines = [d for d in paths if d['type'] == 's']
            sizes = [size(d['rect']) for d in lines if d['level'] == 0]
            assert (50 if page.number else 100, 0) in sizes
            if page.number == 0:
                assert (50, 50) in sizes
                if not large:
                    continue
            tiled = not large and page.number in (1, 2, 3)
            art = [d for d in lines if d['level'] == int(tiled)]
            boxes = [d['rect'] for d in art if round(d['width'] / MM, 3) == .22
                     and size(d['rect']) in centers]
            wanted = [DECK, *RISERS] if large else [DECK] if tiled else RISERS
            assert sorted(map(size, boxes)) == sorted(wanted), (stock, page.number, boxes)
            for box in boxes:
                if tiled:
                    clip, = [d['scissor'] for d in paths if d['type'] == 'clip']
                    assert mm(clip.x0 - box.x0, clip.x1 - box.x0) == tiles[page.number - 1]
                    assert mm(box.y1 - clip.y1, box.y1 - clip.y0) == (-.5, 220.5)
                    assert page.rect.contains(clip)
                    check_marks(box, clip, art)
                else:
                    assert page.rect.contains(box)
                    check_marks(box, box, art)
    print(stock, 'scale, deck coverage, 30 deck centers and 8 riser centers passed.')
