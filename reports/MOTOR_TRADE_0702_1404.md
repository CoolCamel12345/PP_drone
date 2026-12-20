# Motor Trade Study: BETAFPV 0702 30000KV vs iFlight XING2 1404 3000KV

**Project:** PP Drone Rev A, compact open-prop quadcopter  
**Date:** 2026-12-20  
**Status:** Recommendation for project-lead review; no purchase or design release implied

## Executive recommendation

Retain the **iFlight XING2 1404 3000KV** as the candidate for the current 3-inch, 3S architecture. The BETAFPV 0702 30000KV is a different propulsion class: BETAFPV specifies its current 0702 II 30000KV version for 1S micro aircraft with approximately 31 mm propellers, small M1.4 mounting, and a 1S flight controller/battery ecosystem. It does not match the current 3S AIO, 76.5 mm propeller, 9 mm M2 motor mount, or estimated aircraft mass. The exact revision and bundle in the Amazon ASIN could not be independently confirmed because the Amazon page was inaccessible to the research tool.

This is a compatibility recommendation, not a flight-performance validation. The iFlight motor's published test data is not for the selected 3-inch propeller on 3S. The iFlight candidate therefore remains unapproved for purchase/build release until the exact motor/prop/battery current, thrust, and thermal behavior and the propeller retention method are established.

## Mission fit and published specifications

| Attribute | BETAFPV 0702 30000KV (official 0702 II reference) | iFlight XING2 1404 3000KV | PP Drone Rev A need / effect |
|---|---|---|---|
| Intended size | 65 mm micro-whoop / micro racer | Ultralight FPV, approximately 3-inch props | Current airframe is a 3-inch class open-prop concept |
| Supply | 1S | 3S–4S | Candidate pack and AIO are 3S |
| Motor mass | 1.55 g each with connector | 9.1 g each with wires | 0702 saves about 30.2 g across four motors, before architecture changes |
| Mount | 3 × M1.4 on 6.6 mm circle | 4 × M2, 9 × 9 mm pattern | Existing arm CAD uses 9 × 9 mm M2; XING2 matches |
| Shaft / prop interface | 1 mm shaft; 31 mm-class props in BETAFPV pairing | 1.5 mm shaft plus four M2 bell holes for prop attachment | Existing candidate props are 76.5 mm, 1.5 mm bore; retention compatibility still needs closure |
| Published max thrust | 37.2 gf per motor with BETAFPV GF 1219S-3, 1S | Manufacturer test table reports 489 gf per motor with 4×3 prop at 16 V | Neither figure is an exact performance result for the planned prop/battery combination |
| Published peak current | BETAFPV product page does not list a single comparable peak-current figure for the 30000KV entry | 13.8 A for 3000KV version | Candidate AIO is listed as 20 A; exact current margin still needs matched-prop verification |
| Current candidate FC fit | Not compatible as a system: 0702 motor is 1S; current AIO candidate is 2–3S and has 9 mm M2 motor arms | Voltage class and frame mount align with current architecture | XING2 is the only one of these two that fits the current power/geometry concept |

Sources: BETAFPV publishes the 0702 II voltage, mass, shaft, mounting, recommended propeller class, and thrust table [on its product page](https://betafpv.com/products/0702-ii-brushless-motors). This is used as the official reference for the 30000KV family; the Amazon listing revision is unverified. iFlight publishes the XING2 motor specifications [on its product page](https://shop.iflight.com/xing2-1404-toothpick-ultralight-build-unibell-pro1482); its product manual includes a 4×3 propeller test at 16 V and explicitly notes that actual thrust/current depend on propeller and voltage ([manual/test table](https://manuals.plus/m/c39d34a361a102354d26b967e2d7ee717b9a1f2f99f8d714e544f2cfd8f7b58a.pdf)).

## Quantitative screening

The BOM's current estimated all-up mass is **137–176 g**, including the 3S battery, candidate AIO, 1404 motors, current frame estimate, wiring, and hardware. Using the official 0702 II 30000KV reference maximum of 37.2 gf each with its specified GF 1219S-3 propeller (pending match to the exact Amazon revision):

- Four-motor published peak total: `4 × 37.2 gf = 148.8 gf`.
- Screening thrust-to-weight over the current mass estimate: `148.8/176 = 0.85` to `148.8/137 = 1.09`.
- At the upper end of the current mass estimate, the published peak thrust is below weight. At the lower end it leaves only about 9% theoretical peak margin, before allowing control authority, battery depletion, manufacturing variation, or non-peak operation.

This arithmetic is a screening rejection for the 0702 in the **current aircraft**, not a claim about a redesigned lighter 65 mm vehicle. Its maximum-thrust figure is from the manufacturer's specified small propeller and 1S system; it must not be applied to the current 3-inch propeller.

The XING2 motor is much more aligned with the 3-inch/3S concept, but the often-cited 489 gf test point is with a 4×3 propeller at 16 V. It cannot be scaled or relabeled as 3S/3016-3 data. A matched test curve remains needed before we can claim thrust margin, current margin, flight time, or temperature margin.

## Cost and sourcing note

- The BETAFPV official page currently displays **$48.99 for the four-motor product but marks the item sold out**. The user's Amazon ASIN page was not accessible to the research tool, so its current Amazon price, stock, and exact bundle contents could not be confirmed.
- The iFlight product page currently displays **$15.99 per motor**; four would be **$63.96** at that displayed unit price. Confirm the selected 3000KV variant and delivered price at purchase. The prior BOM price snapshot was $14.07 per motor and is retained as historical estimate only.
- The nominal $14.97 four-motor price advantage for the BETAFPV item does not make it a drop-in alternative: it would trigger a 1S powertrain and a substantially different airframe/propeller/FC design. Added redesign and replacement-system costs are not included in that motor-only comparison.
- If the displayed iFlight unit price applies to the 3000KV variant, the current BOM motor line rises by $7.68 and the estimated project subtotal becomes **$263.56 before shipping/tax**, leaving **$36.44** under the $300 target. This is provisional pending variant and delivered-price confirmation.

## Trade assessment

| Criterion | BETAFPV 0702 30000KV | iFlight XING2 1404 | Advantage for current Rev A |
|---|---|---|---|
| Compatibility with 3S AIO and battery | Poor; 1S motor | Good voltage-class match | XING2 |
| Compatibility with 3-inch prop envelope | Poor; recommended 31 mm prop family | Intended around 3-inch props; exact prop still to verify | XING2 |
| Existing CAD motor pattern | Requires arm redesign | Matches 9 × 9 mm M2 pattern | XING2 |
| Weight contribution | Excellent (6.2 g/four) | Higher (36.4 g/four) | 0702 |
| Thrust margin at current estimated mass | Published peak is insufficient at upper mass estimate and marginal at lower end | Exact 3S/3-inch data not yet verified; candidate class is appropriate | XING2 by architecture fit; margin remains open |
| Reuse of present FC, battery, and frame concept | No | Mostly yes, subject to interfaces | XING2 |
| Evidence quality for planned prop/battery | No | No | Neither; test/measurement needed |

## Disposition and actions

1. Keep XING2 1404 3000KV as the **current candidate**, not a released selection.
2. Do not substitute the 0702 motors into the present 3-inch/3S CAD/BOM. Consider them only if the project lead chooses a separate 65 mm, 1S micro-quad architecture and corresponding mass target. Confirm the exact Amazon 0702 revision and bundle before any order.
3. Close the XING2 prop retention interface: its manual identifies both a 1.5 mm shaft and four M2 bell holes, while the current Gemfan prop candidate is a 1.5 mm bore. Confirm the intended retention hardware is compatible and secure before operation.
4. Obtain or generate data for XING2 1404 3000KV + the exact 3-inch prop + 3S pack: thrust, current, and temperature over useful throttle points. Confirm ESC and battery margins using the actual test conditions.
5. Refresh the delivered-cost BOM and exact Amazon availability only after the propulsion and interface choices are closed.

No requirement, component selection, purchase, CAD freeze, or flight readiness is approved by this study.
