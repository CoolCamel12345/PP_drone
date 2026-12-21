# Assumptions and open questions (PDR v0.1, 2026-12-20)

Status: proposed. None of these has been approved. See [[REQUIREMENTS]] for the controlled requirements.

## Assumptions
| ID | Assumption | Basis | Effect if wrong |
|---|---|---|---|
| AS-01 | Printed frame mass is 25 to 60% of the 75 g solid bound | Assumed infill | Mass, CG, thrust margin |
| AS-02 | Motors, props, AIO and battery are placeholder envelopes from BOM.md | Candidate data | Fit, clearances, CAD |
| AS-03 | Hover efficiency 0.22 to 0.45, avionics 1.5 W | Judgement | Endurance only |
| AS-04 | Thrust scales as V^2 D^4 from one published point | Similarity scaling | T/W estimate may be badly wrong |
| AS-05 | Shipping: only BETAFPV is published, others estimated | Policies not visible | Budget |
| AS-06 | Radio, tools and filament ownership unrecorded; filament assumed supplied | BOM.md | Budget |

## Open questions
| ID | Question | Owner / how to close |
|---|---|---|
| Q-01 | How is a 1.5 mm bore prop retained on the XING2 shaft (1.5 mm shaft, 4 mm protrusion, 5.5 mm hub)? | Maker confirmation or inspection of delivered parts |
| Q-02 | AIO outline, hole diameter, motor pad labels and numbering? | Measure the delivered board |
| Q-03 | What is the "small disturbance" for PERF-003, and what are the model-correlation criteria for SW-005? | Project lead decision |
| Q-04 | Provenance of `propulsion_reference_4s.csv` (1606 3900KV, 4S)? | Record the source or replace the table |
| Q-05 | Do the roll-sign and mixer conventions match the flight controller's axes? | Props-off motor map test |
| Q-06 | Is the $300 target delivered cost including shipping and tax, and are the radio and tools already owned? | Project lead decision |
| Q-07 | Which FreeCAD or Blender model is the single geometry master? | Proposed: FreeCAD (DD-015 follow-up) |

Full risk register: `PDR/scripts/risk_data.py` (R-01 to R-16), appendix A3 of the deck.
