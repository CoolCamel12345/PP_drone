# Joints and assembly structure

`assembly/PPDrone_ConceptB_Assembly.FCStd` uses the native FreeCAD Assembly workbench: one `Assembly::AssemblyObject`, a `JointGroup`, a `GroundedJoint` on the bottom plate, and one **Fixed** joint per child. Joint references point at external-file `App::Link` objects, which link to the part files in `parts/`.

- Structure is **flat**: 118 links under the assembly, 117 Fixed joints plus one grounded. Logical grouping exists only in the `Exploded_View` App::Part (sub-Parts) and in `docs/assembly_instances.json`.
- Each child joint frame (`Placement1`) has its translation expression-bound to `Params.*` in the assembly file, so changing those cells moves joint frames only. Part geometry changes come from the Params sheet inside each part file, or from a rebuild (`scripts/rebuild_assembly.sh` after editing `scripts/cb_params.py`; see VERIFICATION.md).
- Fixed joints model a rigid bolted stack. No sliding, rotating or compliance is modelled (motors do not spin, the prop is static).
- Quirk: the first in-process solve can leave strut orientation wrong; `finalize_assembly.py` reopens and re-solves until the error is below 1e-4 and stores the result. If you edit joints in the GUI, press Solve again.
- Exploded view: set `Params.explode_factor` (0 assembled, 1 exploded) in the assembly file; make `Exploded_View` visible and hide the assembled links. Each exploded link is its assembled placement plus factor x offset.

| Group | Links |
|---|---|
| Chassis | 3 |
| Electronics | 2 |
| BatterySystem | 3 |
| Hardware | 84 |
| ArmModule_FL | 5 |
| LandingGear | 6 |
| ArmModule_FR | 5 |
| ArmModule_RR | 5 |
| ArmModule_RL | 5 |

| Child | Parent (joint ground side) | Frame (mm, parent) | Rot Z (deg) |
|---|---|---|---|
| TopPlate | BottomPlate | (0, 0, plate_t+arm_t) | 0.0 |
| Hatch | TopPlate | (0, 0, plate_t) | 0.0 |
| AIO_FC | TopPlate | (0, 0, plate_t+fc_post_h) | 0.0 |
| Capacitor | BottomPlate | (-4, 0, plate_t) | 0.0 |
| BatteryTray | BottomPlate | (0, 0, -tray_H) | 0.0 |
| Battery | BatteryTray | (0, 0, tray_floor_t+batt_clear_z) | 0.0 |
| XT30_Lead | Battery | (-(battery_L/2), 0, battery_H) | 0 |
| Screw_M3x6_tray_0 | BottomPlate | (tray_post_x, tray_post_y, plate_t) | 0.0 |
| Nut_M3_tray_0 | BatteryTray | (tray_post_x, tray_post_y, tray_H-m3_nut_t) | 0.0 |
| Screw_M3x6_tray_1 | BottomPlate | (tray_post_x, -tray_post_y, plate_t) | 0.0 |
| Nut_M3_tray_1 | BatteryTray | (tray_post_x, -tray_post_y, tray_H-m3_nut_t) | 0.0 |
| Screw_M3x6_tray_2 | BottomPlate | (-tray_post_x, tray_post_y, plate_t) | 0.0 |
| Nut_M3_tray_2 | BatteryTray | (-tray_post_x, tray_post_y, tray_H-m3_nut_t) | 0.0 |
| Screw_M3x6_tray_3 | BottomPlate | (-tray_post_x, -tray_post_y, plate_t) | 0.0 |
| Nut_M3_tray_3 | BatteryTray | (-tray_post_x, -tray_post_y, tray_H-m3_nut_t) | 0.0 |
| Screw_M3x14_boss_0 | TopPlate | (boss_x, boss_y, plate_t) | 0.0 |
| Nut_M3_boss_0 | BottomPlate | (boss_x, boss_y, pocket_depth_proud-m3_nut_t) | 0.0 |
| Screw_M3x14_boss_1 | TopPlate | (boss_x, -boss_y, plate_t) | 0.0 |
| Nut_M3_boss_1 | BottomPlate | (boss_x, -boss_y, pocket_depth_proud-m3_nut_t) | 0.0 |
| Screw_M3x14_boss_2 | TopPlate | (-boss_x, boss_y, plate_t) | 0.0 |
| Nut_M3_boss_2 | BottomPlate | (-boss_x, boss_y, pocket_depth_proud-m3_nut_t) | 0.0 |
| Screw_M3x14_boss_3 | TopPlate | (-boss_x, -boss_y, plate_t) | 0.0 |
| Nut_M3_boss_3 | BottomPlate | (-boss_x, -boss_y, pocket_depth_proud-m3_nut_t) | 0.0 |
| Screw_M3x8_hatch_0 | Hatch | (hatch_lug_x, 0, lug_t) | 0.0 |
| Nut_M3_hatch_0 | TopPlate | (hatch_lug_x, 0, pocket_depth_proud-m3_nut_t) | 0.0 |
| Screw_M3x8_hatch_1 | Hatch | (-hatch_lug_x, 0, lug_t) | 0.0 |
| Nut_M3_hatch_1 | TopPlate | (-hatch_lug_x, 0, pocket_depth_proud-m3_nut_t) | 0.0 |
| Screw_M2x6_fc_0 | AIO_FC | (fc_post_xy, fc_post_xy, fc_t) | 0.0 |
| Nut_M2_fc_0 | TopPlate | (fc_post_xy, fc_post_xy, plate_t+fc_post_h-m2_nut_t) | 0.0 |
| Screw_M2x6_fc_1 | AIO_FC | (fc_post_xy, -fc_post_xy, fc_t) | 0.0 |
| Nut_M2_fc_1 | TopPlate | (fc_post_xy, -fc_post_xy, plate_t+fc_post_h-m2_nut_t) | 0.0 |
| Screw_M2x6_fc_2 | AIO_FC | (-fc_post_xy, fc_post_xy, fc_t) | 0.0 |
| Nut_M2_fc_2 | TopPlate | (-fc_post_xy, fc_post_xy, plate_t+fc_post_h-m2_nut_t) | 0.0 |
| Screw_M2x6_fc_3 | AIO_FC | (-fc_post_xy, -fc_post_xy, fc_t) | 0.0 |
| Nut_M2_fc_3 | TopPlate | (-fc_post_xy, -fc_post_xy, plate_t+fc_post_h-m2_nut_t) | 0.0 |
| Arm_FL | BottomPlate | (0, 0, plate_t) | 45 |
| Cassette_FL | Arm_FL | (motor_r, 0, arm_t) | 0.0 |
| Motor_FL | Cassette_FL | (0, 0, cass_t+boss_h) | 0.0 |
| Prop_FL | Motor_FL | (0, 0, motor_h+prop_seat) | 0.0 |
| ClampPlate_FL | TopPlate | (clamp_rc*0.70710678, clamp_rc*0.70710678, plate_t) | 45 |
| Strut_FL | BottomPlate | (clamp_rc*0.70710678, clamp_rc*0.70710678, -strut_H) | 45 |
| Screw_M3x20_clamp_FL_0 | ClampPlate_FL | (-(clamp_r2-clamp_r1)/2, 0, clamp_plate_t) | 0.0 |
| Nut_M3_clamp_FL_0 | Strut_FL | (-(clamp_r2-clamp_r1)/2, 0, strut_H-flange_t-0.4) | 0.0 |
| Screw_M3x20_clamp_FL_1 | ClampPlate_FL | ((clamp_r2-clamp_r1)/2, 0, clamp_plate_t) | 0.0 |
| Nut_M3_clamp_FL_1 | Strut_FL | ((clamp_r2-clamp_r1)/2, 0, strut_H-flange_t-0.4) | 0.0 |
| Screw_M3x10_cass_FL_0 | Cassette_FL | (-cass_bolt_sp/2, 0, cass_t) | 0.0 |
| Nut_M3_cass_FL_0 | Arm_FL | (motor_r-cass_bolt_sp/2, 0, 0) | 0.0 |
| Screw_M3x10_cass_FL_1 | Cassette_FL | (cass_bolt_sp/2, 0, cass_t) | 0.0 |
| Nut_M3_cass_FL_1 | Arm_FL | (motor_r+cass_bolt_sp/2, 0, 0) | 0.0 |
| Screw_M2x6_motor_FL_0 | Cassette_FL | (motor_pattern/2, motor_pattern/2, m2_cb_depth) | 0.0 |
| Screw_M2x6_motor_FL_1 | Cassette_FL | (motor_pattern/2, -motor_pattern/2, m2_cb_depth) | 0.0 |
| Screw_M2x6_motor_FL_2 | Cassette_FL | (-motor_pattern/2, motor_pattern/2, m2_cb_depth) | 0.0 |
| Screw_M2x6_motor_FL_3 | Cassette_FL | (-motor_pattern/2, -motor_pattern/2, m2_cb_depth) | 0.0 |
| Arm_FR | BottomPlate | (0, 0, plate_t) | -45 |
| Cassette_FR | Arm_FR | (motor_r, 0, arm_t) | 0.0 |
| Motor_FR | Cassette_FR | (0, 0, cass_t+boss_h) | 0.0 |
| Prop_FR | Motor_FR | (0, 0, motor_h+prop_seat) | 0.0 |
| ClampPlate_FR | TopPlate | (clamp_rc*0.70710678, -clamp_rc*0.70710678, plate_t) | -45 |
| Strut_FR | BottomPlate | (clamp_rc*0.70710678, -clamp_rc*0.70710678, -strut_H) | -45 |
| Screw_M3x20_clamp_FR_0 | ClampPlate_FR | (-(clamp_r2-clamp_r1)/2, 0, clamp_plate_t) | 0.0 |
| Nut_M3_clamp_FR_0 | Strut_FR | (-(clamp_r2-clamp_r1)/2, 0, strut_H-flange_t-0.4) | 0.0 |
| Screw_M3x20_clamp_FR_1 | ClampPlate_FR | ((clamp_r2-clamp_r1)/2, 0, clamp_plate_t) | 0.0 |
| Nut_M3_clamp_FR_1 | Strut_FR | ((clamp_r2-clamp_r1)/2, 0, strut_H-flange_t-0.4) | 0.0 |
| Screw_M3x10_cass_FR_0 | Cassette_FR | (-cass_bolt_sp/2, 0, cass_t) | 0.0 |
| Nut_M3_cass_FR_0 | Arm_FR | (motor_r-cass_bolt_sp/2, 0, 0) | 0.0 |
| Screw_M3x10_cass_FR_1 | Cassette_FR | (cass_bolt_sp/2, 0, cass_t) | 0.0 |
| Nut_M3_cass_FR_1 | Arm_FR | (motor_r+cass_bolt_sp/2, 0, 0) | 0.0 |
| Screw_M2x6_motor_FR_0 | Cassette_FR | (motor_pattern/2, motor_pattern/2, m2_cb_depth) | 0.0 |
| Screw_M2x6_motor_FR_1 | Cassette_FR | (motor_pattern/2, -motor_pattern/2, m2_cb_depth) | 0.0 |
| Screw_M2x6_motor_FR_2 | Cassette_FR | (-motor_pattern/2, motor_pattern/2, m2_cb_depth) | 0.0 |
| Screw_M2x6_motor_FR_3 | Cassette_FR | (-motor_pattern/2, -motor_pattern/2, m2_cb_depth) | 0.0 |
| Arm_RR | BottomPlate | (0, 0, plate_t) | -135 |
| Cassette_RR | Arm_RR | (motor_r, 0, arm_t) | 0.0 |
| Motor_RR | Cassette_RR | (0, 0, cass_t+boss_h) | 0.0 |
| Prop_RR | Motor_RR | (0, 0, motor_h+prop_seat) | 0.0 |
| ClampPlate_RR | TopPlate | (-clamp_rc*0.70710678, -clamp_rc*0.70710678, plate_t) | -135 |
| Strut_RR | BottomPlate | (-clamp_rc*0.70710678, -clamp_rc*0.70710678, -strut_H) | -135 |
| Screw_M3x20_clamp_RR_0 | ClampPlate_RR | (-(clamp_r2-clamp_r1)/2, 0, clamp_plate_t) | 0.0 |
| Nut_M3_clamp_RR_0 | Strut_RR | (-(clamp_r2-clamp_r1)/2, 0, strut_H-flange_t-0.4) | 0.0 |
| Screw_M3x20_clamp_RR_1 | ClampPlate_RR | ((clamp_r2-clamp_r1)/2, 0, clamp_plate_t) | 0.0 |
| Nut_M3_clamp_RR_1 | Strut_RR | ((clamp_r2-clamp_r1)/2, 0, strut_H-flange_t-0.4) | 0.0 |
| Screw_M3x10_cass_RR_0 | Cassette_RR | (-cass_bolt_sp/2, 0, cass_t) | 0.0 |
| Nut_M3_cass_RR_0 | Arm_RR | (motor_r-cass_bolt_sp/2, 0, 0) | 0.0 |
| Screw_M3x10_cass_RR_1 | Cassette_RR | (cass_bolt_sp/2, 0, cass_t) | 0.0 |
| Nut_M3_cass_RR_1 | Arm_RR | (motor_r+cass_bolt_sp/2, 0, 0) | 0.0 |
| Screw_M2x6_motor_RR_0 | Cassette_RR | (motor_pattern/2, motor_pattern/2, m2_cb_depth) | 0.0 |
| Screw_M2x6_motor_RR_1 | Cassette_RR | (motor_pattern/2, -motor_pattern/2, m2_cb_depth) | 0.0 |
| Screw_M2x6_motor_RR_2 | Cassette_RR | (-motor_pattern/2, motor_pattern/2, m2_cb_depth) | 0.0 |
| Screw_M2x6_motor_RR_3 | Cassette_RR | (-motor_pattern/2, -motor_pattern/2, m2_cb_depth) | 0.0 |
| Arm_RL | BottomPlate | (0, 0, plate_t) | 135 |
| Cassette_RL | Arm_RL | (motor_r, 0, arm_t) | 0.0 |
| Motor_RL | Cassette_RL | (0, 0, cass_t+boss_h) | 0.0 |
| Prop_RL | Motor_RL | (0, 0, motor_h+prop_seat) | 0.0 |
| ClampPlate_RL | TopPlate | (-clamp_rc*0.70710678, clamp_rc*0.70710678, plate_t) | 135 |
| Strut_RL | BottomPlate | (-clamp_rc*0.70710678, clamp_rc*0.70710678, -strut_H) | 135 |
| Screw_M3x20_clamp_RL_0 | ClampPlate_RL | (-(clamp_r2-clamp_r1)/2, 0, clamp_plate_t) | 0.0 |
| Nut_M3_clamp_RL_0 | Strut_RL | (-(clamp_r2-clamp_r1)/2, 0, strut_H-flange_t-0.4) | 0.0 |
| Screw_M3x20_clamp_RL_1 | ClampPlate_RL | ((clamp_r2-clamp_r1)/2, 0, clamp_plate_t) | 0.0 |
| Nut_M3_clamp_RL_1 | Strut_RL | ((clamp_r2-clamp_r1)/2, 0, strut_H-flange_t-0.4) | 0.0 |
| Screw_M3x10_cass_RL_0 | Cassette_RL | (-cass_bolt_sp/2, 0, cass_t) | 0.0 |
| Nut_M3_cass_RL_0 | Arm_RL | (motor_r-cass_bolt_sp/2, 0, 0) | 0.0 |
| Screw_M3x10_cass_RL_1 | Cassette_RL | (cass_bolt_sp/2, 0, cass_t) | 0.0 |
| Nut_M3_cass_RL_1 | Arm_RL | (motor_r+cass_bolt_sp/2, 0, 0) | 0.0 |
| Screw_M2x6_motor_RL_0 | Cassette_RL | (motor_pattern/2, motor_pattern/2, m2_cb_depth) | 0.0 |
| Screw_M2x6_motor_RL_1 | Cassette_RL | (motor_pattern/2, -motor_pattern/2, m2_cb_depth) | 0.0 |
| Screw_M2x6_motor_RL_2 | Cassette_RL | (-motor_pattern/2, motor_pattern/2, m2_cb_depth) | 0.0 |
| Screw_M2x6_motor_RL_3 | Cassette_RL | (-motor_pattern/2, -motor_pattern/2, m2_cb_depth) | 0.0 |
| Skid_L | BottomPlate | (0, skid_y, z_ground+plate_t) | 0.0 |
| Skid_R | BottomPlate | (0, -skid_y, z_ground+plate_t) | 0.0 |
| Screw_M3x6_foot_FL | Skid_L | (skid_foot_x, 0, m3_head_k+0.4) | 0.0 |
| Nut_M3_foot_FL | Strut_FL | (strut_run, 0, 0) | 0.0 |
| Screw_M3x6_foot_FR | Skid_R | (skid_foot_x, 0, m3_head_k+0.4) | 0.0 |
| Nut_M3_foot_FR | Strut_FR | (strut_run, 0, 0) | 0.0 |
| Screw_M3x6_foot_RR | Skid_R | (-skid_foot_x, 0, m3_head_k+0.4) | 0.0 |
| Nut_M3_foot_RR | Strut_RR | (strut_run, 0, 0) | 0.0 |
| Screw_M3x6_foot_RL | Skid_L | (-skid_foot_x, 0, m3_head_k+0.4) | 0.0 |
| Nut_M3_foot_RL | Strut_RL | (strut_run, 0, 0) | 0.0 |
