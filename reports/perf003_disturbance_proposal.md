> **Project lead approved the roughly 5 degree peak disturbance on 2026-12-21 (chat approval). Remaining items D1-D11 and the REQUIREMENTS.md / TEST_PLAN.md wording are still unapproved; those controlled documents have not been edited.**

# PERF-003 "Small Disturbance" Definition: Research and PROPOSED Test Definition

Date: 2026-12-21. Status: **PROPOSED, not approved.** Nothing here changes REQUIREMENTS.md or TEST_PLAN.md. Nothing here is aircraft evidence, a flight result, or a compliance claim. Requirement text being supported (approved 2026-12-20): *"Following a defined small disturbance, roll and pitch shall return to within +/-2 deg of level within 2 seconds, with no sustained oscillation or loss of control."* Disturbance magnitude and method are TBD in the approved text; this document proposes values for the project lead to accept, change or reject.

Related: [REQUIREMENTS.md](../REQUIREMENTS.md) (PERF-002, PERF-003, SW-005, measurement note), [TEST_PLAN.md](../TEST_PLAN.md) (V-013A), [SCENARIO_FINDINGS.md](SCENARIO_FINDINGS.md), [simulation_results_summary.md](../PDR/supporting/calculations/simulation_results_summary.md).

---

## 1. Review of literature and practice

Labels: **[F]** fact from a source I read this session; **[U]** source not opened, recalled from general knowledge, must be verified before being cited in a controlled document; **[I]** my interpretation; **[A]** assumption.

### 1.1 What the repository already says (verified from the repo files)

- **[F]** Simulation `roll_disturbance`: +0.25 rad/s (= 14.3 deg/s) roll-rate kick at t = 2 s from hover. Peak roll 1.70 deg, recovered to 0.002 deg, peak horizontal excursion 5.6 cm. Pitch identical (SCENARIO_FINDINGS.md; simulation_results_summary.md).
- **[F]** Time for roll to return within 0.2 deg was 2.12 s in simulation. Simulation summary states the +/-2 deg criterion "is met trivially" because the peak (1.70 deg) is already inside the +/-2 deg band, and that the project has not defined the disturbance.
- **[I]** Consequence: the existing simulated kick cannot discriminate a good controller from a bad one against PERF-003. A meaningful disturbance must drive the attitude **outside** the +/-2 deg band, otherwise "return to within +/-2 deg" is vacuous.
- **[F]** PERF-002 allows roll/pitch within +/-5 deg during hover; the simulation tilt limit in the scenarios is 15 deg.
- **[F]** TEST_PLAN V-013A requires "the approved, repeatable small disturbance" and states measurement uncertainty must be defined before execution. REQUIREMENTS measurement note says the approval of target values does not select a measurement method.

### 1.2 Control-theory definitions of settling time and overshoot

- **[U]** Standard textbooks (Ogata, *Modern Control Engineering*; Franklin, Powell, Emami-Naeini, *Feedback Control of Dynamic Systems*; Astrom and Murray, *Feedback Systems*) define settling time as the time after which the response stays within a tolerance band around the final value, commonly +/-2 % (some use 5 %) of the final value or step size; percent overshoot as peak excursion beyond the final value divided by the step size. I did not open these books this session; cite exact edition and page before using in a controlled document.
- **[I]** PERF-003 uses an **absolute** band (+/-2 deg) rather than a percentage of the step. For a 5 deg disturbance, +/-2 deg is a 40 % band, much looser than the textbook 2 % band. A looser band is easier to meet; the 2 s limit therefore carries most of the discrimination. The project may wish to record a secondary, informational metric (time to 2 % of peak or to 0.5 deg) because it is comparable with textbook and tuning-tool practice.
- **[I]** Because the requirement is a disturbance response rather than a command step, the "final value" is the pre-disturbance equilibrium attitude (not necessarily 0 deg; see 2.3).

### 1.3 Multirotor tuning practice

- **[F]** PX4 multicopter PID tuning guide (docs.px4.io, "Multicopter PID Tuning Guide", fetched 2026-12-21): rate step test is done by hovering and giving "a fast step-input"; a roll step is produced by "quickly pushing the roll stick to one side, and then let it go back quickly." A well-tuned vehicle should "immediately follow the command, and neither oscillate, nor overshoot." Too little D gives "overshoot after a step input"; too much I gives "slow oscillations." The guide gives **no numeric rise-time, overshoot or settling targets** (confirmed from the fetched text). It recommends testing in Acro for isolating the rate loop and says "Land before changing a parameter."
- **[F]** ArduPilot AutoTune (ardupilot.org/copter/docs/autotune.html, fetched 2026-12-21): roll/pitch "twitches lean the vehicle by up to about half of ATC_ANGLE_MAX (15 degrees with the default of 30 degrees)"; yaw twitches up to ATC_ANGLE_MAX. Before the next twitch the error must relax to at most 5 deg and 10 deg/s (15 deg/s yaw). Conditions: calm day, large open area, wind/gyro noise/frame flex can prevent a good tune. No commanded twitch rate in deg/s is published on that page.
- **[F]** ArduPilot manual roll/pitch tuning page (ac_rollpitchtuning.html): describes raising gains until oscillation then backing off; it contains no step-response, overshoot or disturbance-test metric.
- **[F, weak]** Betaflight/PIDtoolbox/PID-Analyzer: tools estimate step response from logged setpoint and gyro (PIDtoolbox uses a 500 ms step-response window per a third-party DeepWiki page; PID-Analyzer separates inputs below and above 500 deg/s). Searches found no authoritative numeric settling or overshoot target and one forum reply states there are no one-size-fits-all numbers. I did not open betaflight.com performance page content.
- **[I]** Practice is qualitative ("locked-in", no visible oscillation, damps quickly). Neither PX4 nor ArduPilot publishes a pass/fail "allowable attitude error" or settling time for small-vehicle disturbance rejection in the pages read. **I could not find a quadcopter-community-defined allowable error to import**, so the +/-2 deg / 2 s numbers remain project-specific and the proposal below anchors the magnitude to (a) ArduPilot AutoTune amplitudes and (b) the project's PERF-002 +/-5 deg hover band and simulations.

### 1.4 Standards and test methods

- **[F]** ASTM F3478-20 is "Standard Practice for Development of a Durability and Reliability Flight Demonstration Program for Low-Risk UAS under FAA Oversight" (F38.01) per ASTM store/search listing. It is about durability and reliability programs, **not** attitude disturbance rejection; it is not a source for PERF-003. (I did not purchase or read the text.)
- **[F]** NIST sUAS test methods (ASTM E54.09 family) evaluate pilot proficiency and system capabilities (e.g., position/hover tests) from search results; I found nothing that defines an attitude-disturbance metric. A BSI listing describes a test method for multicopter flight stability under wind and rain and says quantitatively specific stability criteria are not specified; I could not confirm its standard number or content.
- **[I]** No standard located defines a "small attitude disturbance" and settling criterion for a hobby-class quadcopter. Not claiming completeness; paywalled texts were not read.

### 1.5 Academic conventions

- **[F, weak]** Search results show tethered/ceiling-wall rigs and single-axis rigs used in academic work (arXiv 2310.03586 suspended aerial manipulation; Politecnico di Torino single-axis quadrotor identification; arXiv 1812.10931 H-infinity attitude control with a roughly 0.3 s settling-time target). Excerpts did not give a common disturbance amplitude.
- **[U]** Papers I recall commonly use attitude step references of roughly 5 to 20 deg, wind-gust or torque impulses, or an initial angular-rate/angle offset. I could not verify a specific citation, so **no citation is made for the 5 to 20 deg range**. Treat it as a literature-practice impression only.

### 1.6 Safe bench injection methods (interpretation)

- **[I]** Options, least to most hardware: (a) hand tap or manual tilt-and-release of a restrained vehicle; (b) stick command step and return (PX4/ArduPilot practice above); (c) differential motor command injection through firmware or an RC channel mix (needs firmware access; not verified for the vendor firmware); (d) ball-joint or gimbal rig that frees roll/pitch (and optionally lets the vehicle be released from a known angle); (e) calibrated impulse via a known mass dropped or swung on a known arm (repeatable torque impulse).
- **[A]** The vendor flight controller exposes attitude and rate logs (blackbox or equivalent) and an angle (self-level) mode; the exact controller and firmware are not verified here.

### 1.7 Estimator error

- **[F]** Project premise from the task: onboard attitude estimate error is comparable to 2 deg.
- **[I]** If estimator error is approximately equal to the pass band, the onboard estimate cannot by itself demonstrate a +/-2 deg criterion (a measurement uncertainty rule of thumb is test uncertainty at most one quarter to one third of the tolerance, i.e. 0.5 to 0.7 deg here; this rule is an assumption, not a cited standard). An independent reference is therefore needed, or the limitation must be recorded and the result labelled "onboard-estimate only."

---

## 2. PROPOSED disturbance definition (for project-lead approval)

**Everything in this section is PROPOSED. Magnitudes marked "estimate" must be confirmed by simulation before use.**

### 2.1 Design principles

1. The disturbance must push the attitude outside the +/-2 deg band; peak target **5 deg (acceptable range 4 to 6 deg)**. Rationale: it matches the PERF-002 hover attitude limit (+/-5 deg), so the aircraft is never asked to recover from an excursion worse than what PERF-002 already allows in hover; it is well below ArduPilot AutoTune's lean of up to 15 deg for tuning twitches (a deliberately aggressive test), and 2.5 times the recovery band. [I]
2. Define the disturbance by **achieved peak angle and initial angular rate measured by the reference**, not by the injection effort, since hand injection is not repeatable.
3. Single axis at a time, both signs, roll and pitch.

### 2.2 Tiers

| Tier | Where | Disturbance type | Magnitude (PROPOSED) | Injection | Rationale |
|---|---|---|---|---|---|
| A | Simulation only (SW-001, SW-004, V-010) | Roll/pitch rate impulse and initial-attitude offset | A1: existing +0.25 rad/s (14.3 deg/s) kick, retained as regression (peak 1.70 deg, not discriminating). A2: rate kick sized so peak roll/pitch is about 5 deg; **estimate** about 0.7 rad/s (about 40 deg/s) by linear scaling of A1 (0.25 rad/s gives 1.70 deg); must be confirmed by running the model. A3: starting attitude offset of 5 deg with zero rate. Also repeat A2 with motor lag x3 and inertia 0.7x and 1.3x (cases already in the scenario set) | Scenario script, starting at hover (initial conditions fixed, not climbing) | Cheap, repeatable, gives expected response before touching hardware. Simulation only; does not demonstrate PERF-003 |
| B | Tethered or restrained bench, props off first, then low-thrust props on only after approval | Tilt-and-release or impulse | Peak 5 deg (4 to 6 deg), +/- roll and +/- pitch | Release from a measured angle on a ball-joint/gimbal rig that frees the axis, or calibrated tap; for props-on, stick step (below) | Allows many repetitions safely, allows SW-005 model comparison |
| C | Free indoor hover (V-013A), after flight-readiness review and explicit project-lead approval | Attitude command step and release (stick) giving 5 deg peak, or a calibrated impulse | Peak 5 deg (4 to 6 deg) at attitude, rate at release logged, not controlled | Pilot or scripted stick step in angle mode to 5 deg then return to centre, **and** the recovery is evaluated from stick release. Hand tap is not allowed in free flight | Realistic closed-loop condition; stick step is the community-standard excitation (PX4 guide) |

Note on type: a stick step then release tests the **command** response (setpoint returning to level), which is arguably not a pure external disturbance. **[Decision D3 below]** whether PERF-003 accepts a command return-to-level as the "disturbance," or requires a true external torque impulse (Tier B methods d/e).

### 2.3 Common definition

- **Initial condition:** stabilised hover (Tier C) at 1.0 m or equivalent steady state (Tier B), at least 5 s settled with roll and pitch within +/-1 deg of the pre-disturbance mean, and vehicle not saturating thrust.
- **"Level":** the pre-disturbance mean attitude over the 2 s before injection, measured by the reference, with a check that this mean is within +/-1 deg of true level (otherwise record trim offset and fix trim before testing). **[A/Decision D4]**: define level relative to the gravity vector (preferred) vs. the pre-disturbance mean.
- **Axes and signs:** roll+, roll-, pitch+, pitch-. Each tested separately.
- **Battery state:** fully charged to a defined voltage (record pack voltage at start and end) and a second set at a defined lower state (for example about 50 % remaining) because control authority falls as voltage drops. Values TBD by project lead; record, do not assume.
- **Repetitions:** Tier B: 5 per axis/sign (20 total) per battery state. Tier C: 3 per axis/sign (12 total) on one battery, split across packs as needed. Repeats limited by battery and safety (stop if any failure).
- **Time reference:** t0 = instant the disturbance ends (release or stick returns to centre), with peak angle theta_pk recorded.
- **Settling band:** +/-2 deg about level. **Settling time** t_s = last time (relative to t0) that |roll or pitch error| exceeds 2 deg. PASS requires t_s <= 2.0 s.
- **Overshoot (PROPOSED, new numeric limit, requires approval):** the opposite-sign excursion after first crossing level must be at most 2 deg (equivalent to staying inside the band), i.e. effectively the same band. Informational: also report percent overshoot = opposite peak / theta_pk.
- **No sustained oscillation:** after t_s, for the following 5 s, attitude stays within +/-2 deg and the peak-to-peak of any residual oscillation is at most 1 deg and decaying. Failure if the amplitude does not decay or any limit cycle appears.
- **Loss of control:** any case where |attitude| exceeds 15 deg, the vehicle leaves the test volume/tether limit, a motor saturates for over 0.5 s, or the pilot must abort. Immediate test stop.
- **Pass/fail rule (PROPOSED):** a condition passes if every repetition meets t_s <= 2.0 s, no sustained oscillation and no loss of control. PERF-003 passes for a tier only if all four axis/sign conditions pass. Any single failure fails that tier and stops progression until the cause is understood. (Strict all-pass is the conservative choice; the lead may prefer a statistical rule such as all trials pass plus the median t_s <= 1.5 s; see D6.)
- **Record (per trial):** date/time, firmware and version and gain set, vehicle mass and CG, propeller, battery pack ID and voltage start/end, temperature, tier, axis/sign, injection method, achieved theta_pk and peak rate (reference), settling time, opposite peak, residual p-p amplitude, onboard attitude trace and gyro rate, motor outputs, reference trace, video, pass/fail, operator, notes. Raw logs are preserved unaltered under data/ and processed results under reports/ per AGENTS.md.

### 2.4 Measurement method and uncertainty

- **Problem:** onboard estimate error is comparable to 2 deg, so the onboard attitude cannot alone verify the band.
- **PROPOSED reference (Tier B and C):** (i) a high-frame-rate video (for example 120 to 240 fps, camera fixed, perpendicular to the rotation axis, a horizon/level target in frame, tracked with a marker or edge line) giving attitude to an estimated 0.5 deg after calibration against a protractor or inclinometer; and/or (ii) an independent calibrated IMU or inclinometer board mounted rigidly on the frame, logged separately and time-synchronised with a visible/electrical event. Estimates of 0.5 deg are **assumptions** that must be demonstrated by a bench calibration (hold the frame at known angles, record reference error) before use. Tier B can use a bench protractor/angle encoder at the ball joint.
- **Uncertainty rule (PROPOSED):** reference uncertainty (k = 1 or stated) at most 0.5 deg; sample rate at least 100 Hz for logs (5 times the highest expected dominant frequency; assumed); clock sync error at most 20 ms. If the reference uncertainty cannot be shown at or below 0.5 deg, the result is reported as "indicative, onboard estimate only" and not used to claim PERF-003.
- **Cross-check:** compare onboard estimate vs. reference over each trial; the difference is itself an SW-005 data point and a bound on estimator error.
- **Do not** claim PERF-003 demonstrated from simulation (Tier A) or from onboard data alone.

### 2.5 Consistency with the approved criterion

The proposal keeps the approved band (+/-2 deg), time limit (2 s), "no sustained oscillation" and "loss of control" text. It only fills the TBD items: magnitude (5 deg peak, 4 to 6 deg accepted), type (tilt/impulse/command), method, repetitions, and measurement uncertainty. The overshoot limit, repetition counts, battery states, residual oscillation threshold (1 deg p-p) and the 15 deg abort limit are new numeric parameters that are not in the approved text and need project-lead approval or revision.

---

## 3. Safety and gates (all PROPOSED; no flight without explicit project-lead approval)

1. **No flight, no motor spin, no purchase** under this document; this is a definition only. Tier B and C each require their own approval, consistent with AGENTS.md.
2. **Progression gates:** Tier A sims pass (A2 peak about 5 deg, t_s <= 2 s across parameter variations) -> bench checks (props off): sensor orientation, motor direction, failsafe, logging, reference calibration -> Tier B with props only after a props-on bench approval, restrained, eye protection, clear zone, kill switch/disarm in hand, guards -> Tier C free hover after flight-readiness review and PERF-001/002 hover first.
3. **Tether/restraint:** tether slack limited so the vehicle cannot reach people; tether attached so it cannot wrap props; ball-joint rig must not let the vehicle translate into hazards. Tether affects dynamics; record this and treat Tier B as not equal to free-flight evidence.
4. **Props:** props off for all injection-method checks, low-thrust or restrained props on only by approval; prop guards recommended indoors.
5. **Battery:** LiPo handled per its charging/storage practice; fixed-voltage cutoff; fire-safe container; abort at low voltage.
6. **Injection limits:** hand taps only on restrained vehicle with props off or guarded; never hand contact with spinning props; no hand injection in free flight.
7. **Abort criteria:** attitude above 15 deg, unexpected oscillation growth, motor temperature or current abnormality, loss of link, any pilot doubt.
8. **Baseline vs custom PID:** run on vendor-supported firmware with vendor-supported baseline gains; do not use unvalidated custom control code (AGENTS.md).
9. **Statuses:** results are labelled with tier; only Tier C with the independent reference can support a PERF-003 pass claim, and only the project lead can declare it.

---

## 4. Open questions and decisions needed from the project lead

| # | Decision | Recommended default (PROPOSED) |
|---|---|---|
| D1 | Disturbance magnitude | 5 deg peak (4 to 6 deg accepted) for roll and pitch, one axis at a time |
| D2 | Disturbance type to adopt in V-013A | Tier-appropriate: sim rate kick/offset; bench release; free-hover stick step |
| D3 | Is a command step-and-release acceptable as the "disturbance," or must PERF-003 use an external torque impulse? | Accept stick step for Tier C and require external impulse (release/gimbal) on Tier B |
| D4 | Definition of "level" | Gravity-referenced, with trim offset recorded; alternatively pre-disturbance mean |
| D5 | Independent measurement method and uncertainty | Video at 120 to 240 fps and/or independent IMU, uncertainty at most 0.5 deg after calibration; accept budget for a camera/IMU board (no purchase made here) |
| D6 | Pass rule and repetitions | All trials pass; 5 per condition bench, 3 per condition free hover; consider additional statistical criterion |
| D7 | Overshoot and residual oscillation limits (1 deg p-p, 5 s hold) | Accept as proposed or supply values |
| D8 | Battery states to test | Full and about 50 %; confirm voltage values |
| D9 | Whether to pursue the ball-joint/gimbal rig (hardware/time) or rely on tethered hover | Ball-joint rig preferred for repeatability; optional |
| D10 | Whether the +/-2 deg absolute band should be supplemented by a textbook 2 % (of peak) settling metric for information | Informational only |
| D11 | Vendor firmware capabilities for logging and for any motor-differential injection | Needs verification; none assumed |

Unresolved or unverified items: textbook settling-time wording (not opened), academic 5 to 20 deg magnitude range (no citation), NIST/ASTM E54 and the BSI standard's actual content, Betaflight performance guidance numbers, and the actual onboard estimator error (stated by project premise, not measured).

## Sources read (dated 2026-12-21)

- PX4 Multicopter PID Tuning Guide: https://docs.px4.io/main/en/config_mc/pid_tuning_guide_multicopter.html
- ArduPilot AutoTune: https://ardupilot.org/copter/docs/autotune.html
- ArduPilot Roll/Pitch tuning: https://ardupilot.org/copter/docs/ac_rollpitchtuning.html
- ASTM F3478-20 listing: https://store.astm.org/f3478-20.html (title/scope from listing only)
- NIST sUAS test methods introduction: https://www.nist.gov/system/files/documents/2020/07/06/NIST%20sUAS%20Test%20Methods%20-%20Introduction%20%282020B1%29.pdf (search listing only, not read in full)
- BSI listing, multicopter flight-stability test method under wind and rain: https://knowledge.bsigroup.com/products/test-method-for-flight-stability-of-a-multi-copter-unmanned-aircraft-system-uas-under-wind-and-rain-conditions (listing only; standard number unconfirmed)
- Academic examples (search excerpts only): arXiv 2310.03586; arXiv 1812.10931; Politecnico di Torino single-axis quadrotor paper (https://iris.polito.it/retrieve/handle/11583/2646781/119032/MED_v4.pdf)
- Betaflight tools (search listings): https://github.com/Plasmatree/PID-Analyzer, https://deepwiki.com/bw1129/PIDtoolbox/4.3-step-response-analysis
