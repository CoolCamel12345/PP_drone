# Unresolved hardware interfaces

All purchased-part geometry is a placeholder envelope until datasheets or measurements replace it.

1. AIO flight controller: outline, hole diameter, motor-pad positions, height (PLACEHOLDER). Hatch-to-AIO clearance is 0.5 mm on these assumed values.
2. Motor: thread depth of the M2 holes and shaft protrusion unverified. Prop retention: hub 5.5 mm versus shaft protrusion 4 mm (published figures), so nut engagement is not demonstrated.
3. Propeller: swept-disc envelope only; no blade geometry.
4. XT30 pigtail and capacitor: sizes PLACEHOLDER; battery lead exit and routing not defined; battery-to-XT30 envelopes touch.
5. Battery strap: not modelled; thickness 1.5 mm is an ASSUMPTION. Battery dimensions 64x28x20 mm are CANDIDATE.
6. Heat-set inserts: assumed as nut traps for M3 nuts; inserts and supplier not selected. Fastener lengths are ASSUMPTIONS.
7. M3 socket-head driver needs a 2.5 mm hex key; project BOM lists a 1.5 mm tool (ANC-12).
8. Motor M2 screws are reachable only after removing the cassette (heads face the arm).
9. FC soft-mount balls and nylon screws not modelled. Sensor pad and antenna port are provisions only, no component chosen.
10. Wire bundle diameters (2.5 mm motor, 3.5 mm battery) are ASSUMPTIONS; connector bodies and bend radii not modelled.
11. Printed-hole shrinkage and nut-trap tolerances unknown: no tolerance analysis, clearance values (M3 3.4 mm, M2 clearance) are ASSUMPTIONS.
12. Structural: no FEA or test. Strut flange cantilever, arm clamp creep in PLA and 1.6 mm walls need engineering review.
