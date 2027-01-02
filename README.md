# BF-Casette

A tabletop Brainfuck interpreter built into an oversized cassette. The program moves on 58 mm paper. The Raspberry Pi holds the data cells. Eight LEDs show the selected byte. The two reel motors trade jobs when the paper reverses.

[![Turing 01 with a walnut enclosure, ivory cassette label and espresso control strip](docs/assembly/Exterior.png)](docs/assembly/Turing-01.html#exterior)

## Start here

- [Inspect the walnut enclosure](docs/assembly/Turing-01.html#exterior) and [finish the square-cut panels](hardware/README.md#walnut-finish). The [full-size decals](docs/assembly/Turing-01-Decals.pdf) and [paper fit check](docs/assembly/Turing-01-Control-Strip.pdf) use the same artwork as the model.
- Use the [cut list](docs/Cut-List.csv) and [one-sheet cutting plan](docs/Walnut-Layout.pdf) for the walnut plywood. Measure the sheet first. The design assumes 5.16 mm (0.203 in) for the nominal ¼ in stock. Mark the walnut face of each panel so it faces out.
- [Mark the front and both back panels](hardware/README.md#drill-and-cut-templates) after edge banding. Print the 1:1 templates on [US Letter](docs/Panel-Templates-Letter.pdf), [A4](docs/Panel-Templates-A4.pdf) or [one 24 × 36 in sheet](docs/Panel-Templates-24x36.pdf). Use Actual size and measure the 50 mm square before drilling.
- [Mark the base and spring roller risers](hardware/README.md#base-and-riser-templates) with the [US Letter](docs/Base-Template-Letter.pdf), [A4](docs/Base-Template-A4.pdf) or [single 18 × 24 in](docs/Base-Template-18x24.pdf) patterns. Tape the base template to the top face with the front edge toward you.
- [Operate the front panel](docs/assembly/Turing-01.html#face) to run BB(2), pause, advance one row or reset the paper. Turn the speed dial and watch the byte LEDs. [Search the parts list in 3D](docs/assembly/Turing-01.html#parts).
- [Follow the power cable](docs/assembly/Turing-01.html#adapter) from the external adapter to the rear panel. Select **Wiring** to look inside.
- [Watch the tape reverse](docs/assembly/Tape-motion.mp4) or [compare the two spring rollers at half speed](docs/assembly/Roller-reversal.mp4).
- [Explore the 3D assembly](docs/assembly/Turing-01.html) offline. Rotate the cassette, remove panels or separate parts. The [render gallery and fit notes](docs/assembly/README.md) include the [GLB model](docs/assembly/Turing-01.glb).
- [Parts and prices](docs/Reel-to-Reel-Parts.pdf) lists power parts on page 2, optics, enclosure and walnut finish on page 3, and print quantities on page 4.
- [Cutaway drawings](docs/Cassette-Cutaway.pdf) show the [paper path](docs/drawings/Cassette-Paper-Path.png), mirror optics, motor stack and shell pieces.
- [Shopping list](docs/Parts.csv) opens in a spreadsheet. Filter the Budget column for **Power**, **Added** and **Finish** if you have the original parts.
- [Hardware notes](hardware/README.md) cover placement, printing, fitting and calibration.
- [GPIO wiring card](docs/GPIO.pdf) maps the Pi 4B header to the controller, drivers, sensors and display. The [pin assignments](hardware/GPIO.csv) are also available as a spreadsheet.
- [Original concept](docs/Cassette-Concept.png) shows the earlier rounded design. Follow the revision B drawings for dimensions and the [front elevation](docs/assembly/Front.png) for the finish.
- [Offline reader](software/paper-tape-reader.html) runs locally in a browser. The illustration uses the original bench layout.

### One power cable and one switch

One 12 V, 5 A adapter plugs into the back. The rocker turns on the Raspberry Pi 4B, three motor drivers and both reader lamps. Switching off cuts motor and lamp power immediately. The PowerBlock asks Linux to shut down, then disconnects the Pi. **Wait for the yellow STATUS light to finish pulsing and go dark before unplugging or switching back on.**

Install and test the [PowerBlock service](hardware/README.md#power) first. Reserve BCM 17 and 18 for the service and move feed STEP to BCM 24. See the [GPIO assignments](hardware/README.md#gpio-assignments), [rear power panel](docs/assembly/Turing-01.html#power) and [controller close-up](docs/assembly/Turing-01.html#controller).

### Revision B budget

| Build | Estimated USD |
| --- | ---: |
| Retained mechanism, frame and electronics | $264.14 |
| Supply, converter, PowerBlock, jack, rocker and wiring | $77.74 |
| Optics, guides and walnut plywood enclosure | $120.36 |
| Walnut edge banding, satin polyurethane, paint, brass screws and decals | $63.25 |
| Enclosed machine before options | $525.49 |
| As rendered, with buttons and speed dial | $540.29 |
| Enclosed machine with printer and five rolls only | $575.43 |
| With printing and optional controls | $590.23 |

These US estimates include power for the cassette and assume you already have a Raspberry Pi 4B, tools and access to 3D printing. The optional receipt printer uses its own supply. The finish includes a $31 allowance for one printed vinyl sheet with matte lamination for the ivory label and espresso control strip. Confirm the print and mirror quotes on page 3 before buying. Prices exclude delivery, tax and assembly labor.

## Run a program without hardware

From the project root, use Python 3.

```sh
python3 software/paper_tape.py --demo bb2
python3 software/paper_tape.py --source software/examples/transfer.bf --trace
```

The BB(2) example halts after 86 executed Brainfuck commands and 210 paper moves. The roll includes framing marks. The interpreter physically searches for matching brackets during execution. The six-command build omits character input and output.

## Prototype status

The PDFs, drawings and meshes describe revision B. The hardware has been checked digitally and still needs physical fitting. Try a scrap strip, a bearing gauge and an inexpensive mirror blank first.

The Python controller, original [bench guide](docs/bench/Brainfuck-Tape-Kit.pdf) and bitmap use the earlier centered-symbol format. They support a bench camera, eight LEDs and a single feed motor. The cassette needs new print coordinates, camera calibration, two reel controllers, tension feedback and any optional button handling. Do not run the single-drive mode with both powered reels threaded. Use the revision B leader lengths, enclosure and guide dimensions throughout.

## Source and checks

The scripts run from the project root. A simulation needs only Python. The optional development environment adds PDF building, camera tests using mock GPIO, and mesh checks.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python tools/build_parts.py
.venv/bin/python tools/build_gpio.py
.venv/bin/python tools/build_bench_guide.py
.venv/bin/python tools/shell.py
.venv/bin/python tools/build_layout.py
.venv/bin/python tools/build_templates.py
.venv/bin/python tools/build_base_template.py
.venv/bin/python tools/build_cutaway.py
.venv/bin/python tools/export_drawings.py
.venv/bin/python tests/check_documents.py
.venv/bin/python tests/check_templates.py
.venv/bin/python tests/check_base_templates.py
.venv/bin/python tests/geometry.py
.venv/bin/python tests/geometry_b.py
.venv/bin/python tests/test_reader.py
.venv/bin/python tests/test_drive.py
```

Edit the product rows in the parts builder to change prices and regenerate both the PDF and CSV. The document checks use this revision’s expected totals. Update those checks if you intentionally change a price. The OpenSCAD files next to the STL models are editable. The four font files in tools/fonts are distributed with their original OFL license notices.

The archive/rev-A folder keeps the earlier shopping list, cutaway, generated images, original print bundle and drawing sources for comparison. The archived dimensions and tape leader guidance have been superseded.
