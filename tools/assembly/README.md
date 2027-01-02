# Build the revision B assembly

The [finished model and images](../../docs/assembly/README.md) are ready to use. Rebuild from the repository root after changing geometry. The model builder reads the current STL files, the project fonts and the example program in `software/paper_tape.py`. Export any changed OpenSCAD parts to STL first.

## Geometry and fit checks

The builder uses millimetres. Positive X runs to the right, Y points into the cabinet and Z points up. The origin is the lower left front corner. The GLB converts to metres with Y up.

```sh
python3 -m venv .venv-assembly
.venv-assembly/bin/python -m pip install -r tools/assembly/requirements.txt
.venv-assembly/bin/python tools/assembly/check.py
.venv-assembly/bin/python tools/assembly/build.py
.venv-assembly/bin/python tools/assembly/print_decals.py
```

- [`shell.py`](../shell.py) defines the measured plywood thickness, installed band allowance, cut sizes and placement used by the model and drawings. Run `python3 tools/shell.py` and `python3 tools/build_layout.py` to regenerate the CSV and sheet layout. Keep `wall` in the mirror SCAD source in sync and re-export the arm before rebuilding. Regenerate the cutaway after the model so it uses the current face SVG.
- `geometry.py` loads the prints and supplies shared primitives.
- `case.py` lays out the cabinet, controls, LEDs and reels. Its `decals()` function supplies both the installed graphics and the untrimmed print shapes. The build writes `Turing-01-Walnut.svg` alongside the GLB. Run `print_decals.py` to rebuild the 20 × 12 in print PDF and Letter-size control strip proof after changing the geometry or palette.
- `walnut.py` generates the embedded texture and maps the grain to the outside of the cabinet. It samples each panel at its cut-list position. The light utility backs, unbanded cuts, walnut edging and black deck edge share that texture. Each of the 13 strips is individually selectable. No external image files are needed.
- `transport.py` fits the rollers and derives the paper tangents and print positions.
- `power.py` builds the motor stacks, Pi, drivers, rear plate, single DC inlet, DPST rocker, insulated sockets, status LED, converter, PowerBlock and example wiring. The `power` group stays visible with the back removed. The `adapter` group contains the external power supply. Use `#adapter` for the desktop supply, `#panel` for the rear panel, `#power` for the rear wiring and `#controller` for the Pi header and PowerBlock.
- `optics.py` positions the mirror, bridge, lamps, camera and bed.
- `check.py` checks positive volumes and uses Manifold to test pairs with overlapping bounds in the assembled pose. It allows 0.001 mm³ of numerical overlap. The existing `tests/geometry_b.py` also checks mirror tilt and ideal camera rays.

## Offline viewer

The viewer build embeds the current `docs/Parts.csv` along with the model. Rebuild it after revising the purchasing sheet. `catalog.js` displays quantities and costs from those rows. `face.js` handles presses on the 3D keys, movement of the keycaps and rotation of the encoder. Open the HTML with `#exterior` for the walnut cabinet, `#edging` for the banded corner, `#face` for the front controls or `#parts` for the purchasing sheet.

The viewer uses Three.js r180. Install the JS build tools in a temporary directory or use matching local packages. The HTML template includes the Three.js licence. The build embeds both the bundled script and a compressed copy of the GLB.

```sh
deps=$(mktemp -d)
npm install --prefix "$deps" three@0.180.0 esbuild@0.25.10
NODE_PATH="$deps/node_modules" "$deps/node_modules/.bin/esbuild" tools/assembly/viewer.js --bundle --minify --outfile="$deps/viewer.js"
.venv-assembly/bin/python tools/assembly/build.py --viewer "$deps/viewer.js"
```

## Blender Cycles

Use a separate Python 3.11 environment for Blender 4.5. The rendering script imports the assembled GLB and sets up its lights, materials and cameras. With no view names it renders the full gallery. Pass one or more names such as `Panel Power Controller` to render a subset. The optional `--save` argument writes a Blender scene for the selected view.

```sh
python3.11 -m venv .venv-render
.venv-render/bin/python -m pip install bpy==4.5.3 'numpy<2' pillow
.venv-render/bin/python tools/assembly/render.py --width 2160 --samples 22
.venv-render/bin/python tools/assembly/render.py --width 2160 --samples 24 Exploded
```

## Tape animation

The offline viewer animates the stationary GLB at runtime. The bundled `bb2.json` contains the printed bits, glyphs and LED values for the short loop. `trace.json` records every row visit of the full run, including the selected cell, byte and execution count. To refresh the data after changing the reader, run the following from the repository root before bundling the viewer.

```sh
python3 tools/assembly/trace.py
node tools/assembly/check-motion.mjs
node tools/assembly/check-program.mjs
```

The trace checks the BB(2) turn at row 44 and the return to row 3. A different demonstration program would require updating the playback endpoints and tests. Use Node 22.12 or newer to run the motion checks.

- `motion.js` samples an 18-second periodic pass. Each 328 mm stroke has smooth ramps, a short dwell and a time-varying follower delay. The capstan sets travel. Each dancer height is solved from the difference between winding and feed. The solver accounts for changes in paper radius and arc length.
- `program.js` applies the same motion model to five runs of the reader trace. It calculates the time for each row centre so Step can follow the paper in either direction. `check-program.mjs` checks all 210 moves, the return searches and the final byte.
- `rig.js` drives the rotating components and the changing spring geometry from the same sample. `web.js` constructs the curved strip and places each printed feature by distance along it. `overlay.js` draws the guides and the two-camera comparison.
- `check-motion.mjs` samples 1,081 positions. It checks the tangent contacts, winding area, free length, roller heights and rotational travel in both directions. It does not predict forces, friction, motor torque or acceleration limits.

To check the finished HTML, add Playwright to the assembly environment. The viewer test compares the embedded geometry and shopping list to the source files, presses the actual 3D controls, checks stepping through a reversal and tests the mobile layout. MP4 export also requires FFmpeg with libx264. The capture script steps the local viewer by frame, using headless Chromium with networking disabled. Run it after rebuilding the HTML.

```sh
.venv-assembly/bin/python -m pip install playwright
.venv-assembly/bin/python -m playwright install chromium --only-shell
.venv-assembly/bin/python tools/assembly/check-viewer.py
.venv-assembly/bin/python tools/assembly/render-motion.py
.venv-assembly/bin/python tools/assembly/render-motion.py --rollers
```
