// Turing cassette, revision B. All dimensions in mm. OpenSCAD.
// Print one tray and two arms, in the exported orientations.
// Preview the optical assembly with part="assembly".
part="assembly"; // [assembly,tray,arm]
angle=45; // [43:0.25:47] Tilt in preview. Aim at 45 degrees.
$fn=64;
pivot=4; // height in the tray as printed
wall=5.16; // walnut plywood face, banding is confined to outer edges
d0=53-(pivot-3.6)/sqrt(2);
h0=73-(pivot-3.6)/sqrt(2);
module tray(){
 difference(){
  union(){
   translate([-59.5,-10,0]) cube([119,20,1.7]);
   for(s=[-1,1]){
    translate([-59.5,s*9.4-.6,0]) cube([119,1.2,3.2]);
    translate([s*54.95-4.55,-10,0]) cube([9.1,20,8.5]);
   }
  }
  for(s=[-1,1]){
   translate([s*55,0,pivot]) rotate([0,90,0]) cylinder(h=12,d=3.45,center=true);
   // Drop a standard M3 hex nut into each pocket with its flats vertical.
   translate([s*54.85-1.5,-2.95,.55]) cube([3,5.9,10]);
  }
 }
}
module arm(){
 // Local x=depth, y=height relative to the pivot. Export with a flat side down.
 dx=wall-d0;
 difference(){
  linear_extrude(height=4.5, convexity=2)
   polygon([[dx,-18.3],[10,-18.3],[10,-17.1],[-5.5,-17.1],[-5.5,-14.7],
            [10,-14.7],[10,6],[5,11],[dx,11]]);
  translate([0,0,-.5]) cylinder(h=6,d=3.5);
 }
}
module assembly(){
 // Global x=travel (centered), y=depth into the case, z=height above floor.
 translate([0,d0,h0]) rotate([180-angle,0,0]) translate([0,0,-pivot]){
  color("#363534") tray();
  color("#44bca8") translate([-50,-8.5,1.7])cube([100,17,1.9]);
 }
 for(i=[-64,59.5]) translate([i,d0,h0])
  multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]]) arm();
 color("#96d7e1",.5) translate([-64,48,55.65])cube([128,10,2.03]);
 color("Ivory") translate([-72,43,52.9])cube([144,58,.1]);
}
if(part=="tray") tray();
if(part=="arm") arm();
if(part=="assembly") assembly();
