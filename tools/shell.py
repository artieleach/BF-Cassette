"""Revision B millwork, in mm. Run this file to export the shop cut list."""
import csv
from pathlib import Path
from typing import NamedTuple

# Use measured stock and the net build-up of a bonded, trimmed test strip.
T = 5.16  # PureBond 1727, nominal 0.203 in
BAND = .50
W, TOP, DECK = 490, 300, 13
BODY, DEPTH, STEP = 180, 220, 88
UPPER_IN, LOWER_IN = BODY-T, DEPTH-T
LID, SIDE_DEPTH, SIDE_HEIGHT = BODY-2*T, DEPTH-2*T, TOP-DECK-T
SAW_WIDTH = W-2*BAND
CLEAT = 12.7
SCREW_X = T + CLEAT/2
KERF = 3
SHEET = (48*25.4, 24*25.4)


class Panel(NamedTuple):
    name: str
    length: float  # finished dimension along the grain
    cross: float   # finished dimension across the grain
    bands: int     # two ends, plus top on vertical full-width panels
    origin: tuple  # lower left of blank on the sheet, walnut face up

    @property
    def blank(self):
        return (SAW_WIDTH if self.bands else self.length,
                self.cross - (BAND if self.bands == 3 else 0))

    @property
    def strips(self):
        if not self.bands:
            return ()
        # Fit both ends first. The continuous top strip covers the end grain.
        return (self.blank[1],)*2 + ((self.length,) if self.bands == 3 else ())


# Crosscut two lengths from the 48-inch sheet, then rip each group.
second = SAW_WIDTH+KERF
side_start = LID + STEP-DECK-BAND + DEPTH-BODY + 3*KERF
PANELS = {
    'front': Panel('Removable front', W, TOP-DECK, 3, (0, 0)),
    'upper': Panel('Upper back', W, TOP-STEP, 3, (0, TOP-DECK-BAND+KERF)),
    'lid': Panel('Lid', W, LID, 2, (second, 0)),
    'lower': Panel('Lower service cover', W, STEP-DECK, 3, (second, LID+KERF)),
    'return': Panel('Step return', W, DEPTH-BODY, 2, (second, LID+STEP-DECK-BAND+2*KERF)),
    'left': Panel('Left side', SIDE_DEPTH, SIDE_HEIGHT, 0, (second, side_start)),
    'right': Panel('Right side', SIDE_DEPTH, SIDE_HEIGHT, 0, (second+SIDE_DEPTH+KERF, side_start)),
}


def export(path):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        out = csv.writer(f)
        out.writerow(['Part','Qty','Stock','Thickness mm','Saw along grain mm','Saw across mm',
                      'Finished along grain mm','Finished across mm','Band edges in order',
                      'Net strips mm','Sheet X mm','Sheet Y mm','Notes'])
        for key, p in PANELS.items():
            note = {
                'front': 'Mark apertures from finished edges. Add 13 mm to heights from panel bottom for case coordinates.',
                'upper': 'Utility face inside. Keep both rear brackets clear.',
                'lower': '100 × 34 opening, R4. Viewed from the back, center 157 from finished left and 35 from bottom (case x 333, height 48).',
                'return': 'Walnut faces up. Fits between upper back inner plane and service cover inner plane.',
                'lid': 'Walnut faces up. Fit between the front and upper back.',
                'left': 'Walnut face up, front at right. Remove 40 × 212 from upper left.',
                'right': 'Walnut face up, front at left. Remove 40 × 212 from upper right.',
            }[key]
            edges = {0:'None', 2:'Left, right', 3:'Left, right, top'}[p.bands]
            out.writerow([p.name, 1, 'PureBond 1727 walnut', T, *[f'{n:.2f}' for n in (*p.blank, p.length, p.cross)],
                          edges, ' + '.join(f'{n:.2f}' for n in p.strips),
                          *[f'{n:.2f}' for n in p.origin], note])
        out.writerow(['Deck', 1, 'PureBond 2915 poplar', DECK, W, DEPTH, W, DEPTH, 'None', '',
                      '', '', 'Separate sheet. Paint exposed edges satin black.'])


if __name__ == '__main__':
    export(Path(__file__).resolve().parents[1]/'docs/Cut-List.csv')
