# Propeller retention, Q-01 (item 10) - Gemfan Hurricane 3016 (1.5 mm) on iFlight XING2 1404 3000KV

**Date:** 2026-12-21. **Status:** research note, proposed; not an approval. Prepared by the structural-analysis agent for the project lead. Source access dates are 2026-12-21. Nothing here has been tested on hardware.

Labels used: **[verified]** = stated by a primary or near-primary source I read; **[retailer claim]** = retailer or reseller listing; **[community]** = forum post; **[estimate]** / **[assumption]** = mine; **[unresolved]** = not established.

## 1. Short answer

There is no prop nut and no threaded shaft on this motor. The shaft is a plain $\varnothing 1.5\ \mathrm{mm}$ pin that protrudes $4\ \mathrm{mm}$. The manufacturer's data says the propeller is meant to be fixed with **four M2 screws into the motor bell** (on a $\varnothing 5\ \mathrm{mm}$ circle), and the motor ships with M2 screws. What is **not** established is whether the Gemfan Hurricane 3016 1.5 mm hub has matching screw holes. Retailers describe it as "press-fit / T-mount" and do not give a hole pattern. Until that is confirmed the retention scheme is unresolved, and a press-fit-only installation should not be flown (reasons in section 4).

Recommended scheme (proposed): hub centred on the 1.5 mm shaft, **hub flange screwed to the bell with the four M2 screws on the $\varnothing 5\ \mathrm{mm}$ circle**, screw length chosen from the measured hub-flange thickness (rule in section 5). If the Hurricane hub has no screw holes, change the prop to one that is documented for this bell pattern, or ask the vendor (questions in section 6).

## 2. Verified facts

| Item | Value | Source and label |
|---|---|---|
| Shaft | $\varnothing 1.5\ \mathrm{mm}$, protrudes $4\ \mathrm{mm}$ | iFlight XING2 1404 3000Kv user manual (importer Rotorama, reproduces the manufacturer's data and drawing), section 1.2 and 1.3 [verified, near-primary] |
| Propeller mounting | "4x M2 on the bell ($\varnothing 5\ \mathrm{mm}$ circle according to drawing)" | same manual, section 1.2 [verified, near-primary] |
| Frame mounting | "4x M2; manufacturer states 9 x 9 mm (drawing shows a $\varnothing 9\ \mathrm{mm}$ circle)" | same manual [verified wording, geometry ambiguous - see section 7] |
| Package | $4\times$ M2x5 and $4\times$ M2x7 screws; no prop nut, no adapter | same manual; iFlight shop listing for the Unibell version also lists 4 x M2x7 and 4 x M2x5 [verified] |
| Overall size | $\varnothing 19.9 \times 18.4\ \mathrm{mm}$ **"including shaft"**, 9.1 g with leads | same manual; iFlight shop gives the same figures [verified] |
| Prop-mount warning | "propeller screws must not touch the winding or obstruct rotation"; "use a propeller that matches the $\varnothing 1.5\ \mathrm{mm}$ shaft and the motor bell mounting" | same manual, section 3.4 [verified] |
| Frame screws | choose 5 or 7 mm so the screw "does not reach the stator winding"; medium threadlocker recommended | same manual, section 3.1 [verified] |
| Hurricane 3016 hub | bore 1.5 mm, centre thickness 5.5 mm, disc $\varnothing 76.49\ \mathrm{mm}$, 1.18 g | multiple retailer listings (GetFPV, Kiwiquads, RaceDayQuads) [retailer claim] |
| Hurricane 3016 mounting | "Press-fit / T-Mount" (1.5 mm); one retailer adds "pressfit or with M2 screws; screws always recommended especially on powerful setups" | retailer listings [retailer claim]; I could not open Gemfan's own datasheet |
| Similar-motor practice | BETAFPV says its 1404 keeps a plain 1.5 mm shaft "instead of thread shaft for saving weight, which means it needs M2 screws to lock props"; its 4025 1.5 mm props are described as secured with M2 screws | BETAFPV product pages (search result excerpts) [vendor claim, other motor] |
| Community | M2x7 prop bolts fit "about 90 percent of T-mount props"; press-fit users report prop sticking or e-clip/shaft push-through risk | IntoFPV forum threads [community, weak] |

Sources: iFlight XING2 1404 3000Kv manual (Rotorama PDF, `rotorama.com/assets/docs/.../manual-xing2-1404-3000kv-en.pdf`); iFlight shop page `shop.iflight.com/product-cat123/xing2-1404-toothpick-ultralight-build-unibell-pro1482`; Rotorama product page; GetFPV, Kiwiquads, RaceDayQuads and BETAFPV listings. GetFPV and BETAFPV pages returned HTTP 403/429 to direct fetch, so their wording comes from search excerpts only.

## 3. What is unresolved

1. **[unresolved]** Does the Hurricane 3016 1.5 mm hub carry clearance holes on a $\varnothing 5\ \mathrm{mm}$ circle (four holes, or two)? No listing gives a pattern.
2. **[unresolved]** Thread depth of the M2 holes in the bell, and whether M2x5 or M2x7 is the intended prop screw. The manual only says the screw must not touch the winding.
3. **[unresolved]** Hub flange thickness at the screw holes (the 5.5 mm figure is the centre thickness).
4. **[unresolved]** Whether the manufacturer approves press-fit only. The manual does not.
5. **[unresolved]** Gemfan's own datasheet (retailers echo "recommended motor 1303-5000", "adaptive 1108-1303"; 1404 is outside that text, although BETAFPV lists 1404 as compatible with a 1.5 mm Gemfan 3016).

## 4. Why a press fit alone is not recommended

Axial: the prop's thrust tries to lift it off the bell. At the screening maximum thrust $T_{max}\approx 1.0\ \mathrm{N}$ (about 100 gf, from `PDR/supporting/calculations/propulsion_screening.md`, a low-confidence scaling) with a safety factor of 2, the retention requirement is only about $2\ \mathrm{N}$, but the press-fit holding force is unspecified and drops after a few removals or a crash.

Torque (the real driver): with yaw coefficient $k_Q = Q/T \approx 0.006\text{ to }0.01\ \mathrm{m}$ (the simulation uses 0.006, an assumption; I use 0.01 for margin), the prop torque at $T=1\ \mathrm{N}$ is

$$Q = k_Q\,T \approx 0.01\ \mathrm{N\,m}.$$

A friction press fit on a shaft of radius $r_s=0.75\ \mathrm{mm}$ must therefore carry a tangential force

$$F_t=\frac{Q}{r_s}\approx\frac{0.01}{0.00075}\approx 13\ \mathrm{N}$$

at the shaft surface. With $\mu\approx0.3$ [assumption] this needs a radial contact force $N\approx 44\ \mathrm{N}$ over the $4\ \mathrm{mm}$ engagement, that is a contact pressure near

$$p=\frac{N}{\pi d L}=\frac{44}{\pi\cdot1.5\cdot4}\approx 2.3\ \mathrm{MPa},$$

which depends entirely on an unspecified interference and on the hub plastic creeping. On a throttle chop the prop inertia reverses the load. By contrast, four M2 screws on a $\varnothing 5\ \mathrm{mm}$ circle (lever arm $2.5\ \mathrm{mm}$) carry the same torque with a total tangential force of about $Q/2.5\ \mathrm{mm}=4\ \mathrm{N}$, a negligible load for M2 screws. These are screening estimates, not a retention test.

## 5. Recommended scheme and CAD implications (proposed)

1. **Retention:** hub seated flat on the bell, centred by the 1.5 mm shaft, fixed by the four M2 screws into the bell. Fit left-hand/right-hand props per motor position. Apply a small amount of medium threadlocker only on the screw threads (the manual recommends it for the frame screws; keep it out of the bearing). Inspect screw tightness before every flight (the manual says check regularly).
2. **Screw length rule** (rule of thumb, [assumption]; confirm against the vendor's thread depth):

$$L_{screw} = t_{flange} + L_{e},\qquad L_e \ge d = 2\ \mathrm{mm}\ \text{(aluminium bell)},\qquad L_{screw} \le t_{flange} + D_{thread} - 0.5\ \mathrm{mm}$$

where $t_{flange}$ is the hub flange thickness at the holes and $D_{thread}$ the bell thread depth. Choose between the supplied M2x5 and M2x7 only after measuring $t_{flange}$; a screw that is too long can reach the winding (manual warning).
3. **No prop nut is needed**, so the open item "nut engagement versus 5.5 mm hub" in `UNRESOLVED_INTERFACES.md` item 2 is replaced by "screw engagement versus hub flange thickness". Shaft engagement in the hub is at most $4/5.5\approx 0.73$ of the hub centre thickness, so the shaft does not protrude through the hub; clearance above the hub is therefore set by the hub, not the shaft.
4. **CAD items to check (the lead owns the CAD; I changed nothing):**
   - The CAD motor model builds `motor_h = 18.4` mm as the **body** and then adds the 4 mm shaft on top (`build_motor`), so it is 22.4 mm tall. The manual says $18.4\ \mathrm{mm}$ **includes** the shaft, which would make the body about $14.4\ \mathrm{mm}$ and the prop plane up to $4\ \mathrm{mm}$ lower than modelled. Verify with calipers on the delivered motor before the arm, hatch and prop-clearance numbers are trusted.
   - `prop_seat = 0.5` mm gap between the bell top and the hub bottom. With screw retention the hub bears on the bell, so this should be $0$.
   - Prop mount pattern on the bell is $\varnothing 5\ \mathrm{mm}$ (square side about $3.5\ \mathrm{mm}$ if the holes are on a square); the CAD has no prop-screw features.
   - The CAD uses an M2x6 motor screw (`len_m2 = 6`), a length that is not in the motor kit (M2x5 and M2x7). Recheck against the cassette counterbore depth and the bell thread depth.
   - Winding clearance: the M2 frame screws must not reach the winding (manual section 3.1), which limits the screw length through the 3 mm cassette.

## 6. Questions to ask the vendor (iFlight or the retailer; also Gemfan)

1. For the XING2 1404 3000KV Unibell: what is the thread depth of the four bell M2 holes, what is the recommended prop screw length (M2x5 or M2x7), and what tightening torque?
2. Does the Gemfan Hurricane 3016 1.5 mm hub have four (or two) M2 clearance holes on a $\varnothing 5\ \mathrm{mm}$ circle, and what is the flange thickness at the holes? If not, which Gemfan or other 3-inch tri-blade prop is recommended for the XING2 1404 bell pattern?
3. Is press-fit only (no screws) an approved installation for this motor?
4. Frame mounting: is the pattern a $\varnothing 9\ \mathrm{mm}$ bolt circle or a $9\times9\ \mathrm{mm}$ square (see section 7)?
5. Is $18.4\ \mathrm{mm}$ the overall height including the 4 mm shaft?

## 7. Related interface warning found while reading the manual

The importer's manual says the manufacturer states "9 x 9 mm" for the frame mounting but the drawing shows a **$\varnothing 9\ \mathrm{mm}$ circle** (dimension marked "4-M2"). The CAD and BOM use a $9\times 9\ \mathrm{mm}$ **square** (hole circle $\varnothing 12.7\ \mathrm{mm}$). If the true pattern is a $\varnothing 9\ \mathrm{mm}$ circle, the four holes sit on a square of side $9/\sqrt{2}\approx 6.4\ \mathrm{mm}$ and the cassette holes will not line up. This should be measured on the delivered motor before the cassette (CB05) is printed; I mark it **[unresolved, potentially affects CB05 and the fit-check print]**.

## 8. Limits

Retailer excerpts are not manufacturer documentation; the Gemfan datasheet was not obtained. The numbers in section 4 use an assumed torque coefficient and friction coefficient. No claim of compatibility, safety or airworthiness is made.
