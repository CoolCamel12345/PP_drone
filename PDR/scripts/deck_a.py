"""Slides 1-20: title, executive summary, audit, architecture, mechanical."""
import json, os
from deck_common import *


def build(deck):
    # ------------------------------------------------------------ 1 title
    s = deck.slide()
    s.notes = "Preliminary Design Review package v0.1. Everything here is preliminary: simulation-only results, concept geometry and unpurchased candidate hardware. No flight approval is requested."
    s.image(os.path.join(REN, "B", "hero.png"), 6.3, 0, W - 6.3, H, fit="cover", crop=(0, 34, 1920, 1080), align="r")
    s.rect(0, 0, 6.6, H, fill=BG)
    s.rect(6.3, 0, 0.5, H, fill=None)
    s.text(0.6, 0.6, 5.6, 0.25, "PRELIMINARY DESIGN REVIEW", size=11, color=CYAN, bold=True)
    s.text(0.6, 1.5, 5.8, 1.2, "PP DRONE", size=54, color=WHITE, bold=True)
    s.text(0.6, 2.65, 5.6, 1.0, "3-inch educational quadcopter\nConcept B modular airframe, 3S, ELRS, cascaded-PID control", size=15, color=TXT)
    s.line(0.6, 3.85, 2.6, 3.85, CYAN, 2)
    s.text(0.6, 4.05, 5.5, 1.6, [dict(text="Review package v0.1  |  2026-12-20", after=4), dict(text="Project lead: Warren Schindler", after=4),
                                  dict(text="Repository branch: codex/airframe-design", color=MUTED)], size=11.5, color=TXT)
    x = 0.6
    for lab, col in (("EDUCATIONAL PROTOTYPE", CYAN), ("NOT AIRWORTHY", AMBER), ("NO FLIGHT APPROVAL REQUESTED", AMBER)):
        x += s.chip(x, 6.55, lab, col) + 0.1
    s.text(0.6, 6.95, 5.6, 0.3, "Hero image: Concept B concept geometry. Hardware dimensions are placeholders.", size=8, color=MUTED)

    # ------------------------------------------------------------ 2 executive summary
    s = std(deck, "01  Executive summary and mission", "A first quadcopter, built to learn from: where the design stands", "mix",
            "Mission paraphrased from MISSION.md. Requirement IDs from REQUIREMENTS.md. Status statements are drawn from the repository audit on slide {#audit}.")
    panel(s, CM, 1.3, 6.15, 3.55, "Mission and objectives")
    bullets(s, CM + 0.15, 1.6, 5.85, 3.2, [
        dict(text=[dict(text="Mission: ", bold=True, color=WHITE), "design, build and fly a first quadcopter that hovers stably under remote pilot control, as an end-to-end exercise in rapid prototyping, additive manufacturing, electric propulsion, flight dynamics and PID control. It becomes the baseline for later multirotor and eVTOL work."]),
        dict(text=[dict(text="Environment: ", bold=True, color=WHITE), "indoor, low-disturbance, one pilot in visual line of sight, open propellers (SYS-006, MECH-009)."]),
        dict(text=[dict(text="Hover target: ", bold=True, color=WHITE), "1.0 m for 30 s on one battery; altitude within \u00b10.25 m, roll/pitch within \u00b15\u00b0, drift within 1 m (PERF-001, PERF-002)."]),
        dict(text=[dict(text="Constraints: ", bold=True, color=WHITE), "$300 target (CST-001), 1 to 3 months (SCH-001), off-the-shelf electronics, printed PLA frame, custom PID developed in MATLAB/Simulink with vendor firmware for first flight (SW-002)."]),
    ], size=10.5, after=5)
    panel(s, 6.85, 1.3, 5.98, 3.55, "Status at a glance")
    rows = [["Area", "State"],
            ["Requirements, plan", cell("Approved baseline; DD-015 proposed", GREEN)],
            ["Simulation (MATLAB)", cell("Internally verified; not validated", AMBER)],
            ["Simulink controller", cell("Architecture only; logic not built", AMBER)],
            ["Airframe", cell("4 concepts; Concept B proposed", AMBER)],
            ["Components", cell("Selected; key data unverified", AMBER)],
            ["Electrical", cell("Logical map; pads partly unpublished", AMBER)],
            ["Manufacturing, procurement, test", cell("Not started; nothing bought or printed", RED)]]
    s.table(6.95, 1.62, [2.15, 3.68], rows, size=9.5, pad=0.05)
    panel(s, CM, 5.0, W - 2 * CM, 1.95, "What we are asking today", fill="#10231f", line=GREEN, tcolor=GREEN)
    s.text(CM + 0.15, 5.32, W - 2 * CM - 0.3, 1.6, [
        dict(text=[dict(text="Proceed with conditions.", bold=True, color=GREEN, size=14)], after=4),
        dict(text="1  Adopt Concept B as the baseline airframe for detailed design (DD-015).", after=2),
        dict(text="2  Release a staged first purchase of bench-characterisation hardware, within the budget decision on slide {#budget}.", after=2),
        dict(text="3  Authorise non-flight fit-check prints of the airframe parts.", after=4),
        dict(text="Not requested: flight, custom-control flight, or release of a final printed frame.", color=AMBER)], size=11)

    # ------------------------------------------------------------ 3 where we are
    s = std(deck, "01  Executive summary and mission", "Development status and the decisions needed", "mix",
            "Phase names follow PLAN.md loosely. This review sits at the end of preliminary design.")
    steps = [("Concept", "done", GREEN), ("Simulation", "internal only", GREEN), ("Preliminary design", "this review", CYAN),
             ("Detailed design", "next", MUTED), ("Procurement + bench", "gated", MUTED), ("Build + ground test", "gated", MUTED), ("Flight", "not requested", RED)]
    x = CM; wd = 1.72
    for i, (a, b, c) in enumerate(steps):
        s.rect(x, 1.35, wd, 0.9, fill=PANEL if c != CYAN else "#0f2a30", line=c, lw=1.5, r=0.05)
        s.text(x + 0.1, 1.45, wd - 0.2, 0.3, a, size=11, bold=True, color=WHITE)
        s.text(x + 0.1, 1.85, wd - 0.2, 0.3, b.upper(), size=8.5, bold=True, color=c)
        x += wd + 0.05
    panel(s, CM, 2.5, 6.05, 4.45, "Approvals requested (proposed)")
    bullets(s, CM + 0.15, 2.82, 5.75, 4.1, [
        dict(text=[dict(text="A. Concept B as baseline. ", bold=True, color=WHITE), "Highest judged fit to the mission: flat printable parts, replaceable arms, hatch access to the flight controller. Judgement only; no structural analysis yet."]),
        dict(text=[dict(text="B. Staged purchase. ", bold=True, color=WHITE), "Motors, props, AIO flight controller and battery first, to characterise the exact propulsion pair. Radio, charger and consumables as the budget decision allows."]),
        dict(text=[dict(text="C. Fit-check prints. ", bold=True, color=WHITE), "Test coupons and non-flight parts to measure fits and tolerances. Not a frame release."]),
        dict(text=[dict(text="D. Re-baseline the simulation ", bold=True, color=WHITE), "to the real mass, inertia and propulsion data before any tuning claim."]),
    ], size=10.5, after=7)
    panel(s, 6.75, 2.5, 6.08, 2.1, "Decisions needed from the supervisor", tcolor=AMBER)
    bullets(s, 6.9, 2.82, 5.8, 1.75, [
        "Budget: expected delivered cost is about $323 against the $300 target. Accept, trim scope, or confirm owned equipment?",
        "Test site, safety observer and tether or cage arrangement for the first powered tests.",
        "Acceptance definition for the PERF-003 'small disturbance' (still open).",
    ], size=10, after=4)
    panel(s, 6.75, 4.75, 6.08, 2.2, "Not requested", tcolor=RED)
    bullets(s, 6.9, 5.07, 5.8, 1.85, [
        "Any flight, including tethered, until the staged gates on slide {#readiness} are met.",
        "Flight of custom control code (SW-002, SW-006): first flight uses vendor-supported firmware.",
        "Release of the printed frame for production or any claim of structural adequacy.",
    ], size=10, after=4)

    # ------------------------------------------------------------ 4 audit
    s = std(deck, "01  Executive summary and mission", "Project audit: what exists, and how far it can be trusted", "ver",
            "Audit performed 2026-12-20 by inspecting repository files and re-running tests, not only reading summaries. Test counts re-run by the simulation analysis agent in a scratch copy: 24/24 unit, 55/55 scenario checks, 44/44 pilot checks.")
    mark(deck, s, "audit")
    rows = [["Area", "Deliverables inspected", "Evidence level", "Caveat"],
            ["Requirements and plan", "MISSION, REQUIREMENTS (SYS, PERF, MECH, ELEC, SW, CST, SCH), TEST_PLAN, DESIGN_DECISIONS to DD-015", cell("VERIFIED: lead-approved baseline", GREEN), "DD-015 (Concept B) is proposed, not approved"],
            ["MATLAB 6-DOF simulation", "Plant, propulsion table, cascaded PID, 7 scenarios, interactive simulator; 24/24 tests, 55/55 scenario and 44/44 pilot checks re-run", cell("VERIFIED internally", GREEN), "Assumed plant; 350 g and a 4S/1606 table; no hardware validation"],
            ["Linear analysis", "16-state hover model, closed-loop poles, four gain sets, robustness", cell("VERIFIED internally", GREEN), "Same assumed plant; original gains were unstable"],
            ["Simulink controller", "Architecture of 8 subsystems, bus interfaces, System Composer schematic; models compile", cell("PRELIMINARY", AMBER), "No control logic built yet; Phase 2 not started"],
            ["Airframe concepts", "4 concepts in Blender and parametric FreeCAD; STEP, STL, 20 renders; geometry checks pass", cell("PRELIMINARY", AMBER), "No structural analysis; placeholder hardware dims; two layouts differ"],
            ["Components and BOM", "7 baseline lines researched against manufacturer pages with sources", cell("PROPOSED", AMBER), "Nothing purchased; prop retention, thrust on 3S, AIO outline unverified"],
            ["Electrical", "Logical wiring map and KiCad pin map; published pad labels only", cell("PRELIMINARY", AMBER), "Not an ERC-checked netlist; motor pad labels unpublished"],
            ["Manufacturing and test", "None printed; no bench or flight data exists", cell("NOT STARTED", RED), "All performance numbers are simulation or screening estimates"]]
    s.table(CM, 1.3, [2.05, 5.0, 2.15, 3.13], rows, size=9.5, pad=0.06, maxh=5.6)

    # ------------------------------------------------------------ 5-9 architecture
    diagram_slide(deck, "02  System architecture", "System architecture: five subsystems and a ground segment",
                  os.path.join(DIA, "01_system_architecture.png"),
                  ["Energy feeds the avionics board; the board drives four motors over three-phase leads.",
                   "The only wireless link is the 2.4 GHz ELRS command path.",
                   "The printed airframe carries every component; mechanical load paths run into the structure.",
                   "Charger and configuration PC stay on the ground. The battery is removed to charge.",
                   "Amber chips mark propulsion performance as unverified."], "mfr",
                  "Source: ARCHITECTURE.md section 3-4, BOM.md, component research (PDR/supporting/research).")
    diagram_slide(deck, "02  System architecture", "Functional block diagram: command path, actuation and feedback",
                  os.path.join(DIA, "02_functional_block.png"),
                  ["Pilot sticks become receiver data, then setpoints, control law and a four-channel mix inside the F405.",
                   "The ESC turns digital commands into three-phase drive.",
                   "Props produce thrust and torque; the airframe responds as a 6-DOF rigid body.",
                   "The IMU closes the loop; the estimator runs in firmware for the baseline."], "mfr",
                  "Logical diagram per ARCHITECTURE.md; board-internal routing is not discrete wiring.")
    diagram_slide(deck, "02  System architecture", "Flight-control architecture: eight subsystems, inner loops first",
                  os.path.join(DIA, "03_flight_control_architecture.png"),
                  ["Cascade: attitude P produces rate setpoints; rate PID produces effort; the mixer produces four motor commands.",
                   "Anti-windup uses the mixer saturation flag through a one-step delay.",
                   "Green blocks run in MATLAB and pass simulation tests. None of them is built in Simulink yet.",
                   "Hardware swap points are SensorBus and MotorCmd."], "sim",
                  "Source: reports/FLIGHT_CONTROLLER_ARCHITECTURE.md (DD-013 approved by the project lead).")
    diagram_slide(deck, "02  System architecture", "Power distribution architecture", os.path.join(DIA, "04_power_distribution.png"),
                  ["Pack voltage is 9.0 to 12.6 V; the AIO states '2-3S' without a numeric maximum.",
                   "ESC rating 20 A continuous and 25 A peak; the per-channel basis is not stated.",
                   "The board BEC supplies 5 V logic; it derates with temperature.",
                   "No inline fuse is specified yet (risk R-06).",
                   "Hover current of 1.6 to 4.6 A is a screening estimate, not a measurement."], "mfr",
                  "Source: BETAFPV product page (S1, S2), RDQ battery listing (S11), SkyRC (S16). Hover current from calc_propulsion.py.")
    diagram_slide(deck, "02  System architecture", "Sensor and communication architecture", os.path.join(DIA, "05_sensors_comms.png"),
                  ["IMU, barometer, voltage/current sensing, receiver and ESC all sit on one board.",
                   "The receiver reaches the F405 over UART3 using CRSF serial.",
                   "USB is for configuration and blackbox download, props off.",
                   "Sensor noise, bias and delay are unmeasured; the simulation assumes ideal sensors."], "mfr",
                  "Source: BETAFPV page (S1). Chips mark manufacturer claims, not measurements.")

    # ------------------------------------------------------------ 10 interface register
    s = std(deck, "02  System architecture", "Interfaces between major subsystems", "mfr",
            "Interface status vocabulary: published = on a manufacturer page; claim = manufacturer statement; open = no source found.")
    rows = [["Interface", "From to", "Medium and protocol", "Levels and loads", "Status"],
            ["I-01 Power", "Battery to AIO", "XT30 cord to two power pads", "9.0-12.6 V; hover 1.6-4.6 A (screening)", cell("Selected; polarity to verify", AMBER)],
            ["I-02 Drive", "AIO ESC to motors", "3 phase wires per motor, soldered", "Pack voltage PWM; ESC 20 A cont. / 25 A pk", cell("Pad labels unpublished", RED)],
            ["I-03 Motor commands", "FC to ESC", "Internal DShot300/600", "Board internal", cell("Claim", AMBER)],
            ["I-04 Inertial data", "IMU to FC", "Internal SPI", "Board internal", cell("Claim", AMBER)],
            ["I-05 Command data", "Receiver to FC", "Internal UART3, CRSF", "5 V logic supply", cell("Claim", AMBER)],
            ["I-06 Radio link", "Transmitter to receiver", "2.4 GHz ELRS", "License-free band; FCC variant", cell("Selected; firmware check", AMBER)],
            ["I-07 Configuration", "PC to FC", "USB-C to SH1.0 4-pin adapter", "5 V USB", cell("Pin order unpublished", RED)],
            ["I-08 Charging", "Charger to battery", "Balance port, 3S 1.6 A", "About 2.5C on 650 mAh", cell("Connector type unverified", RED)],
            ["I-09 Avionics mount", "AIO to frame", "4 x M2 on 26 x 26 mm pattern", "Hole diameter and outline unpublished", cell("Open", RED)],
            ["I-10 Motor mount", "Motor to cassette", "4 x M2 on 9 x 9 mm pattern", "Matches published pattern", cell("Published", GREEN)],
            ["I-11 Prop mount", "Prop to motor shaft", "1.5 mm bore on 1.5 mm shaft", "Retention method unpublished", cell("Open", RED)]]
    s.table(CM, 1.3, [1.9, 2.2, 3.1, 3.2, 1.93], rows, size=9.5, pad=0.055, maxh=5.6)

    # ------------------------------------------------------------ 11 concept lineup
    s = std(deck, "03  Mechanical design and geometry selection", "Four airframe concepts were developed; B is the proposed baseline", "concept",
            "Concepts built in Blender (visual) and FreeCAD (parametric). Numbers are from Mechanical/comparison/ENGINEERING_COMPARISON.md. Printed mass is a 100%-infill upper bound.")
    s.image(os.path.join(REN, "concepts_lineup.png"), CM, 1.25, W - 2 * CM, 2.9, fit="cover", crop=(80, 400, 1860, 790))
    cards = [("A  Compact Tactical", "Faceted shell, integral swept arms, rear battery pod, stilt feet.", "Strongest identity. A damaged arm scraps the deck.", "88 g solid bound  |  gap 14.0 mm", AMBER),
             ("B  Modular Industrial", "Two plates clamp four replaceable arms; bolt-on motor cassettes; top hatch; strapped battery tray; skids.", "Best fit to mission. Most parts and fasteners.", "75 g solid bound  |  gap 16.8 mm", GREEN),
             ("C  Aerospace Minimalist", "Skeletal 4 mm plate, stretched X, transverse battery cradle.", "Lightest. Stiffness and 9.5 mm prop gap are the risks.", "44 g solid bound  |  gap 9.5 mm", AMBER),
             ("D  Protective Robust", "Armoured hull, roll arches, prop-guard hoops, tall legs.", "Most protective. About twice the printed mass.", "163 g solid bound  |  gap 22.5 mm", RED)]
    x = CM; cw = (W - 2 * CM - 0.3) / 4
    for t, d, v, m, c in cards:
        panel(s, x, 4.3, cw, 2.65, line=c)
        s.text(x + 0.12, 4.4, cw - 0.24, 0.3, t, size=12, bold=True, color=WHITE)
        s.text(x + 0.12, 4.78, cw - 0.24, 1.0, d, size=9.5, color=TXT)
        s.text(x + 0.12, 5.72, cw - 0.24, 0.6, v, size=9.5, color=c, bold=True)
        s.text(x + 0.12, 6.5, cw - 0.24, 0.3, m, size=8.5, color=MUTED)
        x += cw + 0.1

    # ------------------------------------------------------------ 12 trade study
    s = std(deck, "03  Mechanical design and geometry selection", "Trade study: Concept B scores highest on the mission's own priorities", "concept",
            "Scores are engineering judgement from geometry (1 poor, 5 best), unweighted. They are not analysis results. Source: ENGINEERING_COMPARISON.md section 2.")
    heat = {5: "#1d5c42", 4: "#24543f", 3: "#5c4a1d", 2: "#6b3a1d", 1: "#6b1f1f"}
    crit = [("Structural simplicity", 3, 2, 4, 2), ("Mass potential", 3, 4, 5, 1), ("Stiffness potential", 4, 3, 2, 4), ("Printability", 3, 5, 4, 3),
            ("Ease of assembly", 3, 3, 4, 2), ("Electronics accessibility", 3, 5, 2, 3), ("Maintainability", 2, 5, 3, 3),
            ("Manufacturing simplicity", 3, 4, 4, 2), ("Aesthetic quality", 5, 4, 3, 4)]
    rows = [["Criterion", "A", "B", "C", "D"]]
    for c in crit:
        rows.append([c[0]] + [cell(str(v), WHITE, True, heat[v]) for v in c[1:]])
    rows.append([cell("Total (max 45)", WHITE, True)] + [cell(str(t), WHITE, True, PANEL2) for t in (29, 35, 31, 24)])
    s.table(CM, 1.3, [2.6, 0.8, 0.8, 0.8, 0.8], rows, size=11, pad=0.07, zebra=False)
    panel(s, 6.6, 1.3, 6.23, 5.6, "Why B, and what would change the answer")
    bullets(s, 6.75, 1.62, 5.95, 5.2, [
        dict(text=[dict(text="Repairability first. ", bold=True, color=WHITE), "MECH-002 and MECH-008 put modular, repairable parts above minimum size. Only B localises crash damage to one arm or cassette."]),
        dict(text=[dict(text="Buildable on a Prusa in PLA. ", bold=True, color=WHITE), "Almost every part is flat and needs no supports (MECH-001)."]),
        dict(text=[dict(text="Access. ", bold=True, color=WHITE), "A top hatch reaches the flight controller stack without opening shells (MECH-003)."]),
        dict(text=[dict(text="Costs of choosing B. ", bold=True, color=AMBER), "Most parts and fasteners, so assembly time is longer; bolted arm joints add compliance; it is the tallest concept."]),
        dict(text=[dict(text="Would change the answer: ", bold=True, color=AMBER), "structural coupon tests showing the clamp creeps (favours A's integral arms), or a hard mass limit from the thrust test (favours C)."]),
        dict(text=[dict(text="Limits of this study: ", bold=True, color=RED), "unweighted judgement, no structural, aerodynamic or thermal analysis, placeholder hardware dimensions."]),
    ], size=10.5, after=6)

    # ------------------------------------------------------------ 13 concept B overview
    s = std(deck, "03  Mechanical design and geometry selection", "Concept B: modular two-plate chassis with replaceable arms", "concept",
            "Parameters from the Blender concept B model (PDR/renders/B/dim_meta.json, Mechanical/comparison/metrics_concept_B.json) and CONCEPT_SPEC.md. Hardware dimensions are placeholders from BOM.md.")
    s.chip(6.7, 0.25, "EARLIER BLENDER LAYOUT (SUPERSEDED)", AMBER)
    s.image(os.path.join(REN, "B", "hero_annotated.png"), CM, 1.28, 7.6, 4.2, fit="contain", crop=(0, 34, 1920, 1080))
    rows = [["Parameter", "Value (concept geometry)"],
            ["Layout", "X quad, 4 motors, 132 mm diagonal (\u00b146.7 mm)"],
            ["Plates", "2 x 3 mm PLA, 6 mm gap clamps the arms"],
            ["Arms", "4 replaceable, 12 x 6 mm, 2 x M3 clamp each"],
            ["Motors", "Bolt-on cassettes, 9 x 9 mm M2 pattern"],
            ["Battery", "Underslung strapped tray, 64 x 28 x 20 mm pack"],
            ["Flight controller", "26 x 26 mm stack under a top service hatch"],
            ["Landing", "Bolt-on skid pair, 4 struts"],
            ["Envelope", "170 x 170 x 71 mm with props"],
            ["Prop gap, vertical clearance", "16.8 mm, 17.5 mm (targets 8, 3)"],
            ["Printed mass", "75 g solid bound; assumed 19-45 g real"]]
    s.table(8.3, 1.3, [1.75, 2.78], rows, size=9, pad=0.05)
    panel(s, CM, 5.62, 7.6, 1.35, "Design intent")
    s.text(CM + 0.15, 5.92, 7.3, 1.0, "Replaceable arms and bolt-on cassettes localise crash damage; the underslung battery keeps mass low and central; the hatch keeps the flight controller reachable. All of this is concept intent: none of it is structurally analysed, and printing has not started.", size=10, color=TXT)
    s.chip(8.3, 6.62, "HARDWARE DIMS ARE PLACEHOLDERS", AMBER)

    # ------------------------------------------------------------ 14 exploded
    s = std(deck, "03  Mechanical design and geometry selection", "Exploded assembly with component identification", "concept",
            "Exploded offsets are presentation offsets, not an assembly sequence. Legend source: PDR/renders/B/legend.json.")
    s.chip(6.7, 0.25, "EARLIER BLENDER LAYOUT (SUPERSEDED)", AMBER)
    mark(deck, s, "exploded")
    s.image(os.path.join(REN, "B", "exploded_annotated.png"), CM, 1.25, 8.75, 5.7, fit="contain", crop=(0, 34, 1920, 1080))
    leg = json.load(open(os.path.join(REN, "B", "legend.json")))
    rows = [["#", "Part", "Source"]]
    for d in leg:
        mp = d["material_process"]
        src = "Purchased" if mp.startswith("Purchased") else ("Generic hardware" if ("M3" in mp or "strap" in mp.lower()) and "PLA" not in mp else "Printed PLA")
        if d["label"] == "Skid": src = "Printed / rod, TBD"
        rows.append([str(d["number"]), d["label"], src])
    s.table(9.4, 1.3, [0.35, 1.7, 1.38], rows, size=8.5, pad=0.04)
    s.text(9.4, 6.4, 3.43, 0.6, "Motors, props, FC stack and battery are placeholder envelopes from BOM.md. 8 of the 15 items are printed or generic parts.", size=8.5, color=MUTED)

    # ------------------------------------------------------------ 15 close-ups
    s = std(deck, "03  Mechanical design and geometry selection", "Key mechanical interfaces", "concept",
            "Close-ups render the concept B Blender model. They show intent, not tolerance-checked fits.")
    cells = [("detail_motor_cassette.png", "Motor cassette and prop", "Bolt-on cassette on the 9 x 9 mm M2 pattern replaces a motor mount without touching the arm. Prop retention on the 1.5 mm shaft is UNVERIFIED."),
             ("detail_hatch_fc.png", "Service hatch over the FC stack", "Hatch with vents and four captive M3 sits over the 26 x 26 mm stack. FreeCAD layout leaves only 3.75 mm plan clearance to the prop disc."),
             ("detail_battery_skid.png", "Battery tray, strap and skid", "Underslung tray with strap slots for the 64 x 28 x 20 mm pack; skids and struts bolt to the bottom plate."),
             ("detail_arm_clamp.png", "Arm clamp between plates", "Arm clamped by 2 x M3 at radii 27 and 33 mm, clear of the hatch footprint. Joint creep and PLA crush are unverified.")]
    for i, (f, t, d) in enumerate(cells):
        cx = CM + (i % 2) * 6.2; cy = 1.3 + (i // 2) * 2.85
        s.image(os.path.join(REN, "B", f), cx, cy, 4.2, 2.36, fit="cover", crop=(0, 34, 1920, 1080))
        s.text(cx + 4.3, cy, 1.8, 0.45, t, size=10.5, bold=True, color=WHITE)
        s.text(cx + 4.3, cy + 0.5, 1.8, 2.3, d, size=8.5, color=MUTED)

    # ------------------------------------------------------------ 16 dimensions
    s = std(deck, "03  Mechanical design and geometry selection", "Dimensioned views: only dimensions that are exact in the geometry", "concept",
            "Dimension lines were generated from the Blender camera projection (PDR/renders/B/dim_meta.json). Span includes the placeholder prop mesh (76.66 mm swept disc).")
    s.chip(6.7, 0.25, "EARLIER BLENDER LAYOUT (SUPERSEDED)", AMBER)
    s.image(os.path.join(REN, "B", "dim_top.png"), CM, 1.25, 6.1, 3.43, fit="contain")
    s.image(os.path.join(REN, "B", "dim_side.png"), 6.73, 1.25, 6.1, 3.43, fit="contain")
    rows = [["Dimension", "Value", "Basis", "Dimension", "Value", "Basis"],
            ["Motor-to-motor diagonal", "132.0 mm", "Model", "Plate thickness", "3.0 mm x 2", "Assumed"],
            ["Prop swept disc", "76.7 mm", "Placeholder prop (nominal 76.5)", "Arm gap between plates", "6.0 mm", "Model"],
            ["Overall span, X and Y", "170.0 mm", "Motor offset + tip radius", "Overall height", "70.9 mm", "Model"]]
    s.table(CM, 4.85, [2.1, 1.0, 2.25, 2.1, 1.1, 1.78], rows, size=9, pad=0.05)
    s.text(CM, 6.35, W - 2 * CM, 0.6, "Not a released drawing. Hardware envelopes are candidates from BOM.md; fastener lengths, tolerances and the AIO outline are open. Blender and FreeCAD layouts differ in detail (slide {#cad}).", size=9.5, color=AMBER)

    # ------------------------------------------------------------ 17 CG / mass
    cg = json.load(open(os.path.join(PDR, "supporting", "calculations", "cg_inertia_concept_B.json")))
    s = std(deck, "03  Mechanical design and geometry selection", "Centre of gravity, mass and inertia: preliminary estimate", "est",
            "Method: exact mesh volume and second moments for printed parts, point masses for placeholder hardware (PDR/supporting/calculations/cg_inertia_concept_B.md). Effective-fill factors are assumptions; no slicer data.")
    s.chip(6.7, 0.25, "EARLIER BLENDER LAYOUT (SUPERSEDED)", AMBER)
    s.image(os.path.join(REN, "B", "component_id.png"), CM, 1.25, 7.3, 4.1, fit="contain", crop=(0, 34, 1920, 1080))
    rows = [["Scenario", "Total mass", "CG x, z [mm]", "Ixx / Iyy / Izz [g mm\u00b2]"],
            ["25% effective fill", "142.5 g", "-0.5, -3.5", "137k / 139k / 204k"],
            ["40% effective fill", "153.8 g", "-0.4, -3.8", "147k / 150k / 219k"],
            ["100% solid (bound)", "198.9 g", "-0.1, -4.6", "185k / 194k / 279k"]]
    s.table(CM, 5.5, [1.95, 1.2, 1.55, 2.6], rows, size=9, pad=0.05)
    panel(s, 8.0, 1.3, 4.83, 5.65, "What the estimate says")
    bullets(s, 8.15, 1.62, 4.55, 5.2, [
        "CG sits within 1 mm of the centre in plan and about 4 mm below the plate mid-plane (origin).",
        "The rotor plane is about 31 mm above the CG, because the pack hangs below the plates. This couples lateral acceleration into attitude and the simulation ignores it (risk R-16).",
        "Inertia about the CG is 0.00014 to 0.00019 kg\u00b7m\u00b2 (roll, pitch). The simulation assumes 0.0005: about 2.7 to 3.6 times larger (risk R-02).",
        "Mass 142 to 154 g with the same placeholder hardware lies inside the BOM planning range of 137 to 176 g.",
        dict(text="Colours in the image are illustrative. CG must be measured with the battery installed (MECH-006).", color=AMBER),
    ], size=10, after=6)

    # ------------------------------------------------------------ 18 geometry table
    s = std(deck, "03  Mechanical design and geometry selection", "Geometry decisions, rationale and open items", "concept",
            "Rationale lines are design intent. Open items are the work needed before a CAD freeze (MECH-007).")
    mark(deck, s, "geometry")
    rows = [["Topic", "Selected geometry (Concept B)", "Why", "Open"],
            ["Motor arrangement", "X quad, \u00b146.7 mm, 132 mm diagonal; CW/CCW pairs", "Matches simulation motor order FL, FR, RR, RL", "Confirm board motor numbering and spin directions"],
            ["Arm geometry", "12 x 6 mm straight arm, clamped between plates, triangular lightening cut-outs", "Replaceable; flat print; simple section", "Section stiffness, creep and crush not analysed"],
            ["Central structure", "Two 3 mm plates, hex standoffs, 6 mm arm gap", "Flat parts, no supports", "Plate stiffness; vibration path to the IMU"],
            ["Landing gear", "Bolt-on skid pair on four struts", "Replaceable; clears the battery", "Impact loads; strut joints"],
            ["Battery", "Underslung tray with strap slots; 64 x 28 x 20 mm", "Low mass, centred, retained (ELEC-007)", "Real pack dimensions; lead exit; CG height"],
            ["FC enclosure", "Top hatch, vents, 4 captive M3; 26 x 26 mm stack", "Access without opening shells", "AIO outline; USB access; 3.75 mm plan clearance in FreeCAD"],
            ["Prop clearance", "Prop gap 16.8 mm; vertical clearance 17.5 mm", "Targets 8 mm and 3 mm met in Blender", "Re-check with real prop and motor"],
            ["Fastening", "M3 structure, M2 motors and FC; nylon locknuts; heat-set inserts proposed", "Serviceable joints", "Inserts not sourced; lengths TBD"]]
    s.table(CM, 1.3, [1.55, 4.2, 3.1, 3.48], rows, size=9.2, pad=0.055, maxh=5.6)

    # ------------------------------------------------------------ 19 CAD status
    s = std(deck, "03  Mechanical design and geometry selection", "CAD status: editable parametric models exist; one master is still needed", "concept",
            "FreeCAD masters re-opened in a fresh process and checked (counts below). Blender and FreeCAD concept B models follow the same architecture but differ in layout details (comparison section 4).")
    mark(deck, s, "cad")
    s.image(os.path.join(REN, "B", "freecad_master.png"), CM, 1.28, 6.1, 3.43, fit="contain", crop=(0, 34, 1920, 1080))
    rows = [["FreeCAD concept B master", "Result"],
            ["Objects / valid bodies", "173 objects, 10 of 10 bodies valid"],
            ["Sketches / constraints", "24 sketches, 494 constraints, 0 unsolved"],
            ["Parameter bindings", "343 expressions on a Params spreadsheet"],
            ["Exports", "STEP re-imports valid; STL manifold"],
            ["Printed mass bound", "77.2 g solid"],
            ["Assembly size", "170 x 170 x 62 mm"],
            ["Prop-disc gap / printed clearance", "16.9 mm / 3.75 mm"]]
    s.table(6.85, 1.3, [2.55, 3.43], rows, size=9.5, pad=0.055)
    panel(s, CM, 4.9, W - 2 * CM, 2.05, "Before manufacturing: reconcile and complete", tcolor=AMBER)
    bullets(s, CM + 0.15, 5.22, 6.0, 1.7, [
        "Make the FreeCAD model the single master and bring the Blender model to it (battery position, plate layout and tray differ today).",
        "Replace placeholder motor, prop, AIO and battery envelopes with measured parts.",
        "Add fillets, fastener pockets, tolerances and a revision-controlled release (MECH-007).",
    ], size=10, after=4)
    bullets(s, 6.85, 5.22, 5.9, 1.7, [
        "FreeCAD shows this image's props as discs and has no tray, strap or struts yet; it is not the same assembly as the renders.",
        "No structural, thermal or aerodynamic analysis exists for any concept.",
    ], size=10, after=4, color=MUTED)
    return deck
