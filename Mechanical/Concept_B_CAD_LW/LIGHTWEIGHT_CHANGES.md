# Concept B lightweight variant (proposed, not approved)

Copy of `../Concept_B_CAD` with three mass-reduction changes. The original is untouched. Drawings, renders, BOM and inspection docs in this folder are stale copies from the original and were not regenerated.

| Change | Detail | Printed mass effect (1.24 g/cm^3, 100% infill upper bound) |
|---|---|---|
| Skids removed | Four struts end in 12 x 10 x 3 mm foot pads; foot screws and nuts deleted. Ground clearance under the tray 8 -> 6 mm | CB08 -9.40 g; strut 2.13 -> 2.31 g each (+0.7 g total) |
| Arm plan taper | Concave cosine taper, 15 mm root width to 10 mm at the motor radius (66.04 mm), regained to 12 mm at the outer cassette bolt | with I-section below |
| Arm I-section | 1.6 mm flanges, 2.4 mm web, open side channels from r = 55.5 to 75.5 mm; the motor lead runs in the channel | CB04 6.53 -> 5.31 g each (-4.9 g total) |

Printed total 109.66 -> 97.01 g (-12.65 g, -11.5%). Assembly envelope 74.8 -> 72.8 mm tall. Interference check: 0 overlapping pairs (before the check script stopped on the deleted skid).

Not verified: print behaviour (side channels need 5 mm bridges), stiffness of the thinner arm, wall where the lead groove meets the taper (about 0.8 mm), the I-channel start next to the first cassette nut trap. Stale: part drawings, renders, BOM, INSPECTION. Edit parameters in `scripts/cb_params.py`; arm outline numbers are in `cb_parts.py` build_arm.
