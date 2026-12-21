# Integration findings: purchased components against the printed Concept B parts

**Status: PRELIMINARY, 2026-12-20.** Produced by the component-integration agent. Nothing here is approved, verified by test, or a fit check. Printed geometry is the FreeCAD Concept B master (read-only dump `freecad_B_dump.json`, concept geometry, not released drawings). Component geometry is limited to published values in `PDR/supporting/research/component_data.json` (manufacturer/retailer claims). Every number below is computed by `PDR/scripts/integration/integ_geom.py` and stored in `integration_numbers.json`.

Local part labels used on the drawings: P1 BottomPlate, P2 TopPlate, H1 Hatch, A1 Arm, C1 MotorCassette, S1 Skid (align with the released drawing IDs later). Units: mm, SI.

Placement self-check: arm FL local point at $u=32.044$ lands at $(46.700, 46.700)$ (residual $0.0002$ mm); cassette M3 bolt pitch $19.0$ lands on the arm holes at $u=22.544$ and $41.544$. The assembly scenes therefore reproduce the master.

## 1. Interfaces confirmed (pattern or position only)

These are positional matches between printed geometry and published values. Hole diameters were not published for the AIO (printed $2.2$ is an assumed clearance); the motor hole diameter is published as $2.0$. A pattern match is **not** a fit verification.

| Interface | Printed | Published | Result |
|---|---|---|---|
| AIO FC mount pitch, P2 posts | $\pm13$ so $26.0 \times 26.0$ | $26 \times 26$ | match, $\Delta=26.0-26=0$ |
| Motor M2 pattern, C1 | $\pm4.5$ so $9.0 \times 9.0$ | $9 \times 9$, 4x M2 | match, $\Delta=9.0-9=0$ |
| C1 to A1 bolts | $19.0$ pitch | internal | arm holes at $22.544$, $41.544$ coincide |
| S1 to P1 | bolts $x=\pm14$, plate holes $(\pm14,\pm27)$ | internal | match |
| H1 to P2 lugs | holes at $y=\pm24$ in both | internal | match |
| Bay height | bay $21$ vs pack $20$ | pack $20$ (seller) | $1.0$ above pack |

## 2. Mismatches and defects found in the printed geometry (for the mechanical owner)

1. **Battery rail gap contradicts its own parameter.** Rails give an inner gap of $30$ mm, so $(30-28)/2=1.0$ mm per side. The parameter `batt_clear = 3` mm per side implies $28+2\times3=34$ mm. Either the rails or the parameter are wrong. A real pack with shrink-wrap tolerance may not slide in at $1.0$ mm. (Pack width is a seller figure, not measured.)
2. **M2 holes breach the cassette boss.** Hole centres lie at $r=\sqrt{2}\times4.5=6.364$ mm; with hole radius $1.1$ the outer reach is $7.464$ mm against boss radius $7.0$ mm, so each hole notches the boss edge by $0.464$ mm. The wall to the $7$ mm bore is $6.364-1.1-3.5=1.764$ mm. Visible in render `01b`.
3. **M2 screw access is blocked.** The cassette sits directly on arm A1 (arm top = cassette underside). The four M2 holes at $(u,v)=(27.544,\pm4.5)$ and $(36.544,\pm4.5)$ lie over solid arm; the arm has no M2 clearance holes (nearest arm hole is $6.727$ mm from a hole centre). Screws inserted from below, the usual route, have no path. The cassette bore ($7$ mm) is through, with the arm top as its floor, so any motor bottom feature (shaft end, retaining hardware) has $0$ mm of room below the mounting face. Motor bottom protrusion is not published.
4. **M2 reach is unverified and probably short.** Stack at the M2 holes is $3+2=5$ mm of printed material. The supplied M2x5 screw has no net length past the cassette top; M2x7 gives at most $2$ mm. Motor thread depth is not published.
5. **M3 cassette bolts sit under the motor.** The bolt holes are $9.5$ mm from the motor axis (motor radius $9.95$). The gap between cassette base top ($z=-1.5$) and motor underside ($z=0.5$) is $2.0$ mm, whereas a nominal M3 socket head (ISO 4762) is about $3$ mm tall. Low-profile heads or insertion from below are needed; the arm is directly on the bottom plate, so access to the underside nut position is a further TBD. The arm holes are $3.4$ mm clearance holes, so a nut or insert is required and is not designed.
6. **FC placeholder overlaps the hatch cavity and has zero vertical margin.** The $32\times32$ placeholder corner has $x+y=32.0$ against the cavity chamfer at $31.737$; each corner protrudes with legs of $0.263$ mm, total $4\times\tfrac12(0.263)^2\times8=1.1$ mm$^3$. FC top $z=24.5$ equals the cavity ceiling $24.5$, so vertical clearance is $0.0$ mm. Both depend on the placeholder (outline and height unpublished), so this is a sizing flag, not an FC fact.
7. **Hatch to prop plan gap is $3.757$ mm.** Prop centre $(46.7,46.7)$ to hatch chamfer line $x+y=34$ is $(93.4-34)/\sqrt{2}=42.002$ mm; minus prop radius $38.245$ gives $3.757$ mm. The prop plane ($z=20.4$) lies inside the hatch z-range $13.5$ to $26.1$, so this plan gap is the only separation. Prop blade thickness and flex are not published. Adjacent props are $93.4-76.49=16.91$ mm apart.
8. **Prop retention and stack-up are not demonstrated.** Shaft protrusion is $4$ mm; hub thickness $5.5$ mm; the model assumes a $1.5$ mm gap (`prop_gap`, an assumption). With that gap the shaft engages $2.5$ mm of the hub; seated on the bell it engages $4$ mm. Retention method is not published.
9. **Clamp posts are close to the rails.** Arm clamp posts clear the rails by only $0.713$ mm and the battery footprint by $3.713$ mm (plan). Arm A1 itself is $1.738$ mm from the rails in plan, with overlapping z-range.

## 3. Unverified or not designed

- **Strap**: width $10$ mm published; slots are $3\times16$ mm at $x=\pm22$ (margin $3$ mm each side), thickness unpublished, length marked TBC. The slots lie inside the pack footprint and the clearance above the pack is only $1.0$ mm, so the routing is not obvious. **No route is drawn.**
- **XT30 and balance-lead exit**: pack length equals plate length ($64$ mm, $0$ overhang) and no cut-out or guide exists. Balance connector type is not stated by the seller. **No wiring route has been designed.**
- **AIO**: board outline (non-square with a power tab), hole diameter, height and motor-pad labels are unpublished. The $32\times32$ square is a placeholder.
- **Hatch retention**: $3.4$ mm clearance holes only; no thread or insert, no fastener length.
- **M2/M3 fastener lengths and head styles**: unresolved in the BOM (ANC-05, ANC-07).
- **Prop**: blade shape, hub diameter and swept-disc thickness unpublished (renders use an illustrative $9$ mm hub and $1$ mm disc).

## 4. What the deck must not claim

- That the printed parts "fit" the components, that clearances are verified, or that anything is airworthy or ready to fly. Only pattern positions were compared.
- That the AIO board outline, hole size or height is known, or that the drawn FC block is the FC.
- That the battery slides into the bay (rail gap $1.0$ mm per side against a seller dimension) or that strap or lead routing exists.
- That the motor is screwed to the cassette as designed (items 3 to 5 above).
- That propeller retention is solved, or that $3.757$ mm hatch clearance is safe (blade flex and tip clearance unverified).
- That the component photos are dimensioned, or that the XT30 photo (spare pigtail, proposed) is the lead on the baseline pack. The charger and strap are *proposed*, not selected.
- Any thrust, current or flight claim from these drawings.

## 5. Honest limits of this work

- Envelope models only; no scans, no manufacturer CAD (none was found).
- No FEA, tolerance stack or print-property analysis. PLA print accuracy is not applied to any clearance.
- Printed geometry is the concept master and may change; the Blender scene copies its STL tessellation and link placements at 2026-12-20.
- Overlays use the dump's sketch geometry; $1.5$ mm arm-tip and $3$ mm cassette corner fillets are approximated from the STL/sketch.
- Visual checks were made by inspecting each PNG; there was no automated overlap test beyond the shapely distance checks in `integ_geom.py`.

## Files

Scripts `PDR/scripts/integration/`; numbers `PDR/supporting/mechanical/integration_numbers.json`; overlays `PDR/figures/diagrams/14*.png`; renders `PDR/renders/integration/` (+ `manifest.json`); scene `PDR/blender/PDR_Integration_scene.blend`; component cards `PDR/figures/components/`; image provenance `PDR/supporting/sources/component_image_sources.md`.
