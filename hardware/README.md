# Cassette hardware • revision B

All dimensions are millimeters. Use [the cutaway](../docs/Cassette-Cutaway.pdf) as a placement study. The fit checks are geometric. Test parts, lens focus, light, paper friction and spring pressure on the bench.

## Print schedule

Print at 100% in the supplied orientations. Try PLA with 0.2 mm layers and three or four walls. Print the gauge first. Correct the 22.2 mm bearing seat in the source if needed. Keep the bolt pattern and shaft spacing unchanged.

| Folder | Models and quantities |
|---|---|
| reels | 2 reel-male and 2 reel-female |
| drive | 1 bearing-gauge, 1 capstan, 2 feed-post, 1 center-spacer, 2 side-spacer, 2 dancer-roller and 4 dancer-post |
| feed | 8 guide-post and exactly 1 of the three shim options |
| mirror | 1 tray and 2 arm |

There are 15 distinct STL files. Print 29 pieces including the gauge and one chosen shim. The 12 pieces in feed and mirror are the additions to the original 17. The 1 kg spool budget covers both sets. Allow about 600 g including trial parts. For a 1.75 mm shim, choose a layer height that gives the intended finished thickness and measure the print.

Print both reel halves with the [embossed face](../docs/Paper-Reel.jpg) on the bed. The six symbols read `[>+<-]` clockwise, each raised 0.6 mm above its pocket. For plain faces, set `face_relief = 0` in [paper-reel.scad](reels/paper-reel.scad) and export both halves again.

## Placement

Read x from the left of the assembled front panel, height from the case bottom, and depth from the outside front face. Keep shaft axes parallel and center the 58 mm web at depth 72. The top of the deck is at height 13. Check actual panel thickness and make up the difference at the deck before setting the optical heights.

| Part | x | Height | Notes |
|---|---:|---:|---|
| Reel axes | 133 and 357 | 191 | Set each shelf from the measured motor center height. |
| Fixed guides | 38, 128, 362, 452 | 59.35 | Outside diameter 12.7. Paper touches the underside. |
| Spring rollers | 83 and 407 | 79 nominal | Set post bases at height 40. Axle centers travel from 60 to 97. |
| Lower feed and pinch shafts | 164 | 45 and about 64 | Upper shaft follows the tires. |
| Paper surface | 245 | 53 | Smooth flat bed, printed side up. |
| Mirror pivot axis | 245 center | 72.7 | Depth 52.7. Each pivot is near one end of the tray. |
| Camera lens | 245 | 115 | Depth 77. Adjust the 62 working distance and calibrate. |

### Feed and reel motors

Use one aluminum hub for each reel. From inside each male half, fit four M3 × 8 screws into the hub outside. Check set screw access, screw ends and flange clearance. Test the joint before bonding the halves. Keep the barrel smooth and let the adhesive cure before mounting. The removable rear should clear the bracket feet and cable exits. Mount the Pi with connectors accessible behind the reel plane.

The feed posts have a 68 mm inside gap. Install one 608 bearing in each post from the outside. Center the capstan on the first shaft, fit both #9 O-rings and bond the capstan after dry fitting. The second shaft carries a short spacer, a 608 bearing, the center spacer, a second bearing and the other short spacer. Lower it into the open slots, retain both ends and check tire alignment.

The lower drive bracket front is at depth 155. Its foot reaches 208.5 at most. For the reel brackets the corresponding depths are 116 and 169.5. The rear interior surfaces are at depths 214.84 and 174.84, leaving 6.34 and 5.34 respectively. Leave these gaps unobstructed. Set the motor shaft 32 above the deck. Measure the bracket’s shaft height and subtract it from 32. Fit one 1.50, 1.75 or 2.00 shim, or adjust the source to match. Check the 5 to 8 coupler for clearance and keep shaft ends apart.

### Four guides and two spring rollers

Cut four 68 mm pieces from the 12 inch acetal rod. Deburr each end. Set the paired post sockets facing in at depths 42 and 102. Keep the feet outward. Fit the rods before fastening the posts. The feet take two #6 screws each. Pilot holes are at x ± 4.6 from the guide center and depths 27 and 117. Keep all fasteners away from the strip.

Each movable roller gets two 608s and a shaft through the closed slots. Space the inner post faces 63 apart and mount on risers. Retain the axles and fit two matched light springs per roller pulling upward. Test friction and load with scrap. Fit a nonrotating opaque flag and two sensors per roller, clear of the paper. Set the limits before the mechanical stops. Rising means excess slack. Falling means excess tension. Reverse feed and take-up roles on a backward search. Stop for persistent limits, conflicting sensors or invalid reads.

Start with 1 m of blank leader at each end. Two wraps around a 60 mm core plus the longest path to the reader use about 821 mm per side. Wind print inward. Route under the first guide, over the spring roller and under the next guide. Continue through the pinch drive, across the reader and through the matching three guides on the opposite side. The paper advances 8 mm per command. Test registration over several moves in both directions before threading the reels.

### Viewing assembly

1. Check a scrap blank in the mirror tray. The target is 100 × 17 × 1.9 first-surface glass. Leave the exposed optical coating untouched. With the back of the glass against the tray, use small adhesive dots near the ends on the back only. Allow for adhesive thickness when setting focus and tilt.
2. Drop an M3 nut into each end pocket with flats against the sidewalls. If tight, clear the slot before fitting glass. Fit an M3 × 12 screw with washer through each arm from the outside. Check that neither screw protrudes into the glass pocket.
3. Keep the two inside arm faces 119 apart, centered about x = 245. Support them on blocks behind the removable faceplate. Set the pivot line at depth 52.7 and height 72.7 before fastening. The supplied [arm](mirror/arm.stl) fits a 5.16 mm face. Print two. For other thicknesses set `wall` in [mirror.scad](mirror/mirror.scad) and export the arm again. The edge strips are outside the mounting area. The high mirror edge goes toward the front. Start at 45 degrees and lock by friction.
4. Cut a clear 128 × 10 bridge from the 0.080 inch sheet. Draw two fine red lines across its underside at 60.5 and 67.5 from one end. Slide the bridge into the arm slots, centered from depths 48 to 58. Retain the ends. Check for free paper travel below the bridge. The front slit uses a separate clear cover.
5. Use the two Ice White modules to illuminate the symbol and code bands. Frost two small clear offcuts to soften the light. Keep the lamps out of the direct view. Connect in parallel to switched 12 V power. Check for glare and shadow in both the slit and live camera.
6. The symbol center is 10 mm from the front edge of the paper. Use nine mark centers at 18, 22, 26, 30, 34, 38, 42, 46 and 50. The mark span is now 32 mm. The drawing shows the 12th command of the BB(2) example with upcoming instructions to the left. Adjust the print orientation and camera coordinates together. The nominal camera ray passes close to the rear of the tray. Bench-test the whole view before final attachment.

## Power

Use one [12 V, 5 A adapter](https://www.adafruit.com/product/352) with a center-positive 5.5 × 2.1 mm plug. The optional receipt printer has its own supply. See the [rear panel](../docs/assembly/Panel.png), [power wiring](../docs/assembly/Turing-01.html#power) and [PowerBlock close-up](../docs/assembly/Turing-01.html#controller).

```text
Jack +12 V
  ├── always live ── 5 V, 3 A converter ── USB-C ── PowerBlock
  │                                                    ├── Pi 4B via header
  │                                                    └── OUT ± to four slot sensors
  └── rocker pole A ──┬── three A4988 VMOT inputs in parallel
                      └── two reader lamps in parallel
Jack sleeve ── common return for converter, drivers and lamps

PowerBlock SWITCH ── rocker pole B ── PowerBlock SWITCH
PowerBlock LED + ── 1 kΩ ── yellow LED anode → cathode ── LED −
```

Use one maintained double-pole, single-throw (DPST) rocker. **Pole B is an isolated dry contact.** Wire its two terminals only to the PowerBlock SWITCH pair. Never bridge poles A and B or apply supply voltage to SWITCH. The PowerBlock automatically recognizes a maintained switch.

| Rocker | Yellow STATUS LED | What happens |
| --- | --- | --- |
| ON | Slow pulse | The drivers and lamps receive 12 V. The Pi boots with motion disabled. |
| ON | Steady | The PowerBlock service is running. Check tape alignment before enabling motion. |
| OFF | Fast pulse | The motors lose holding torque and the lamps go out immediately. The PowerBlock requests Linux shutdown and keeps the Pi powered during shutdown. |
| OFF | Dark after shutdown | The PowerBlock has switched off its Pi output. You can unplug or switch on again. |

Stop the tape before switching off in normal use. **Wait for the fast pulse to finish and the LED to stay dark.** If the expected sequence fails, check the Pi and service before disconnecting power. The LED reports the controller state. It cannot confirm a filesystem flush. A stalled OS, missing driver or mains outage can still cause data loss. The converter and PowerBlock input remain live in standby. Unplug the adapter before opening or rewiring the machine.

### Rear panel and controller

Dimensions are in mm using front-view coordinates. Seen from behind, the rocker is on the left, the LED in the middle and the jack on the right. Confirm the fittings on scrap before cutting the panel.

1. Center a 100 × 34 opening with 4 mm corner radii at x = 333, height 48 in the lower back. Cover it from outside with a 130 × 54 offcut of 2.03 mm acrylic. The model shows a dark label and four fasteners at x = 276 and 390, heights 29 and 67. Leave slack to remove the cover.
2. At x = 304, height 48, fit the [Tensility 54-00526 jack](https://tensility.s3.us-west-2.amazonaws.com/imports/product_spec_sheets/54-00526.pdf) in a 13.9 mm round cutout with horizontal flats 12.8 mm apart. Its panel range is 1.5 to 3.5 mm.
3. At x = 362, height 48, fit the [Würth 471017268143 rocker](https://www.we-online.com/components/products/datasheet/471017268143.pdf#page=1). Add an insulating backing ring cut from scrap to bring the thickness to 2.5 mm, nominally 0.47 mm extra. Follow the 2.5 mm panel drawing for the Ø20.2 cutout and 2.2 wide lower keyway ending 11 mm below center. Meter the four 4.8 × 0.8 tabs with power disconnected. Confirm 1a–2a and 1b–2b close only at ON and stay isolated from one another in both positions. Use insulated receptacles.
4. At x = 333, height 48, use a 5.2 mm hole for a [5 mm yellow LED](https://www.adafruit.com/product/2700). Retain its flange on the inside. Use one of the spare 1 kΩ resistors in series with its anode and insulate both leads. Follow the polarity on the [PowerBlock LED terminals](https://www.petrockblock.com/powerblock-getting-started/). This ninth LED uses no Pi GPIO.
5. Fit the [USB-C PowerBlock](https://www.petrockblock.com/product/powerblock/) over physical header pins 1–12, aligned with pin 1. Support the [22 × 56 board](https://www.petrockblock.com/2020/03/21/new-powerblock-high-current-power-switch-ic-usb-c/) with insulating spacers sized to the seated connector. Verify the supplied revision, socket positions, spacer height and header clearance against the actual parts.
6. Mount the [Konnected converter](https://konnected.io/products/12v-to-5v-usb-power-converter?variant=31177730064457) on the deck at x = 250, depth 178. Its 46 × 27 × 14 body runs left to right with mounting centers 52 apart. The model uses 229 mm of the roughly 350 mm USB-C lead. Secure the excess clear of moving parts. Leave space for cooling. Plug it into **PowerBlock USB-C only**. Leave the Pi USB-C port and other 5 V inputs empty. Avoid USB peripherals that can backfeed the Pi.

### Wiring and commissioning

- Split the positive lead **before** the rocker. Use stranded 18 AWG wire for 12 V, insulate the splices and secure the harness. Red carries unswitched 12 V, orange switched 12 V and black the return. Return motor current directly to the supply and keep logic grounds common. Keep 12 V off the Pi and PowerBlock.
- Supply the [A4988 logic](https://www.pololu.com/product/1182) from Pi 3.3 V. Fit a 100 µF, 25 V capacitor at each driver, positive to VMOT and negative to GND. Set the current limit to 350 mA per [motor](https://www.adafruit.com/product/324) phase. Power the [slot sensors](https://www.adafruit.com/product/3986) from PowerBlock switched 5 V OUT. Pull each open-collector output up to **3.3 V** through 10 kΩ.
- Budget about 17 W at the converter input for 15 W out at 90% efficiency. Counting both phases of all three motors at nameplate ratings gives 25.2 W. The two [Mini3 lamps](https://www.wired4signsusa.com/products/mini3-led-sign-module-mini-series) add 0.48 W. This rough 43 W allowance leaves headroom within 60 W. The Pi, camera, controller and sensors share the converter's 3 A limit, which derates above 40 °C. Check actual loads, switch inrush and temperature.
- Verify polarity and 5 V output before connecting the controller. Commission without motors or tape first. Install the [PowerBlock driver](https://github.com/petrockblog/PowerBlock) on the Pi and check that the `powerblock` service starts `powerblockservice` at boot. Verify `activated=1`, `statuspin=17` and `shutdownpin=18` in `/etc/powerblockconfig.cfg`. Leave the [shutdown hook](https://github.com/petrockblog/PowerBlock/blob/master/scripts/powerblockservice) enabled.
- Exercise an ON → OFF → ON cycle, waiting for the LED sequence above. Verify that Linux shuts down normally, VMOT falls immediately at OFF and Pi power falls only after shutdown. Confirm the next boot leaves motion disabled. Repeat the voltage and [undervoltage checks](https://www.raspberrypi.com/documentation/computers/os.html#get_throttled) with the camera running, the motors starting and reversing, and the case closed. These checks still require physical hardware.

## GPIO assignments

Use the [printable wiring card](../docs/GPIO.pdf) or [40-pin CSV](GPIO.csv). All software uses BCM numbering. The physical column follows the [Pi 4B header](https://pinout.xyz/). The first 12 positions are covered by the PowerBlock, including **BCM 17 on physical 11** and **BCM 18 on physical 12**. Move the old feed STEP wire to **BCM 24 on physical 18** before attaching the board. Disable SPI0 so BCM 7–11 remain available. Leave physical pins 27 and 28 free for the ID EEPROM.

| Signal, in order | BCM | Physical | Direction at Pi |
| --- | --- | --- | --- |
| PowerBlock S2 status / S1 shutdown | 17 / 18 | 11 / 12 | Out / in |
| M1 left reel STEP / DIR | 27 / 25 | 13 / 22 | Out |
| M2 feed STEP / DIR | 24 / 23 | 18 / 16 | Out |
| M3 right reel STEP / DIR | 12 / 11 | 32 / 23 | Out |
| Shared active-low EN | 22 | 15 | Out |
| Left roller upper / lower limits | 7 / 8 | 26 / 24 | In |
| Right roller upper / lower limits | 9 / 10 | 21 / 19 | In |
| Byte LEDs 128 / 64 / 32 / 16 | 5 / 6 / 13 / 19 | 29 / 31 / 33 / 35 | Out |
| Byte LEDs 8 / 4 / 2 / 1 | 26 / 16 / 20 / 21 | 37 / 36 / 38 / 40 | Out |
| Optional I²C SDA1 / SCL1 | 2 / 3 | 3 / 5 | Data / clock |
| Logic supply / ground | — | 17 / 14 | 3.3 V / GND |

Fit 10 kΩ pull-downs on STEP and DIR and a 10 kΩ pull-up to 3.3 V on EN so the drivers start disabled. Give each byte LED a separate 1 kΩ resistor. The bench reader supports only M2 and the byte LEDs. Use `--drive 24 23 22 32` for the example 32 pulses per row. Keep the reel drivers disconnected from EN and disabled during bench tests. The shared EN, reel signals, limit inputs and optional controls describe the full build and need corresponding software.

The optional [PCF8574 breakout](https://learn.adafruit.com/adafruit-pcf8574/pinouts) fits inside the front panel beside Reset. Power it at 3.3 V, use common ground and enable I²C1. Keep the expander at its default address `0x20`. Access SDA1 and SCL1 at the underside solder pads of physical pins 3 and 5 before mounting the Pi. Insulate and strain-relieve the leads. With P0–P5 written high, wire Run, Pause, Step and Reset to P0–P3 and the encoder A/B to P4/P5. Contacts close to ground. Leave P6/P7 free. Poll and debounce fast enough to resolve both encoder channels.

## Enclosure

The [cut list](../docs/Cut-List.csv) gives the **saw blank** and **finished size** of each panel. Use the [one-sheet layout](../docs/Walnut-Layout.pdf) for grain direction and the [front elevation](../docs/drawings/Cassette-Panels.png) for openings. The finished cabinet measures 490 wide × 300 high × 220 deep. The upper body is 180 deep and the rear step starts at height 88. All corners stay square.

### Check the stock

The shell uses one [PureBond 1727 walnut plywood panel](https://www.homedepot.com/p/203552966). The nominal ¼ in sheet is listed at 0.203 in, modeled here as **5.16 mm**. The walnut veneer faces out. Use the separate 13 mm poplar stock for the deck and save the offcuts for the reader bed, risers and motor shelves.

Measure the plywood thickness `t` before cutting. Iron the [matching edging](https://www.homedepot.com/p/314095456) onto one edge of a square scrap, let it cool and trim it flush. Measure the change in width to find the installed band thickness `b`. The cut list allows **0.50 mm** per edge, including adhesive. If your measurements differ, use these adjustments.

- **Width** of each full-width saw blank is `490 − 2b`. Subtract `b` from the finished height of the front, upper back and lower service cover. The lid and step return only get end strips.
- **Lid depth** is `180 − 2t`. The return stays 40 deep. Both side blanks are `(220 − 2t) × (287 − t)`. The 40 × 212 notch stays the same.
- **Mounts** follow the inside surfaces. Front and rear screw centers sit `t + 6.35` in from each finished side with the specified square cleats. Set the mirror arm's `wall` value to `t`. Check the acrylic, switch collars and encoder on the actual face.

### Cut the shell

Set the 48 in grain direction left to right with the walnut face up. Sheet X and Y in the CSV start at the lower left of this layout. Each cut allows a 3 mm kerf between pieces. Recalculate the positions for a different blade or stock size. The dimensions below are in mm, along the grain first.

| Part | Saw blank | Finished size | Band in this order |
| --- | ---: | ---: | --- |
| Removable front | 489 × 286.5 | 490 × 287 | Left, right, top |
| Upper back | 489 × 211.5 | 490 × 212 | Left, right, top |
| Lower service cover | 489 × 74.5 | 490 × 75 | Left, right, top |
| Step return | 489 × 40 | 490 × 40 | Left, right |
| Lid | 489 × 169.68 | 490 × 169.68 | Left, right |
| Sides, mirrored pair | 209.68 × 281.84 each | Same, then notch | None |
| Poplar deck | 490 × 220 | 490 × 220 | Paint exposed edge black |

1. Crosscut two 489 mm lengths. Rip the front and upper back from the first. Rip the lid, lower back, return and a strip 281.84 high from the second. Cut the two side blanks side by side from that strip.
2. Mark both sides with the walnut face up. **The front edges face each other on the sheet.** Remove 40 wide × 212 high at the upper left of the left piece and upper right of the right piece. The other panels cover all sawn edges of the sides.
3. Fit the 13 strips individually, allowing extra length for trimming. The exact installed length totals 3,034.36 mm. One 25 ft roll gives 7,620 mm. Start with the short ends. Cool and trim flush before fitting the continuous top strip across the ends. Leave the bottom edges, cutouts and mating surfaces bare.
4. Dry-fit the shell on the deck. The underside of the lid is at height 294.84 and the underside of the return is at 82.84. Fix the sides to 12.7 square cleats. Place the front screws at x = 11.51 and 478.49, heights 22 and 288. Use the same x positions at heights 105 and 280 on the upper back and 22 and 74 on the lower back. Pilot-drill into the cleats. Leave the front and lower cover removable.
5. Lay out the openings on the **finished** panels. Heights on the drawing are measured from the case bottom. Subtract 13 for heights from the bottom edge of the front or service cover. Viewed from behind, mark the [service opening](#rear-panel-and-controller) 157 from the finished left edge and 35 up from the panel bottom. Keep slack in the cables for removal.
6. Check the hardware behind the face and rear wall. The model holds the optics and circuit boards fixed. The camera rails reach 115.84 from depth 59, the display spacers span 130.09 from depth 44.75 and the board standoffs span 13.24 from depth 161.6. These are target distances. Fit the actual supports to the measured wall positions. Keep the motor feet and power rocker clear.

### Base and riser templates

Print the [US Letter](../docs/Base-Template-Letter.pdf) or [A4](../docs/Base-Template-A4.pdf) set single-sided at **Actual size (100%)**. Check the 50 mm square and 100 mm rule on page 1. Join pages 2–4 from left to right, trimming the left dashed line on B2 and B3 and matching the diamonds. Page 5 has four separate riser patterns and the base coordinates. The [18 × 24 in sheet](../docs/Base-Template-18x24.pdf) includes everything at full size without joins.

Check the assembled rectangle measures **490 × 220 mm**. Trim to the outside border and tape it to the **top** of the 13 mm poplar base before installing the sides. Read X from the left and Y from the front edge of the base. The gray strips show where the cabinet walls sit.

| Mark | What to do |
| --- | --- |
| 20 plain crosses | Check the eight fixed guide feet and two feed posts over the marks. Transfer the centers. The holes through the printed feet are screw clearances. Use a smaller pilot in the wood. |
| 10 ringed crosses | Dry-fit the feed bracket on its shim, the converter tabs and the two lamp brackets. Check the shaft and wiring clearances. Use the actual parts to confirm the centers before drilling. |
| Shaded footprints | Mark the four corner cleats, two mirror supports, reader bed and four risers for placement. The model specifies no base screws for these blocks. |
| Eight crosses on separate patterns | Drill the **tops of the riser blocks** for the spring roller posts. Use 55 × 16 blocks at the front and 55 × 24 at the rear, all 27 high. Match LF, RF, LR and RR to the deck labels. |

Remove the paper and test the pilot bit and depth on scrap with the actual screw and foot. Use a depth stop and keep the tips inside the wood. Check the 63 mm gap between each pair of spring roller posts and the 68 mm gap between feed posts. The reel motors mount on shelves. The Pi, drivers and camera rails mount on the upper back. The sensor boards sit above the rear risers.

### Drill and cut templates

Print [US Letter](../docs/Panel-Templates-Letter.pdf) or [A4](../docs/Panel-Templates-A4.pdf) single-sided at **Actual size (100%)** with auto-rotate enabled. Turn off scaling and mirroring. Check page 1 first. The square should measure 50 mm both ways and the long rule should measure 100 mm. A print shop can use the [single 24 × 36 in sheet](../docs/Panel-Templates-24x36.pdf) to skip taping.

1. Separate pages 5–7 at the dotted line. Join F1–F3 above F4–F6 for the front, U1–U3 for the upper back and L1–L2 for the lower back. Trim each incoming sheet at the left dashed line, overlap it onto the preceding sheet and match the diamonds. Trim the upper dashed line of the lower front row and overlap it onto the top row.
2. Check that each assembled plywood pattern measures **490 mm across**. Trim to the gray outline and tape it to the outside walnut face with the banded edge at the top. The templates already account for the deck and step. The single lower rear opening sits to your left as you face the back.
3. Mark the **S** centers above the cleats. Verify the inset against your stock thickness as described [above](#check-the-stock). Choose clearance and pilot sizes for the actual screws. Use **P** to match the four acrylic plate fasteners to the lower cover. Check their length against the plywood and acrylic together.
4. Leave the saw line on the part and finish to the line. The small corner crosses in the slit and service opening locate 6 and 8 mm drills respectively. The R65 marks are compass centers. Skip unused controls and check the encoder bushing against the nominal 7.2 mm opening on scrap. Use the rocker, LED and jack pattern only on the [separate acrylic plate](#rear-panel-and-controller).

### Walnut finish

1. **Check the artwork.** Print the [control strip proof](../docs/assembly/Turing-01-Control-Strip.pdf) on Letter paper at 100%. Check the 50 mm scale and tape the two pieces together. The 426 × 79 strip sits flush with the bottom of the removable front, 32 in from each finished side. The button centers are 22 apart. Test the openings against the fittings in hand.
2. **Finish the wood.** Protect the thin walnut face when trimming the edging. Sand lightly with the grain. Test the clear finish on a banded offcut. Apply at least three coats of [satin polyurethane](https://www.homedepot.com/p/100276302) to the walnut face and matching edges, following the label for recoating and curing. The [exterior](../docs/assembly/Exterior.png) shows natural walnut without stain. The actual grain will vary. Paint the exposed 13 mm poplar deck edge satin black.
3. **Fit the two decals.** Check adhesion on the fully cured sample. The [print PDF](../docs/assembly/Turing-01-Decals.pdf) centers the [490 × 287 mm artwork](../docs/assembly/Turing-01-Walnut.svg) on one 20 × 12 in sheet. Request one unscaled rectangular print on opaque white vinyl with matte lamination. Trim the ivory label and espresso strip separately by hand. Center the ivory label on the reel window, then position the lower strip as in step 1. Open the windows and control holes before installing trim. If omitting the controls, use only the upper decal or remove the control markings and fill the five holes in the SVG before printing.
4. **Reassemble.** Keep the four brass front screws accessible. Check the switch and encoder threads with the decal fitted. For the cream reel faces, paint only the outward surfaces of the visible flanges. Keep paint off the bores, bonding surfaces and paper path. Let finishes cure before mounting parts.

### Exporting prints

Open a .scad file in OpenSCAD, set part to the required filename stem and render. For example, from the hardware directory use the following commands.

```sh
openscad -D 'part="tray"' -o mirror/tray.stl mirror/mirror.scad
openscad -D 'part="guide-post"' -o feed/guide-post.stl feed/feed-hardware.scad
```

Mirror assembly mode is a preview. Export the individual parts for printing.
