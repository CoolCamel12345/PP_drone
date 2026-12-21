"""Slides 20-45: components, electrical, software, simulation, manufacturing, budget, risks, readiness, appendix."""
import json, os, sys
from deck_common import *
import bom_data as B
from risk_data import RISKS
from eqkit import eq

CALC = json.load(open(os.path.join(PDR, "supporting", "calculations", "propulsion_screening.json")))


def build(deck, hooks=None):
    hooks = hooks or {}
    bd = B.budget()
    # ------------------------------------------------------------ 20 BOM overview
    s = std(deck, "04  Components and bill of materials", "Bill of materials: 15 counted lines, nothing purchased", "mfr",
            "Full BOM with specifications, rationale, interfaces and sources is in PP_Drone_PDR_BOM.xlsx. Prices are displayed retailer prices on 2026-12-20; re-check before ordering.")
    rows = [["Subsystem", "Component", "Model", "Qty", "Unit", "Ext.", "Status"]]
    for r in B.BOM:
        if not r[12]:
            continue
        sub, comp, mfr, model, qty, unit, basis, specs, why, iface, status, src, inb = r
        ext = f"${qty*unit:,.2f}" if unit else "-"
        nm = model if mfr.startswith(("In-house", "unbranded", "TBD", "-")) else f"{mfr} {model}"
        rows.append([sub, comp.replace(" (2 CW + 2 CCW)", ""), nm, str(qty), f"${unit:,.2f}" if unit else "-", ext, cell(status, status_color(status))])
    s.table(CM, 1.3, [0.95, 2.05, 2.95, 0.4, 0.7, 0.8, 1.0], rows, size=8.3, pad=0.045, maxh=5.65)
    panel(s, 9.5, 1.3, 3.33, 5.65, "Cost build-up (USD)")
    rows2 = [["Core flight and ground hardware", f"${bd['core']:.2f}"], ["Hardware, safety, consumables", f"${bd['must']:.2f}"],
             [cell("Subtotal before shipping", WHITE, True), cell(f"${bd['subtotal']:.2f}", WHITE, True)], ["BOM.md as written", "$255.88"]]
    s.table(9.62, 1.65, [2.15, 0.95], rows2, size=9, header=False, pad=0.05)
    bullets(s, 9.62, 3.2, 3.1, 3.7, [
        "Selected = baseline per BOM.md. Proposed = candidate pending verification. Unresolved = no part chosen.",
        "The old $15 hardware allowance is replaced by a $41 must-have list.",
        "Excluded from the total: soldering iron (ownership unknown), spare motor, heat shrink, hex driver.",
        dict(text="Motor price displays $14.07 after a drop from $15.99. At $15.99 the total rises $7.68.", color=AMBER),
    ], size=9.5, after=5)

    # ------------------------------------------------------------ 21 compatibility
    s = std(deck, "04  Components and bill of materials", "Compatibility review: what is established and what is not", "mfr",
            "Evidence labels: published = on a manufacturer page; estimate = this review's arithmetic (calc_propulsion.py); unverified = no source found.")
    rows = [["Check", "Evidence", "Result"],
            ["Motor voltage class vs 3S pack", "iFlight lists 3-4S for XING2 1404 3000KV; pack is 3S 11.1 V nominal, 12.6 V full", cell("Compatible (published)", GREEN)],
            ["Motor mount vs frame", "9 x 9 mm, 4 x M2 pattern published; matches the cassette", cell("Compatible (published)", GREEN)],
            ["Prop vs motor shaft", "1.5 mm bore, 5.5 mm hub; shaft 1.5 mm with 4 mm protrusion; retention method not published", cell("Unverified", RED)],
            ["Motor current vs ESC", "Published peak 13.8 A is on a 4030 prop at 16 V; ESC is 20 A continuous / 25 A peak. 3S with a 3-inch prop is expected lower but has no data", cell("Plausible; unverified", AMBER)],
            ["Thrust margin", f"Hover needs {CALC['hover_thrust_per_motor_gf'][0]:.0f}-{CALC['hover_thrust_per_motor_gf'][1]:.0f} gf per motor. Scaled maximum 76-97 gf gives T/W {CALC['screening_scaled_max_thrust']['11.1 V']['twr_range'][0]}-{CALC['screening_scaled_max_thrust']['12.6 V']['twr_range'][1]}, low confidence", cell("Open: bench test", RED)],
            ["Battery vs load", f"Hover {CALC['hover_power']['current_A_at_11p1V'][0]}-{CALC['hover_power']['current_A_at_11p1V'][1]} A is {CALC['hover_power']['avg_C_rate'][0]}-{CALC['hover_power']['avg_C_rate'][1]}C on 650 mAh; '80C' is a seller label", cell("Likely fine; unverified", AMBER)],
            ["AIO maximum voltage", "Page says '2-3S' with no numeric maximum; 12.6 V full charge is within a 3S rating by convention only", cell("Verify with maker", AMBER)],
            ["Receiver vs transmitter", "Onboard ELRS 2.4 GHz V3.3.0; RadioMaster Pocket ELRS FCC", cell("Compatible by design", GREEN)],
            ["Charger vs pack", "3S charge 1.6 A is about 2.5C, inside the 1C-5C listing; balance connector type not stated", cell("Plausible; connector open", AMBER)]]
    s.table(CM, 1.3, [2.4, 7.2, 2.73], rows, size=9.2, pad=0.055, maxh=5.6)

    # ------------------------------------------------------------ 22 propulsion screening
    s = std(deck, "04  Components and bill of materials", "Mass, thrust and endurance: screening arithmetic, not a prediction", "est",
            "Scaling: T proportional to V squared times D to the fourth at constant KV from the single published 4030 / 16 V data point; momentum-theory hover power with assumed efficiency 0.22-0.45. See PDR/supporting/calculations/propulsion_screening.md.")
    s.image(os.path.join(DIA, "08_mass_budget_screening.png"), CM, 1.28, 8.9, 5.0, fit="contain")
    panel(s, 9.6, 1.3, 3.23, 5.65, "Reading the numbers")
    bullets(s, 9.72, 1.62, 3.0, 5.3, [
        "Mass budget 137 to 178 g agrees with the BOM planning range and the CG model (142 to 154 g).",
        "Hover needs 34 to 45 gf per motor, 18 to 24% of the lowest published thrust row.",
        "Scaled thrust-to-weight of 1.7 to 2.8 may be marginal for control authority: a thrust stand test is the gate.",
        "Endurance of 6 to 19 minutes dwarfs the 30 s hover need (about 0.4 Wh).",
        dict(text="No 3S, 3-inch data exists for this motor. Nothing here is measured.", color=AMBER, bold=True),
    ], size=9.8, after=5)
    s.text(CM, 6.35, 8.9, 0.6, "Reference data: iFlight XING2 1404 3000KV, '4030' prop, 16 V: 50 to 100% throttle gives 2.4 to 13.8 A and 186 to 489 gf. Different prop and voltage from the baseline.", size=9, color=MUTED)

    # ------------------------------------------------------------ 23-25 electrical
    diagram_slide(deck, "05  Electrical architecture and schematics", "Electrical block diagram: power paths separate from signal paths",
                  os.path.join(DIA, "06_electrical_block.png"),
                  ["Power: pack, capacitor, board pads, ESC and BEC.",
                   "Signal: radio link, receiver, F405, ESC drive, IMU feedback.",
                   "Voltages: 9.0 to 12.6 V pack, 5 V logic. Currents are screening estimates.",
                   "Protection is proposed, not designed: no inline fuse yet."], "mfr",
                  "Source: BETAFPV page (S1, S2), iFlight (S7), RDQ (S11).")
    diagram_slide(deck, "05  Electrical architecture and schematics", "Connection-level schematic using published labels only",
                  os.path.join(DIA, "07_connection_schematic.png"),
                  ["Only labels printed on the manufacturer's wiring image are used.",
                   "Motor pads are NOT labelled and motor numbering is not published: verify on the delivered board.",
                   "Phase order is not assumed; direction is set in ESC config or by swapping two wires.",
                   "Balance-lead plug type and orientation are unverified.",
                   dict(text="Not an ERC-checked netlist.", color=AMBER)], "mfr",
                  "Complements outputs/quad_rev_a.kicad_sch (graphical pin map, not a netlist).", head="Cautions")
    s = std(deck, "05  Electrical architecture and schematics", "Electrical interface register and unresolved items", "mfr",
            "Currents marked estimate come from calc_propulsion.py. Pin assignments are listed only where the manufacturer publishes them.")
    rows = [["Interface", "Voltage", "Current", "Connector", "Protocol", "Pin assignment", "Unresolved"],
            ["Battery to AIO", "9.0-12.6 V", "Hover 1.6-4.6 A (est.)", "XT30, cord supplied", "n/a", "'+' and '-' pads published", "Max volts; fuse; real C-rating"],
            ["AIO to motors", "Pack V, 3 phase", "Motor peak 13.8 A (other prop); ESC 20/25 A", "Soldered, 26 AWG, 120 mm leads", "DShot (internal)", cell("Not published", RED), "Pad labels, numbering, phase order"],
            ["BEC logic", "5 V 3 A, 9 V 2 A", "Logic loads not published", "Internal", "n/a", "5V, 9V, GND pads published", "Derating at temperature"],
            ["Receiver", "5 V", "n/a", "Internal", "CRSF on UART3", "Internal", "Firmware version; binding"],
            ["Configuration", "5 V USB", "n/a", "SH1.0 4-pin + Type-C adapter", "USB", cell("Order not published", RED), "Host cable"],
            ["Charging", "Up to 12.6 V", "1.6 A (about 2.5C)", "Balance connector (type TBC)", "n/a", cell("Keying, not wire colour", AMBER), "Connector type; US charger SKU"],
            ["Protection", "-", "-", "-", "-", "-", "Capacitor supplied; no fuse specified; voltage alarm in firmware"]]
    s.table(CM, 1.3, [1.35, 1.35, 2.2, 2.1, 1.3, 1.75, 2.28], rows, size=8.8, pad=0.055, maxh=5.4)
    s.text(CM, 6.4, W - 2 * CM, 0.55, "Requirements touched: ELEC-002 (voltage limits checked on actual revisions), ELEC-004 (interface documentation), ELEC-007 (battery retention), SYS-004 and SYS-005 (arming, failsafe) to be demonstrated in props-off tests.", size=9.5, color=MUTED)

    if 'after_electrical' in hooks:
        hooks['after_electrical'](deck)

    # ------------------------------------------------------------ 26 control structure
    s = std(deck, "06  Flight software and control architecture", "Cascaded PID controller: implemented in MATLAB, not yet in Simulink", "sim",
            "Source: Simulation/MATLAB/+ppdr/controller_step.m and default_config.m (gain set v2, DD-011 accepted). Simulink status from reports/FLIGHT_CONTROLLER_ARCHITECTURE.md.")
    rows = [["Layer", "Implementation in the MATLAB reference", "Parameters, gain set v2", "Simulink"],
            ["Command processing", "Stick deadband and expo, max angle, yaw reference integrator", "cfg.pilot.*", cell("Planned, Phase 2-3", AMBER)],
            ["Altitude", "PID with filtered vertical-velocity damping; hover feed-forward", "kp 0.25, ki 0.04, kd 0.20; u_hover 0.427", cell("Stub", AMBER)],
            ["Position and modes", "PD to acceleration, heading-frame rotation, tilt limit 15 deg", "kp 1.0, kd 1.4; 2 m/s\u00b2 limit", cell("Later stage", AMBER)],
            ["Attitude", "P controller with yaw wrap to rate setpoint", "kp 4.0, 4.0, 2.0 1/s; rate limits 3, 3, 2 rad/s", cell("Planned, Phase 2-3", AMBER)],
            ["Angular rate", "PID, derivative on measurement, 0.02 s filter, clamped integral", "Roll/pitch kp 0.004, ki 0.0013, kd 0.00005; yaw kp 0.04, ki 0.02", cell("Planned, Phase 2-3", AMBER)],
            ["Motor mixer", "X-quad matrix, clamp 0 to 1, saturation flag; order FL, FR, RR, RL", "Anti-windup gain 0.5, one-step delay", cell("Planned, Phase 2-3", AMBER)],
            ["State estimation", "Ideal state in simulation; optional placeholder noise model", "Complementary filter later", cell("Not built", RED)],
            ["Safety and failsafe", "Arm gate: outputs zero when disarmed", "Kill and failsafe logic to add", cell("Partial skeleton", AMBER)]]
    y = s.table(CM, 1.3, [1.7, 4.55, 4.28, 1.8], rows, size=9, pad=0.05, maxh=4.4)
    panel(s, CM, 5.2, 6.1, 1.75, "What works today", tcolor=GREEN)
    bullets(s, CM + 0.14, 5.5, 5.85, 1.4, ["MATLAB cascade runs the 7 scenarios and an interactive pilot simulator.", "Stable closed loop for the assumed plant; 24/24 tests, 55/55 and 44/44 checks pass."], size=9.8, after=4)
    panel(s, 6.73, 5.2, 6.1, 1.75, "Under development or missing", tcolor=AMBER)
    bullets(s, 6.87, 5.5, 5.85, 1.4, ["Simulink inner loops, estimator, altitude and failsafe logic.", "Multi-rate timing, sensor and ESC models, hardware-in-the-loop path (SW-002)."], size=9.8, after=4)

    # ------------------------------------------------------------ 27 Simulink transition
    s = std(deck, "06  Flight software and control architecture", "From MATLAB reference to modular Simulink: plan and gates", "sim",
            "System Composer export: reports/diagrams/fc_system_composer.png (light-theme export of PPDrone_ControlLoop_SysComposer.slx). Phases 2-4 are defined in FLIGHT_CONTROLLER_ARCHITECTURE.md section 5.")
    s.rect(CM, 1.3, 7.9, 3.55, fill="#f4f4f4", line=LINE)
    s.image(os.path.join(ROOT, "reports", "diagrams", "fc_system_composer.png"), CM + 0.05, 1.35, 7.8, 3.45, fit="contain")
    s.text(CM, 4.9, 7.9, 0.3, "Actual System Composer control-loop schematic. Green: inner-loop stage. Orange: later stage. Blue: pilot and plant.", size=8.5, color=MUTED)
    rows = [["Phase", "Build", "Gate", "Status"],
            ["1", "Audit, buses, 8-subsystem skeleton", "Architecture approved (DD-013)", cell("Done", GREEN)],
            ["2", "Inner loop from standard blocks", "T1 controller equivalence; T2 closed loop vs sim_step", cell("Not started", RED)],
            ["3", "Separate subsystems, tunable parameters", "Re-run T1 and T2", cell("Not started", RED)],
            ["4", "Closed loop with the shared plant", "Compare scenarios with MATLAB", cell("Not started", RED)]]
    s.table(8.6, 1.3, [0.55, 1.55, 1.45, 0.68], rows, size=8.5, pad=0.05)
    panel(s, 8.6, 3.9, 4.23, 2.05, "Principles")
    bullets(s, 8.72, 4.2, 4.0, 1.7, ["One physics path: plant_step is shared by MATLAB and Simulink.", "Parameters in one workspace struct; none hard-coded in blocks.", "SI units, ENU world, FRD body, documented signal dimensions."], size=9.2, after=3)
    panel(s, CM, 5.25, 7.9, 1.7, "Software-to-aircraft path (SW-002, SW-006)", tcolor=AMBER)
    bullets(s, CM + 0.14, 5.55, 7.6, 1.35, ["First flight uses vendor-supported firmware. Custom control progresses through offline logs, then hardware-in-the-loop or restrained tests.",
                                            "Compiling or passing simulation is not flight readiness. No hardware code generation is planned in this phase."], size=9.8, after=4)
    panel(s, 8.6, 6.05, 4.23, 0.9, "Open", tcolor=RED)
    s.text(8.74, 6.35, 4.0, 0.55, "Roll sign convention and mixer signs are not yet checked against the flight controller's axes.", size=9, color=TXT)

    # ------------------------------------------------------------ 28 sim model
    s = std(deck, "07  Simulation and engineering analysis", "Simulation model: what is modelled, and how it differs from the build", "sim",
            "Source: simulation_results_summary.md sections 1 and 4; Simulation/MATLAB/+ppdr. CG-model values from cg_inertia_concept_B.md.")
    panel(s, CM, 1.3, 5.75, 5.65, "6-DOF rigid body (as implemented)")
    from PIL import Image
    EQS = [r"m\,\dot{\mathbf{v}} = R(\mathbf{q})\,\left[0,\,0,\,-\sum_{i=1}^{4}T_i\right]^{\top} - m g\,\hat{\mathbf{z}} - R\,D\,R^{\top}\mathbf{v}",
           r"\dot{\mathbf{q}} = \frac{1}{2}\,\Omega(\vec{\omega})\,\mathbf{q}",
           r"I\,\dot{\vec{\omega}} = \sum_{i=1}^{4}\mathbf{r}_i \times \mathbf{F}_i + \vec{\tau}_{\mathrm{yaw}} - \vec{\omega} \times \left(I\,\vec{\omega}\right)",
           r"T_i = f(\mathrm{rpm}_i), \qquad \dot{\mathrm{rpm}}_i = \left(\mathrm{rpm}_i^{\mathrm{cmd}} - \mathrm{rpm}_i\right)/\tau, \quad \tau = 40\ \mathrm{ms}",
           r"\mathbf{u} = \mathrm{clip}_{[0,1]}\!\left(M\,[\,c,\ \tau_x,\ \tau_y,\ \tau_z\,]^{\top}\right)"]
    pics = [eq(tex, size=20) for tex in EQS]
    dims = [Image.open(p_).size for p_ in pics]
    sc = min(min(5.3 / (iw / 300.0), 0.62 / (ih / 300.0)) for iw, ih in dims)
    yy = 1.68
    for pth, (iw, ih) in zip(pics, dims):
        w, h = iw / 300.0 * sc, ih / 300.0 * sc
        s.image(pth, CM + 0.25, yy + (0.62 - h) / 2, w, h, fit="contain", align="l")
        yy += 0.78
    s.text(CM + 0.15, 5.6, 5.45, 1.3, [
        dict(text="v, q, \u03c9: velocity, attitude quaternion (body to ENU), body rates. T: rotor thrust. D: drag matrix. M: mixer. Explicit Euler, 2 ms step (500 Hz). Frames: ENU world, FRD body; motor order FL, FR, RR, RL.", color=MUTED, size=9, after=4),
        dict(text="Not modelled: sensor noise (optional placeholder), ESC dynamics, battery sag, ground effect, flapping, gyroscopic rotor torque, thermal limits, structural flexibility.", color=AMBER, size=9),
    ], size=9)
    rows = [["Parameter", "Simulation", "Project data", "Gap"],
            ["Mass", "0.350 kg (assumed)", "137-178 g budget; 142-154 g CG model", cell("2.0-2.6x", RED)],
            ["Inertia Ixx, Iyy", "0.00050 kg\u00b7m\u00b2", "0.00014\u20130.00019 kg\u00b7m\u00b2 (CG model, est.)", cell("2.7-3.6x", RED)],
            ["Inertia Izz", "0.00080 kg\u00b7m\u00b2", "0.00020\u20130.00028 kg\u00b7m\u00b2 (CG model, est.)", cell("2.9-3.9x", RED)],
            ["Arm length", "0.064 m", "0.066 m (132 mm diagonal)", cell("3%", AMBER)],
            ["Propulsion", "1606 3900KV, 4S table", "1404 3000KV on 3S (no table)", cell("Different hardware", RED)],
            ["Motor lag", "40 ms (assumed)", "Not measured", cell("Open", AMBER)],
            ["Yaw torque ratio kQ", "0.006 m (assumed)", "Not measured", cell("Open", AMBER)],
            ["Sensors", "Ideal", "Not measured", cell("Open", AMBER)]]
    s.table(6.4, 1.3, [1.45, 1.55, 2.4, 1.03], rows, size=9, pad=0.055)
    panel(s, 6.4, 5.0, 6.43, 1.95, "Consequence", tcolor=RED)
    s.text(6.55, 5.3, 6.15, 1.6, "Controller gains scale with the thrust slope, mass and inertia, so the current gain set is a template, not a tuned result for this aircraft. Re-baseline the model on the real parameters and propulsion data before using it to predict hover command, margin or stability (risk R-02).", size=10, color=TXT)

    # ------------------------------------------------------------ 29 hover / altitude
    s = std(deck, "07  Simulation and engineering analysis", "Hover and altitude response", "sim",
            "Source: scenario_results.mat hover run (matches log_hover.csv); numbers computed in simulation_results_summary.md section 6. Simulation only: assumed 0.350 kg plant and 4S/1606 propulsion table.")
    s.image(os.path.join(SIM, "sim_hover_and_altitude.png"), CM, 1.28, 8.5, 4.78, fit="contain")
    rows = [["Quantity", "Value"],
            ["Hover thrust", "3.4335 N = m g"],
            ["Hover command", "0.427 (22,974 rpm)"],
            ["Hover current", "6.45 A total (4S table)"],
            ["1 m rise 10-90%", "1.25 s"],
            ["Overshoot", "6.6 cm"],
            ["Within \u00b15 cm from", "6.4 s"],
            ["Final error", "0.6 mm"]]
    s.table(9.2, 1.3, [1.9, 1.73], rows, size=9.5, pad=0.055)
    panel(s, 9.2, 4.0, 3.63, 2.95, "Significance")
    bullets(s, 9.32, 4.3, 3.4, 2.6, ["The loop acquires 1 m with overshoot far inside the \u00b10.25 m PERF-002 band, for this assumed plant.", dict(text="It does not predict the real hover command, current or margin: propulsion and mass are different.", color=AMBER)], size=9.5, after=5)
    s.text(CM, 6.15, 8.5, 0.7, "The four motor traces overlap by symmetry. A 4S table at 350 g gives T/W 4.64; the same table at 176 g would give 9.2, as arithmetic only.", size=9, color=MUTED)

    # ------------------------------------------------------------ 30 attitude + disturbance
    s = std(deck, "07  Simulation and engineering analysis", "Attitude tracking and disturbance recovery", "sim",
            "Source: scenario_results.mat combined_step, roll, pitch and altitude disturbance runs. PERF-003 'small disturbance' is not defined, so the numbers are not a pass or fail.")
    s.image(os.path.join(SIM, "sim_attitude_tracking.png"), CM, 1.25, 6.1, 3.43, fit="contain")
    s.image(os.path.join(SIM, "sim_disturbance_response.png"), 6.73, 1.25, 6.1, 3.43, fit="contain")
    rows = [["Test", "Result (simulation)"],
            ["Roll or pitch kick, 0.25 rad/s", "Peak 1.70 deg; within 0.2 deg after 2.12 s; peak excursion 5.6 cm"],
            ["Altitude kick, -0.25 m/s", "Dip 2.7 cm; within 1 cm after 0.83 s"],
            ["Combined step (position, altitude, 15 deg yaw)", "Tracking error peak 1.46 deg roll/pitch; yaw within 0.5 deg in 1.42 s"]]
    s.table(CM, 4.85, [4.0, 8.33], rows, size=9.5, pad=0.055)
    s.text(CM, 6.4, W - 2 * CM, 0.55, "Ideal sensors, single 40 ms motor lag, no noise or delay: real recovery will be slower and noisier. The kick size was chosen by the analyst, not by a requirement.", size=9.5, color=AMBER)

    # ------------------------------------------------------------ 31 stability
    s = std(deck, "07  Simulation and engineering analysis", "Stability analysis: the first gain set was unstable and was found by linearising", "sim",
            "Source: analyze_linear_model re-run; motor-lag margin is the author's bisection on the assumed lag, a model sensitivity and not a hardware margin.")
    s.image(os.path.join(SIM, "sim_poles_stability.png"), CM, 1.28, 8.5, 4.78, fit="contain")
    panel(s, 9.2, 1.3, 3.63, 5.65, "What it shows")
    bullets(s, 9.32, 1.62, 3.4, 5.3, [
        "Gain set v2: every closed-loop pole is in the left half plane; slowest pole \u22120.19 1/s.",
        "Least-damped pair: zeta 0.37 for roll and pitch, 0.66 to 0.67 for yaw and altitude.",
        "Lateral loop tolerates motor lag up to 4.4 times the assumed 40 ms; v2 survives lag x3 and inertia \u00b130%.",
        "The original gains (v1) were unstable at nominal. That defect was invisible in time-domain runs until the implemented code was linearised.",
        "North step of 0.25 m settles to 2 cm in 2.95 s with v2; v1 never settles.",
        dict(text="Stable for the assumed plant only.", color=AMBER, bold=True),
    ], size=9.6, after=5)
    s.text(CM, 6.15, 8.5, 0.8, "State-space: 16-state hover linearisation verified against 12 hand-derived entries (residual 0). Closed loop: 27 states, decoupled into four blocks (pitch/north, roll/east, altitude, yaw).", size=9, color=MUTED)

    # ------------------------------------------------------------ 32 proves / not + correlation
    s = std(deck, "07  Simulation and engineering analysis", "What the analysis supports, what it does not, and how we will correlate it", "sim",
            "Correlation plan from simulation_results_summary.md section 8. Acceptance criteria for model-to-measurement agreement are not defined and need project-lead approval (SW-005).")
    panel(s, CM, 1.3, 5.2, 2.55, "Supports (simulation only)", tcolor=GREEN)
    bullets(s, CM + 0.14, 1.6, 4.95, 2.2, ["Equations, signs and frames agree with hand calculations.", "The assumed closed loop is stable with margin to lag and inertia error.", "Controller structure and test workflow are ready for correlation."], size=9.6, after=4)
    panel(s, CM, 3.95, 5.2, 3.0, "Does not prove", tcolor=RED)
    bullets(s, CM + 0.14, 4.25, 4.95, 2.65, ["Anything about the real 1404 / 3S aircraft: hover command, current, margin, flight time.", "ESC and motor response, battery sag, thermal limits.", "Noise, vibration, filtering or estimator behaviour.", "PERF-001, 002 or 003 compliance: those are hardware tests.", "That custom PID is flight-ready (SW-002, SW-006)."], size=9.6, after=3)
    rows = [["Measure", "How", "Updates"],
            ["Thrust, current, rpm vs throttle", "Thrust stand, exact motor, prop and battery", "Propulsion table, hover command"],
            ["Motor and ESC step response", "Throttle step, restrained, high-rate logging", "Lag tau, slew limit"],
            ["Yaw torque ratio", "Torque-capable stand", "kQ"],
            ["Mass, CG, inertia", "Scale, balance, bifilar swing", "Mass, inertia"],
            ["Gyro noise and delay", "Blackbox, props off then restrained", "Sensor model, filters"],
            ["Attitude step response", "Small restrained step, vendor firmware", "Loop model, gains"],
            ["Axis and sign convention", "Props-off motor map test", "Mixer and roll sign"]]
    s.table(5.9, 1.3, [2.2, 2.85, 1.88], rows, size=8.8, pad=0.055, maxh=5.6)
    s.text(5.9, 5.0, 6.93, 1.9, [dict(text="Linked requirements: SW-004, SW-005, PERF-001 to PERF-006, MECH-006.", color=MUTED, after=5), dict(text="Provenance of the propulsion reference table is not recorded anywhere in the repository; record it before the table is cited.", color=AMBER)], size=9.5)

    # ------------------------------------------------------------ 33 manufacturing strategy
    s = std(deck, "08  Manufacturing and 3D printing strategy", "From concept geometry to printed parts: proposed strategy", "prop",
            "Print values are proposed starting points to be validated by coupon tests. They are not qualified settings and PLA is not claimed to be flight-qualified.")
    rows = [["Topic", "Proposed approach", "Note"],
            ["Printed parts", "FreeCAD master: 6 unique parts, 13 instances (2 plates, hatch, 4 arms, 4 cassettes, 2 skids). Blender layout: 18 solids, adds tray and struts. Prusa FDM, PLA (MECH-001)", "77 g solid upper bound (master); real mass from slicer. Layouts differ, slide {#layout}"],
            ["Purchased", "Motors, props, AIO, battery, strap, M2 and M3 hardware, heat-set inserts", "See BOM workbook"],
            ["Orientation", "Plates, hatch and tray flat on the bed. Arms flat with layer lines along the arm", "Thrust bending loads the weak layer interface: test edge-on arms or stiffer filament"],
            ["Walls and infill (start)", "0.2 mm layers, 3 to 4 perimeters, 30 to 40% infill", "Perimeters carry most stiffness on small parts"],
            ["Fits (start)", "M3 clearance 3.2 to 3.4 mm; M2 2.2 to 2.4 mm; press pockets +0.15 to 0.25 mm; all as FreeCAD parameters", "Measure on the first coupons"],
            ["Fasteners", "M3 structure, M2 motors and FC, nylon locknuts, heat-set inserts (unsourced)", "Lengths from the printed stack"],
            ["Assembly", "Sub-assemblies: arm + cassette + motor x4; plate stack; electronics; tray; skids", "Low torque in PLA; threadlock only on metal"],
            ["Required test prints", "Tolerance coupon; arm-clamp joint coupon; cassette with real motor; hatch with real AIO; tray with real battery", "Gate the frame release"]]
    s.table(CM, 1.3, [1.75, 6.1, 4.48], rows, size=9.2, pad=0.055, maxh=5.6)

    # ------------------------------------------------------------ 34 readiness of parts
    s = std(deck, "08  Manufacturing and 3D printing strategy", "Part readiness: nothing is release-ready; some prints can start now", "prop",
            "Readiness is judged against open items on slide {#geometry}. 'Fit-check print' means a non-flight print to measure tolerances.")
    rows = [["Part group", "Count", "Status", "Blocked by"],
            ["Tolerance and clamp-joint coupons", "2", cell("Can print now", GREEN), "Nothing: they exist to measure fits"],
            ["Skids and struts", "6", cell("Fit-check print", GREEN), "Strut-to-plate bolt pattern only"],
            ["Motor cassettes", "4", cell("Needs motor in hand", AMBER), "Real motor dimensions, prop retention"],
            ["Arms", "4", cell("Needs section check", AMBER), "Joint creep and bending analysis"],
            ["Plates", "2", cell("Needs hardware", AMBER), "AIO outline and hole diameter, arm fasteners"],
            ["Service hatch", "1", cell("Needs revision", RED), "Plan clearance to prop disc, AIO outline"],
            ["Battery tray", "1", cell("Needs battery in hand", AMBER), "Real pack size and lead exit"]]
    s.table(CM, 1.3, [2.9, 0.7, 1.9, 2.6], rows, size=9.5, pad=0.06)
    panel(s, 9.0, 1.3, 3.83, 5.65, "Assembly strategy (proposed)")
    bullets(s, 9.12, 1.62, 3.6, 5.3, [
        "1  Print and measure coupons; set clearances.",
        "2  Build four arm + cassette + motor units; check shaft run-out.",
        "3  Clamp arms between plates with M3; check squareness.",
        "4  Mount the AIO, solder power and motors, props off.",
        "5  Fit the battery tray and strap; weigh and find CG.",
        "6  Close the hatch; run props-off checks.",
        dict(text="Exploded view: slide {#exploded}.", color=MUTED),
    ], size=9.8, after=5)
    s.text(CM, 4.85, 8.3, 1.9, [dict(text="Not manufacturing-ready", bold=True, color=RED, size=11, after=3),
                                 dict(text="Preliminary CAD is not a release: no tolerances, fastener design or structural verification. A release needs a reconciled FreeCAD master, measured hardware, passing coupon tests and project-lead approval of the revision (MECH-007).", size=10, color=TXT)])

    # ------------------------------------------------------------ 35 budget
    s = std(deck, "09  Budget and procurement", "Budget: the delivered cost is likely to exceed $300", "mfr",
            "Prices: displayed retailer prices 2026-12-20 (volatile). Shipping: BETAFPV published ($5); others estimated from policies not fully visible. Tax not estimated. See the Budget and Shipping sheets in PP_Drone_PDR_BOM.xlsx.")
    mark(deck, s, "budget")
    s.image(os.path.join(DIA, "10_budget.png"), CM, 1.28, 8.3, 3.73, fit="contain")
    rows = [["Line", "USD"], ["Core flight and ground hardware", f"{bd['core']:.2f}"], ["Hardware, safety, consumables", f"{bd['must']:.2f}"],
            ["Shipping (estimate)", f"{bd['shipping']:.2f}"], [cell("Expected total", WHITE, True), cell(f"{bd['expected']:.2f}", WHITE, True)],
            ["Contingency 10%", f"{bd['contingency']:.2f}"], [cell("Planning total", WHITE, True), cell(f"{bd['planning']:.2f}", WHITE, True)],
            ["If radio and cells already owned", f"{bd['expected']-83.49:.2f}"], ["If motors revert to $15.99", f"{bd['expected']+7.68:.2f}"]]
    s.table(9.0, 1.3, [2.85, 0.98], rows, size=9.2, pad=0.055)
    panel(s, CM, 5.15, 12.33, 1.8, "Reading and options", tcolor=AMBER)
    bullets(s, CM + 0.14, 5.45, 12.0, 1.45, [
        "The BOM.md total of $255.88 excludes shipping and fits only if the $15 hardware allowance and free shipping both hold. An itemised list and realistic shipping give about $323.",
        "Options: confirm owned equipment (radio, charger, tools), consolidate vendors to reach free-shipping thresholds, drop the optional items, or accept a variance. Decision requested from the supervisor.",
    ], size=10, after=4)

    # ------------------------------------------------------------ 36 procurement
    s = std(deck, "09  Budget and procurement", "Procurement status: nothing bought; blockers per item", "mfr",
            "Procurement sheet of the BOM workbook carries the full list. Stock and price must be re-checked at order time.")
    block = {"Brushless motor": "Prop retention; no 3S data. Buy 4 and test one pair first.", "Propeller 4-pack": "Retention method unpublished.",
             "AIO flight controller": "Only the ICM42605/F405 variant is in stock; outline unpublished.", "Flight battery": "Balance plug type; measure the delivered pack.",
             "Balance charger": "US plug version and price unidentified.", "Transmitter": "Order the ELRS variant (headline price is the other model).",
             "Transmitter cells": "Must ship in the same order as the radio.", "Printed frame": "Filament user-supplied; no print started.",
             "M3 socket-head": "Lengths from the printed stack.", "Nylon nuts": "-", "Heat-set inserts": "No candidate found and priced.",
             "Battery strap": "Length against pack section.", "LiPo safe bag": "Fire resistance not stated in listing."}
    rows = [["Item", "Status", "Purchased", "Blocker or next step"]]
    for r in B.BOM:
        if not r[12] or r[1].startswith("USB") or r[1].startswith("PLA"):
            continue
        key = next((k for k in sorted(block, key=len, reverse=True) if r[1].startswith(k)), None)
        rows.append([r[1].replace(" (2 CW + 2 CCW)", ""), cell(r[10], status_color(r[10])), "No", block.get(key, "-")])
    s.table(CM, 1.3, [4.2, 1.3, 0.95, 5.88], rows, size=9, pad=0.055, maxh=5.6)
    s.text(CM, 6.55, W - 2 * CM, 0.4, "Proposed first order: 4 motors, 2 prop packs, AIO, battery, charger, LiPo bag and strap, about $175 before shipping.", size=10, color=CYAN, bold=True)

    # ------------------------------------------------------------ 37 risk map
    s = std(deck, "10  Risks, open items and tradeoffs", "Risk map: the top risks are structural, propulsion and model fidelity", "est",
            "Severity and likelihood are the author's judgement. Full register on the appendix slide and in PDR/supporting/assumptions.")
    s.image(os.path.join(DIA, "11_risk_heatmap.png"), CM, 1.28, 6.2, 5.1, fit="contain")
    panel(s, 7.0, 1.3, 5.83, 5.65, "Reading the map")
    bullets(s, 7.15, 1.62, 5.55, 5.3, [
        dict(text=[dict(text="R-02 model fidelity (score 20). ", bold=True, color=RED), "The simulation mass, inertia and propulsion are not the build's. Cheap to fix; must be fixed before any tuning claim."]),
        dict(text=[dict(text="R-01, R-03, R-09 (score 15). ", bold=True, color=RED), "Printed joints, prop retention and control stability on hardware are the severity-5 risks."]),
        dict(text=[dict(text="R-04, R-07, R-10, R-11, R-13, R-14, R-17 (score 12). ", bold=True, color=AMBER), "Thrust margin, vibration, wiring errors, print fits, budget, CAD consistency and motor-screw access."]),
        dict(text=[dict(text="R-06 battery safety ", bold=True, color=AMBER), "is low likelihood but severe: controls are procedural."]),
        dict(text="Most mitigations are inexpensive tests that precede the first flight; none needs flight to close.", color=MUTED),
    ], size=10, after=7)

    # ------------------------------------------------------------ 38 top risks
    s = std(deck, "10  Risks, open items and tradeoffs", "Top risks and how each will be addressed", "est",
            "Score = severity x likelihood. Gate = latest point by which the mitigation must be complete.")
    top = sorted(RISKS, key=lambda r: -r[2] * r[3])[:11]
    rows = [["ID", "Risk", "S", "L", "Score", "Mitigation", "Gate"]]
    for r in top:
        sc = r[2] * r[3]
        rows.append([r[0], r[1], str(r[2]), str(r[3]), cell(str(sc), WHITE, True, "#6b1f1f" if sc >= 15 else "#5c4a1d"), r[4], r[5]])
    s.table(CM, 1.3, [0.5, 4.2, 0.3, 0.3, 0.5, 4.9, 1.63], rows, size=8, pad=0.04, maxh=5.65)

    # ------------------------------------------------------------ 39 readiness
    s = std(deck, "11  Manufacturing readiness and next steps", "Readiness assessment by area", "open",
            "Statuses are this review's assessment against the open items listed; they are not approvals.")
    mark(deck, s, "readiness")
    rows = [["Area", "Assessment", "Status", "What is needed"],
            ["Components ready for procurement", "Motors, props, AIO, battery, charger, bag, strap: selected with known gaps", cell("Ready with conditions", AMBER), "Staged first order; measure parts on arrival"],
            ["Geometry ready for manufacturing", "None released. Coupons and skids can be printed as fit checks", cell("Not ready", RED), "Real hardware dimensions; reconciled FreeCAD master"],
            ["Designs requiring revision", "Hatch clearance, tray for the real pack, AIO mount, CAD reconciliation", cell("Revision needed", AMBER), "Detailed design pass"],
            ["Bench tests required", "Static thrust, current, temperature; prop retention; motor/ESC lag; weigh and CG", cell("Not started", RED), "Thrust stand; supervised, restrained"],
            ["Structural verification", "Coupons, hand calcs or FEA with defined loads, proof and impact tests (MECH-005)", cell("Not started", RED), "Load cases to be defined"],
            ["Electrical integration tests", "Continuity, polarity, props-off motor map, arm/disarm, failsafe (SYS-004, SYS-005)", cell("Not started", RED), "Hardware in hand; test procedure"],
            ["Flight-controller validation", "Vendor firmware baseline first; Simulink Phase 2 equivalence; custom control via offline replay, then HIL (SW-002)", cell("Not started", RED), "Hardware; separate readiness approval"],
            ["First-flight preparation", "Site, tether or cage, observer, checklist, test plan approvals", cell("Not started", RED), "Project-lead approval; TEST_PLAN"]]
    s.table(CM, 1.3, [2.5, 5.0, 1.65, 3.18], rows, size=9, pad=0.055, maxh=5.65)

    # ------------------------------------------------------------ 40 recommendation
    s = std(deck, "11  Manufacturing readiness and next steps", "Recommendation: ready to proceed with conditions", "mix",
            "The recommendation concerns procurement and fit-check prints only. No requirement, test or flight readiness is claimed as passed.")
    s.rect(CM, 1.3, 12.33, 0.85, fill="#10231f", line=GREEN, lw=1.5, r=0.06)
    s.text(CM + 0.2, 1.42, 11.9, 0.6, [dict(text=[dict(text="READY TO PROCEED WITH CONDITIONS", bold=True, color=GREEN, size=20)])], size=20)
    panel(s, CM, 2.3, 4.4, 4.65, "Why")
    bullets(s, CM + 0.14, 2.62, 4.15, 4.3, [
        "The concept is selected against stated mission priorities, and the controller architecture is modelled and tested in simulation.",
        "The remaining risks are closed by inexpensive bench tests and a reconciled CAD, not by redesign.",
        "Not ready for manufacturing release or flight: key hardware interfaces, thrust margin and structure are unverified, and the simulation does not yet represent the build.",
    ], size=10, after=7)
    panel(s, 5.05, 2.3, 4.0, 4.65, "Conditions", tcolor=AMBER)
    bullets(s, 5.19, 2.62, 3.75, 4.3, [
        "C1  Budget decision (slide {#budget}).",
        "C2  Measure AIO, battery and prop retention on arrival; update CAD before any frame print.",
        "C3  Thrust, current and temperature test on the exact pair; margin criteria defined (PERF-006).",
        "C4  Re-baseline the simulation to real mass, inertia and propulsion data.",
        "C5  Structural coupon and joint tests before any flight.",
        "C6  First flight on vendor firmware; custom control only through the SW-002 stages and a separate approval.",
    ], size=9.6, after=5)
    panel(s, 9.2, 2.3, 3.63, 4.65, "Approval requested", tcolor=GREEN, line=GREEN)
    bullets(s, 9.34, 2.62, 3.4, 4.3, [
        dict(text=[dict(text="1  ", bold=True), "Concept B as baseline (DD-015)."]),
        dict(text=[dict(text="2  ", bold=True), "Stage-1 purchase, about $175 before shipping."]),
        dict(text=[dict(text="3  ", bold=True), "Coupon and fit-check prints."]),
        dict(text="Return for a Critical Design Review with bench data, a reconciled CAD master and a re-baselined simulation.", color=CYAN, after=0),
    ], size=10, after=7)

    if 'appendix_first' in hooks:
        hooks['appendix_first'](deck)
    # ================================================================ appendix
    # ------------------------------------------------------------ A1 sources
    s = std(deck, "Appendix A1", "Source register (component research, accessed 2026-12-20)", "mfr",
            "Full URLs: PDR/supporting/sources/source_register.md. Prices and stock change; re-verify before ordering.")
    src = []
    for line in open(os.path.join(PDR, "supporting", "sources", "source_register.md")).read().splitlines():
        if line.startswith("| S"):
            p = [x.strip() for x in line.strip("|").split("|")]
            src.append((p[0], p[1][:78], p[2]))
    half = (len(src) + 1) // 2
    for k, part in enumerate((src[:half], src[half:])):
        rows = [["#", "Title", "Publisher"]] + [list(x) for x in part]
        s.table(CM + k * 6.2, 1.3, [0.45, 4.35, 1.33], rows, size=7, pad=0.035, maxh=5.7)

    # ------------------------------------------------------------ A2 assumptions
    s = std(deck, "Appendix A2", "Assumptions and unresolved questions", "open",
            "Also recorded in PDR/supporting/assumptions/.")
    rows = [["ID", "Assumption or question", "Basis", "Effect if wrong"],
            ["AS-01", "Printed frame mass is 25 to 60% of the solid 75 g bound", "Assumed infill", "Mass, CG, thrust margin"],
            ["AS-02", "Motors, props, AIO and battery are placeholder envelopes from BOM.md", "Candidate data", "Fit, clearances, CAD"],
            ["AS-03", "Hover efficiency 0.22 to 0.45 and avionics 1.5 W", "Judgement", "Endurance estimate only"],
            ["AS-04", "Thrust scales with voltage squared and prop diameter to the fourth power, from one published point", "Similarity scaling", "T/W estimate: large error possible"],
            ["AS-05", "Shipping: only BETAFPV is published; others estimated", "Policies not visible", "Budget"],
            ["AS-06", "Radio, tools and filament ownership not recorded; filament assumed supplied", "BOM.md", "Budget"],
            ["Q-01", "How is a 1.5 mm bore prop retained on the XING2 shaft?", "Unpublished", "Prop loss"],
            ["Q-02", "AIO outline, hole diameter, motor pad labels and numbering?", "Unpublished", "CAD, wiring"],
            ["Q-03", "What is the 'small disturbance' for PERF-003, and the correlation criteria for SW-005?", "Lead decision", "Acceptance"],
            ["Q-04", "Provenance of the 1606 4S propulsion table?", "Not recorded", "Citation of sim"],
            ["Q-05", "Does the roll-sign convention match the flight controller axes?", "Not checked", "Control sign errors"]]
    s.table(CM, 1.3, [0.7, 6.4, 2.2, 3.03], rows, size=9, pad=0.055, maxh=5.65)

    # ------------------------------------------------------------ A3 full risk register
    s = std(deck, "Appendix A3", "Full risk register", "est", "Severity and likelihood are judgement. Owner: project lead unless a gate says otherwise.")
    rows = [["ID", "Risk", "S", "L", "Mitigation", "Gate"]]
    for r in RISKS:
        rows.append([r[0], r[1], str(r[2]), str(r[3]), r[4], r[5]])
    s.table(CM, 1.3, [0.5, 4.6, 0.3, 0.3, 5.2, 1.43], rows, size=7, pad=0.03, maxh=5.7)

    # ------------------------------------------------------------ A4 more sim figures
    s = std(deck, "Appendix A4", "Gain-set comparison and propulsion reference data", "sim",
            "Left: re-run of compare_full_controllers gain sets. Right: Simulation/MATLAB/data/propulsion_reference_4s.csv, a 1606 3900KV 4S table; NOT the candidate motor.")
    s.image(os.path.join(SIM, "sim_gain_sets_comparison.png"), CM, 1.3, 6.1, 3.43, fit="contain")
    s.image(os.path.join(SIM, "sim_propulsion_map.png"), 6.73, 1.3, 6.1, 3.43, fit="contain")
    s.text(CM, 4.9, W - 2 * CM, 1.6, [dict(text="Gain set v1 is unstable; v2 (baseline) is stable and survives motor-lag x3 and inertia \u00b130%; the aggressive set loses stability at lag x3.", after=6),
                                       dict(text="The propulsion map documents what the simulation uses. The candidate 1404 3000KV on 3S has no published equivalent.", color=AMBER)], size=10.5)

    # ------------------------------------------------------------ A5 concept overview
    s = std(deck, "Appendix A5", "All four concepts: contact-sheet overview", "concept",
            "Source: Mechanical/renders/overview_four_concepts.jpg; per-concept renders and contact sheets are in Mechanical/renders/. All concept geometry; hardware dimensions are placeholders.")
    s.image(os.path.join(MECH, "renders", "overview_four_concepts.jpg"), CM, 1.25, 12.33, 5.7, fit="contain")
    return deck
