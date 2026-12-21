"""Parameters for the PP Drone motor/propeller thrust stand (PRELIMINARY, untested).
All lengths mm. Frame: x = thrust direction (horizontal, +x = prop side), y lateral, z up.
z = 0 is the underside of the base plate (table surface).
Every value marked [VERIFY] depends on a delivered part and must be measured before printing.
"""
P = dict(
    # --- base and mast -------------------------------------------------------
    base_x0=-95.0, base_x1=45.0, base_y=80.0, base_t=6.0,     # base plate 140 x 160 x 6
    mast_half=20.0,                  # mast is 40 x 40, centred on x=0,y=0
    mast_top=130.0,                  # absolute z of mast top
    gusset_len=50.0, gusset_h=70.0, gusset_t=6.0, gusset_y=14.0,
    # --- load cell (1 kg-class bar, nominal 80 x 12.7 x 12.7)  [VERIFY all] ---
    lc_len=80.0, lc_w=12.7, lc_t=12.7,   # length (z), width (y), thickness (x, = sensing axis)
    lc_hole_d=5.5,                   # clearance for M5 (cell is threaded M5)  [VERIFY thread size]
    lc_hole_first=6.0, lc_hole_pitch=10.0,   # hole centres from each bar end, then pitch  [VERIFY]
    lc_bottom_below_top=24.0,        # bar bottom sits this far below mast top
    pocket_w=11.0, pocket_depth=32.0, # rear screw-access pocket in mast (Ø5.5 holes continue through)
    # --- motor plate ---------------------------------------------------------
    plate_w=40.0, plate_t=7.0, plate_z_lo=33.0, plate_z_above=20.0,   # plate bottom rel. to mast_top; top = axis + plate_z_above
    cbore_d=9.0, cbore_depth=4.5,    # recess for low-head M5 screws
    motor_pattern=9.0,               # square side of 4 x M2 frame pattern [VERIFY: could be a 9 mm circle -> 6.36 square]
    motor_hole_d=2.3,
    motor_d=19.9, motor_body_h=18.4, # [VERIFY: 18.4 may include the 4 mm shaft, body ~14.4]
    eyelet_y=15.5, eyelet_d=3.2,     # calibration eyelets (thread loop)
    lead_hole_d=7.0, lead_hole_dz=14.5,
    axis_above_bar_top=9.0,          # motor axis height above load-cell top
    # --- propeller -----------------------------------------------------------
    prop_d=76.5, prop_x_min=54.0, prop_x_max=62.0,  # disc plane lies inside this band for 14.4 to 18.4 mm body
    # --- guard ---------------------------------------------------------------
    ring_id=100.0, ring_od=110.0, ring_x0=47.0, ring_x1=87.0,
    arm_y0=20.0, arm_y1=26.0, arm_z_lo=-40.0, arm_z_hi=18.0,  # arm vertical extent, relative to mast_top
    arm_x_back=-20.0, arm_x_front=70.0, arm_arm_z_lo=4.0,   # horizontal arm band lower edge, relative to mast_top
    guard_bolt_d=3.4,
    grille_t=3.0, spokes=16, spoke_w=1.6, grille_rings=(24.0, 36.0), ring_w=2.0, rim_in=46.0, hub_r=13.0,
    ring_screw_r=52.5, ring_screw_pilot_d=2.5, ring_screw_depth=8.0, grille_hole_d=3.4,
    # --- electronics tray ----------------------------------------------------
    tray_x=66.0, tray_y=50.0, tray_h=28.0, tray_wall=2.0, tray_floor=2.5,
    tray_y0=28.0,
)
