// Cassette, fixed guide post and drive-motor shims. All dimensions in mm.
// Print eight identical guide posts upright. Match each pair with the
// sockets facing in, feet out. Center on the web depth and set the
// flat inner faces 60 mm apart, i.e. depths 42 and 102 at datum 72.
// Capture one 68 mm x 12.7 mm rod before attaching the second post.
// Deburr and check socket fit. Pilot-drill for two #6 x 1/2 in screws per foot.
// Print ONE shim after measuring the motor centerline from its mounting
// surface. Choose thickness = 32 minus actual shaft height. Dry-fit first.
// https://cdn-shop.adafruit.com/datasheets/1297dim.jpg
// Example: openscad -D 'part="shim-1.75"' -o shim-1.75.stl feed-hardware.scad

part = "guide-post"; // [guide-post,shim-1.50,shim-1.75,shim-2.00]
rod_diameter = 12.7;
socket_clearance = 0.30;  // Diametral. Increase if the printed bore runs small.
socket_depth = 4.20;
rod_length = 68;
inner_gap = 60;
web_height = 40;
$fn = 100;

module blank(w,d,h,r) {
    hull() for (x=[-w/2+r,w/2-r], y=[r,d-r])
        translate([x,y,0]) cylinder(r=r,h=h);
}

module guide_post() {
    // Origin on deck at inside face. +Y points away from the strip.
    // Full 18 mm travel width. All screw heads and tools clear the upright.
    axis_h = web_height + rod_diameter/2;
    socket_d = rod_diameter + socket_clearance;
    assert(rod_length < inner_gap + 2*socket_depth);
    assert(rod_length > inner_gap + socket_depth);
    assert(socket_d < 14.5 && socket_depth < 6);
    difference() {
        union() {
            blank(18,22,5.2,1.6);
            // Flat inward face, subtly rounded top. Shaft parallel to Y.
            translate([0,8,0]) rotate([90,0,0])
                linear_extrude(height=8) hull() {
                    translate([-9,0]) square([18,axis_h]);
                    translate([0,axis_h]) circle(r=9);
                }
        }
        translate([0,-1,axis_h]) rotate([-90,0,0])
            cylinder(d=socket_d,h=socket_depth+1);
        for(x=[-4.6,4.6])
            translate([x,15,-1]) cylinder(d=4.25,h=7.2);
    }
}

module shim(t) {
    // Front edge Y=0 at the outer vertical face. Rear edge has clipped corners.
    // Slot width 5.0 leaves clearance for the 4.2 mm bracket slots.
    difference(){
        linear_extrude(height=t) polygon([
           [-25,0],[25,0],[25,48.5],[20,53.5],[-20,53.5],[-25,48.5]]);
        for(x=[-15,15]) hull()
            for(y=[11.5,42.5]) translate([x,y,-1]) cylinder(d=5,h=t+2);
    }
}

if(part=="guide-post") guide_post();
else if(part=="shim-1.50") shim(1.5);
else if(part=="shim-1.75") shim(1.75);
else if(part=="shim-2.00") shim(2);
else assert(false,"Select a listed part");
