# Motor fit research: iFlight XING2 1404 3000KV (2026-12-21)

Status: research findings, **proposed**; nothing here is approved or hardware-verified. Author: motor-fit-research-agent. Related: [[BOM]], [prop retention screening](structural/prop_retention_2026-12-21.md), [[UNRESOLVED_INTERFACES]]. Machine-readable values: [motor_fit_params_2026-12-21.json](motor_fit_params_2026-12-21.json).

## 1. Bottom line

1. **The frame pattern is a $\varnothing 9\ \mathrm{mm}$ bolt circle (four M2 holes on a cross), not a $9\times 9\ \mathrm{mm}$ square.** I measured the manufacturer's drawing (reproduced in the Rotorama manual): the hole-to-hole span across the base view is $\approx 9.1\ \mathrm{mm}$ when scaled against the $\varnothing 19.9\ \mathrm{mm}$ outline, and the dimension is annotated "$\varnothing 9$, 4-M2". A $9\times9$ square would have a $12.7\ \mathrm{mm}$ diagonal, $\approx 40\%$ larger, which the drawing clearly does not show. Confidence: **high** for circle, $\pm0.3\ \mathrm{mm}$ on diameter (measured from a 500 px image). The iFlight shop text "9*9 $\varnothing 2$" is a loose label for the same hole set (vendor claim, geometry not stated).
2. **CB05 as built (holes at $\pm4.5,\pm4.5$, radius $6.36\ \mathrm{mm}$) does not match.** It needs changing before the cassette is printed. Recommended: radial slots that cover both patterns (section 6).
3. **Height:** the $18.4\ \mathrm{mm}$ **includes** the shaft/nub features; the body is about $13.5\ \mathrm{mm}$ from base to bell-top face. The CAD ($18.4$ body $+4$ shaft $=22.4$) is about $8\ \mathrm{mm}$ too tall. The prop plane is about $14.4\ \mathrm{mm}$ above the motor base at most.
4. **Open and important:** on the drawing the $\varnothing1.5\times4\ \mathrm{mm}$ pin appears on the **base** side, and the bell side shows only a $\varnothing2\ \mathrm{mm}$ nub about $0.9\ \mathrm{mm}$ high. That contradicts the CAD (shaft sticking up through the prop). Needs a caliper look at the real motor. If true, a 1.5 mm-bore press-fit prop has nothing to centre on, and prop retention rests on the $\varnothing5$ M2 bell pattern (see section 5).

## 2. Source ledger

| ID | Source | Type | Date checked |
|---|---|---|---|
| S1 | [iFlight shop XING2 1404 page](https://shop.iflight.com/product-cat123/xing2-1404-toothpick-ultralight-build-unibell-pro1482) | manufacturer | 2026-12-21 |
| S2 | [iFlight XING2 1404 3000Kv user manual (Rotorama PDF)](https://www.rotorama.com/assets/docs/84b07d19c390b5b7ffc8f34924bb2c25/47588-1/manual-xing2-1404-3000kv-en.pdf), spec table and drawing (I extracted and measured the embedded drawing image) | importer reproducing manufacturer data and drawing | 2026-12-21 |
| S3 | [ReadyMadeRC Gemfan 3016 1.5 mm listing](https://www.readymaderc.com/products/details/86709-gemfan-3016-hurricane-pc-3-blade-1-5mm-clear-gray) and several retailer pages via search (GetFPV, BETAFPV, RaceDayQuads) | retailer | 2026-12-21 |
| S4 | BETAFPV 1404 4500KV / 3800KV listings ([GetFPV](https://www.getfpv.com/betafpv-1404-brushless-motor-1pc-4500kv.html), [BETAFPV](https://betafpv.com/products/1404-3800kv-brushless-motors)), search excerpts only | retailer/vendor, other motor | 2026-12-21 |
| S5 | EMAX ECO Micro 1404 3700KV ([RotorGeeks](https://rotorgeeks.com/emax-eco-micro-1404-3700kv)), search excerpt only | retailer, other motor | 2026-12-21 |

Not retrievable: GetFPV and iflight-rc.eu pages returned 403/429 to the fetch tool; no official STEP file found (a GrabCAD "iFlight XING2 1404" model exists but is a placeholder of unknown accuracy and was not downloaded; do not trust it for dimensions without a caliper check). No log-ins were used.

## 3. Findings by question

### 3.1 Frame mounting pattern

| Item | Value | Basis | Confidence |
|---|---|---|---|
| Holes | 4x M2 | S1, S2 | high |
| Pattern | $\varnothing 9\ \mathrm{mm}$ circle, holes on a cross (0, 90, 180, 270 deg in the base view) | S2 drawing, measured | high (circle), medium-high (exact 9.0) |
| Square equivalent | side $9/\sqrt2 = 6.36\ \mathrm{mm}$ | derived | high given the circle |
| Hole size (shop) | $\varnothing 2\ \mathrm{mm}$ holes (shop text) | S1 | medium; thread is M2, tap drill is $\approx 1.6\ \mathrm{mm}$, so $\varnothing2$ is a nominal label |
| Thread depth | **not published** | none | unknown; caliper/depth-gauge check |
| Screws supplied | 4x M2x5 and 4x M2x7 | S1, S2 | high |

Corroboration: BETAFPV's 1404 4500KV is listed with "4-M2 $\varnothing 9$" mount holes and its 3800KV with a choice of $\varnothing9$ or $\varnothing12$ mount (S4, search excerpts). So the "$\varnothing9$ circle" convention is normal for 14xx micro motors; the EMAX 1404 is reported as $9\times9$ (S5), so a square pattern does exist on some 1404s, which is why the shop's "9*9" label misled. Pattern knowledge of other brands does not change the XING2 result, which comes from its own drawing.

Calculation (LaTeX): for a bolt circle of diameter $d=9\ \mathrm{mm}$ the hole centres sit at radius $r=d/2=4.5\ \mathrm{mm}$, and the equivalent square side is $s=d/\sqrt{2}\approx 6.36\ \mathrm{mm}$. The CB05 square pattern has half-diagonal $r_{sq}=4.5\sqrt{2}=6.36\ \mathrm{mm}$, so the holes are $\Delta r = 6.36-4.5=1.86\ \mathrm{mm}$ too far out.

### 3.2 Height, shaft

From the S2 side view (dimensions from the drawing; interpretation mine):

| Feature | Value | Confidence |
|---|---|---|
| Overall $18.4\ \mathrm{mm}$ | spans bell-side nub tip to shaft end; the manual states "including shaft" | high |
| Bell-top face to base | $13.5\ \mathrm{mm}$ (drawing dimension) | high |
| Bell-side nub | $\varnothing 2\ \mathrm{mm}$, height by subtraction $18.4-13.5-4.0\approx0.9\ \mathrm{mm}$ | medium (derived, consistent) |
| Prop-mount boss on bell | $2\ \mathrm{mm}$ thick (drawing) | medium |
| Pin | $\varnothing 1.5\ \mathrm{mm}$, $4\ \mathrm{mm}$ protrusion; **drawn on the base side** | geometry/dimension high; which side is the question |

The arithmetic $13.5+4+0.9=18.4$ closes, which is why I trust the 13.5. The manual's text calls it "shaft $\varnothing1.5$, protrudes 4 mm" without side. Reading A (CAD assumption): a 4 mm pin rises above the bell, giving body $=14.4\ \mathrm{mm}$. Reading B (drawing as I read it): pin below the base, nub above. In both readings the bell top is $13.5$ to $14.4\ \mathrm{mm}$ above the motor base, so the top-of-bell number is robust; only the pin location differs. Confidence reading B: **medium-low** (a drawing view-orientation convention, not a statement); the caliper check settles it.

### 3.3 Diameters

Overall $\varnothing19.9\ \mathrm{mm}$ (S1, S2; high). Stator $14\times4\ \mathrm{mm}$ (S2; high). Bell outer is the $19.9\ \mathrm{mm}$ envelope (7075 Al, unibell, rubber O-ring between bell and stator, S2). Bearings $5\times2\times2.5\ \mathrm{mm}$ (S2; one retailer says $2\times5\times2.5$, same part). Base-plate/mount-ear footprint: not published (the base view shows the four lugs inside the $\varnothing19.9$ outline; measure).

### 3.4 Prop mounting on the bell and the Gemfan hub

- **Motor side:** 4x M2 on a $\varnothing 5\ \mathrm{mm}$ circle (S2 drawing; I measured $\approx4.9\ \mathrm{mm}$, cross pattern). High confidence for $\varnothing5$. Manual: "use a propeller that matches the $\varnothing1.5$ shaft and the motor bell mounting"; screws must not reach the winding.
- **Gemfan Hurricane 3016, 1.5 mm variant (S3):** bore $1.5\ \mathrm{mm}$, "Press-fit/T-Mount", centre thickness $5.5\ \mathrm{mm}$, $76.49\ \mathrm{mm}$ disc, 3 blades, $\approx1.18\ \mathrm{g}$ each (BETAFPV lists $1.24\ \mathrm{g}$); "recommended motor 1303-5000KV", adaptive range 1108-1303. **Hub diameter and any screw-hole pattern are not published.** No retailer lists screw holes. Confidence that the hub has no $\varnothing5$ M2 pattern: medium (absence of evidence). BETAFPV lists its 1404 as using a 1.5 mm Gemfan 3016 (previous agent finding), and says its 1.5 mm shaft needs M2 screws to lock props (S4), a different motor.
- CAD hub diameter $9\ \mathrm{mm}$ stays a **placeholder**.

Implication: a plain press-fit 3016 has no documented way to be retained on this bell. See the prop retention report; the safest research outcome is "get a prop that is documented for a $\varnothing5$ M2 pattern, or confirm the Gemfan hub by caliper before buying". This research does not change that.

### 3.5 Leads, weight, props, current

| Item | Value | Source | Confidence |
|---|---|---|---|
| Leads | 3 wires, 120 mm, 26 AWG, no connector | S1, S2 | high |
| Weight | 9.1 g with wires (another retailer: 8.5 g without cable) | S1, S2 | high |
| Voltage | 3S-4S | S1, S2 | high |
| Peak current / power | 13.8 A / 220.8 W (3000KV) | S1, S2 | high (manufacturer claim) |
| Intended props | "around 3 inch", toothpick builds (S2); manufacturer test used a 4030 prop at 16 V: 489 g, 13.8 A at 100 % | S2 | high as claim; the test prop is not our 3016 and the voltage is 4S, not 3S |
| Interphase resistance | 309 mOhm | S2 | manufacturer claim |

## 4. CAD values to use now (proposed)

| Parameter | Current | Recommended | Note |
|---|---|---|---|
| motor pattern | `motor_pattern = 9.0` interpreted as square | **new `motor_bcd = 9.0`, circle, holes at $(\pm4.5,0),(0,\pm4.5)$ in the motor frame** | keep the slot design below until caliper check |
| `motor_h` | 18.4 (body) | **13.5** (base to bell-top face) | prop-plane reference 13.5 to 14.4 |
| `motor_shaft_h` | 4.0 above body | **0.9 above bell (nub, $\varnothing2$)**; 4.0 pin **below** base ($\varnothing1.5$) | reading B, medium-low; model pin as a separate feature so it can be flipped |
| `prop_seat` | 0.5 | **0.9** (hub clear of the nub) until retention known | conservative for clearance |
| prop hub | $\varnothing9\times5.5$ | keep $5.5$ thick (published), $\varnothing9$ placeholder | hub diameter unknown |
| prop screw circle | n/a | $\varnothing5$, 4x M2 | for the retention design |

Effect: prop plane drops from $z_{motor}+18.4$ to about $z_{motor}+13.5\ \mathrm{to}\ 14.4$; the hatch/prop clearance numbers improve by about $4$ to $5\ \mathrm{mm}$ versus the current model (check the current model's 22.4 total).

The current cassette already has a $\varnothing7$ central bore and a $5\ \mathrm{mm}$ stack ($3$ base $+\ 2$ boss), so a $4\ \mathrm{mm}$ base-side pin clears with no change under reading B.

## 5. Caliper checklist on the delivered motor (before printing CB05 for real)

1. Base: measure the hole-centre to hole-centre span on both axes. Expect $\approx9.0\ \mathrm{mm}$ opposite pairs (circle) and $\approx6.4\ \mathrm{mm}$ between neighbours. Record any $12.7$ or $9.0$ neighbour spacing.
2. Thread depth in the base holes (depth rod or a measured screw): needed to pick screw length. Rule: engagement $\ge 1.5\times$ thread diameter, tip must stay out of the winding.
3. Which side the pin is on; pin length and diameter; bell-side nub diameter and height.
4. Height from base to bell-top face, and overall.
5. Base lug footprint (largest diameter touching the cassette seat).
6. Bell prop holes: circle diameter ($\approx5$) and thread (M2), depth.
7. Gemfan hub: bore, hub diameter, thickness, whether any holes exist, and whether a $\varnothing2$ nub would clear the $1.5\ \mathrm{mm}$ bore.
8. Lead length and exit position on the base (wire routing vs the cassette bore).

## 6. Cassette strategy tolerating both patterns

Since the motor can be clocked about its axis freely (only the lead exit moves), orient it so the circle holes lie on the $45^\circ$ diagonals of the cassette. Then each square hole ($r=6.36$) and each circle hole ($r=4.5$) lies on the same radial line, and **one radial slot per corner covers both**:

- Slot axis at $45^\circ,135^\circ,225^\circ,315^\circ$ from the cassette axes.
- Slot centreline from $r_1=4.5$ to $r_2=6.36\ \mathrm{mm}$ (travel $\Delta r=1.86\ \mathrm{mm}$), width $2.2\ \mathrm{mm}$ (the existing M2 clearance), overall slot length $L=\Delta r+2.2\approx4.1\ \mathrm{mm}$ (outer edge at $r=7.46\ \mathrm{mm}$, inner edge at $r=3.4\ \mathrm{mm}$).
- Counterbore (underside) as a matching slot of width $4.2$, depth $1.5\ \mathrm{mm}$ (existing values). For nylon M2 pan heads (typical $\varnothing\approx4$) this is a fit; check the actual heads.
- Inner edge at $r=3.4$ is within the existing $\varnothing7$ bore ($r=3.5$): reduce the bore to $\varnothing6$ ($r=3.0$) to keep a $0.4\ \mathrm{mm}$ web. A $4\ \mathrm{mm}$, $\varnothing1.5$ pin still clears. Lead relief: keep the relief but not larger.
- Boss: outer slot edge $r=7.46$ against the current boss $\varnothing16$ ($r=8$) leaves $0.54\ \mathrm{mm}$, too thin for PLA. **Raise `boss_d` to $17.5\ \mathrm{mm}$** (wall $1.29\ \mathrm{mm}$), still inside the $18\ \mathrm{mm}$ cassette width.
- Weakening: four slots add $\approx4\times(2.2\times1.9)\ \mathrm{mm^2}$ of void under the motor lugs; the cassette's load path is the M3 pair at $\pm14\ \mathrm{mm}$, not the motor screws, so strength change is negligible [engineering judgement, not analysed].
- Tolerance: a screw in the slot self-locates at whichever radius the motor holes demand, so a $\pm0.3\ \mathrm{mm}$ error in the $9.0$ is absorbed.

Trade-off: a motor with the circle pattern is retained by four screws in slots only by clamping friction in the radial direction; use the screw heads' counterbore edge and a drop of threadlocker (manual recommendation), and once the caliper check settles the pattern, print a closed-hole cassette at the true $r$.

## 7. Does CB05 need to change?

**Yes.** With a $\varnothing9$ circle the current $\pm4.5,\pm4.5$ holes are $1.86\ \mathrm{mm}$ off radially and cannot line up. Interim fix: the slot design above (clocked $45^\circ$). If the caliper check shows the circle, replace the slots with four holes at $r=4.5$ on the $45^\circ$ diagonals. If it unexpectedly shows a $9\times9$ square, the slots already fit. I did not edit Mechanical/ or PDR/ (restricted); these are recommendations for the CAD agent.

## 8. Limits and unresolved

- Drawing measured from a 500x476 px JPEG: $\pm0.3\ \mathrm{mm}$.
- Pin side (reading A versus B), hub geometry, thread depth, base-lug footprint: unverified.
- No prop thrust or current for the 3016 on this motor on 3S: not established; the manufacturer's data is a 4030 prop at 16 V.
- Nothing here validates fit, retention or flight safety.
