# Thrust margin refresh: XING2 1404 3000KV + Gemfan Hurricane 3016 on 3S (R-04 / R-19)

**Date:** 2026-12-21. **Status:** ESTIMATE ONLY, proposed for lead review. Nothing here is measured, validated or approved; PERF-006 margins stay TBD. The aircraft is an unbuilt educational prototype.

## 1. Evidence found (verified facts vs claims)
| Item | Value | Class | Source (checked 2026-12-21) |
|---|---|---|---|
| XING2 1404 3000KV peak current / max power / mass / cells | 13.8 A / 220.8 W / 9.1 g with wire / "3S-4S" | manufacturer claim | https://shop.iflight.com/product-cat123/xing2-1404-toothpick-ultralight-build-unibell-pro1482 |
| Thrust/current/rpm test table | Present only as an image ("XING2-1404-3000KV.png", the 4030 / 16 V table already in the PDR); page names no recommended prop; **could not be read by this agent** | manufacturer claim, unread | same page |
| Matched XING2 1404 + 3016 on 3S data | **None found** (iFlight page, retailer pages, IntoFPV Recursion Labs thread https://intofpv.com/printthread.php?tid=20429, which tests T-Motor F1404 on HQProp 3x3x3 at 4S and Emax 1306B on 3016-3 at 4S, with results as chart images only) | gap | searches 2026-12-21 |
| Reference table (1606 3900KV, Gemfan 3016-3, 14.8 V): 100% = 47,913 rpm, 406 gf, 12.61 A | provenance unrecorded (Q-04) | unverified reference | Simulation/MATLAB/data/propulsion_reference_4s.csv |

Conclusion: no primary published thrust figure exists for the candidate pairing. The two estimates below are scaling arguments, not data.

## 2. Two independent estimates of per-motor maximum thrust (100% throttle)
**(a) PDR method.** T proportional to V^2 D^4 from the iFlight 4030 point (489 gf at 16 V), diameter factor 0.321 (propeller diameter 76.49 vs 101.6 mm): **75.6 gf at 11.1 V**, 97.4 gf at 12.6 V (PDR/supporting/calculations/propulsion_screening.md). Ignores pitch, blade count, loading; error plus/minus 50 % or more.

**(b) Propeller-based scaling from the 3016-3 reference table.** Reference C_T = T/(rho n^2 D^4) = 3.98 N / (1.225 x 798.6^2 x 0.0765^4) = 0.149 at 100%. Loaded-to-no-load speed ratio in the table: 47,913 / (3900 x 14.8) = 0.83. Assume the 1404 keeps C_T (T proportional to rpm^2) and rpm100 = r x KV x V with r a loaded ratio:
| Case | Assumption | rpm100 | Thrust / motor | 4 motors | Current / motor (P proportional to n^3, same efficiency; weak) |
|---|---|---:|---:|---:|---:|
| low | r=0.75, 10.5 V (sagging 3S) | 23,625 | **98.7 gf** | 395 gf | ~2.1 A |
| nominal | r=0.83, 11.1 V | 27,639 | **135.1 gf** | 540 gf | ~3.2 A |
| high | r=0.88, 12.6 V (fresh) | 33,264 | **195.7 gf** | 783 gf | ~5.0 A |
The (a) and (b) results disagree by up to 1.8x at the same 11.1 V. The spread is the result; neither is preferred. Both inherit the unrecorded provenance of the reference (b) or a different prop and voltage (a). The 1404's higher winding resistance probably gives a lower loaded ratio than the 1606 (so nominal could be optimistic); prop retention and inflow effects are not modelled. Confidence: **low** for all.

## 3. Thrust-to-weight range (T/W = 4 x T_max / (m g)), mass scenarios from reports/simulation_rebaseline_2026-12-21.md
| Mass scenario | m [g] | (a) 75.6 gf | low 98.7 | nominal 135.1 | high 195.7 |
|---|---:|---:|---:|---:|---:|
| A: 25 % infill, 6 g hardware (optimistic) | 139.5 | 2.17 | 2.83 | 3.87 | 5.61 |
| B: 40 % infill, 8 g hardware | 155.8 | 1.94 | 2.53 | 3.47 | 5.02 |
| C: 100 % infill bound, 8 g hardware | 201.0 | 1.50 | 1.96 | 2.69 | 3.89 |
| E: 100 % infill, CAD hardware in steel | 239.8 | 1.26 | 1.65 | 2.25 | 3.26 |
**Overall range 1.26 to 5.6; planning range for scenarios B and C with estimates (a) to nominal: 1.5 to 3.5.** Hover needs 35 to 60 gf per motor (0.39 to 0.86 throttle on the estimated tables), i.e. the usual 2:1 rule of thumb is not assured in the heavy scenarios, and the heavy-hardware case may leave almost no control headroom if estimate (a) is right. Reducing mass (fasteners especially) is worth more than any motor change.

## 4. What a thrust-stand test must measure (gate before any flight; proposed)
Exact delivered motor + prop + ESC (the BETAFPV AIO) + 3S 650 mAh pack, props retained as they will fly (resolves Q-01); at fixed throttle steps (10 to 100 %) measure thrust (gf, load cell with at least 0.5 gf resolution), rpm, pack voltage under load, motor and ESC current, electrical power, motor/ESC temperature after a 30 s hold at hover throttle and at 100 % for a short burst; record pack sag and cut-off behaviour, vibration. Also: torque or yaw coefficient kQ (replaces the assumed 0.006 m), thrust step response for the 40 ms lag assumption, and the throttle at which the real printed-frame weight is lifted. Keep props guarded, firm mount, one-at-a-time, pack fresh and mid-charge states. Output: replacement table for the simulation.

## 5. Hover current (estimate, tied to the sim runs)
Estimated hover battery current 1.8 to 4.1 A (sum over four motors, scaled table) in the 11 re-baselined configurations; energy for the 30 s hover criterion is small (about 0.3 Wh at 3 A, 11.1 V). Not a validated figure.
