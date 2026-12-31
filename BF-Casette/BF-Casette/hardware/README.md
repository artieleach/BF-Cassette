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

### Enclosure

Use the thicker sheet for the deck and offcuts for the reader bed, risers and motor shelves. The thinner shell uses a single 2 × 4 ft panel. Cut the five 490-wide pieces in sequence and place both 208.8-wide side blanks next to each other in the remainder. The layout fits with a 3 mm saw kerf. The upper rear notch on each side is 40 deep and 212 high. Screw the lower back to cleats. Keep the face removable for loading, route cable slack out of the path and mask the space behind the smoked window as desired. Keep cleats clear of motor feet and allow access to the rear cutoff. Check panel thickness against switch and encoder fittings. Recess locally if needed.

Open a .scad file in OpenSCAD, set part to the required filename stem and render. For example, from the hardware directory use the following commands.

```sh
openscad -D 'part="tray"' -o mirror/tray.stl mirror/mirror.scad
openscad -D 'part="guide-post"' -o feed/guide-post.stl feed/feed-hardware.scad
```

Mirror assembly mode is a preview. Export the individual parts for printing.
