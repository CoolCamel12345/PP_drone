// Quad Rev A packaging CAD | concept only, not flight-qualified
// Set part to "layout", "plate", or "arm". All dimensions in mm.
part = "layout";
prop_d = 76.5;             // Gemfan 3016-3
motor_radius = 64;         // 128 mm diagonal motor spacing
plate_w = 58;
plate_t = 3;
arm_w = 12;
arm_t = 5;
motor_pad_d = 22;
motor_pattern = 9;         // iFlight XING2 1404, verify drawing
motor_hole_d = 2.2;        // M2 clearance
fc_pattern = 26;           // BETAFPV F4 2-3S 20A AIO FC V1
fc_hole_d = 2.2;           // M2 clearance
m3_clearance = 3.3;
$fn = 48;

module plate() {
  difference() {
    cube([plate_w, plate_w, plate_t], center=true);
    // 26 mm AIO mount pattern
    for (x=[-fc_pattern/2,fc_pattern/2], y=[-fc_pattern/2,fc_pattern/2])
      translate([x,y,0]) cylinder(h=plate_t+1,d=fc_hole_d,center=true);
    // battery straps run across a 63 x 30 mm pack mounted below the body
    for (x=[-18,18]) translate([x,0,0]) cube([4,48,plate_t+1],center=true);
    // M3 arm clamp pattern; both plates clamp each replaceable arm
    for (a=[45,135,225,315]) rotate([0,0,a])
      for (x=[22,31],y=[-5,5]) translate([x,y,0]) cylinder(h=plate_t+1,d=m3_clearance,center=true);
  }
}

module arm() {
  difference() {
    hull() {
      translate([27,0,0]) cube([28,arm_w,arm_t],center=true);
      translate([motor_radius,0,0]) cylinder(h=arm_t,d=motor_pad_d,center=true);
    }
    // M3 clamp bolts through arm and both center plates
    for (x=[22,31],y=[-5,5]) translate([x,y,0]) cylinder(h=arm_t+1,d=m3_clearance,center=true);
    // M2 motor mounting pattern
    for (x=[-motor_pattern/2,motor_pattern/2],y=[-motor_pattern/2,motor_pattern/2])
      translate([motor_radius+x,y,0]) cylinder(h=arm_t+1,d=motor_hole_d,center=true);
  }
}

module layout() {
  // Two plates sandwich the four arms. Add the correct spacers/fasteners after hardware fit check.
  color("#aab4c2") translate([0,0,arm_t/2+plate_t/2]) plate();
  color("#aab4c2") translate([0,0,-arm_t/2-plate_t/2]) plate();
  for (a=[45,135,225,315]) rotate([0,0,a]) color("#d0d6df") arm();
  // Battery packaging volume, 16 x 30 x 63 mm; strapped below center plates
  color([0.15,0.35,0.75,0.45]) translate([0,0,-11]) cube([30,63,16],center=true);
  // Propeller clearance envelopes
  for (a=[45,135,225,315]) rotate([0,0,a])
    translate([motor_radius,0,arm_t/2+plate_t+0.4]) color([0.95,0.55,0.15,0.35]) difference() {
      cylinder(h=0.6,d=prop_d);
      translate([0,0,-0.1]) cylinder(h=0.8,d=prop_d-1.2);
    }
}

if (part == "layout") layout();
if (part == "plate") plate();
if (part == "arm") arm();
