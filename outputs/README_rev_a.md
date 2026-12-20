# Quad Rev A concept files

- `quad_rev_a.scad`: editable packaging CAD. `part` selects `layout`, `plate`, or `arm`.
- `quad_rev_a.kicad_sch`: KiCad wiring/interface map with named connections for every external component. It is a graphical pin map, not an electrical netlist or fabrication release.
- `quad_rev_a.kicad_pro`: minimal KiCad project settings file.

## Provisional component set

- BETAFPV F4 2-3S 20A AIO FC V1, STM32F405 + ICM42605, integrated serial ELRS 2.4 GHz.
- iFlight XING2 1404 3000KV motors, x4.
- Gemfan 3016-3 3-inch T-mount props.
- RDQ 11.1V 3S 650mAh XT30 LiPo (standard LiPo voltage label; 3S balance connector).
- RadioMaster Pocket ELRS FCC with two 18650 cells.
- SkyRC e3S balance charger for 2S/3S packs.

Prices and stock are a research snapshot, before taxes and shipping. Estimated parts subtotal is $270.36: FC $54.99, four motors $87.96, radio $71.50, two radio cells $11.99, battery $15.49, charger $22.65, two prop sets $5.78. The controller product page and receiver setup article disagree about the default ELRS firmware version; check the installed revision and match transmitter/receiver firmware before binding. The motor/prop combination still needs a thrust/current check; the published motor data does not establish performance for this exact 3S prop.

## CAD assumptions

128 mm diagonal motor spacing, 58 mm two-plate center, four replaceable arms, 26 mm AIO mounting pattern, 9 x 9 mm M2 motor mounting pattern, 3-inch prop envelopes, and a 63 x 30 x 16 mm battery packaging volume. Fastener engagement, board orientation, prop clearance, stiffness, impact resistance and vibration remain to be checked against physical parts. PLA geometry is for fit and bench development; it is not flight-qualified.

## Wiring boundary

The AIO BAT+ / BAT- pads take the XT30 battery leads. Fit the included filter capacitor across those same pads with correct polarity. ESC1-ESC4 each drive one motor's three phase wires; phase order can be corrected in ESC configuration or by swapping two wires. The onboard ELRS receiver has no external RX wiring. USB uses the included SH1.0 adapter. The charger uses the separate battery 3S balance connector: balance pins are pack negative, cell-1 tap, cell-2 tap, pack positive (verify keyed connector orientation and charger labels). The charger is not connected to the aircraft.
