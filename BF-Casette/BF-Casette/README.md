# BF-Casette

A tabletop Brainfuck interpreter built into an oversized cassette. The program moves on 58 mm paper. The Raspberry Pi holds the data cells. Eight LEDs show the selected byte. The two reel motors trade jobs when the paper reverses.

![Cassette with its front panel removed](docs/drawings/Cassette-Paper-Path.png)

## Start here

- [Parts and prices](docs/Reel-to-Reel-Parts.pdf) includes the whole list, the extra purchases on page 3 and the print quantities on page 4.
- [Cutaway drawings](docs/Cassette-Cutaway.pdf) show the paper path, mirror optics, motor stack and shell pieces.
- [Shopping list](docs/Parts.csv) opens in a spreadsheet. Filter the Budget column for Added if you have the original parts.
- [Hardware notes](hardware/README.md) cover placement, printing, fitting and calibration.
- [Original concept](docs/Cassette-Concept.png) shows the intended finish. Follow the revision B drawings for dimensions.
- [Offline reader](software/paper-tape-reader.html) runs locally in a browser. The illustration uses the original bench layout.

### Revision B budget

| Build | Estimated USD |
| --- | ---: |
| Original mechanism and electronics | $294.03 |
| Newly itemized optics, guides and enclosure | $101.80 |
| Enclosed machine | $395.83 |
| Enclosed machine plus printer and five rolls | $445.77 |
| With printing and optional controls | $455.62 |

These US estimates assume a Pi with power supply and access to tools and printing. They exclude delivery, tax, outsourced labor and decorative finishes. The custom mirror quote is the biggest new line. Recheck the calculator linked on page 3 before buying.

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
.venv/bin/python tools/build_cutaway.py
.venv/bin/python tools/export_drawings.py
.venv/bin/python tests/check_documents.py
.venv/bin/python tests/geometry.py
.venv/bin/python tests/geometry_b.py
.venv/bin/python tests/test_reader.py
.venv/bin/python tests/test_drive.py
```

Edit the product rows in the parts builder to change prices and regenerate both the PDF and CSV. The document checks use this revision’s expected totals. Update those checks if you intentionally change a price. The OpenSCAD files next to the STL models are editable. The four font files in tools/fonts are distributed with their original OFL license notices.

The archive/rev-A folder keeps the earlier shopping list, cutaway, generated images, original print bundle and drawing sources for comparison. The archived dimensions and tape leader guidance have been superseded.
