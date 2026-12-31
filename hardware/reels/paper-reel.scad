// Direct-drive reel for 58 mm paper, dimensions in millimeters.
// Print two reel-male (motor) and two reel-female (free) halves at 100%.
// Both parts sit flat on the build plate in their exported orientations.
// Example: openscad -D 'part="reel-male"' --export-format binstl -o reel-male.stl paper-reel.scad
//
// One Pololu 1998 hub per reel, per manufacturer drawing
// https://www.pololu.com/file/0J665/1998-5mm-m3-hub-dimensions.pdf
// Seat its flat face outside the motor flange. Before joining the halves,
// install four M3 x 8 mm pan-head screws from INSIDE the motor half.
// Check screw ends, centering and set-screw access before gluing.
// Align round windows, dry fit, then bond the center spigot with epoxy.
// Keep the barrel seam smooth and the paper path free of adhesive.
// Mount on the 5 mm motor shaft using the hub's radial set screw.
// Allow room for a hex key between the motor mount and the flange.

/* [Output] */
part = "assembly"; // [assembly, reel-male, reel-female]
exploded_gap = 0; // [0:1:30]

/* [Paper spool] */
paper_width = 58;
side_clearance = 1;
barrel_d = 60;
barrel_wall = 2.4;
flange_d = 118;
flange_thickness = 3.2;
window_count = 6;
window_d = 19.2;

/* [Fit] */
shaft_bore_d = 6; // [5.5:0.05:6.5]
joint_diametral_clearance = 0.4; // [0.15:0.05:0.8]
m3_hole_d = 3.4; // [3.2:0.05:3.8]
bolt_circle_d = 12.7;

/* [Hidden] */
eps = 0.05;
spigot_length = 4;
spigot_wall = 1.8;
half_width = paper_width/2 + side_clearance;
t = flange_thickness;
joint_z = half_width + t;
body_width = 2*joint_z;
barrel_r = barrel_d/2;
inner_r = barrel_r - barrel_wall;
spigot_r = inner_r - joint_diametral_clearance/2;
tip_inner_r = spigot_r-spigot_wall;
window_r = (flange_d+barrel_d)/4;
$fn = 160;

assert(inner_r > 8+spigot_wall+2);
assert(window_r-window_d/2 >= barrel_r+2 && window_r+window_d/2 <= flange_d/2-2);
assert(window_count >= 3 && 2*window_r*sin(180/window_count) >= window_d + 2);
assert(half_width > spigot_length+6);
assert((bolt_circle_d-shaft_bore_d-m3_hole_d)/2 > 1);
assert(t >= 3);

function barrel_profile(male) = male ? [
    [barrel_r,joint_z], [spigot_r,joint_z],
    [spigot_r,joint_z+spigot_length-0.4],
    [spigot_r-0.4,joint_z+spigot_length],
    [tip_inner_r,joint_z+spigot_length],
    [tip_inner_r,joint_z],
    [inner_r,joint_z-(inner_r-tip_inner_r)], [inner_r,t]
] : [
    [barrel_r,joint_z], [inner_r+0.3,joint_z],
    [inner_r,joint_z-0.3], [inner_r,t]
];

module reel_half(male) {
    difference() {
        rotate_extrude(convexity=10)
            polygon(concat([[flange_d/2,0], [flange_d/2,t], [barrel_r,t]],
                barrel_profile(male), [[shaft_bore_d/2,t], [shaft_bore_d/2,0]]));
        for (i = [0:window_count-1])
            rotate([0,0,i*360/window_count]) translate([window_r,0,-eps])
                cylinder(h=t+2*eps,d=window_d,$fn=80);
        if (male) for (angle=[0:90:270]) rotate([0,0,angle])
            translate([bolt_circle_d/2,0,-eps])
                cylinder(d=m3_hole_d,h=t+2*eps,$fn=48);
    }
}

module assembly() {
    color([0.28,0.43,0.43]) reel_half(true);
    color([0.28,0.43,0.43]) translate([0,0,body_width+exploded_gap])
        rotate([180,0,0]) reel_half(false);
}

if (part=="reel-male") reel_half(true);
else if (part=="reel-female") reel_half(false);
else if (part=="assembly") assembly();
else assert(false, "Choose a listed part");
