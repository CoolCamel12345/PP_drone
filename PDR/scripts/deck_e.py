"""Section 10: performance estimates and hardware-arrival runbook (proposed; nothing here is approved or validated)."""
import json, os
from deck_common import *
from eqkit import eq

SEC = "10  Hardware arrival runbook"
PERF = json.load(open(os.path.join(ROOT, "data", "performance_estimates_2026-12-21.json")))


def tbl(s, rows, widths, size=9, maxh=4.6, y=1.3):
    s.table(CM, y, widths, rows, size=size, pad=0.055, maxh=maxh)


def build_runbook(deck):
    # ---------------------------------------------------------------- performance
    s = std(deck, SEC, "Theoretical acceleration and top speed (screening estimate)", "est",
            "Inputs: mass cases from reports/simulation_rebaseline_2026-12-21.md (case B uses aluminium and nylon fasteners, about 14 g, an estimate); total thrust 302 gf (estimate a) or 540 gf (estimate b) at 11.1 V from reports/propulsion_margin_2026-12-21.md; air density 1.225 kg/m3; drag area CdA 0.010 to 0.030 m2 is an assumption. Results are from src/performance_estimates.py. Not validated; no thrust data exists for this motor and prop.")
    mark(deck, s, "perf")
    eqs = [r"a_{z} = \frac{T}{m} - g", r"\theta_{max} = \arccos\!\left(\frac{m g}{T}\right)", r"a_{x} = g\,\sqrt{\left(\frac{T}{m g}\right)^{2} - 1}", r"v_{max} = \sqrt{\frac{2\,m\,a_{x}}{\rho\,C_{d}A}}"]
    x = CM
    for tex in eqs:
        s.image(eq(tex, size=17), x, 1.3, 2.9, 0.55, fit="contain"); x += 3.1
    rows = [["Mass case", "T/W (a) / (b)", "Climb accel, g (a) / (b)", "Max tilt, deg", "Horizontal accel, g (a) / (b)", "Top speed, m/s (CdA 0.02): range 0.01-0.03"]]
    for mc in sorted({r["mass_case"] for r in PERF}):
        ra = [r for r in PERF if r["mass_case"] == mc]
        a, b = ra[0], ra[1]
        rows.append([mc, f"{a['TW']} / {b['TW']}", f"{a['climb_acc_g']} / {b['climb_acc_g']}", f"{a['max_tilt_deg']} / {b['max_tilt_deg']}", f"{a['horiz_acc_g']} / {b['horiz_acc_g']}",
                     f"{a['vmax_mps']['nom 0.020']} / {b['vmax_mps']['nom 0.020']}   ({a['vmax_mps']['high 0.030']}-{a['vmax_mps']['low 0.010']} / {b['vmax_mps']['high 0.030']}-{b['vmax_mps']['low 0.010']})"]
                    )
    tbl(s, rows, [3.2, 1.5, 1.9, 1.5, 2.2, 2.03], size=9.5, y=2.1, maxh=2.2)
    panel(s, CM, 4.45, 12.33, 2.5, "How to read this", tcolor=AMBER)
    bullets(s, CM + 0.14, 4.77, 12.0, 2.15, [
        "Case B, the expected build, is estimated at about 0.9 to 2.3 g of vertical acceleration at full throttle, 1.6 to 3.2 g of horizontal acceleration at the tilt limit, and 12 to 29 m/s (43 to 103 km/h) top speed. The spread is mostly the thrust uncertainty (two estimates differ up to 1.8 times) and the unknown drag area.",
        "Assumes steady flight at the tilt that just holds altitude, thrust from a fresh 3S pack, no thrust gain or loss from forward flight, and an ideal controller. A real top speed is lower: the flight controller's angle limit, battery sag, motor and ESC limits, and rotor drag all reduce it.",
        "Hover is only the starting point: a T/W below about 2 leaves little control headroom for the first flights, so these figures are an upper bound on what the aircraft is allowed to do, not a flight plan. Replace with thrust-stand data."], size=9.5, after=4)

    # ---------------------------------------------------------------- overview
    s = std(deck, SEC, "Runbook overview: from delivered parts to a first hover, with gates", "prop",
            "Proposed sequence for project-lead review. Gates are approval points owned by the project lead; no purchase, power-up or flight happens without them (AGENTS.md). First flight uses vendor firmware (SW-002).")
    mark(deck, s, "runbook")
    rows = [["Phase", "What happens", "Evidence recorded", "Gate (project lead)"],
            ["P0 Incoming inspection", "Unbox, weigh, measure motor, AIO, props, battery; photos", "Measurement sheet, masses", "Parts match CAD or CAD is updated"],
            ["P1 Fit-check prints", "Print the fit-check set, measure holes and clearances, weigh", "Print log, tolerances", "Dimensions accepted; print list released"],
            ["P2 Final prints and assembly", "Print the rest, assemble modules, weigh the aircraft, find CG", "Assembly log, mass, CG", "Assembly inspected"],
            ["P3 Bench, props off", "Polarity, continuity, firmware, motor map and direction, receiver, failsafe, arming", "Bench log (SYS-004, SYS-005)", "Props-off tests passed"],
            ["P4 Thrust stand", "One motor and prop on the stand: thrust, current, RPM, efficiency", "CSV data, plots", "Margin acceptable (T/W)"],
            ["P5 Simulation update", "Put measured values into the simulation, compare, adjust gains", "Parameter file, comparison plots", "Model discrepancies recorded (SW-005)"],
            ["P6 Restrained and tethered tests", "Gain checks under restraint, attitude disturbance test with independent reference", "Logs; PERF-003 evidence", "Explicit flight approval"],
            ["P7 Free hover", "Indoor, low disturbance, 30 s hover (PERF-001)", "Logs, video", "Project lead sign-off"]]
    tbl(s, rows, [2.4, 4.9, 2.6, 2.43], size=9, maxh=4.8)
    s.text(CM, 6.35, W - 2 * CM, 0.65, "Rule of the whole section: nothing here claims the aircraft is safe or ready; each phase produces evidence that the project lead reviews before the next phase starts. Never fly unvalidated custom control code.", size=9.8, color=AMBER)

    # ---------------------------------------------------------------- P0 inspection
    s = std(deck, SEC, "P0 Incoming inspection: what to measure the day the parts arrive", "prop", "Closes open questions Q-01, Q-02, Q-05 and risks R-03, R-18; every measured number should replace a placeholder in Mechanical/Concept_B_CAD_LW/scripts/cb_params.py.")
    rows = [["Item", "Measure or check", "Why / CAD parameter"],
            ["Every part, on a 0.01 g scale", "Mass of motor, prop, AIO, battery, XT30 lead, capacitor, receiver, screws, wire", "Simulation mass; replaces published masses"],
            ["Motor (calipers)", "Frame hole pattern (circle or square), thread size and depth, body height with and without shaft, bell diameter, shaft diameter and protrusion, wire length", "motor_pattern, motor_h, motor_shaft_h, cassette CB05 (risk R-03)"],
            ["Propeller", "Bore, hub diameter and thickness, screw holes or press fit, balance on a pin", "prop_hub_d, prop_hub_t, prop_seat"],
            ["AIO flight controller", "Outline, corner radius, mounting hole pattern and diameter, board height, connector heights, pad labels; Betaflight target and firmware version", "fc_outline, fc_pattern, hatch fit (Q-02)"],
            ["Battery", "Length, width, height (swollen or not), lead length, connector type, mass, voltage", "battery_L/W/H, tray fit (R-18)"],
            ["Strap and wire", "Strap width and thickness; motor lead and XT30 lead lengths and gauge", "strap_t, slot sizes, cable routing"],
            ["Fasteners", "Actual lengths and head sizes (aluminium M3, nylon where bought); thread fit in the printed nut traps", "len_m3_*, nut and head pockets"],
            ["Tools", "2.5 mm hex key for M3 sockets, 1.5 mm for small screws, soldering gear, 0.01 g scale, calipers", "ANC-12 correction"],
            ["Photographs", "Every part with a ruler in frame", "Record for the CAD update"]]
    tbl(s, rows, [2.5, 6.1, 3.73], size=9, maxh=5.0)

    # ---------------------------------------------------------------- printing
    s = std(deck, SEC, "Printing the parts: order, orientation and settings (proposed)", "prop",
            "Orientation of the strut and arm follows reports/structural/structural_screening_2026-12-21.md and is PROPOSED. Settings are starting points for a Prusa-class printer; tune on the first prints. Filament brand and exact PLA grade are not yet chosen.")
    mark(deck, s, "runprint")
    rows = [["Part", "Qty", "Orientation", "Notes"],
            ["CB01 bottom plate, CB02 top plate", "1 each", "Flat, large face down", "Honeycomb ribs 1.4 to 1.6 mm: use 3 to 4 perimeters and 0.45 mm lines; check ribs are solid"],
            ["CB05 motor cassette", "4", "Flat, base down", "Only after the motor hole pattern is measured; test one first"],
            ["CB06 clamp plate", "4", "Flat", "Print a spare"],
            ["CB03 hatch", "1", "Open side up (cavity up)", "0.96 mm clearance to clamp plates: test fit"],
            ["CB09 battery tray", "1", "Floor on the bed, posts up", "Check 0.3 mm floor gap with the real pack"],
            ["CB04 arm", "4", "Flat; I-channels bridge 5 mm", "Needs the groove and channel tweaks; check thin walls; print one first"],
            ["CB07 landing strut", "4", "On its side (proposed, see below)", "Layer lines then run along the leg, not across it; spare set recommended"]]
    tbl(s, rows, [3.4, 0.8, 3.1, 5.03], size=9, maxh=3.3)
    panel(s, CM, 4.75, 6.0, 2.2, "Settings and order", tcolor=CYAN)
    bullets(s, CM + 0.14, 5.07, 5.75, 1.85, ["PLA, 0.4 mm nozzle, 0.2 mm layers, 3 to 4 perimeters, 3 top and bottom layers, 25 to 40% gyroid infill (thin parts are nearly all walls).",
                                               "Order: coupon (hole and slot test) first, then CB01, CB02, CB05, CB09, CB03, CB06 as the fit-check set; arms and struts after the design tweaks.",
                                               "Weigh every printed part and update the mass table."], size=9.3, after=3)
    panel(s, 6.83, 4.75, 6.0, 2.2, "Checks after printing", tcolor=AMBER)
    bullets(s, 6.97, 5.07, 5.75, 1.85, ["Measure hole diameters with pin gauges or drill shanks: printed holes shrink; ream if needed.",
                                          "Test a nylon or aluminium M3 screw and nut in each trap; use washers under heads on PLA, tighten hand-snug only.",
                                          "Dry-fit the whole stack with no electronics, then with dummy masses; photograph and log."], size=9.3, after=3)

    # ---------------------------------------------------------------- assembly + bench
    s = std(deck, SEC, "P2 to P3: assembly sequence and props-off bench tests", "prop", "Sequence is a proposal derived from the CAD assembly order and the existing props-off test intent (TEST_PLAN.md is controlled and not edited here).")
    mark(deck, s, "runasm")
    panel(s, CM, 1.3, 6.0, 5.65, "Assembly sequence", tcolor=CYAN)
    bullets(s, CM + 0.14, 1.62, 5.75, 5.3, ["Bench-assemble four motor and cassette modules (M2 screws into the motor), then fit each to its arm with 2 M3 screws and nuts.",
                                              "Solder the motor leads to the AIO board (check pad labels and orientation first), then route leads through the arm grooves; cable-tie slots.",
                                              "Clamp each arm between the plates with the strut flange and clamp plate; M3 washers; hand-snug.",
                                              "Mount the AIO board on its posts in the hatch stack; fit the hatch; fit the receiver and antenna.",
                                              "Fit the battery tray, battery and strap; check XT30 lead route; check the strap does not touch struts.",
                                              "Weigh the aircraft, locate the CG on a knife edge, and photograph.", dict(text="Props stay OFF until the thrust stand and bench tests are complete.", color=AMBER)], size=9.8, after=5)
    panel(s, 6.83, 1.3, 6.0, 5.65, "Props-off bench tests (battery connected, props removed)", tcolor=AMBER)
    bullets(s, 6.97, 1.62, 5.75, 5.3, ["Continuity and polarity checks with the battery disconnected; check no shorts at the XT30.",
                                         "Load the Betaflight target and record the version; set motor protocol and directions.",
                                         "Motor map test: spin each motor alone at low throttle and confirm the numbering and direction match the mixer (Q-05); mark the CW and CCW props.",
                                         "Receiver binding, channel map, arm and disarm switches, failsafe action (SYS-004, SYS-005).",
                                         "Accelerometer calibration level; read the attitude on the OSD or configurator and confirm sign conventions (roll, pitch, yaw).",
                                         "Log a short blackbox of the motors with no props to see vibration noise and filter settings.", "Record current draw at idle and battery voltage."], size=9.8, after=5)

    # ---------------------------------------------------------------- thrust stand
    s = std(deck, SEC, "P4 Thrust stand: one motor, one prop, measured thrust", "prop",
            "Design package: ThrustStand/ (printed stand, bill of materials, procedure, logging and analysis scripts). Hardware-untested; the stand design and scripts are proposals until built and checked with calibration masses.")
    mark(deck, s, "runstand")
    panel(s, CM, 1.3, 6.0, 5.65, "What it is", tcolor=CYAN)
    bullets(s, CM + 0.14, 1.62, 5.75, 5.3, ["A small printed stand that clamps one motor and propeller to a load cell (about 1 kg class) read by an HX711 amplifier, with voltage and current measurement.",
                                              "Measures thrust (gf), current, voltage and RPM at each throttle step, giving thrust against throttle, thrust against current and efficiency in gf per watt.",
                                              "Run props off first, then props on behind a guard, with eye protection, a secured clamp and an abort rule.",
                                              "Keep the prop disc well clear of the table and walls (several prop diameters) to avoid prop-wash errors.",
                                              "Calibrate the load cell with known masses before every session."], size=9.8, after=5)
    panel(s, 6.83, 1.3, 6.0, 5.65, "What the results update", tcolor=AMBER)
    bullets(s, 6.97, 1.62, 5.75, 5.3, ["Thrust against throttle and voltage, which resolves the 1.8 times disagreement in the thrust estimates (risks R-04, R-19).",
                                         "Maximum safe continuous current for the ESC, motor and battery, which sets the usable thrust; this is where running higher current for more thrust is tested, within limits.",
                                         "Thrust and torque coefficients, motor time constant and efficiency for the simulation (propulsion model).",
                                         "The real thrust-to-weight margin once the aircraft mass is known; a T/W below about 2 means light-handling and a smaller disturbance test.",
                                         "Do the stand test before building a second airframe."], size=9.8, after=5)

    # ---------------------------------------------------------------- sim comparison + tuning
    s = std(deck, SEC, "P5 to P6: simulation comparison and tuning", "prop",
            "Parameter list: reports/sim_parameters_to_update_at_assembly.md. PERF-003 disturbance of about 5 degrees approved by the project lead on 2026-12-21; the rest of the proposal (reports/perf003_disturbance_proposal.md) and the controlled documents are not yet approved or edited.")
    mark(deck, s, "runsim")
    rows = [["Update in the simulation", "From (assumed)", "To (measured)"],
            ["Mass, CG, inertia", "350 g default; 140 to 240 g scenarios", "Weighed aircraft, balance test, pendulum or CAD with real masses"],
            ["Thrust and torque curves", "Estimates differing up to 1.8 times", "Thrust-stand fit"],
            ["Motor time constant, rotor inertia, battery sag", "Placeholders", "Stand and bench logs"],
            ["Sensor noise and filter delays", "Placeholders", "Blackbox logs"],
            ["Arm radius and mixer", "64 mm default (CAD 66.04 mm)", "Measured; verified motor map"]]
    tbl(s, rows, [3.6, 3.7, 5.03], size=9.3, maxh=2.4)
    panel(s, CM, 3.85, 6.0, 3.1, "Comparison and tuning steps", tcolor=CYAN)
    bullets(s, CM + 0.14, 4.17, 5.75, 2.75, ["Start with vendor firmware and the vendor's default tune (SW-002); do not fly custom code.", "Log restrained attitude steps with the independent reference.",
                                               "Run the same step in the simulation and compare rise time, overshoot and settling; list each discrepancy and its cause (SW-005).",
                                               "Adjust the model, then the gains, in that order; keep a changelog."], size=9.3, after=3)
    panel(s, 6.83, 3.85, 6.0, 3.1, "PERF-003 test (proposed method)", tcolor=AMBER)
    bullets(s, 6.97, 4.17, 5.75, 2.75, ["Disturbance: about 5 degrees peak (4 to 6 accepted) in roll or pitch, one axis at a time, both signs.", "Pass: settles to within 2 degrees of level in 2 s, then a 5 s hold with at most 1 degree peak-to-peak residual oscillation; abort above 15 degrees.",
                                          "Needs an independent attitude reference of about 0.5 degree uncertainty; the onboard estimate is about as accurate as the band."], size=9.3, after=3)

    # ---------------------------------------------------------------- gates
    s = std(deck, SEC, "Safety gates and what stays unapproved", "prop",
            "Proposed gate list for the project lead; none of it has been approved. Test plan and requirements documents are controlled and unchanged.")
    mark(deck, s, "rungates")
    rows = [["Gate", "Condition to pass", "Approved by"],
            ["G1 Power-up", "Props off, battery on a fireproof surface, polarity and short checks passed", "Project lead"],
            ["G2 Props on the thrust stand", "Stand clamped, guard in place, abort rule agreed, eye protection", "Project lead"],
            ["G3 Restrained test", "Aircraft held on a tether or a restraint rig, clear area, battery below a set current", "Project lead"],
            ["G4 Disturbance test", "Independent attitude reference ready; disturbance and abort limits agreed", "Project lead"],
            ["G5 Free hover", "Indoor, low disturbance, 30 s hover criteria, observer and kill switch", "Project lead, explicit flight approval"]]
    tbl(s, rows, [2.8, 6.8, 2.73], size=9.8, maxh=3.2)
    panel(s, CM, 4.6, 12.33, 2.35, "Not yet established", tcolor=RED)
    bullets(s, CM + 0.14, 4.92, 12.0, 2.0, ["Airworthiness, structural adequacy beyond the screening, print properties, firmware support for the delivered board, propeller retention (hub holes unconfirmed), and thrust margin are all unverified.",
                                              "The aircraft is an educational prototype. Open propellers need guards in tests, and the first flights use vendor firmware.",
                                              "Anything the checks find that differs from the CAD is recorded and fed back into the controlled design records before the next gate."], size=9.8, after=4)
    return deck
