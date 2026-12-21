# Design changes versus the earlier Concept B master (`Mechanical/freecad`, untouched)

Concept intent is kept: matte graphite/black, angular, plate-and-arm modular architecture, clamped arms, replaceable motor cassettes, FC hatch, skid gear. The changes below were needed to make the geometry assemble. Each is recorded with its reason; none is approved by the project lead (proposed).

| # | Change | Reason / evidence | Cost |
|---|---|---|---|
| 1 | Plates 64x64 mm to 82x58 mm, chamfered 12 mm | Room for the underslung tray posts, FC posts and the arm clamp bolt pattern without overlap | Larger printed mass |
| 2 | Plate gap 21 mm to 6 mm (equal to the arm thickness); arms are clamped between the plates | Old 21 mm spacing left arms unsupported and was not tied to a hole pattern | Battery can no longer sit between plates |
| 3 | Battery placement: underslung strapped tray (CB09) | Three placements exist in the project: the spec "top-mounted under strap/hatch", the Blender concept (underslung) and the old FreeCAD master (between plates). Underslung matches the Blender concept and PDR items B-07/B-08, and is the only one that fits a 64x28x20 mm pack with a 6 mm plate gap | Envelope height about 75 mm (ground -39.4 to prop plane 35.4) against the 28 mm quoted in the old spec; battery lead path and strap routing are open |
| 4 | Arm width 12 to 15 mm | Fits M3 clamp holes, nut traps and the 3.0x2.6 mm lead groove with 1.6 mm walls | +mass |
| 5 | Motor cassette 26 to 36 mm long, bolt pitch 19 to 28 mm | Two M3 cassette bolts with nut traps clear of the motor 16 mm M2 pattern and the 7 mm bore | |
| 6 | Hatch 39.2 mm square, top 22.1 mm (sensor pad 24.1) | Old hatch overlapped the clamp plates; hatch now sits below the prop disc (32.15 mm) | 0.5 mm to AIO, 0.96 mm to clamp plates |
| 7 | Landing: 2 skids + 4 identical struts whose flanges double as arm-clamp plates (nut traps shared) | Removes separate leg fasteners | Strut is coupled to the arm clamp bolts; flange is cantilevered past the plate edge |
| 8 | Cable routing: top lead groove, pocket under the motor bore, tie slot on each arm | Lead path from motor to AIO window verified with a rigid-tube test | Bundle size ASSUMED |
| 9 | Clamp screws M3x18 to M3x20 | Thread engagement through plate stack | |

Mass cost: printed upper bound about 109.7 g (100% infill) against 77.2 g for the old master; total modelled 222.9 g excluding fasteners, wires, solder and strap.
