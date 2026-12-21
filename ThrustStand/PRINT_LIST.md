# Thrust stand printing list (PRELIMINARY; nothing printed yet)

Prusa printer, PLA, 0.4 mm nozzle, 0.20 mm layers, STLs in `cad/` are already in print orientation. Printed masses are estimates (volume x 1.24 g/cm3 x fill fraction), not slicer output; weigh the parts. **Do not print the motor plate until the frame hole pattern is re-verified; do not print the base and plate until the load-cell hole spacing is measured** (change `cad/scripts/ts_params.py` and rebuild).

| Part (STL) | Qty | Orientation | Perimeters | Infill | Supports | Solid volume | Est. mass | Notes |
|---|---:|---|---:|---|---|---:|---:|---|
| base_mast.stl | 1 | as modelled: base flat on the bed, mast up (130 mm tall) | 4 | 25 % gyroid | none; the rear screw pocket roof bridges | 355 cm3 | 150 to 200 g | large flat base can warp: brim, enclosed or draught-free. Check the M5 holes and cross-holes are clear after printing. |
| motor_plate.stl | 1 | lying flat, motor face up | 5 | 100 % | none | 13.3 cm3 | about 16 g | layers parallel to the plate. Open holes with a drill bit. Print after the motor pattern is confirmed. |
| guard_frame.stl | 1 | on its side (+y up), ring axis horizontal | 4 | 20 % gyroid | yes, organic/tree supports under the ring and arms (known compromise) | 101 cm3 | 55 to 75 g | clean the 8 M3 pilot holes (2.5 mm) in the ring faces. |
| grille_front.stl | 1 | flat | 3 | 100 % | none | 14.5 cm3 | about 18 g | 1.6 mm spokes: check they printed through; thin parts, do not use if damaged. |
| grille_rear.stl | 1 | flat | 3 | 100 % | none | 13.4 cm3 | about 17 g | has two notches for the guard arms. |
| tray.stl | 1 | open side up | 3 | 15 % | none | 19.1 cm3 | about 12 g | holds ESP32, HX711, INA260 behind the mast. |

Total about 0.3 to 0.4 kg of PLA, roughly 20 to 25 h of printing [estimate]. Fasteners: M5 low-head screws (2) for the load cell free end, 2 x M5 for the fixed end, 3 x M3 x 50 through-bolts with nuts for the guard arms, 8 x M3 x 8 to 10 for the grilles, M2 screws for the motor. Do not over-tighten into PLA.

Inspect every part for layer splits and warping before assembly; replace any part with a crack. PLA softens near 55 to 60 C: keep the motor plate cool, do not leave the stand in a hot car or in sun.
