# Propulsion, Mass and Hover-Power Screening (PDR supporting calculation)

**Date:** 2026-12-20. **Status:** screening arithmetic only. Labels: *published* = from a manufacturer/retailer page (see source register); *derived* = arithmetic on published numbers; *assumption* = chosen by the author. **Nothing here is a measured result or a performance claim; PERF-006 margins stay TBD until the exact motor + prop + battery is bench-measured.**

## 1. Mass budget (concept B, all-up, with battery)
| Item | Low [g] | High [g] | Basis |
|---|---:|---:|---|
| Motors x4 | 36.4 | 36.4 | iFlight: 9.1 g each with leads (manufacturer claim) |
| AIO board | 5.6 | 5.9 | BETAFPV: 5.58 g without / 5.92 g with motor connectors |
| Propellers x4 | 4.7 | 5.0 | RDQ 1.18 g / BETAFPV 1.24 g each |
| Battery | 60.0 | 64.0 | RDQ 62 g +/-2 g |
| Printed frame | 18.8 | 45.1 | ASSUMPTION: 25-60% effective infill of the 75 g solid bound; slicer TBD |
| Fasteners + inserts | 6.0 | 10.0 | ASSUMPTION (M2/M3 hardware for 18 printed parts) |
| Wiring, cord, cap, straps | 6.0 | 12.0 | ASSUMPTION (AIO accessories not mass-published) |
| **Total** | **137.5** | **178.4** | sum; BOM.md planning range 137-176 g |

The frame line scales the Blender 100%-infill upper bound (75.1 g) by an assumed 25-60% effective infill. The simulation uses 350 g (assumed), which is 2.0-2.5x this budget (see risk R-02).

## 2. Hover thrust requirement (derived)
- Weight at 137-178 g: 1.35-1.75 N; per motor 34-45 gf.
- Lowest row in the published iFlight table is 186 gf (50% throttle, '4030' prop, 16 V). Hover requirement is 0.18-0.24 of that row. **Different prop and voltage, informational only.**

## 3. Maximum-thrust scaling (low confidence)
The only published data point set is 4030 prop at 16 V (100% throttle: 13.8 A, 489 gf, 221 W). To see whether the 3S/3016 pairing is plausible at all, apply similarity scaling T proportional to V^2 D^4 at constant KV (ignores pitch, blade count, loading; error could be +/-50% or more):

| Supply | Scaled max thrust per motor | Four motors | Thrust/weight over 137-178 g |
|---|---:|---:|---:|
| 11.1 V | 75.6 gf | 302.4 gf | 1.7-2.2 |
| 12.6 V | 97.4 gf | 389.7 gf | 2.18-2.83 |

Reading: hover is feasible on this arithmetic but thrust-to-weight could be near or below the usual ~2:1 control-authority rule of thumb. This is why an exact-pair static thrust/current/temperature test is a gate before flight. Diameter factor $(76.49/101.6)^4=0.321$.

## 4. Hover electrical power and endurance (momentum theory, assumptions stated)
- Disc area per rotor $A=\pi(0.03825\ \mathrm{m})^2=45.95\ \mathrm{cm^2}$; ideal hover power $P=\sum_i T_i^{3/2}/\sqrt{2\rho A}$ with $\rho=1.225\ \mathrm{kg/m^3}$.
- Ideal: 7.4-10.9 W. With figure-of-merit x motor/ESC efficiency 0.22-0.45 and 1.5 W avionics: 17.9-51.0 W, i.e. 1.61-4.6 A at 11.1 V (2.5-7.1 C on a 650 mAh pack).
- Battery energy 7.21 Wh nominal, 70-80% usable: 5.05-5.77 Wh -> endurance **5.9-19.4 min** screening range. PERF-001 needs 30 s (about 0.425 Wh), so energy margin is large on this arithmetic. Real packs sag; real props are less efficient than momentum theory. Treat as an order-of-magnitude figure only.

## 5. Electrical compatibility checks
| Check | Result | Basis |
|---|---|---|
| Motor voltage class vs pack | XING2 listed 3-4S; pack 3S | published |
| ESC current vs published motor peak | 13.8 A (4-inch, 16 V) < 20 A continuous / 25 A peak | published; applies to one channel only if the rating is per-channel (not stated) |
| Pack C-rating | '80C' x 0.65 Ah = 52 A is a seller label, not continuous-current evidence | listing |
| AIO max voltage | only '2-3S' stated; 12.6 V fully charged not numerically confirmed | published gap |
| Prop retention | 5.5 mm hub on a 1.5 mm shaft with 4 mm protrusion; method unpublished | UNVERIFIED |
| Matched 3S / 3-inch thrust, current, temperature | none published | UNVERIFIED |

Script: PDR/scripts/calc_propulsion.py (re-run to regenerate).
