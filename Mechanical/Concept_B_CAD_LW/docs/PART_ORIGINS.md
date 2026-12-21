# Part origins and conventions

Global frame: X forward, Y left, Z up. Global z = 0 is the arm underside (top of the bottom plate). All units mm. Master parameters: `scripts/cb_params.py` (also written as a `Params` spreadsheet into every FCStd). Status tags: SPEC, PUBLISHED, CANDIDATE, PLACEHOLDER, ASSUMPTION, DERIVED, STANDARD, CHANGE.

| Part file | Origin and axes |
|---|---|
| CB01 BottomPlate, CB02 TopPlate | centre of the plate in plan; z = 0 underside; X forward |
| CB03 Hatch | plate-centre axis; z = 0 on the top-plate surface |
| CB04 Arm | chassis centre axis; X radial outward, z = 0 underside; placed at 45, 135, -45, -135 deg about Z |
| CB05 MotorCassette | motor axis; z = 0 underside |
| CB06 ArmClampPlate | clamp-bolt pair centre; z = 0 underside |
| CB07 LandingStrut | clamp-pair centre; x radial; z = 0 at foot bottom |
| CB08 Skid | centre; z = 0 underside |
| CB09 BatteryTray | centre; z = 0 floor underside |
| Screws HW_* | head bearing face at z = 0, shank toward -z |
| Nuts HW_* | z = 0 bottom face |
| PH01 motor, PH02 prop, PH03 battery, PH04 AIO | centre; z = 0 at base |

Stack (global z, mm): bottom plate -3 to 0; arms 0 to 6; top plate 6 to 9; hatch 9 to 22.1; cassette 6 to 9, boss to 11; motor 11 to 29.4; prop disc 32.15 to 33.15; tray bottom -31.4; ground -39.4. Motor positions at x, y = +/-46.7 (adjacent spacing 93.4, diagonal 132.1).
