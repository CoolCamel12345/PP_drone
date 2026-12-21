"""Single source of truth for BOM, budget and procurement used by the xlsx builder and the deck.
All prices are 'displayed retailer price on 2026-12-20' unless marked estimate. Nothing is purchased.
Sources: PDR/supporting/research/component_data.json + BOM.md + PDR/supporting/sources/source_register.md"""

PRICE_DATE = "2026-12-20"

# status vocabulary: SELECTED (baseline per BOM.md), PROPOSED (candidate pending verification), UNRESOLVED (no part chosen)
# basis: D = displayed retailer price, E = estimate / allowance, U = user-supplied (assumed $0 cash)
# in_base: counted in the expected budget
BOM = [
    # subsystem, component, manufacturer, model, qty, unit, basis, specs, rationale, interface, status, src, in_base
    ("Propulsion", "Brushless motor", "iFlight", "XING2 1404 3000KV", 4, 14.07, "D",
     "3000 KV; 3-4S; 9.1 g with leads; O19.9 x 18.4 mm; 9x9 mm M2 pattern; O1.5 mm shaft (4 mm protrusion); 309 mOhm; test peak 13.8 A / 489 gf on '4030' prop at 16 V",
     "3S-4S class and ~3-inch prop family; mount pattern already matches the frame concept; lightest candidate that fits 3S",
     "Motor leads (3-phase) to AIO ESC pads; M2 x4 to printed cassette; prop on 1.5 mm shaft",
     "SELECTED", "S6, S7", True),
    ("Propulsion", "Propeller 4-pack (2 CW + 2 CCW)", "Gemfan", "Hurricane 3016 tri-blade, 1.5 mm", 2, 3.99, "D",
     "O76.49 mm; 1.6 in pitch; 3 blades PC; 5.5 mm hub; 1.5 mm bore; 1.18 g (RDQ) / 1.24 g (BETAFPV)",
     "Matches the 3-inch disc assumed in CAD; second pack is the spare set",
     "Press-fit on motor shaft (retention method NOT published)", "SELECTED", "S9, S10", True),
    ("Avionics", "AIO flight controller + 4-in-1 ESC + ELRS receiver", "BETAFPV", "F4 2-3S 20A AIO FC V1 (ICM42605 / F405 variant)", 1, 54.99, "D",
     "STM32F405; ICM42605 IMU; 4-in-1 ESC 20 A cont. / 25 A pk; BEC 5 V 3 A + 9 V 2 A; ELRS 2.4 GHz V3.3.0; 16 MB blackbox; 26x26 mm holes; 5.58 g (5.92 g with motor connectors)",
     "Single board gives FC, ESC and receiver at lowest mass and cost; Betaflight baseline supports SW-002 first-flight path",
     "BAT +/- pads; 4 motor pad groups; USB SH1.0 4-pin; onboard RX (no external harness)",
     "SELECTED", "S1, S2", True),
    ("Power", "Flight battery", "RDQ", "Series 3S 650 mAh 80C LiPo, XT30", 1, 15.49, "D",
     "11.1 V nominal (9.0-12.6 V); 650 mAh; 64 x 28 x 20 mm; 62 g +/-2; XT30; '80C' is a seller label",
     "Standard LiPo avoids the unresolved LiHV 13.05 V full-charge question on a 2-3S AIO",
     "XT30 to AIO power cord; balance lead (plug type not stated) to charger",
     "SELECTED", "S11", True),
    ("Power", "Balance charger", "SkyRC", "e3S (SK-100219)", 1, 22.65, "D",
     "2S/3S LiPo/LiHV/LiFe; 3S charge 1.6 A; 20 W; 92 x 58 x 36 mm; 104 g",
     "Low-cost balance charger matched to a 650 mAh 3S pack (~2.5C)",
     "Balance port only; pack removed from aircraft",
     "PROPOSED", "S16, S17 (price from a EU retailer; US plug/price unverified)", True),
    ("Radio", "Transmitter (ELRS, FCC)", "RadioMaster", "Pocket Radio Controller, Charcoal / ELRS / FCC", 1, 71.50, "D",
     "2.4 GHz ELRS internal module; EdgeTX; 156.6 x 65.1 x 125.3 mm folded; 288 g without cells; 2 x 18650",
     "ELRS matches the onboard receiver; handheld, widely documented",
     "2.4 GHz link to the AIO receiver", "SELECTED", "S13", True),
    ("Radio", "Transmitter cells (2-pack 18650)", "RadioMaster", "18650 3200 mAh 3.7 V", 1, 11.99, "D",
     "3200 mAh; 3.7 V; cannot be shipped without a radio per vendor",
     "Required to power the transmitter; must ship in the same order as the radio",
     "Transmitter cell bay (terminal style not stated)", "SELECTED", "S14", True),
    ("Structure", "Printed frame set, lightweight Concept B (FreeCAD assembly: 8 printed part types, 21 instances, 75.3 g at 100% infill)", "In-house (Prusa, PLA)", "PP Drone Concept B, preliminary", 1, 0.00, "U",
     "2 honeycomb plates, 4 arms, 4 motor cassettes, 4 arm clamp plates, service hatch, honeycomb battery tray, 4 landing struts with foot pads (no skids). 100%-infill upper bound 75.3 g; real mass TBD from slicer",
     "Concept B: replaceable arms, bolt-on cassettes, hatch access (MECH-002, MECH-008). Filament assumed user-supplied",
     "M2 (motors, FC) and M3 (structure) hardware", "PROPOSED", "Mechanical/", True),
    ("Structure", "PLA filament, 1 kg spool (material value)", "Prusament", "PLA 1 kg", 0, 25.49, "U",
     "1.24 g/cm3; ~120 g estimated for one set, spares and test prints (assumption)",
     "BOM.md assumes filament supplied by the project lead; spool shown for reference only",
     "n/a", "PROPOSED", "S29", False),
    ("Hardware", "M3 socket-head screw kit", "unbranded", "M3 Steel Bolt 340 Piece Kit (RDQ)", 1, 11.99, "D",
     "assortment; head style and lengths to be confirmed against the printed joint stack",
     "Plate / arm / standoff / skid joints (M3 structure fasteners)",
     "Printed frame", "PROPOSED", "S24", True),
    ("Hardware", "Nylon nuts M2 and M3 (4-pack each)", "unbranded", "M2 / M3 Nylon Nut 4 Pack (RDQ)", 2, 1.49, "D",
     "4 per pack", "Self-locking retention on the FC stack and motor screws", "Printed frame / FC stack", "PROPOSED", "S23", True),
    ("Hardware", "Heat-set inserts M2/M3 (allowance)", "TBD", "not selected", 1, 8.00, "E",
     "no candidate found and priced", "Reusable threads in PLA at the arm clamp and cassette", "Printed frame", "UNRESOLVED", "none; estimate", True),
    ("Hardware", "Battery strap (3-pack)", "RDQ", "180 mm Kevlar micro battery strap", 1, 6.99, "D",
     "3 g each; length to be confirmed against a 28 x 20 mm pack", "Battery retention against flight and landing loads (ELEC-007)", "Battery tray", "PROPOSED", "S25", True),
    ("Safety", "LiPo safe bag", "RDQ", "LiPo Bag", 1, 10.99, "D",
     "4.5 x 8 x 5.75 in; fire resistance not stated in the listing", "Charge and storage containment", "Bench", "PROPOSED", "S26", True),
    ("Hardware", "Heat shrink assortment (optional)", "unbranded", "Heat Shrink Tube Set (530 pc)", 1, 9.99, "D",
     "sizes TBC", "Insulating solder joints", "Wiring", "PROPOSED", "S21", False),
    ("Tools", "1.5 mm hex driver (optional); NOTE: M3 socket screws need a 2.5 mm hex key (not in BOM)", "RDQ", "Hex Driver Tool 1.5 mm", 1, 3.99, "D",
     "for M2 socket heads, TBC", "Assembly", "Bench", "PROPOSED", "S28", False),
    ("Tools", "Soldering iron (only if not owned)", "Sequre", "SI012", 1, 41.99, "D",
     "AIO and motor leads need soldering", "Ownership of tools not recorded; excluded from the expected total", "Bench", "UNRESOLVED", "S30", False),
    ("Spares", "Spare motor (recommended)", "iFlight", "XING2 1404 3000KV", 1, 14.07, "D",
     "same as above", "Crash spare; motors are the most exposed electrical part", "as motor", "PROPOSED", "S6", False),
    ("Hardware", "USB-C data cable", "-", "not selected", 1, 0.00, "U",
     "AIO ships a Type-C to SH1.0 adapter; a host USB-C data cable is needed", "Assumed already owned (unconfirmed)", "PC to adapter", "UNRESOLVED", "S1", True),
]

# vendor shipping assumptions (published policy where known)
SHIPPING = [
    # vendor, items, subtotal basis, shipping est, basis
    ("BETAFPV", "AIO FC", 54.99, 5.00, "PUBLISHED: $5 flat for $20-$99.98 (S4)"),
    ("iFlight", "4 motors", 56.28, 8.00, "ESTIMATE: free air post only over $100 (S6); fee for smaller orders not visible"),
    ("RaceDayQuads", "props, battery, hardware, strap, bag", 7.98 + 15.49 + 11.99 + 2.98 + 6.99 + 10.99, 8.00, "ESTIMATE: free over $199 (S12); smaller-order rate not visible"),
    ("RadioMaster", "radio + cells", 71.50 + 11.99, 12.00, "ESTIMATE: weight-based; no free threshold found (S15)"),
    ("Charger vendor", "SkyRC e3S", 22.65, 8.00, "ESTIMATE: US vendor/plug not identified (S17)"),
]

TARGET_USD = 300.00
CONTINGENCY = 0.10


def line_total(r):
    return round(r[4] * r[5], 2)


def budget():
    items = [(r, line_total(r)) for r in BOM]
    core = sum(t for r, t in items if r[12] and r[0] in ("Propulsion", "Avionics", "Power", "Radio"))
    must = sum(t for r, t in items if r[12] and r[0] not in ("Propulsion", "Avionics", "Power", "Radio"))
    sub = round(core + must, 2)
    ship = round(sum(s[3] for s in SHIPPING), 2)
    cont = round(CONTINGENCY * sub, 2)
    return dict(core=round(core, 2), must=round(must, 2), subtotal=sub, shipping=ship, contingency=cont,
                expected=round(sub + ship, 2), planning=round(sub + ship + cont, 2),
                low=round(255.88 + 5.00, 2), bom_md=255.88)


if __name__ == "__main__":
    import json
    print(json.dumps(budget(), indent=1))
