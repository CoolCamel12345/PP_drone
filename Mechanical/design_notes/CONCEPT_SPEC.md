# PP Drone Mechanical Concept Sprint — Shared Spec (PRELIMINARY)

Date: 2026-12-20. Conceptual design only. Nothing here is released, tolerance-checked, structurally analysed, airworthy or flight-approved. All hardware dimensions are **candidate/placeholder** values from `BOM.md` and must be verified against the real parts before any CAD freeze. Units: mm, kg, degrees. Frame: **X forward (nose), Y left, Z up**, origin at the airframe centre (plan view), Z=0 at mid-plate. Motor order FL, FR, RR, RL (matches simulation). Existing `outputs/quad_rev_a.scad` is left untouched; these concepts are new.

## Common hardware envelope (placeholders, from BOM.md)
| Item | Value | Status |
|---|---|---|
| Propeller | Ø76.5 mm swept disc, hub 5.5 mm thick, 1.5 mm bore (Gemfan 3016, open prop) | candidate datasheet |
| Motor | Ø19.9 × 18.4 mm body, 9 × 9 mm 4-hole M2 pattern, shaft Ø1.5 | candidate (XING2 1404); retention unverified |
| Flight controller / ESC stack | 26 × 26 mm hole pattern (M2 assumed); board outline **placeholder 32 × 32 mm**, stack height **placeholder 8 mm** | outline not published |
| Battery | **64 × 28 × 20 mm** envelope (seller data) + 3 mm/side clearance placeholder; 62 g | verify delivered pack |
| Fasteners | M2 (motor, FC), M3 (structure) cap screws | placeholder, lengths TBD |
| Material | PLA (initial), printed; density 1.24 g/cm³ | project decision |
Minimum prop-tip to prop-tip gap target: ≥ 8 mm. Minimum prop to structure vertical clearance: ≥ 3 mm.

## Concepts (distinct silhouettes and architectures)
| | A Compact Tactical | B Modular Industrial | C Aerospace Minimalist | D Protective / Robust |
|---|---|---|---|---|
| Architecture | Faceted two-half shell body with integral swept arms; battery in rear bay | Two-plate chassis, four separate bolt-on arms, separate motor cassettes, top service hatch, bolt-on leg set | Single lightened plate spine, blade arms, slim underslung battery, thin canopy | Armoured shell, roll-bar, perimeter prop-guard hoops, deep arms, tall legs |
| Motor positions (x, y) | (±45.25, ±45.25) → 128 diag | (±46.7, ±46.7) → 132 diag | stretched-X (±58, ±43) → 145 diag (corridor |x|<19.7 mm is prop-free; transverse battery) | (±49.5, ±49.5) → 140 diag |
| Body envelope L × W × H | 86 × 46 × 30 | 64 × 46 × 28 (plates 3 mm, 20 mm spacing) | 98 × 30 × 18 + battery under | 92 × 58 × 40 |
| Arm | integral, 12→8 mm wide, 5 mm thick, swept | separate 12 × 6 mm, 2 × M3 clamp, replaceable | blade 5 mm thick, tapered 10→6 mm | 14 × 8 mm box web with gusset |
| Battery | rear drawer bay inside shell, strap-free | top-mounted under strap/hatch | underslung, rail-clip | belly cradle inside armour |
| Landing gear | four integral feet on arm undersides | bolt-on skid pair | two minimal skid loops | four tall legs with cross-brace |
| Prop guards | none (open) | none | none | 4 partial/full hoops, ID 82, OD 90 |

## Rules for any detail added later
Label every assumption. Do not state mass, stiffness or print success as validated. Use configurable parameters for every hardware-dependent dimension.
