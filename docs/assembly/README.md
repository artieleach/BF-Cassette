# Turing 01 · Revision B assembly

Open [the interactive model](Turing-01.html) locally in a browser with WebGL 2. The page contains the entire model and works offline. [Turing-01.glb](Turing-01.glb) contains the same geometry in metres, grouped by assembly for import into a 3D editor.

[![Walnut case with the original square edges, smoked window and flat control strip](Exterior.png)](Turing-01.html#exterior)

### Walnut enclosure

Open [Exterior](Turing-01.html#exterior) for the whole cabinet or [Face](Turing-01.html#face) to see the controls straight on. The seven shell pieces use 5.16 mm walnut plywood with a clear satin finish. The [corner close-up](Edging.png) shows how the matching edge strips meet. Four brass screws hold the front on, and the exposed poplar deck edge is black. The inside faces stay light. The espresso trapezoid is a flat decal on the existing removable front.

The [cut list](../Cut-List.csv) separates saw sizes from finished sizes. The [sheet layout](../Walnut-Layout.pdf) shows the grain, mirrored side notches and 13 strips of [walnut edging](../../hardware/README.md#walnut-finish).

The [20 × 12 in print sheet](Turing-01-Decals.pdf) contains both decals at actual size. Use the [Letter-size paper proof](Turing-01-Control-Strip.pdf) to check the controls first. The [editable SVG](Turing-01-Walnut.svg) has a 490 × 287 mm canvas matching the removable panel. Search for **08 Finish** in the [parts list](Turing-01.html#parts) to find the supplies.

## Operate the cassette

Open [Face](Turing-01.html#face) to start at the **S** mark. Press the actual keys on the model or use the matching buttons below it. Choose **Buttons** or **Speed dial** for a close-up. Shift-click a control to inspect the part.

| Control | Action | Keyboard |
| --- | --- | --- |
| Run | Start or resume BB(2). Run again after the end to replay it. | G |
| Pause | Freeze the current tape position. | P |
| Step | Stop on the next printed row in the current direction. Searches cross one row at a time. | S |
| Reset | Stop and return to row 0 with all eight byte LEDs off. | R |
| Speed | Drag right or up to go faster, left or down to slow down. Scroll over the dial or tap it to cycle through ¼×, ½×, 1× and 2×. | Speed menu |

The display follows the project's BB(2) reader through 210 paper moves, four direction changes and 86 executed commands. A search moves the paper without executing the commands it passes. For example, step from row 44 to row 43 and watch the move count increase while the executed count holds. The full run stops at **E**, row 46. Switch to **Motion** or **Reader** to keep watching the same run. **Reversal loop** switches back to the short repeating demonstration.

The keys operate an offline simulation. They do not send commands to a Raspberry Pi or motors.

## Find parts

Open [Parts → Parts list](Turing-01.html#parts) to search the current purchasing sheet by name, part number or specification. **View in 3D** opens the appropriate camera for supported items. **Visible parts** controls which groups appear in the model. Quantities on the shopping list include packs, spares, supplies and optional extras.

Choose **Face → Control board** to look behind the removable panel. The [Adafruit 5545](https://www.adafruit.com/product/5545) PCF8574 board sits beside the Reset switch. Its placement and connector details are illustrative. Signal leads are omitted. Use [Controller](Turing-01.html#controller) for the separate PowerBlock on the Pi and [Power](Turing-01.html#power) for the rear switch and status light.

## Watch the tape reverse

[Watch a complete pass and return](Tape-motion.mp4) or [compare both spring rollers at half speed](Roller-reversal.mp4).

In the [offline viewer](Turing-01.html), choose **Motion** and **Show reversal**. Try **Left roller** or **Right roller** at ½× speed. Scrub the timeline to hold an exact position. The **Guides** button toggles the orange tracking stripe and the motion labels. **Reader** shows the moving print reflected between the red cursor lines.

Click the empty background to use the keyboard. Press **Space** to pause or resume. The **←** and **→** keys pause and step through the motion in increments of 1/24 second.

The loop follows the first BB(2) backward search. The feed moves paper to the right from row 3 to row 44. At the closing bracket it stops, then moves left to find the opening bracket at row 3. Both reels turn counterclockwise during forward travel as seen from the front. On the return both turn clockwise, the left reel winds and the right reel supplies paper.

The free strip stays the same length. When one side gains slack its spring lifts the roller and stores extra paper in that loop. On the tighter side the moving roller drops and its spring stretches. The millimetre readings are axle heights above the bottom of the case. The changing roll diameters assume 0.10 mm paper.

The viewer hides the front reel halves and some supports in **Motion**. Select **Inside** to see the assembled mechanism. The orange marks and arrows are visual aids. Playback smooths the 8 mm steps into continuous movement with a brief simulated reel delay. Speed, spring response and motor timing are illustrative. The separate GLB contains the stationary assembly.

![Cassette with the front, sides and top removed](Inside.png)

Drag to rotate, scroll or pinch to zoom, and right-drag to pan. Select a part to identify it, focus on it or hide it. **Parts** controls whole groups. **Exploded** separates the assemblies. Slide **Separate parts** back to zero to see how they line up. Choose a view again to restore its original camera and visibility.

## Render gallery

| View | What to look for |
| --- | --- |
| [Exterior](Exterior.png) · [Straight on](Front.png) | The walnut finish, smoked acrylic, LED byte display and optional controls. |
| [Walnut edging](Edging.png) · [Open in 3D](Turing-01.html#edging) | The end strip on the lid, the top and side strips of the removable face, and the brass corner screw. |
| [Inside](Inside.png) · [Exploded](Exploded.png) | How the deck, reel plane, rear electronics and shell fit together. The exploded offsets are for visibility. |
| [Paper path](Paper.png) · [Threading detail](Threading.png) | The 58 mm web passes under the white rods, over the spring rollers and through the pinch drive. The first view hides the two front reel halves. |
| [Reader](Reader.png) | The mirror reflects the printed symbols through the cursor bridge. The lens looks straight down at the separate code band. |
| [Rear drive](Drive.png) | Two reel motors on shelves, the lower drive motor and coupling, three driver boards and the rear power panel. |
| [External adapter](Adapter.png) · [Open in 3D](Turing-01.html#adapter) | Follow the DC lead from the desktop supply to the rear jack. |
| [Rear panel](Panel.png) · [Open in 3D](Turing-01.html#panel) | One I/O rocker, a yellow STATUS indicator and the single 12 V jack. |
| [Power](Power.png) · [Open in 3D](Turing-01.html#power) | Follow the two isolated switch circuits and the LED pair from the removable rear panel. |
| [Controller](Controller.png) · [Open in 3D](Turing-01.html#controller) | See the blue PowerBlock, its USB-C input and its two signal plugs over the left end of the Pi. |

In **Power**, the rear cover is hidden. Red carries unswitched 12 V, orange supplies the motors and lamps through pole A and black is the return. The purple pair runs from pole B to the PowerBlock SWITCH input. The yellow and teal pair connects the status LED. The converter's thick black USB-C lead plugs into the PowerBlock, which powers the Pi through its header.

The model shows the steady running light. At OFF, the drives and lamps lose power immediately. The PowerBlock requests Linux shutdown and the light pulses quickly. Wait until it stays dark before unplugging or switching on again. See the [installation and test sequence](../../hardware/README.md#power) and [printable pinout](../GPIO.pdf). Use the pinout for wiring. The model groups signal wires into looms and omits some connections.

## How closely it matches the build

The assembly uses all 28 installed prints from the [hardware schedule](../../hardware/README.md) at their original scale, including the embossed reel halves and the example 1.75 mm shim. The bearing gauge is a bench tool. The model shows cream reels, a dark window mask and the optional buttons and speed dial. The walnut grain and sheen are illustrative. The model includes 0.50 mm of edging on each banded edge. Clear finish and paint are surface treatments. Check the actual thickness at the controls before final assembly.

The enclosure, motion axes, web and optics follow the [revision B drawings](../Cassette-Cutaway.pdf). The stationary model shows BB(2) command 12 under the cursor. Wound rolls are shown as annuli at the illustrated diameters. Motors, bearings, electronics and other purchased parts are reconstructed from the drawings and parts list. The camera board uses the [B0292 outline and mounting pattern](https://www.welectron.com/mediafiles/productimg/arducam/Amazon/B0292_8MP_IMX219_Autofocus_USB_Camera_Datasheet.pdf).

| Nominal dimension | Value |
| --- | ---: |
| Enclosure width × height × base depth | 490 × 300 × 220 mm |
| Upper body depth | 180 mm |
| Walnut plywood thickness / installed edge allowance | 5.16 / 0.50 mm |
| Lid depth / side blank depth | 169.68 / 209.68 mm |
| Paper centre behind front face | 72 mm |
| Lateral paper clearance at each reel flange | 1 mm |
| Upper bracket foot to rear wall | 5.34 mm |
| Feed bracket foot to service cover | 6.34 mm |
| Gap between shaft ends inside coupling | 2 mm |
| Rear plate width × height × thickness | 130 × 54 × 2.03 mm |
| Converter input routes / supplied leads | 62 and 63 mm / about 120 mm each |
| USB-C route to PowerBlock / supplied lead | 229 mm / about 350 mm |
| Rocker cutout / total thickness with backing shim | Ø20.2 mm keyed / 2.50 mm |
| PowerBlock board / Pi header positions | 22 × 56 mm / 1–12 |
| Mirror tray to ideal camera field at 45° (projected) | About 1.25 mm |

The knob, rear plate, rocker and plug project beyond the case dimensions. **Power → Adapter** includes a separate model of the [Adafruit 352](https://www.adafruit.com/product/352) external supply. Its casing uses the [115 × 50 × 25 mm envelope listed by Letmeknow](https://letmeknow.fr/fr/alimentations-secteurs/1892-adafruit-alimentation-12v-5a-3760415510873.html). The cords are shortened and the wall plug is omitted. Other views hide the external adapter by default. The optional receipt printer, tools and unused spares are outside the assembly.

The four insulated sockets on the rocker illustrate where the two pairs of leads attach. Check the actual sockets against the available space. Mounts, fastener details, connector shapes and cable routes are illustrative. Wiring is partial.

A static intersection check found no overlaps larger than 0.001 mm³ between separate modeled objects at the nominal position. Several objects contain multiple details. The check does not test motion, access for tools, actual component tolerances or the installation sequence. Confirm the shim thickness, spring travel, paper tracking, lens focus and mirror alignment on the bench.

[Rebuild the model, viewer and renders](../../tools/assembly/README.md)
