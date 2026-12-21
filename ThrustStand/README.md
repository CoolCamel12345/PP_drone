# PP Drone thrust stand: design and procedure (PROPOSED, UNBUILT, UNTESTED)

**Date:** 2026-12-21. **Status:** concept for project-lead review. Nothing in this folder has been printed, assembled, powered or flown. No requirement, test or safety property is claimed approved or passed. The aircraft remains an educational prototype. Purchases, first power-up and every live test need the project lead's explicit go-ahead.

**Purpose (approved by the project lead):** measure thrust (gf), current, voltage and rpm versus throttle for one iFlight XING2 1404 3000KV motor with a Gemfan Hurricane 3016 propeller on a 3S pack (RDQ 650 mAh), so that the simulation and the thrust-to-weight margin can be corrected. Linked: risks R-04, R-19, R-02; [propulsion margin report](../reports/propulsion_margin_2026-12-21.md) (its estimated range of 75 to 196 gf per motor at full throttle is exactly what this stand is meant to replace); [prop retention note](../reports/structural/prop_retention_2026-12-21.md); [BOM](../BOM.md); [scratchpad](../agents/thrust-stand-agent.md).

Contents: 1 Concept and key choices, 2 Bill of materials, 3 Wiring (text), 4 Calibration, 5 Procedure (props off, then props on), 6 Logging and what to compute, 7 Uncertainty, 8 Numbers that go back into the simulation, 9 Verification status, 10 Open items. Printing list: [PRINT_LIST.md](PRINT_LIST.md).

## 1. Concept and key choices

![assembly](cad/render/thrust_stand_assembly.png)

*(crude matplotlib view of the CAD meshes; blue = guard, grey = base and mast, yellow = load cell, dark = motor, red = swept prop volume)*

| Choice | Detail | Reason |
|---|---|---|
| Thrust direction | Horizontal, along +x, prop in front (tractor), operator behind and beside | Wash leaves along the table, not into it. The prop plane is vertical so fragments travel in the y-z plane: keep the operator out of that plane (section 5). |
| Load path | Direct push: the 1 kg bar cell stands vertical on the mast, its sensing axis is x (through the M5 holes). The motor plate bolts to the free end. | No lever, so no lever ratio or friction in the calibration. Force is measured as a bending moment, so it depends on the height of the thrust line above the gauges, which is fixed by the geometry; calibrate along the same line (section 4). |
| Height above table | Motor axis 195 mm = 2.55 D; lowest blade tip 157 mm = 2.05 D above the table (D = 76.5 mm) | Rule of thumb (common practice, not verified here): keep a rotor at least 1 D, better 2 D, from a floor/table in thrust measurements, and clear of side walls by about 1 D; keep the slipstream path clear for about 4 to 5 D (300 to 400 mm) downstream. The CAD respects the 2 D height; the room layout must respect the rest. |
| Guard | Printed ring (ID 100 mm, 11.75 mm radial clearance to the disc) plus two printed grilles (front and rear), all fixed to the mast, **not** to the load cell | Deters fingers and catches a thrown blade tip only as far as PLA can; it is a deterrent, not a rated enclosure. The procedure also requires a clear barrier (3 mm polycarbonate sheet) between operator and the prop plane. |
| Grille effect on data | Open area (projected, inside r < 46 mm): 70 % front, 76 % rear | The grilles block part of the flow and their drag is not measured by the load cell, so thrust is biased. Size unknown (section 7). Suggested A/B check in section 5, project-lead decision. |
| Motor mount | Printed plate with a parametric square 4 x M2 pattern (default 9 x 9 mm), lead hole, two calibration eyelets | **The frame hole pattern is being re-verified by another agent** (the manual wording is "9 x 9 mm" but its drawing shows a 9 mm circle, which is a 6.36 mm square). Set `motor_pattern` in `cad/scripts/ts_params.py` and rebuild before printing the plate. Do not print it until that is settled. |
| Prop retention | Prop screwed to the bell with M2 per the retention note, or press fit with the guard fitted | Resolve Q-01 first; the stand tests the retention as it will fly. Never run a press-fit-only prop on this stand without the project lead accepting that. |
| Electronics | ESP32 + HX711 + INA260 (voltage, current, power in series with the pack) + optional IR rpm pickup, all on a printed tray on the base | Low cost, serial CSV, hard safety limits in firmware. |
| ESC options | **A (proposed baseline):** the delivered BETAFPV AIO driven from the Betaflight Configurator motor tab, MCU in log-only mode. **B:** a separate 20 A BLHeli_S ESC driven by the MCU (servo-style 1000 to 2000 us PWM, scripted steps, firmware aborts). | The AIO's ESC is wired to its own flight controller, so the MCU cannot drive it directly; it is the ESC that will fly, so its data is the most relevant. Option B has automated limits but a different ESC (different timing, active-freewheel behaviour and throttle curve). DShot is not implemented. |

The dimensions of the load cell (80 x 12.7 x 12.7 mm, hole spacing and thread) are **placeholders**. The Adafruit page gives 80.0 x 12.7 x 12.7 mm and other sellers give 75 to 81 mm; no source I found gave hole diameter or spacing (they are in the CAD parameters `lc_hole_*`, flagged [VERIFY]). Measure the delivered cell with calipers before printing the base and plate.

## 2. Bill of materials (prices from search-result excerpts of the vendor pages, 2026-12-21, USD before tax and shipping; re-check before ordering)

| Item | Qty | Candidate / source | Price | Class |
|---|---:|---|---:|---|
| 1 kg bar load cell, 4-wire | 1 | [Adafruit 4540](https://www.adafruit.com/product/4540) (80 x 12.7 x 12.7 mm per Adafruit; other sellers 75 to 81 mm) | 3.95 | page price; hole spec not found |
| HX711 load-cell amplifier | 1 | [SparkFun SEN-13879](https://www.sparkfun.com/products/13879) (one SparkFun page shows 4.95, another 11.50; any HX711 board works) | 4.95 | conflicting page prices |
| ESP32 dev board | 1 | [Espressif ESP32-DevKitC-32E, Mouser](https://www.mouser.co.il/ProductDetail/356-ESP32-DEVKITC32E) (Mouser $10.00; clones 4 to 12) | 10.00 | page price |
| INA260 current / voltage / power monitor (36 V, 15 A continuous, 1.25 mA/LSB) | 1 | [Adafruit 4226](https://www.adafruit.com/product/4226) | 9.95 | page price (stock to check) |
| Optional: standalone 20 A BLHeli_S ESC for option B | 1 | e.g. [Spedix ES20 Lite 20 A, RaceDayQuads](https://www.racedayquads.com/products/spedix-20a-esc-dshot-600-blheli_s?variant=36300447431) | 10.99 | page price; PWM input support not confirmed |
| Optional: IR reflective sensor module (rpm, 1 pulse/rev) | 1 | generic TCRT5000-type module | 2 | **estimate, no page checked** |
| Screws: 2 x low-head M5 (about 12 mm), 3 x M3 x 50 plus nuts, 8 x M3 x 10, M2 x 5 or 7 per motor kit, plus a few spares | lot | hardware assortment | 8 | **estimate** |
| C-clamps (2) to fix the base to the table | 2 | hardware store | 10 | **estimate** |
| 3 mm polycarbonate sheet about 300 x 300 mm (operator barrier) | 1 | hardware store / plastics supplier | 12 | **estimate** |
| Safety glasses | 1 | | 5 | **estimate** |
| Battery hard-cut: inline 30 A switch or XT30 plug with a 1.5 m lanyard | 1 | | 5 | **estimate** |
| PLA about 0.3 kg (user supplied; estimate $20/kg) | 0.3 kg | Prusa PLA | 6 | **estimate, filament already owned** |
| Jumper wires, 22 AWG leads, heat shrink | lot | from stock | 0 | |
| Already in project BOM | | RDQ 3S 650 mAh pack, XING2 1404 motor, Gemfan 3016 props, BETAFPV AIO, SkyRC e3S charger | 0 | |

**Totals:** items with a published page price (load cell, HX711, ESP32, INA260) = **$28.85**; optional ESC option = $10.99; estimated consumables and safety items = $42 plus $6 filament. **All-in about $88 including the estimates and the optional ESC (about $77 without the optional ESC), before tax and shipping.** This is an addition to the aircraft's $255.88 candidate BOM total and is outside the $300 aircraft target unless the project lead treats test equipment separately (decision needed, section 10). A bench supply with current limit is a worthwhile extra but is not priced here.

## 3. Wiring (text diagram, logical map, not a KiCad netlist; verify against the delivered boards)

```
 Load cell (4 wire)           HX711                      ESP32 DevKitC
  red   E+  ---------------   E+
  black E-  ---------------   E-
  white A-  ---------------   A-         DT  ------------>  GPIO16
  green A+  ---------------   A+         SCK ------------>  GPIO17
  (colours differ by vendor: check)      VCC  <----------   3V3     GND <-> GND
 INA260 (I2C)                                       SDA <-> GPIO21   SCL <-> GPIO22   VCC 3V3  GND
 Power path (HIGH CURRENT, short thick wires, XT30):
  Battery(+) --[ hard-cut switch ]--> INA260 VIN+ ==shunt== VIN- --> ESC power (+) ;  Battery(-) --> ESC power (-)
  (INA260 is in the positive lead; its logic ground and the ESP32/ESC signal ground must be common)
 ESC signal (option B): ESP32 GPIO25 --> ESC signal pad, common ground to ESC ground (3.3 V logic level; check ESC accepts it)
 IR rpm pickup: OUT --> GPIO27 (pulse once per revolution, e.g. black mark on a white-painted bell/hub), VCC 3V3, GND
 Option A: the ESC is the AIO. ESP32 GPIO25 is left unconnected, firmware flag THROTTLE_OUTPUT_ENABLED = false, throttle by hand in Betaflight.
 USB: ESP32 to laptop, 3 m cable, laptop behind the barrier.
```

Keep the load-cell cable slack and tie it to the fixed side only, so it does not push on the free end (a stiff cable reads as force). Route the motor leads away from the load-cell wires and keep every lead clear of the prop and grille. The ESC and INA260 get warm: leave them in free air, not in the printed tray lid.

## 4. Calibration

Calibrate with the stand fully assembled (motor, plate and leads fitted, **props removed**).

1. Raw counts are logged as the `raw` column. Tare with the `TARE` command or in software.
2. **Orientation A (preferred):** clamp the base plate to a rigid vertical surface (a plywood board clamped upright to the table, or a table apron) so that **+x points straight down**. Tie a thread loop through the two eyelets in the motor plate (they sit at y = +/-15.5 mm on the motor-axis line, so the load line equals the thrust line). Hang masses of 20, 50, 100, 200, 300, 500 g (kitchen-scale checked; note the true value) one at a time, wait 10 s, record 5 s of raw counts. Up and down sequence to see hysteresis.
3. **Orientation B (if no vertical surface):** keep the stand upright, run the thread horizontally from the eyelets over a low-friction pulley (608 bearing on a post) set at exactly the axis height (195 mm above the table), and hang the masses from the other end. Check the thread is level to within about 1 degree (cosine error then 0.02 %).
4. Fit raw = scale x mass + offset with `software/calibrate_loadcell.py` (CSV with columns `mass_g,raw`). 1 gf is 1 g of mass, so no conversion is needed. Put the scale into `SCALE_COUNTS_PER_GF` in the firmware.
5. Record rms residual and the maximum residual in gf; repeat after the first motor run (thermal drift, creep of the PLA mount). Gate: if the residual exceeds the instrument uncertainty you are willing to accept (proposed: 0.5 gf, the resolution asked for in the margin report), find the cause before trusting thrust data.
6. Verify the sign: a thread pull in the thrust direction must give a positive reading.
7. Current and voltage: compare the INA260 voltage with a multimeter on the pack terminals at rest. For current, compare with a known load (for example a power resistor or a 12 V lamp with the multimeter in series) before relying on the INA260 at 5 to 13 A.

## 5. Procedure

Everything below is **proposed** and needs the project lead's approval before first use. Never leave the stand running unattended.

### 5.0 Set-up and gates (props OFF)

Gate 0, before power: the printed parts are inspected for cracks, layer splits and warping; the bar load cell is bolted with the correct screw lengths (screws must not bottom out or touch the active strain section); the base is clamped with two C-clamps to a rigid table; the barrier is placed; clear space: nothing within about 150 mm (2 D) in front of or beside the disc other than the guard, nothing in the 300 to 400 mm downstream path; no loose clothing, hair, cables or tools near the stand; fire-safe LiPo bag/box and a fire extinguisher suitable for electrical/lithium fires within reach; safety glasses on; all phones and metal off the table.

Gate 1, **props off bench check** (this is the first power-up, and all firmware/electronics bugs get found here):
1. Props are physically not on the motor. Verify by looking, and put the props in a drawer.
2. Connect USB only (no battery). Confirm the logger connects, `raw` changes when you press the plate lightly (use a pencil eraser, not fingers near the motor), and tare works.
3. Calibrate (section 4).
4. Connect the battery through the hard-cut switch (switch OFF while connecting). Switch on, ESC arms, check INA260 voltage reads the pack, idle current is a few tens of mA.
5. Option B: send `ARM` then `GO` with props off; run the whole schedule once; confirm the heartbeat abort works (unplug USB mid-run, expect output to 1000 us within 1.5 s) and the thrust-limit abort works (push the plate by hand a little, then press `X`). Do not skip: the sketch is untested.
6. Check motor direction and rotation sense visually at low throttle: it must spin the way that gives thrust along +x with the intended prop (the prop is CW or CCW by motor position; the Hurricane is sold as a tri-blade with separate CW/CCW sets). If it spins the wrong way, swap two motor leads or change the direction in the ESC firmware (not both). Do this before fitting the prop.
7. Check vibration/rattle of the plate and the arm at 30 to 50 % throttle, props off. Check that nothing touches the plate or the moving end of the bar (the nominal gap of the plate to the arms is 14 mm and of the plate to the rear grille is 4.3 mm).

### 5.1 Props ON

Only after gate 1 is signed off by the project lead.

1. Battery disconnected, switch OFF. Fit the prop **with the retention scheme chosen in the prop-retention note**. Tighten, check by hand that the prop spins freely, clears all grille spokes, and the front/rear grilles and ring are bolted on. Re-check with a finger **only with the battery physically unplugged**.
2. Barrier up, operator behind the barrier and **out of the plane of the prop**, at least 1.5 m from the stand, with the hand-held parts (laptop, transmitter, tools) kept behind the barrier. Never reach into the guard while the battery is connected; to touch the prop, unplug the pack first.
3. Eye protection on. Fresh, balanced 3S pack at storage-to-full voltage (note the voltage). Charge only with the SkyRC charger as already planned. Check pack for puffing or damage.
4. Start the logger. Connect the pack (switch OFF), then switch ON, wait for the ESC arming tones. State out loud "arming" so everyone present knows.
5. Option B: `ARM`, check the heartbeat is flowing, then `GO`. Option A: arm with Betaflight Configurator motor tab (motor test slider; remember the warning dialog, and only motor 1 is connected to the tester; props on).
6. Throttle steps (proposed): 10 %, 20 %, ... 100 % of the PWM range (option B schedule in the firmware: dwell 5 s up to 80 %, 4 s at 90 %, 3 s at 100 %, slew limit 800 us/s, cooling 5 s after each step below 70 % and 15 s after each step at 70 % or more). Do not increase to 100 % in the first session until 70 % has been logged and the data reviewed. For option A set the slider by hand and send `M<us>` (for example `M1300`) to the logger for each step, then `M1000` at the end of each step.
7. After the 10 %-to-70 % sweep, one 30 s hold at the hover throttle estimated from the data (about 35 to 60 gf per motor on the current estimates, so roughly 40 to 85 %), then a burst of 3 s at 100 %. Measure motor, ESC and pack surface temperatures with an IR thermometer after each hold (after the battery is disconnected).
8. End: throttle to zero, switch OFF, disconnect the pack, wait until the prop has stopped, then touch anything.
9. Pack sag and cut-off: log the pack voltage under load at each step. Stop discharging when the resting voltage reaches about 3.5 V/cell (proposed); never run to the low-voltage cut-off. Store or charge per the charger manual.

### 5.2 Abort criteria (any one: press `X` and open the hard-cut switch)

| Condition | Limit (proposed; project lead to approve) |
|---|---|
| Current | above 13 A for 150 ms (the motor peak is claimed as 13.8 A, the INA260 is rated 15 A continuous); the AIO ESC rating is 20 A (claim, not verified). Do not exceed the lowest rating that applies |
| Pack voltage under load | below 9.0 V (3.0 V/cell) |
| Thrust reading | above 350 gf, or a reading that jumps (loose mount) |
| rpm | above 40,000 (if a pickup is fitted) |
| Heartbeat | no host message for 1.5 s (firmware cut), or total run longer than 150 s |
| Temperatures | motor, ESC or the plate near the motor above 80 C or hot to the touch (PLA softens near 55 to 60 C, so stop earlier if the plate itself is warm); pack surface above 60 C; any smell of burning, smoke, swelling |
| Mechanical | any unusual noise, rattle, grille contact, prop or plate movement, cracked print, stand sliding, blade strike |
| People | anyone enters the prop plane or the zone |

In option A the MCU cannot cut the ESC; the hard-cut switch and the operator are the abort. Never rely on the software abort alone. If the prop strikes the guard, stop, unplug the pack, replace the prop and inspect the guard and the load cell. Do not reuse a nicked prop.

### 5.3 Suggested A/B check of the grille blockage (project-lead decision, props-on bare ring)

Run the 10 to 50 % steps once with the front grille fitted and once without it (ring left on, rear grille on). A difference above the noise means the grille biases the data (section 7); the remaining un-guarded run is a hazard and should only be done at 50 % or below, behind the barrier, with the operator out of the plane. If the project lead does not approve this, record the grille open area (70 %) as an unquantified bias.

## 6. Logging and what to compute

Serial line format (documented in `software/log_thrust.py` and the sketch header): `D,<t_ms>,<state>,<step>,<cmd_us>,<raw>,<thrust_gf>,<bus_v>,<current_a>,<rpm>` at about 50 Hz; `E,<t_ms>,<text>` events; `#` comments. The logger writes CSV (`host_utc, t_ms, state, step, cmd_us, raw, thrust_gf, bus_v, current_a, power_w, rpm`) and sends a 0.5 s heartbeat. The HX711 delivers 10 samples/s unless its RATE pin is set for 80 samples/s, so thrust is repeated between samples; for the lag-step test fit the 80 SPS rate.

Run `software/analyze_thrust.py data.csv --out-prefix <name> --i-limit 12`. The steady-state window drops the first 2 s of each hold. It computes:

- thrust versus throttle, fitted with

$$T = k\,u^{n},\qquad u=\frac{t_{\mathrm{cmd}}-1000\,\mu\mathrm{s}}{1000\,\mu\mathrm{s}}$$

by least squares on $\ln T$ versus $\ln u$ (so $k$ is thrust at 100 % and $n$ the exponent);
- thrust versus rpm, $T = k_T\,\mathrm{rpm}^2$ through the origin, and the coefficient

$$C_T=\frac{T}{\rho\,n_r^2\,D^4},\qquad n_r=\frac{\mathrm{rpm}}{60},\ D=0.0765\ \mathrm{m},\ \rho=1.225\ \mathrm{kg\,m^{-3}}$$

with $T$ in newtons ($1\ \mathrm{gf}=9.80665\times10^{-3}\ \mathrm N$); correct $\rho$ for the room temperature and pressure;
- thrust versus current, and efficiency in gf/W = thrust divided by $V I$ (electrical input power at the pack, so ESC and motor losses are included);
- the highest step inside the stated current and thrust limits (`--i-limit`, `--t-limit`), which is the **maximum continuous value only if** the 30 s hold at that throttle shows stable temperatures and no sag trend; otherwise it is only a short-burst value;
- per aircraft: $T_{aircraft} = 4\,T_{motor}$ only as a first approximation (no inflow, no wash interference, no frame effects), and
$$\frac{T}{W}=\frac{4\,T_{\max}}{m\,g}$$
with $m$ the measured all-up mass.

A synthetic demonstration (`software/synthetic_demo/`) confirms that the analysis recovers the invented parameters $k=130$ gf, $n=1.8$ (it returned 129.95 and 1.799). **Those data are synthetic and say nothing about the real motor.**

## 7. Uncertainty sources (qualitative unless marked; none characterised yet)

| Source | Effect | Mitigation |
|---|---|---|
| Load-cell non-linearity, creep, temperature drift, hysteresis | order 0.03 to 0.05 % of rated output is typical for such cells [typical value, not from the seller, unverified] = a few tenths of a gf | calibrate with masses at several points, re-tare often, repeat the zero after runs |
| HX711 noise and 10 SPS | about 0.5 gf rms typical [estimate]; slow | average over the 3 s window; use 80 SPS for dynamics |
| Thrust-line offset / moment arm | bending-beam cell measures moment; calibration at the eyelet line equals the thrust line only if the eyelets stay at the motor axis | keep the plate geometry; do not move the hook points |
| Grille and ring blockage | thrust bias of unknown sign and size; the grille's drag is not in the cell | A/B check (5.3), keep the open area high |
| Stand and table in the wash, floor and wall effects | thrust changes with proximity | the 2 D height, clear 4 to 5 D downstream, repeat run with the stand moved |
| Mount flex and PLA creep | spurious drift and vibration | stiff base, check zero after runs; PLA softens warm: keep the plate cool |
| Vibration pick-up and prop imbalance | noisy load-cell signal | balance props, fix the cell firmly |
| Cable force on the free end | offset | slack, tied to the fixed side |
| Battery sag and temperature, ESC throttle curve, ESC timing/settings | thrust versus throttle depends on pack state | note voltage at each step, same pack state, record ESC settings and Betaflight version; compare to the pack at hover voltage |
| Inflow differences between the stand and a flying aircraft (no forward flight, no frame, one motor) | translates thrust into flight only approximately | use as a first correction, not a flight guarantee |
| INA260 accuracy and its 15 A limit | about 0.15 % gain error is the datasheet figure [from memory of the product page, verify], plus ESC switching ripple | cross-check against a multimeter |
| Air density | $C_T$ scales with $\rho$ | log room temperature and pressure |

## 8. Numbers that go back into the simulation configuration

The simulation work lives outside this folder; this list says what to carry over, not an edit to it.

| Quantity | From | Where it is used |
|---|---|---|
| Thrust per motor versus throttle (or $k$, $n$ and the step table) at the pack voltage state measured | `*_steps.csv`, fit | replaces the estimated propulsion table (the reference table `propulsion_reference_4s.csv` has unrecorded provenance) |
| Maximum thrust (gf) and thrust-to-weight margin | step table, measured mass | PERF-006 margin (still TBD until measured); risks R-04 and R-19 |
| rpm versus throttle, $C_T$ | `analyze_thrust.py` | rotor model |
| Current and power versus thrust | steps | hover-current and 30 s energy estimate; battery margin |
| Voltage sag under load | `bus_v` | battery model |
| Efficiency in gf/W | steps | flight-time estimates |
| Temperatures after 30 s | IR thermometer | thermal margin |
| Torque coefficient $k_Q=Q/T$ (sim default 0.006 m, assumed) | **not measured by this version** (a torque arm or a rotating-torque sensor would be needed) | still an assumption; flag it |
| Thrust lag (sim 40 ms, assumed) | needs the 80 SPS rate or the rpm pickup (HX711 at 10 SPS cannot resolve 40 ms) | a first estimate only |
| Printed-frame weight lift throttle | measured mass divided by 4 compared with the thrust curve | hover throttle |

## 9. Verification status (honest)

| Item | Status |
|---|---|
| CAD parts: each is one valid solid, STL meshes are closed with every edge shared by exactly two triangles | checked in FreeCAD and again with `cad/scripts/check_stl.py` ([stl_check.txt](cad/stl_check.txt), [cad_checks.txt](cad/cad_checks.txt)); no part-to-part interference in the assembly (zero common volume) |
| CAD against real hardware (load-cell hole pattern, motor pattern and body height, battery, tray fit) | **not verified; placeholders marked [VERIFY]** |
| Structural adequacy of the printed parts | **not analysed**. Loads are small (order 1 to 2 N) but nothing here is a calculation; the thin rear wall of the access pocket and the long mast are unchecked |
| Prints | **not printed** |
| Firmware | **not compiled, not run on hardware**; only reviewed by reading |
| Logger | parser and CSV writer exercised on the synthetic transcript only (`--replay`); the serial path, heartbeat thread and commands are untested |
| Analysis script | tested on synthetic data only; recovers the invented parameters |
| Calibration script | tested on invented numbers only |
| Prices | search-result excerpts, not live carts; several are estimates, labelled |

## 10. Open items and decisions needed from the project lead

1. Approve (or change) the ESC route: option A (delivered AIO, by hand in Betaflight) versus option B (separate PWM ESC, automatic steps, firmware aborts). Recommendation: A for the baseline data, B for gate-1 commissioning if a spare ESC is purchased.
2. Whether the roughly $77 to $88 of test equipment counts against the $300 aircraft target.
3. Approve the abort limits in 5.2 and the A/B grille test in 5.3.
4. Motor frame hole pattern (re-verification by another agent), prop hub screw pattern (Q-01), load-cell hole spacing: measure and update `cad/scripts/ts_params.py`, rebuild, re-run the checks.
5. A real enclosure for the operator: the polycarbonate barrier and standoff distance are proposals, not a validated safety measure.
6. Torque measurement is not included; say if you want a torque arm added.

## Folder map

`cad/` parametric build scripts (`cad/scripts/ts_params.py` holds every dimension, `build_parts.py` builds), native `.FCStd`, `.step` (assembly frame) and `.stl` (print orientation) for each part, `stand_assembly.FCStd` (printed parts plus phantom load cell, motor and prop), `cad_checks.txt`, `stl_check.txt`, `render/`. `firmware/thrust_stand.ino`. `software/` logger, analysis, calibration, synthetic generator and `synthetic_demo/`. `PRINT_LIST.md`.

Rebuild: `PPD_SCRIPT=ThrustStand/cad/scripts/build_parts.py /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd Mechanical/Concept_B_CAD_LW/scripts/_runner.py`, then `python3 ThrustStand/cad/scripts/check_stl.py ThrustStand/cad/*.stl`.
