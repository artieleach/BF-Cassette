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

The lower drive bracket front is at depth 155. Its foot reaches 208.5 at most. For the reel brackets the corresponding depths are 116 and 169.5. The rear interior surfaces are nominally 214.4 and 174.4. Leave these gaps unobstructed. Set the motor shaft 32 above the deck. Measure the bracket’s shaft height and subtract it from 32. Fit one 1.50, 1.75 or 2.00 shim, or adjust the source to match. Check the 5 to 8 coupler for clearance and keep shaft ends apart.

### Four guides and two spring rollers

Cut four 68 mm pieces from the 12 inch acetal rod. Deburr each end. Set the paired post sockets facing in at depths 42 and 102. Keep the feet outward. Fit the rods before fastening the posts. The feet take two #6 screws each. Pilot holes are at x ± 4.6 from the guide center and depths 27 and 117. Keep all fasteners away from the strip.

Each movable roller gets two 608s and a shaft through the closed slots. Space the inner post faces 63 apart and mount on risers. Retain the axles and fit two matched light springs per roller pulling upward. Test friction and load with scrap. Fit a nonrotating opaque flag and two sensors per roller, clear of the paper. Set the limits before the mechanical stops. Rising means excess slack. Falling means excess tension. Reverse feed and take-up roles on a backward search. Stop for persistent limits, conflicting sensors or invalid reads.

Start with 1 m of blank leader at each end. Two wraps around a 60 mm core plus the longest path to the reader use about 821 mm per side. Wind print inward. Route under the first guide, over the spring roller and under the next guide. Continue through the pinch drive, across the reader and through the matching three guides on the opposite side. The paper advances 8 mm per command. Test registration over several moves in both directions before threading the reels.

### Viewing assembly

1. Check a scrap blank in the mirror tray. The target is 100 × 17 × 1.9 first-surface glass. Leave the exposed optical coating untouched. With the back of the glass against the tray, use small adhesive dots near the ends on the back only. Allow for adhesive thickness when setting focus and tilt.
2. Drop an M3 nut into each end pocket with flats against the sidewalls. If tight, clear the slot before fitting glass. Fit an M3 × 12 screw with washer through each arm from the outside. Check that neither screw protrudes into the glass pocket.
3. Keep the two inside arm faces 119 apart, centered about x = 245. Support them on blocks behind the removable faceplate. Set the pivot line at depth 52.7 and height 72.7 before fastening. The supplied arms assume a 5.6 mm face. Adjust wall in mirror.scad and export again if needed. The high mirror edge goes toward the front. Start at 45 degrees and lock by friction.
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

Use the thicker sheet for the deck and offcuts for the reader bed, risers and motor shelves. The thinner shell uses a single 2 × 4 ft panel. Cut the five 490-wide pieces in sequence and place both 208.8-wide side blanks next to each other in the remainder. The layout fits with a 3 mm saw kerf. The upper rear notch on each side is 40 deep and 212 high. Screw the lower back to cleats. Keep the face removable for loading, route cable slack out of the path and mask the space behind the smoked window as desired. Keep cleats clear of motor feet and allow access to the power rocker. Check panel thickness against switch and encoder fittings. Recess locally if needed.

### Walnut finish

Keep the revision B cuts and square corners. The [exterior](../docs/assembly/Exterior.png) shows a satin walnut effect on birch plywood. The [parts list](../docs/Parts.csv) groups the supplies under **08 Finish**. The grain and sheen in the render are illustrative. Test the film, primer and decal on an offcut first.

1. **Dry-fit the front.** With the windows and controls off, print the [control strip proof](../docs/assembly/Turing-01-Control-Strip.pdf) on Letter paper at 100%. Check its 50 mm scale, cut out the two pieces and tape them together. The 426 × 79 mm strip sits flush with the bottom of the removable front, 32 mm in from each side. The button centers are 22 mm apart. Check all openings against the parts in hand.
2. **Prepare the panels.** Fill any exposed voids, smooth the edges and remove the dust. Prime the unfinished birch and let it dry. Follow the [film maker's preparation and application notes](https://www.d-c-fix.com/us-en/faq-moebelfolie/diy-260125.html). Paint the exposed perimeter of the 13 mm poplar deck satin black. Leave the deck top and interior faces bare.
3. **Apply the film panel by panel.** Run the grain across the front, lid and rear pieces and front to back on the sides. Smooth from the center out. Trim each piece at its own seams so the front and rear service cover can still come off. Cover visible plywood edges with narrow strips from the offcuts. Keep film off mating faces and out of openings.
4. **Fit the two decals.** The [print PDF](../docs/assembly/Turing-01-Decals.pdf) centers the [490 × 287 mm artwork](../docs/assembly/Turing-01-Walnut.svg) on one 20 × 12 in sheet. Request one unscaled rectangular print on opaque white vinyl with matte lamination. Trim the ivory label and espresso strip separately by hand. Center the ivory label on the reel window, then position the lower strip as in step 1. Open the windows and control holes before installing trim. If omitting the controls, use only the upper decal or remove the control markings and fill the five holes in the SVG before printing.
5. **Reassemble.** Keep the four brass screws accessible at the front corners. Check the switch and encoder threads with both film and decal fitted. For the cream reel faces, paint only the outward surfaces of the visible flanges. Keep paint off the bores, bonding surfaces and paper path. Let finishes cure before mounting parts.

The following film blanks allow 4 mm extra on each edge for trimming. Dimensions are in mm, with the first dimension along the roll. Cut the rear notches on the two side pieces after alignment.

| Roll | Piece | Film blank | Quantity |
| --- | --- | ---: | ---: |
| 1 | Front | 498 × 295 | 1 |
| 1 | Lid | 498 × 176.8 | 1 |
| 1 | Upper back | 498 × 220 | 1 |
| 2 | Lower service cover | 498 × 83 | 1 |
| 2 | Step return | 498 × 48 | 1 |
| 2 | Sides | 216.8 × 289.4 | 2 |

### Exporting prints

Open a .scad file in OpenSCAD, set part to the required filename stem and render. For example, from the hardware directory use the following commands.

```sh
openscad -D 'part="tray"' -o mirror/tray.stl mirror/mirror.scad
openscad -D 'part="guide-post"' -o feed/guide-post.stl feed/feed-hardware.scad
```

Mirror assembly mode is a preview. Export the individual parts for printing.
