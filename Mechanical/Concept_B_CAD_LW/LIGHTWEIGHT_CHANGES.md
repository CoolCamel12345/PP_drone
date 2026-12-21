# Concept B lightweight variant (proposed, not approved)

Copy of `../Concept_B_CAD` with three mass-reduction changes. The original is untouched. Drawings, renders, BOM and inspection docs in this folder are stale copies from the original and were not regenerated.

| Change | Detail | Printed mass effect (1.24 g/cm^3, 100% infill upper bound) |
|---|---|---|
| Skids removed | Four struts end in 12 x 10 x 3 mm foot pads; foot screws and nuts deleted. Ground clearance under the tray 8 -> 6 mm | CB08 -9.40 g; strut 2.13 -> 2.31 g each (+0.7 g total) |
| Arm plan taper | Concave cosine taper, 15 mm root width to 10 mm at the motor radius (66.04 mm), regained to 12 mm at the outer cassette bolt | with I-section below |
| Arm I-section | 1.6 mm flanges, 2.4 mm web, open side channels from r = 55.5 to 75.5 mm; the motor lead runs in the channel | CB04 6.53 -> 5.31 g each (-4.9 g total) |

| Battery tray (CB09) | Honeycomb floor (23 open hexagonal cells, 5 mm across flats, 2 mm ribs, solid rim), floor 2.0 -> 1.2 mm, wall 1.6 -> 1.2 mm, posts hollowed from below (1.2 mm wall) | CB09 15.41 -> 9.42 g (-6.0 g) |

Printed total 109.66 -> 90.86 g (-18.8 g, -17.1%). Tray underside now 6 mm above the ground (feet at z = -36.6 mm). Interference check: 0 overlapping pairs across the assembly.
Tray not yet checked: battery rests on 2 mm ribs (0.3 mm clearance kept), 1.2 mm walls and floor are thin for PLA and unanalysed, strap slots unchanged.

Not verified: print behaviour (side channels need 5 mm bridges), stiffness of the thinner arm, wall where the lead groove meets the taper (about 0.8 mm), the I-channel start next to the first cassette nut trap. Stale: part drawings, renders, BOM, INSPECTION. Edit parameters in `scripts/cb_params.py`; arm outline numbers are in `cb_parts.py` build_arm.
