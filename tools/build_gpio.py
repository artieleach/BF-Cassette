"""Render the Pi 4B wiring card from the physical pin plan in hardware/GPIO.csv."""
import csv
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = landscape(letter)
INK, TEAL, MID, LINE = '#142A2B', '#006857', '#40575A', '#CFDBD8'
POWER, DRIVE, PB, BYTE, SENSOR, PANEL = (
    '#A63F20', TEAL, '#70468F', '#8C5204', '#1C5D9B', '#146878')
PAPER = '#FFFFFF'
TINT = {POWER: '#FCE9DF', DRIVE: '#E2F2EC', PB: '#F0E8F6',
        BYTE: '#FFF1CB', SENSOR: '#E5EFFB', PANEL: '#E4F4F7', MID: '#F1F4F3'}


def read_header():
    with (ROOT / 'hardware/GPIO.csv').open(encoding='utf-8-sig', newline='') as file:
        rows = list(csv.DictReader(file))
    pins = {int(row['Pin']): row for row in rows}
    gpio = [int(row['BCM']) for row in rows if row['BCM']]
    assert len(rows) == 40 and set(pins) == set(range(1, 41))
    assert sorted(gpio) == list(range(28)), 'Missing or duplicated BCM number'
    return pins


def signal(row):
    """Keep each contact legible at print size, using at most two short lines."""
    function = row['Function']
    if function in ('Shutdown', 'Status'):
        return PB, (row['Notes'].split()[-1], row['Direction'].upper())
    if function == 'Enable':
        return DRIVE, ('EN', 'LOW')
    if function in ('SDA1', 'SCL1'):
        return PANEL, ('I2C', function)
    if function in ('3V3', '5V'):
        return POWER, (function,)
    if function in ('GND', 'ID_SD', 'ID_SC', 'Unused'):
        return MID, ('SPARE' if function == 'Unused' else function,)
    group, value = function.split()
    color = BYTE if group == 'LED' else SENSOR if value in ('low', 'high') else DRIVE
    return color, (group.upper(), value.upper())


class Card:
    def __init__(self):
        for key, path in [('R', 'ibm-plex-sans/IBMPlexSans_400Regular'),
                          ('B', 'ibm-plex-sans/IBMPlexSans_700Bold'),
                          ('T', 'space-grotesk/SpaceGrotesk_700Bold'),
                          ('M', 'dm-mono/DMMono_400Regular')]:
            pdfmetrics.registerFont(TTFont(key, ROOT / 'tools/fonts' / (path + '.ttf')))
        self.pdf = Canvas(str(ROOT / 'docs/GPIO.pdf'), pagesize=(WIDTH, HEIGHT))
        self.pdf.setCreator('tools/build_gpio.py')
        self.pdf.setTitle('Turing 01 | Raspberry Pi 4B GPIO wiring card')
        self.pdf.setAuthor('Paper tape workshop')

    def text(self, x, y, value, font='R', size=10, color=INK, align='l', width=None):
        s = str(value)
        if width:
            assert pdfmetrics.stringWidth(s, font, size) <= width, s
        self.pdf.setFont(font, size)
        self.pdf.setFillColor(HexColor(color))
        draw = {'l': self.pdf.drawString, 'c': self.pdf.drawCentredString,
                'r': self.pdf.drawRightString}
        draw[align](x, HEIGHT - y, s)

    def rect(self, x, y, w, h, color, r=0):
        self.pdf.setFillColor(HexColor(color))
        self.pdf.roundRect(x, HEIGHT - y - h, w, h, r, fill=1, stroke=0)

    def dot(self, x, y, radius, color):
        self.pdf.setFillColor(HexColor(color))
        self.pdf.circle(x, HEIGHT - y, radius, fill=1, stroke=0)

    def paragraph(self, x, y, words, width=232):
        for line in simpleSplit(words, 'R', 10, width):
            self.text(x, y, line)
            y += 12.7
        return y

    def title(self, x, y, title, color):
        self.rect(x, y-12, 3.5, 13, color)
        self.text(x+10, y, title, 'T', 13.5, color, width=222)

    def heading(self):
        self.text(28, 25, 'PAPER TAPE    /    TURING 01', 'M', 9, TEAL)
        self.text(764, 25, 'REV B    /    RASPBERRY PI 4B    /    3.3 V LOGIC', 'M', 9, TEAL, 'r')
        self.rect(28, 32, 736, 1, TEAL)
        self.text(27, 62, 'GPIO wiring card', 'T', 26)
        self.text(28, 81, 'The dark strip shows physical pins. Code uses BCM. IN and OUT refer to the Pi.', 'R', 10.4, width=402)
        self.text(665, 56, 'Component side up', 'B', 11, INK, 'r')
        self.text(665, 72, 'Header at top, USB-A on right. Pin 1 is at lower left.', 'R', 9.8, MID, 'r')
        # Orientation inset. Match the board and square pin 1 to the drawing below.
        self.rect(678, 39, 83, 52, TEAL, 4)
        for x in (682, 738):
            for y in (43, 87):
                self.dot(x, y, 1.7, PAPER)
        self.rect(686, 40.5, 48, 7, INK)
        for i in range(20):
            for y in (42.6, 45.4):
                self.dot(687.5+i*2.35, y, .8, '#EAC476')
        self.rect(686, 44, 3, 3, PAPER)
        self.text(687.5, 57, '1', 'B', 8.5, PAPER, 'c')
        self.rect(702, 54, 17, 17, '#AACAC3', 1.4)
        for y in (42, 58, 74):
            self.rect(744, y, 20, 14, '#BFD3D0', 1)
        for x, w in ((688, 9), (703, 7), (715, 7)):
            self.rect(x, 86, w, 6, '#BFD3D0')

    def header(self, pins):
        start, pitch = 74, 34.5
        stop = start+6*pitch
        self.rect(start, 101, 6*pitch, 18, PB)
        self.rect(stop, 101, 14*pitch, 18, '#E3EDEA')
        self.text(start+3*pitch, 113.5, 'POWERBLOCK COVERS PINS 1–12', 'M', 9, PAPER, 'c')
        self.text(stop+7*pitch, 113.5, 'EXPOSED PINS 13–40', 'M', 9, MID, 'c')
        for y, lbl in [(139, 'SIGNAL'), (164, 'BCM'), (184, 'EVEN'), (210, 'ODD'),
                       (230, 'BCM'), (255, 'SIGNAL')]:
            self.text(67, y, lbl, 'M', 9, MID, 'r')
        self.rect(start, 168, 20*pitch, 52, INK)
        self.rect(start, 168, 6*pitch, 52, '#402B53')
        for number in range(1, 41):
            row = pins[number]
            color, labels = signal(row)
            odd = number % 2
            x = start + pitch*((number-1)//2+.5)
            y = 207 if odd else 181
            self.rect(x-pitch/2+.5, 221 if odd else 120, pitch-1, 47, TINT[color])
            if number == 1:
                self.rect(x-10, y-10, 20, 20, '#FFDA75', 1.5)
            else:
                self.dot(x, y, 10, PAPER)
            self.text(x, y+3.8, number, 'B', 11.5, INK, 'c')
            self.text(x, 232 if odd else 164, row['BCM'] or '–', 'M', 11.5, INK, 'c')
            center = 252 if odd else 136
            for i, label in enumerate(labels):
                self.text(x, center+3+10.5*(i-(len(labels)-1)/2),
                          label, 'B', 9.1, color, 'c', width=pitch-2)
        self.rect(stop-1, 119, 2, 149, PB)

    def wiring(self, pins):
        lookup = {row['Function']: row for row in pins.values()}

        def bcm(function):
            return lookup[function]['BCM']

        x, m, r = 28, 280, 532
        self.title(x, 294, 'PowerBlock and rear switch', PB)
        for y, name in ((315, 'Status'), (332, 'Shutdown')):
            row = lookup[name]
            self.text(x, y, f"PIN {row['Pin']}   BCM {row['BCM']}", 'M', 10, PB)
            self.text(x+101, y, f"{row['Notes'].split()[-1]}   {name} {row['Direction'].lower()}", 'B')
        y = self.paragraph(x, 352, 'Install and test powerblockservice. Feed the 5 V converter output only to PowerBlock USB-C. The header supplies the Pi.')
        y = self.paragraph(x, y+6, 'DPST pole A switches +12 V to the three VMOT inputs and both lamps. Pole B is a dry contact across PowerBlock SWITCH only. Keep 12 V off pole B and the Pi.')
        self.title(x, y+14, 'Yellow status LED', PB)
        y = self.paragraph(x, y+31, 'Wire LED + through 1 kΩ to the anode and the cathode to LED − on the PowerBlock. Slow pulses mean boot, steady means running and fast pulses mean shutdown.')
        assert y < 536, y

        self.title(m, 294, 'A4988 motor drivers', DRIVE)
        for offset, title in ((6, 'DRIVE'), (96, 'STEP'), (168, 'DIR')):
            self.text(m+offset, 315, title, 'M', 9, MID)
        for i, axis in enumerate(('Left', 'Feed', 'Right')):
            top = 321 + i*20
            if axis == 'Feed':
                self.rect(m, top, 232, 20, TINT[DRIVE])
            self.rect(m, top, 232, .5, LINE)
            motor = lookup[axis+' STEP']['Notes'].split()[0]
            self.text(m+6, top+13.5, f'{motor}  {axis}', 'B', 10, DRIVE)
            for offset, control in ((96, 'STEP'), (168, 'DIR')):
                self.text(m+offset, top+13.5, 'BCM '+bcm(axis+' '+control), 'M', 10)
        self.rect(m, 381, 232, .5, LINE)
        en = lookup['Enable']
        y = self.paragraph(m, 397, f"Share active-low EN (BCM {en['BCM']}) in the full build. Pull EN up to 3.3 V and STEP and DIR down to GND with 10 kΩ each. Disable SPI0. Use common ground.")
        self.title(m, y+12, 'Roller limits', SENSOR)
        for i, side in enumerate(('Left', 'Right')):
            self.text(m, y+30+15*i, side, 'B', 10)
            self.text(m+45, y+30+15*i, f"Low BCM {bcm(side+' low')}    High BCM {bcm(side+' high')}", 'M', 9.5, SENSOR)
        y = self.paragraph(m, y+62, 'Use PowerBlock switched 5 V OUT. Pull each sensor signal up to 3.3 V through 10 kΩ.')
        assert y < 536, y

        self.title(r, 294, 'Byte LEDs, left to right', BYTE)
        for i in range(8):
            value = str(128 >> i)
            self.rect(r+40+24*i, 305, 23, 19, TINT[BYTE])
            self.text(r+51.5+24*i, 318, value, 'B', 10.2, BYTE, 'c')
            self.text(r+51.5+24*i, 337, bcm('LED '+value), 'M', 10, INK, 'c')
        self.text(r, 318, 'VALUE', 'M', 9, MID)
        self.text(r, 337, 'BCM', 'M', 9, MID)
        y = self.paragraph(r, 356, 'Use one 1 kΩ resistor from each output to its LED anode. Connect each cathode to GND.')
        self.title(r, y+15, 'Optional front panel', PANEL)
        y = self.paragraph(r, y+33, f"Use the PCF8574 at 3.3 V on I2C1 (0x20). Wire SDA1 (BCM {bcm('SDA1')}) and SCL1 (BCM {bcm('SCL1')}) at the underside pads before mounting the Pi.")
        for i, (pin, use) in enumerate([('P0–P3', 'Run, pause, step, reset'), ('P4, P5', 'Speed encoder A, B')]):
            self.text(r, y+6+16*i, pin, 'M', 10, PANEL)
            self.text(r+55, y+6+16*i, use, 'B', 10)
        y = self.paragraph(r, y+41, 'Write P0–P5 high. Contacts close to ground. Reserve ID_SD and ID_SC for the EEPROM.')
        assert y < 536, y

        feed = lookup['Feed STEP']
        self.rect(28, 537, 736, 37, TINT[POWER])
        self.text(38, 552, 'Bench mode', 'B', 10.5, POWER)
        self.text(116, 552, f"Only the feed motor is supported. Use STEP on BCM {feed['BCM']} (pin {feed['Pin']}). Keep reel EN inputs isolated and held high.", width=639)
        self.text(38, 566, 'Power off', 'B', 10.5, POWER)
        self.text(116, 566, 'Wait for the yellow LED to stop pulsing and go dark before restarting or unplugging. Unplug before rewiring.', width=639)
        self.text(28, 592, 'SOURCE    /    hardware/GPIO.csv', 'M', 8.8, TEAL)
        self.text(764, 592, 'PROTOTYPE PIN PLAN    /    01', 'M', 8.8, TEAL, 'r')


if __name__ == '__main__':
    header = read_header()
    card = Card()
    card.heading()
    card.header(header)
    card.wiring(header)
    card.pdf.showPage()
    card.pdf.save()
