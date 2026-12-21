# Risk register (PDR v0.1, 2026-12-20)

Severity (S) and likelihood (L) are author judgement on 1-5 scales. Proposed, not approved.

| ID | Risk | S | L | Score | Mitigation | Gate |
|---|---|---|---|---|---|---|
| R-01 | Printed PLA joints (arm clamp, cassettes, plates) fail or creep under thrust, vibration or crash | 5 | 3 | 15 | Coupon tests; hand calcs and FEA with defined load cases (MECH-005); proof/impact tests; printed crash spares | Before flight |
| R-02 | Simulation does not represent the build: mass 350 g vs 137-178 g, inertia 5e-4 vs ~1.4-2.8e-4 kg m^2, 4S/1606 propulsion table | 4 | 5 | 20 | Re-parameterise from BOM/CAD and measured propulsion; re-derive gains; keep sim claims separate | Before any tuning claim |
| R-03 | Propeller retention / motor-prop compatibility (1.5 mm bore, 5.5 mm hub vs 4 mm shaft protrusion) | 5 | 3 | 15 | Inspect delivered parts; maker confirmation; retention hardware; props-on restrained bench run | Before first spin-up |
| R-04 | Thrust margin: screening T/W 1.7-2.8 (low confidence); no 3S / 3-inch data published | 4 | 3 | 12 | Static thrust, current and temperature test on the exact pair; lighten frame if needed | Before flight |
| R-05 | Thermal: motors, ESC and BEC at 3S in a small enclosure; PLA softens near warm motors | 3 | 3 | 9 | Bench temperature logging; heat path away from PLA; vents | Bench |
| R-06 | LiPo safety: charging, storage, crash damage; no inline fuse specified | 5 | 2 | 10 | LiPo bag; supervised balance charging; voltage alarm; post-crash inspection; fuse decision | Before first charge |
| R-07 | Vibration from motors/props on PLA corrupts gyro data | 3 | 4 | 12 | AIO soft-mount balls; balanced props; blackbox noise review; filter settings | Bench |
| R-08 | Sensor accuracy and estimation: no measured noise/bias; barometer unused; custom estimator not built | 3 | 3 | 9 | Props-off and restrained logging; characterise noise; estimator later with its own gate | Before custom control |
| R-09 | Control stability on hardware: ESC/motor lag unmeasured; custom PID unproven | 5 | 3 | 15 | Vendor firmware for first flight (SW-002); staged props-off / restrained / tethered tests; lead approval | Before custom-control flight |
| R-10 | Electrical integration errors: unlabelled motor pads and numbering, polarity, solder quality | 4 | 3 | 12 | Props-off motor-direction test; photograph and continuity-check each joint; documented wiring map | Before power-up |
| R-11 | Print tolerances and fits: M2/M3 holes, pockets, heat-set inserts not selected | 3 | 4 | 12 | Fit-check coupons; parametric clearances in the FreeCAD master | Before part release |
| R-12 | Availability and price: AIO variants, stock, price drops, US charger SKU | 2 | 3 | 6 | Re-check at order time; buy the in-stock variant; identify US charger | Procurement |
| R-13 | Budget: expected delivered cost $323 and planning cost $351 vs $300 target | 3 | 4 | 12 | Consolidate orders; confirm owned tools/radio; scope trade; lead decision | Procurement |
| R-14 | CAD inconsistency: Blender and FreeCAD layouts differ; B hatch has 3.75 mm plan clearance to prop disc in FreeCAD | 3 | 4 | 12 | Make FreeCAD the single master; reconcile with real hardware dimensions | Before CAD freeze |
| R-15 | Test environment: open propellers, indoor 30 s hover | 4 | 2 | 8 | Tether / cage, observer, eye protection, defined test area (TEST_PLAN) | Before any powered test |
| R-16 | CG about 31 mm below the rotor plane (estimate) couples lateral acceleration into attitude; simulation assumes thrust at the CG plane | 2 | 3 | 6 | Measure CG; include offset in the model; consider raising the battery | Detailed design |
