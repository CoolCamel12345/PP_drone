# Structural screening, lightweight Concept B (printed parts)

**Date:** 2026-12-21. **Status:** screening-level, proposed, **not an approval**. The aircraft is an educational prototype; nothing here says any part is safe, airworthy or approved. The project lead has stated that high-fidelity FEA will be done later in SolidWorks; this report is therefore a screening pass whose main use is to rank weak points and set priorities for that work.

**Geometry basis:** committed STEP files in `CAD/Concept_B_Lightweight` (git `048a188`; sha256 prefixes in `data/step_sha256_prefix.txt`). Volumes reproduce the masses in `LIGHTWEIGHT_CHANGES.md` (CB01 8.37 g, CB02 9.12 g, CB09 8.08 g), so the honeycombs are present. The lead had uncommitted edits to the arm (CB04) while I worked, so results go stale if geometry changes. Nothing under `Mechanical/` or `PDR/` was modified.

Labels: **[fact]** verified source; **[claim]** manufacturer claim; **[est]** estimate; **[assm]** assumption.

## 1. Method and limits

- **Method used:** linear-elastic 3D finite elements, second-order tetrahedra (gmsh 4.15, bundled with FreeCAD), CalculiX 2.23, units mm-N-MPa, run as unit-load solves per part and scaled (the problem is linear). Hand checks agree with the FE (arm tip stiffness: FE $0.0098\ \mathrm{mm/N}$ versus beam $\delta=FL^3/(3EI)=0.0084\ \mathrm{mm/N}$).
- **Benchmark:** cantilever, FE tip deflection $0.2209\ \mathrm{mm}$ versus beam $0.2222\ \mathrm{mm}$ (`data/benchmark_cantilever.txt`).
- **Mesh convergence:** plates 0.8 to 0.6 mm: peak stress changed $-6\%$ (BP1) and $+8\%$ (BP2); tray $+12\%$ (strap case). The 0.6 mm values are used. **Arm and strut peaks are not converged**: the arm peaks sit at idealised clamp edges, and the strut peak is at a sharp re-entrant corner (singular, 1.66 to 2.0 MPa/N going from 0.8 to 0.5 mm). I used the finer value as an upper bound. These are bounds, not predictions.
- **Boundary conditions (all idealised [assm]):** arm clamped on both faces over the plate's solid band ($20\le r\le 41\ \mathrm{mm}$), with a washer-footprint-only variant as a pessimistic bound; strut flange supported on its top face with a compression-only active-set variant plus bolt-ceiling support; plates and tray loaded by self-equilibrated unit loads (bolt heads, flange footprints, tray posts, strap slots). Contact, preload, friction and bolt stiffness are **not** modelled. The bolt-couple case for the plates sends the whole arm-root moment through bolt heads, which is deliberately conservative (real arm bearing spreads it).
- **Not covered:** fatigue, creep beyond a flat sustained allowable, print defects, thermal effects, prop strike (out of scope), crash energy beyond the equivalent-drop table in section 6.

## 2. Material allowables and safety factor

| Quantity | Value | Label and source |
|---|---|---|
| PLA yield, in layer plane (XY) | $51\ \mathrm{MPa}$ | [claim] Prusament PLA technical data sheet v1.1 (printed ISO 527 specimens, horizontal: $51\pm3$; modulus $2.3\ \mathrm{GPa}$). The user's filament brand is unknown, so this is a representative value [assm] |
| Through-layer (Z) strength | $0.5\times51=25.5\ \mathrm{MPa}$ | [assm] derate; published FDM PLA studies report Z or perpendicular tensile strength about 50% of XY (e.g. $30.8$ vs $57.7\ \mathrm{MPa}$, one study; larger drops, down to about 20%, in others) |
| Sustained (creep) allowable | $0.3\times51=15.3\ \mathrm{MPa}$ | [assm], no primary source; PLA creeps under sustained bolt load |
| Modulus used | $E=2300\ \mathrm{MPa}$, $\nu=0.36$, $\rho=1.24\ \mathrm{g/cm^3}$ | [claim]/[assm], isotropic |
| Safety factor | $\mathrm{SF}=2.0$ on the above | [assm], applied to the allowable |

Margin of safety: $\mathrm{MoS}=\dfrac{\sigma_{allow}/\mathrm{SF}}{\sigma}-1$. $\mathrm{MoS}<0$ means the screening stress exceeds the factored allowable (not necessarily failure).

Print orientation is **not in the STEP files**. Assumed [assm]: plates, tray and arm printed flat (layers parallel to the plate); strut printed upright as modelled (feet on the bed) unless stated.

## 3. Loads [assm unless noted]

- All-up mass $m=0.210\ \mathrm{kg}$, $W=2.06\ \mathrm{N}$ (BOM range 137 to 178 g was written before the frame was reduced; 0.21 kg covers 100% infill printed frame of 75 g plus hardware and the 64 g pack).
- Hover thrust per motor $T_h=W/4=0.515\ \mathrm{N}$. Maximum thrust per motor $T_{max}=1.0\ \mathrm{N}$ (about 100 gf; the screening scaling in `PDR/supporting/calculations/propulsion_screening.md` gives 75.6 to 97.4 gf, low confidence).
- Motor torque reaction $Q=k_Q T$ with $k_Q=0.01\ \mathrm{m}$ (simulation uses 0.006); at $T_{max}$: $Q=10\ \mathrm{N\,mm}$.
- Arm tip mass (motor 9.1 g + prop 1.18 g + cassette 2.37 g + screws) $=13.5\ \mathrm{g}$.
- Landing: $n=3,5$ times $W$ shared by two legs (diagonal pair), plus a horizontal foot force $H=0.5F_v$ (friction/snag, [assm]); single-leg cases also shown. Bump: $10\ g$ quasi-static on every axis.
- Battery 64 g (BOM upper), tray 8.1 g.

## 4. Results (margins, SF = 2 included)

Full table: `data/margins.csv`; chart: `margins_by_case.png`; stress maps: `stress_maps_unit_loads.png`. Peak stresses are max principal unless noted.

| Part | Governing case | Peak stress (MPa) | Allowable/SF (MPa) | MoS | Comment |
|---|---|---:|---:|---:|---|
| CB04 arm | hover, sustained | 0.8 | 15.3 | 18 | |
| CB04 arm | $T_{max}$ + torque | 1.8 | 25.5 | 13 | |
| CB04 arm | 10 g bump, 3 axes | 3.6 | 25.5 | 6.0 | peaks summed; capacity about $16\ \mathrm{N}$ at the tip with SF, $33\ \mathrm{N}$ at yield |
| CB07 strut as built, upright | 2-leg 3 g | 3.9 (layer-normal) | 12.8 | 2.3 | |
| CB07 strut as built, upright | 2-leg 5 g | 6.5 | 12.8 | **0.96** | marginal |
| CB07 strut as built, upright | 1-leg 5 g | 13.0 | 12.8 | **-0.02** | fails screening |
| CB07 strut as built, on its side | 2-leg 5 g / 1-leg 5 g | 7.6 / 15.2 | 25.5 | 2.4 / 0.68 | orientation change alone roughly doubles margin |
| CB07 strut v3 (proposed), upright | 2-leg 5 g / 1-leg 5 g | 5.0 / 10.1 | 12.8 | 1.5 / 0.27 | |
| CB07 strut v3, on its side | 2-leg 5 g / 1-leg 5 g | 5.5 / 11.0 | 25.5 | 3.6 / 1.3 | |
| CB01 bottom plate | 3 g / 5 g / 10 g (tray load + arm couple) | 9.0 / 12.4 / 20.8 | 25.5 | 1.8 / 1.06 / **0.23** | couple is a conservative bound |
| CB01 bottom plate | $T_{max}$ per arm | 8.3 | 25.5 | 2.1 | |
| CB02 top plate | 3 g / 5 g / 10 g | 5.4 / 7.1 / 11.4 | 25.5 | 3.7 / 2.6 / 1.2 | |
| CB09 tray | 3 g floor / strap-pop / lateral y | 1.1 / 1.5 / 1.6 | 25.5 | 21 / 16 / 15 | |
| CB09 tray | 10 g floor / strap-pop / lateral y | 3.8 / 4.9 / 5.2 | 25.5 | 5.7 / 4.2 / 3.9 | hollow posts and 1.2 mm floor are not limiting |

Quasi-static capacity in g (SF applied): strut two-leg landing about $9.8\ g$ upright as built, $16.8\ g$ on its side, $12.7\ g$ upright and $23\ g$ on its side for v3; bottom plate (tray load only) about $37\ g$; tray floor $67\ g$, strap $52\ g$, lateral $49\ g$.

**Reading.** In hover and at 3 g every part has positive margin. The load paths that matter are the landing strut (leg root and flange) and the bottom plate under the arm-root couple at high g. The arm, top plate and tray have comfortable margin at these loads.

## 5. Weak points and recommended changes (numbers are proposals; verify in SolidWorks)

1. **CB07 strut (priority 1).** The leg-to-flange corner is a sharp re-entrant corner and the leg is only $5\times 8\ \mathrm{mm}$. Layers printed upright put the bending stress across the layers. Recommend: (a) **print on its side** (layers along the leg), worth about $\times 2$ margin; (b) leg $7\times 10\ \mathrm{mm}$ (flush with the flange width) and flange outward length $13\to 16.5\ \mathrm{mm}$ (I ran this as variant v3: mass $+1.16\ \mathrm{g}$ per strut, $+4.6\ \mathrm{g}$ total; FE layer-normal stress down $\approx 20$ to $45\%$); (c) fillet radius $\ge 1.5\ \mathrm{mm}$ at the leg root (CAD fillet failed on the open edge loop, so not FE-tested; a gusset variant v2 lowered layer-normal stress but raised in-plane peaks at the side corner, so it is not recommended as drawn). The bolt-supported case is then governed by the flange: the nut-pocket ceiling is only $3.6-2.0=1.6\ \mathrm{mm}$ thick; raising it to $2.4\ \mathrm{mm}$ (flange $4.4\ \mathrm{mm}$ or shallower pocket) cuts ceiling bending stress by about $(1.6/2.4)^2=0.44$ [est, not FE-checked]. Single-leg 5 g landing is still marginal even for v3 upright.
2. **CB01 bottom plate.** Peak stress sits in the thin ribs along the long edges (e.g. near $(\mp4,\pm27.8)$) where the 1.2 mm border meets the hex lattice, driven by the bolt-couple bound. Recommend border $1.2\to1.6\ \mathrm{mm}$ along $y=\pm29$ and widening the solid band near each clamp pair; expect roughly $-20$ to $-30\%$ peak [est]. Minimum rib width measured from the STEP: no region thinner than $1.2\ \mathrm{mm}$ (`data/thin.json`); top plate no thinner than $1.4\ \mathrm{mm}$. Hex-to-ring necks were not the peak locations (peaks are 1 to 1.6 MPa per N).
3. **CB04 arm geometry (print-ability, not stress).** The lead-groove edge ($y=3.1$ to $6.1$) meets the tapering outline where half-width is about $6.7\ \mathrm{mm}$ at $x\approx56$, leaving a **$0.63\ \mathrm{mm}$ wall** (opening analysis loses material at $2\times0.4$ to $2\times0.6\ \mathrm{mm}$ near $x=53$ to $56$). Recommend `groove_y` $4.6\to4.0$ and groove width $3\to2.6\ \mathrm{mm}$ (wall $\approx1.4\ \mathrm{mm}$, lead 2.5 mm assumed). The first cassette nut trap ends about $0.56\ \mathrm{mm}$ from the start of the I-channel ($x=55.5$); start the channel at $x\approx57$.
4. **Bolted clamps (creep).** Head bearing area $\tfrac{\pi}{4}(5.5^2-3.4^2)=14.7\ \mathrm{mm^2}$; a $150\ \mathrm{N}$ preload gives $10.2\ \mathrm{MPa}$ (washer, OD 7 mm: $5.1\ \mathrm{MPa}$), close to the $15.3\ \mathrm{MPa}$ sustained allowance; $300\ \mathrm{N}$ gives $20\ \mathrm{MPa}$, which exceeds it. Use M3 washers under heads on PLA, hand-snug torque about $0.06$ to $0.09\ \mathrm{N\,m}$ ($T\approx0.2\,d\,F$ [assm]), and re-check tightness after the first flights. Arm slip against yaw is not a concern: friction capacity about $0.4$ to $0.6\ \mathrm{N\,m}$ versus demand about $0.04\ \mathrm{N\,m}$ at $T_{max}$ [est, $\mu=0.3$].
5. **Vibration, not strength.** Arm first bending mode (13.5 g tip mass) is $291$ to $374\ \mathrm{Hz}$ depending on clamp assumption (`data/arm_modal.json`; scales by about $\times1.16$ if $E=3.1\ \mathrm{GPa}$). Estimated hover prop frequency (momentum scaling with $C_T=0.10$ to $0.15$ [assm]): $289$ to $354\ \mathrm{Hz}$ (`arm_mode_vs_hover.png`). The 1x motor/prop vibration at hover may excite the arm. Flag for the controls side (gyro filtering, RPM filter) and for a hover accelerometer test. In-plane mode $462$ to $738\ \mathrm{Hz}$. Tray with battery as a rigid lump: about $315\ \mathrm{Hz}$ (upper bound).

## 6. Hard landing and drops

Quasi-static 3 g and 5 g are mild for a stiff PLA frame. For a linear spring of peak compression $s$ and peak deceleration $n g$, the equivalent drop height is

$$h=\left(\tfrac{n}{2}-1\right)s,\qquad v=\sqrt{2gh}.$$

With $s=2\ \mathrm{mm}$ [assm], $n=5$ gives $h=3\ \mathrm{mm}$ ($0.24\ \mathrm{m/s}$); $n=10$ gives $8\ \mathrm{mm}$ ($0.40\ \mathrm{m/s}$); $n=20$ gives $18\ \mathrm{mm}$ ($0.59\ \mathrm{m/s}$) (`data/hand.json`). So the capacities above cover soft touchdowns only; a hard-floor drop of tens of centimetres will exceed them unless the feet or ground are compliant. The strut leg alone is very stiff ($0.0006\ \mathrm{mm/N}$ vertical), so any real stopping distance comes from plate flexure and ground compliance. Consider compliant foot pads (TPU) as a design option.

## 7. Items not resolved and decisions for the project lead

- Print orientation and filament brand/infill (drives Z allowable and mass).
- Whether to adopt strut v3 and print on its side (adds about 4.6 g total).
- Accept or revise the groove/channel and border changes in item 2 and 3 (small mass effect).
- Prop retention and motor pattern issues: see `prop_retention_2026-12-21.md` (frame hole pattern $\varnothing9$ circle versus $9\times9$ square, motor height including shaft, M2 prop screws on a $\varnothing5\ \mathrm{mm}$ circle).
- All results to be re-checked in SolidWorks with real contact, preload and measured print properties; a coupon test of the chosen PLA would replace the assumed allowables.

Supporting files: `data/` (JSON/CSV), `scripts/` (gmsh/CalculiX drivers, rerunnable with the FreeCAD bundle), PNGs in this folder.
