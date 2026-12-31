// Paper transport hardware. Print in the supplied orientations, all units mm.
// Use bottom of each flat post against the deck after turning it upright.
// Example: openscad -o capstan.stl -D 'part="capstan"' tape-drive.scad
part = "capstan"; // [capstan,feed-post,center-spacer,side-spacer,dancer-roller,dancer-post,bearing-gauge]
seat = 22.2; // Nominal 608 shielded bearing, 22 OD. Test before making the set.
bore = 8.20; // Adjust for a close sliding fit, then bond drive roller to shaft.
slide = 8.6; // Free motion of an 8 mm axle in a vertical slot.
$fn = 112;

// Grooves centered 40 mm apart for Danco 96726 #9 rings.
// 11.5 mm roots, 2.6 mm flat, 45 degree chamfers. Effective OD ~16 mm.
module capstan() {
    rotate_extrude(convexity=8) polygon([
        [bore/2,0],[6.65,0],[7.05,0.4],[7.05,4.4],
        [5.75,5.7],[5.75,8.3],[7.05,9.6],
        [7.05,44.4],[5.75,45.7],[5.75,48.3],
        [7.05,49.6],[7.05,53.6],[6.65,54],[bore/2,54]]);
}
module spacer(h) {
    difference(){
        cylinder(h=h,d=11.6);
        translate([0,0,-1]) cylinder(h=h+2,d=8.45);
    }
}
// The paper wraps over the outside. 608s sit flush at each end.
// End shoulders only contact the outer races. No support in the center.
module roller() {
    rotate_extrude(convexity=6) polygon([
        [seat/2+.35,0],[13.6,0],[14,.4],[14,61.6],[13.6,62],
        [seat/2+.35,62],[seat/2,61.65],[seat/2,54.95],
        [9.5,54.95],[9.5,8.7],[seat/2,7.05],[seat/2,.35]]);
}
module slot(lo,hi){
    hull() for(y=[lo,hi]) translate([0,y,-1]) cylinder(h=12,d=slide);
}
// Post thickness 10. Set the two flat inner faces 68 apart for the drive.
// A dancer pair mounts 63 apart. Put the center of each pair on the tape centerline.
module post(feed){
    H = feed ? 61 : 82;
    M = feed ? 15 : 12;
    difference(){
        union(){
            translate([-M,0,0]) cube([M*2,H,10]);
            translate([-26,0,0]) cube([52,7,10]);
        }
        for(x=[-20,20]) translate([x,-1,5]) rotate([-90,0,0]) cylinder(h=9,d=4.2);
        if(feed){
            // Seat opens to outer face z=10, flat face z=0 inwards.
            translate([0,32,-1]) cylinder(h=12,d=17);
            translate([0,32,2.9]) cylinder(h=8,d=seat);
            slot(47,65);
            for(x=[-11,11]) translate([x,16,-1]) cylinder(h=12,d=3.3);
        } else {
            slot(20,57);
            // Auxiliary spring anchor positions.
            for(y=[65,71,77]) translate([0,y,-1]) cylinder(h=12,d=3.3);
        }
    }
}
if(part=="capstan") capstan();
if(part=="feed-post") post(true);
if(part=="center-spacer") spacer(33);
if(part=="side-spacer") spacer(10);
if(part=="dancer-roller") roller();
if(part=="dancer-post") post(false);
if(part=="bearing-gauge") difference(){
    cylinder(d=28,h=7);
    translate([0,0,-1]) cylinder(d=seat,h=9);
}
