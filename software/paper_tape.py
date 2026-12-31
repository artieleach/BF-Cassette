#!/usr/bin/env python3
"""A Brainfuck controller that reads one physical row at a time.

  python3 paper_tape.py --demo transfer --trace
  python3 paper_tape.py --demo bb2
  python3 paper_tape.py --camera 0                # USB camera, hand feed
  python3 paper_tape.py --demo bb2 --bitmap bb2.png
  python3 paper_tape.py --source my.bf --bitmap my.png

The demo needs only Python 3. Camera mode needs desktop OpenCV (cv2).
Bitmap export needs Pillow. No network access. GPIO is opt-in via --leds or --drive.
With --drive, read the build guide first. An active-low enable line with a
hardware pull-up, a current-limited stepper driver and calibrated steps per
8 mm row are required. Space moves one row. G runs. P pauses after the
current move. Q exits. Keep the motor cutoff in reach. The PowerBlock
service owns BCM 17 (status) and 18 (shutdown). Its status LED connects
to the PowerBlock, independently of the eight byte LEDs.
"""
import argparse
import time
from pathlib import Path

# BCM numbering. The reader only drives the feed motor on the bench.
POWERBLOCK_PINS = frozenset((17, 18))
BENCH_DRIVE = (24, 23, 22, 32)  # STEP, DIR, active-low EN, pulses per row
BYTE_PINS = (5, 6, 13, 19, 26, 16, 20, 21)

DEMOS = {
    "transfer": "++[>+++<-]>",
    "nested": "++[>[[]+]<-]",
    "counter": "+[+]",
    "bb2": ">+[<[>-<<<]>[-<+>>>>>]<+<[>->>>]>[-<+<<+>]<]<",
}
# S and E are physical framing marks. Reserve the other two opcodes for I/O.
CODES = dict(zip("S+-><[].,E", ("11000", "10100", "10010", "10001",
                               "01100", "01010", "01001", "00110",
                               "00101", "00011")))
DECODE = {v: k for k, v in CODES.items()}
# Center positions in mm from left edge. Two fiducials, two phase bits,
# five opcode bits. A visible character occupies the space around x=23.
POSITIONS = (7.5, 12, 16, 30, 34, 38, 42, 46, 50.5)


def marks(row, cmd):
    return '1' + format(row % 4, '02b') + CODES[cmd] + '1'


def parse(bits):
    if len(bits) != 9 or bits[0] != '1' or bits[-1] != '1':
        raise ValueError("Align both outside marks")
    if bits[3:8] not in DECODE:
        raise ValueError("Invalid opcode - align the five data lanes")
    return int(bits[1:3], 2), DECODE[bits[3:8]]


def validate(text):
    src = ''.join(c for c in text if c in '+-<>[],.')
    depth = 0
    for c in src:
        if c in ',.':
            raise ValueError("This model omits , and . (input and output)")
        depth += (c == '[') - (c == ']')
        if depth < 0:
            raise ValueError("Unmatched ]")
    if depth:
        raise ValueError("Unmatched [")
    return src


class Reader:
    """Feed accept() one detected row. No program buffer or jump table."""
    def __init__(self):
        self.cells = {}           # Sparse, two-sided data tape. Missing = zero.
        self.pointer = 0
        self.row = 0              # Next requested physical row. S is row 0.
        self.direction = 1
        self.mode = 'start'
        self.depth = 0            # Brackets to match during a search
        self.open_loops = 0       # Active execution depth
        self.executed = 0
        self.moves = 0            # Inter-row moves, including S to first command

    @property
    def byte(self):
        return self.cells.get(self.pointer, 0)

    @property
    def lamps(self):
        return format(self.byte, "08b")  # Left lamp is 128, right is 1

    def accept(self, phase, cmd):
        if self.mode == 'halt':
            raise ValueError("Already halted")
        if phase != self.row % 4:
            raise ValueError("Wrong row phase - align the requested row")
        if self.mode == 'start':
            if cmd != 'S':
                raise ValueError("Begin on S")
            self.mode = 'execute'
        elif cmd == 'S' or cmd not in CODES or cmd in '.,':
            raise ValueError("Unexpected or unsupported symbol")
        elif cmd == 'E':
            if self.mode != 'execute' or self.open_loops:
                raise ValueError("Unmatched [ at E")
            self.mode, self.direction = 'halt', 0
            return
        elif self.mode == 'seek':
            # A search reads every row but never performs its arithmetic.
            self.depth += self.direction * ((cmd == '[') - (cmd == ']'))
            if not self.depth:
                self.mode, self.direction = 'execute', 1
        else:
            if cmd == ']' and not self.open_loops:
                raise ValueError("Unmatched ]")
            if cmd in '+-':
                new = (self.byte + (1 if cmd == '+' else -1)) % 256
                if new:
                    self.cells[self.pointer] = new
                else:
                    self.cells.pop(self.pointer, None)
            elif cmd in '<>':
                self.pointer += 1 if cmd == '>' else -1
            elif cmd == '[':
                if self.byte:
                    self.open_loops += 1
                else:
                    self.mode, self.depth = 'seek', 1
            elif cmd == ']':
                if self.byte:
                    self.mode, self.depth, self.direction = 'seek', 1, -1
                else:
                    self.open_loops -= 1
            self.executed += 1
        self.row += self.direction
        self.moves += 1


def summary(r):
    return (f"{r.mode.upper()} | {r.executed} commands | {r.moves} moves from S"
            f" | cell {r.pointer} = {r.byte} ({r.lamps})"
            f" | nonzero cells {dict(sorted(r.cells.items()))}")


def demo(src, trace=False, limit=1_000_000):
    strip = 'S' + validate(src) + 'E'
    r = Reader()
    while r.direction:
        if r.moves > limit:
            raise ValueError("Demo move limit reached (this does not prove an infinite loop)")
        i, mode = r.row, r.mode
        if not 0 <= i < len(strip):
            raise ValueError("Ran off the strip")
        r.accept(*parse(marks(i, strip[i])))
        if trace:
            print(f"{i:04} {strip[i]}  {mode:7}  cell {r.pointer:4}  {r.lamps}  "
                  f"{r.byte:3}  next {r.direction:+}")
    return r


# A simple 5 by 7 font keeps thermal output independent of system fonts.
FONT = {
    "S": (15,16,16,14,1,1,30), "E": (31,16,16,30,16,16,31),
    "+": (0,4,4,31,4,4,0), "-": (0,0,0,31,0,0,0),
    ">": (16,8,4,2,4,8,16), "<": (1,2,4,8,4,2,1),
    "[": (14,8,8,8,8,8,14), "]": (14,2,2,2,2,2,14),
}


def bitmap(src, filename):
    """384 dots wide. 8 dots/mm. No auto-scaling or inter-line gaps."""
    from PIL import Image, ImageDraw
    strip = 'S' + validate(src) + 'E'
    im = Image.new('1', (384, len(strip)*64 + 640), 1)
    draw = ImageDraw.Draw(im)
    for i, cmd in enumerate(strip):
        y = 320 + i*64 + 32  # 40 mm leader at each end
        for x_mm, bit in zip(POSITIONS, marks(i, cmd)):
            x = int((x_mm-5)*8)
            if bit == '1':
                draw.rectangle((x-12, y-12, x+11, y+11), fill=0)
        for j, line in enumerate(FONT[cmd]):
            for k, bit in enumerate(format(line, "05b")):
                if bit == '1':
                    x0, y0 = 144-15+k*6, y-21+j*6
                    draw.rectangle((x0,y0,x0+5,y0+5), fill=0)
    # Refuse to overwrite existing files.
    with Path(filename).open('xb') as out:
        im.save(out, format='PNG', dpi=(203.2,203.2))
    print(f"Wrote {filename} | {im.width} x {im.height} dots | "
          f"{im.height/8:g} mm including both leaders")


def measure(gray):
    """Sample a centered, upright strip. Takes a 2D grayscale array."""
    h, w = gray.shape
    scale = w * .60 / 43  # 43 mm between outer marks
    cx, cy = w // 2, h // 2
    d = max(1, round(scale * .48))
    def patch(x, y):
        return float(gray[y-d:y+d+1, x-d:x+d+1].mean())
    points = [(round(cx + (mm-29)*scale), cy) for mm in POSITIONS]
    samples = [patch(x,y) for x,y in points]
    # Two unprinted gaps next to the character provide white references.
    white = min(patch(round(cx + (mm-29)*scale), cy) for mm in (19, 27))
    black = max(samples[0], samples[-1])
    if white - black < 65:
        return points, None, "Center the two outer marks in the boxes"
    values = [(v-black)/(white-black) for v in samples]
    if any(.30 < v < .70 for v in values):
        return points, None, "Ambiguous patch - check focus or alignment"
    bits = ''.join('1' if v < .5 else '0' for v in values)
    try:
        return points, parse(bits), ""
    except ValueError as error:
        return points, None, str(error)


def show_lamps(r, leds):
    for device, bit in zip(leds, r.lamps):
        device.value = int(bit)


def vertical_offset(gray, points):
    """Estimate vertical displacement of the two 3 mm edge marks, in mm."""
    scale = gray.shape[1] * .60 / 43
    radius = round(scale * 3)
    half = max(1, round(scale * .4))
    offsets = []
    for x, y in (points[0], points[-1]):
        profile = gray[y-radius:y+radius+1, x-half:x+half+1].mean(axis=1)
        dark = profile < (profile.max()+profile.min())/2
        indexes = dark.nonzero()[0]
        if not 2.0*scale <= len(indexes) <= 4.0*scale:
            raise ValueError("Check the size of the edge marks")
        if indexes[-1] - indexes[0] + 1 > 4.1*scale:
            raise ValueError("Check for shadows on the paper")
        offsets.append(((indexes[0]+indexes[-1])/2-radius)/scale)
    if max(map(abs, offsets)) > 1 or abs(offsets[0]-offsets[1]) > 1:
        raise ValueError("Align both edge marks on the center line")
    return sum(offsets)/2


class Drive:
    """Optional GPIO Zero STEP/DIR driver. EN high disables the motor."""
    def __init__(self, settings, reverse):
        from gpiozero import OutputDevice
        step, direction, enable, self.steps = settings
        self.reverse = reverse
        self.enable = OutputDevice(enable, initial_value=True)
        self.step = OutputDevice(step, initial_value=False)
        self.direction = OutputDevice(direction, initial_value=False)

    def move(self, sign, offset):
        if sign not in (-1, 1) or abs(offset) > 1:
            raise ValueError("Invalid drive request")
        # Forward motion slides the paper up. A low mark needs extra travel.
        pulses = round(self.steps * (1 + sign * offset / 8))
        self.direction.value = int((sign > 0) != self.reverse)
        self.enable.off()
        time.sleep(.006)
        for _ in range(pulses):
            self.step.on()
            time.sleep(.0015)
            self.step.off()
            time.sleep(.0015)

    def stop(self):
        self.enable.on()

    def close(self):
        self.stop()
        self.step.close()
        self.direction.close()
        self.enable.close()


def draw_preview(cv, frame, r, points, seen, message, ready, driven=False, running=False):
    """Display the original camera view with a fixed read line and LED panel."""
    h, w = frame.shape[:2]
    cyan, amber, ink = (230,203,109), (81,189,255), (244,245,243)
    d = max(3, round(w*.60/43*1.5))
    for i,(x,y) in enumerate(points):
        color = amber if i in (0,8) else cyan
        cv.rectangle(frame,(x-d,y-d),(x+d,y+d),color,2)
    view = cv.resize(frame, (800,round(800*h/w)))
    canvas = cv.copyMakeBorder(view, 76, 128, 0, 0, cv.BORDER_CONSTANT,
                               value=(30,31,29))
    def label(s,x,y,color=ink,size=.58):
        cv.putText(canvas, s, (x,y), cv.FONT_HERSHEY_SIMPLEX, size, color, 1, cv.LINE_AA)
    label(f"Cell {r.pointer}   =   {r.byte}", 22,31)
    label(f"{r.executed} commands  /  {r.moves} moves",22,58,cyan,.50)
    for i,b in enumerate(r.lamps):
        x = 357+55*i
        cv.circle(canvas,(x,27),12,amber if b=='1' else (76,77,75),-1,cv.LINE_AA)
        weight = str(128>>i)
        label(weight,x-5*len(weight),60,ink,.47)
    y = canvas.shape[0]-99
    action = ('Align S' if r.mode == 'start' else 'HALT' if not r.direction else
              'Slide UP' if r.direction > 0 else 'Slide DOWN')
    if driven and r.direction and r.mode != 'start':
        action = 'Running' if running else 'Step mode'
    status = f"{action}    |    {r.mode.upper()}" if r.direction else "HALT"
    label(f"{status}    |    row {r.row}    |    phase {r.row%4:02b}",
          22,y,amber,.64)
    if r.direction:
        detected = f"Found {seen[1]}   " if seen else ""
        label(detected + message,22,y+37,cyan if ready else ink,.55)
    else:
        label("End mark read. Final memory is in the terminal.",22,y+37,cyan)
    controls = ("SPACE  step     G  run     P  pause     R  reset     Q  quit" if driven
                else "SPACE  accept centered row        R  reset        Q  quit")
    label(controls,22,y+77,ink,.52)
    return canvas


def camera(index, pins, settings=None, reverse=False):
    import cv2 as cv
    leds = []
    drive, running, deadline = None, False, None
    cap = cv.VideoCapture(index)
    try:
        if not cap.isOpened():
            raise ValueError("Cannot open camera. Try a different camera index.")
        if settings:
            drive = Drive(settings, reverse)
        if pins:
            from gpiozero import LED
            for pin in pins:
                leds.append(LED(pin))
        r = Reader()
        last, stable = None, 0
        print("Keep the text upright. Align S, press SPACE, then follow the directions.")
        if drive:
            print("MOTOR MODE. Press Space to step or G to run. Keep clear of the rollers.")
        while True:
            ok, frame = cap.read()
            if not ok:
                raise ValueError("Camera stopped delivering frames")
            gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
            points, seen, msg = measure(gray)
            stable = stable+1 if seen == last else 1
            last = seen
            ready = False
            if seen and r.direction:
                if seen[0] != r.row % 4:
                    msg = "Move to the requested phase"
                elif (r.row == 0) != (seen[1] == 'S'):
                    msg = "Check the start mark or row alignment"
                elif stable < 3:
                    msg = "Hold steady"
                else:
                    msg, ready = "SPACE to accept", True
            if drive and ready:
                try:
                    offset = vertical_offset(gray,points)
                    msg = "Automatic feed" if running else "SPACE steps one row. G runs."
                except ValueError as error:
                    ready, msg = False, str(error)
            if deadline is not None:
                if time.monotonic() > deadline:
                    raise ValueError("Next row not confirmed within 3 s. Check grip, direction and pitch.")
                if ready:
                    deadline = None
            panel = draw_preview(cv,frame,r,points,seen,msg,ready,drive is not None,running)
            cv.imshow("Paper tape",panel)
            key = cv.waitKey(25) & 255
            if key in (ord('q'),27) or cv.getWindowProperty("Paper tape",cv.WND_PROP_VISIBLE) < 1:
                return
            if key == ord('r'):
                if drive:
                    drive.stop()
                    running, deadline = False, None
                r = Reader()
                show_lamps(r,leds)
                last, stable = None,0
            elif drive and key == ord('p'):
                running = False
                drive.stop()
            elif ready and (key == 32 or running or (drive and key == ord('g'))):
                if drive and key == ord('g'):
                    running = True
                r.accept(*seen)
                show_lamps(r,leds)
                last, stable = None,0
                if not r.direction:
                    if drive:
                        drive.stop()
                    running = False
                    print(summary(r))
                elif drive:
                    drive.move(r.direction,offset)
                    deadline = time.monotonic()+3
    finally:
        if drive:
            drive.close()
        cap.release()
        for led in leds:
            led.close()
        cv.destroyAllWindows()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    inputs = p.add_mutually_exclusive_group()
    inputs.add_argument('--demo', choices=DEMOS)
    inputs.add_argument('--source', type=Path, help="Text Brainfuck file without I/O")
    inputs.add_argument('--camera', type=int, help="Hand feed under a desktop OpenCV camera")
    p.add_argument('--trace', action='store_true', help="Show each simulated row")
    p.add_argument('--bitmap', type=Path, help="Export a new 384-dot thermal PNG instead of executing")
    p.add_argument('--leds', type=int, nargs=8, metavar='BCM',
                   help="Optional byte LEDs, MSB first. The bench uses BCM " + ' '.join(map(str, BYTE_PINS)))
    p.add_argument('--drive', nargs=4, type=int, metavar=('STEP','DIR','EN','PULSES'),
                   help="Opt-in feed motor. The bench uses --drive " + ' '.join(map(str, BENCH_DRIVE)))
    p.add_argument('--reverse', action='store_true', help="Invert DIR for a reversed motor installation")
    a = p.parse_args()
    try:
        if a.reverse and not a.drive:
            p.error("--reverse requires --drive")
        if a.camera is not None:
            if a.trace or a.bitmap:
                p.error("Use --trace and --bitmap only with a simulated program")
            pins = (a.leds or []) + (a.drive[:3] if a.drive else [])
            if POWERBLOCK_PINS.intersection(pins):
                p.error("PowerBlock reserves BCM 17 (status) and 18 (shutdown). "
                        "Use BCM 24 for the bench feed STEP signal.")
            if len(set(pins)) != len(pins) or not all(2 <= n <= 27 for n in pins):
                p.error("Provide distinct available BCM GPIO numbers between 2 and 27")
            if a.drive and not 10 <= a.drive[3] <= 256:
                p.error("Choose 10 to 256 pulses per row. Check motor and roller geometry.")
            camera(a.camera, a.leds, a.drive, a.reverse)
        else:
            if a.leds or a.drive:
                p.error("--leds and --drive are used with --camera only")
            src = validate(a.source.read_text(encoding='utf-8') if a.source else DEMOS[a.demo or 'transfer'])
            if a.bitmap:
                bitmap(src,a.bitmap)
            else:
                print(summary(demo(src, a.trace)))
    except (OSError, ValueError, ImportError) as e:
        p.exit(1, f"Stopped: {e}"+chr(10))


if __name__ == '__main__':
    main()
