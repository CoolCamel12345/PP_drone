# Preliminary Bill of Materials — PP Drone Rev A

**Document ID:** PPDR-BOM-001
**Revision:** 0 (candidate selection for review)
**Price snapshot:** 2026-12-20, USD, before shipping/tax
**Status:** Proposed; no parts purchased; verify exact variants and dimensions before procurement/CAD freeze

This BOM supports the compact 3-inch, 3S, open-prop quadcopter concept. BETAFPV is preferred where a suitable part is available. Parts remain candidates until their mechanical and electrical interfaces are checked against the actual CAD and manufacturer documentation. The links are order/product pages; the listed prices are snapshots and can change.

## Aircraft and ground-system BOM

| Item | Qty | Candidate and order link | Price | Published package / mass | Fit and selection note |
|---|---:|---|---:|---|---|
| Flight controller + four ESCs + receiver | 1 | [BETAFPV F4 2–3S 20A AIO FC V1](https://betafpv.com/products/f4-2-3s-20a-aio-fc-v1) | $54.99 | 5.58 g bare; 26 × 26 mm mounting-hole spacing. Full PCB outline not published in surfaced specs. | Integrated 2.4 GHz ELRS receiver, F405, 4-in-1 20 A ESC. Proposed with 3S conventional LiPo and Betaflight baseline. Confirm board revision, receiver firmware, actual outline, port access, and maximum input voltage before CAD freeze. |
| Brushless motors | 4 | [iFlight XING2 1404 3000KV](https://shop.iflight.com/product-cat123/xing2-1404-toothpick-ultralight-build-unibell-pro1482) | $14.07 ea; $56.28 | Ø19.9 × 18.4 mm; 9.1 g each with wires; 9 × 9 mm, 4-hole M2 frame pattern; 1.5 mm prop shaft; 120 mm leads | Manufacturer lists 3S–4S. Exact motor/prop current and thrust data for this pairing is not established. Confirm prop hub interface: 1.5 mm press-fit versus motor’s bell pattern. |
| Propellers | 2 packs (8 props) | [Gemfan Hurricane 3016 tri-blade, 1.5 mm, 4-pack](https://www.racedayquads.com/products/gemfan-hurricane-3016-durable-tri-blade-3-prop-4-pack-1-5mm-choose-your-color) | $3.99 ea; $7.98 | Ø76.49 mm; hub thickness 5.5 mm; 1.18 g each; 1.5 mm center bore | One pack installs the aircraft; second pack is a spare set. Confirm shaft retention/mount compatibility and correct CW/CCW installation. |
| Flight battery | 1 | [RDQ 3S 650 mAh 80C standard LiPo, XT30](https://www.racedayquads.com/products/rdq-series-11-1v-3s-650mah-80c-lipo-micro-battery-square-type-xt30) | $15.49 | 64 × 28 × 20 mm; 62 g ±2 g; 11.1 V nominal | Standard LiPo chosen to avoid the unresolved 13.05 V fully charged LiHV compatibility question. Verify measured pack envelope, polarity, balance plug, and actual charge instructions. Seller’s “80C” label is not treated as validated continuous current evidence. |
| RC transmitter | 1 | [RadioMaster Pocket ELRS FCC](https://radiomasterrc.com/products/pocket-radio-controller-m2) | $71.50 | 156.6 × 65.1 × 125.3 mm folded; 156.6 × 73.1 × 154.8 mm unfolded; 288 g stated without cells | 2.4 GHz ELRS version matches proposed onboard receiver. Ground equipment; not an aircraft package item. |
| Transmitter cells | 2 | [RadioMaster 18650 3200 mAh cells, 2-pack](https://radiomasterrc.com/collections/battery/products/18650-3200mah-3-7v-battery-2pcs-for-tx16s-boxer-tx12-mt12-radios) | $11.99 | 46.22 g each; nominal 18 × 65 mm 18650 format | Listed by RadioMaster as Pocket compatible. Confirm terminal style and cell requirements at purchase. |
| Balance charger | 1 | [SkyRC e3S](https://shop.robitronic.com/en/skyrc-e3s-sk100219-01) | $22.65 | 92 × 58 × 36 mm; 104 g | Supports 2S/3S LiPo/LiHV/LiFe; 3S charge current 1.6 A max; uses balance connector. Verify U.S. mains plug/version and exact manual. |
| Printed frame | 1 set | Existing [OpenSCAD concept](outputs/quad_rev_a.scad); filament supplied by user | $0 assumed | Current CAD: two 58 × 58 × 3 mm plates and four nominal arms, 128 mm diagonal motor-center spacing | CAD is preliminary and dimensions are not hardware-verified. Material, infill, perimeters, orientation, and final print mass are TBD. |
| Frame fasteners, battery straps, wire protection | 1 lot | [Example M2/M3 assortment](https://www.amazon.com/s?k=M2+M3+drone+frame+screw+assortment) | $15 allowance | Select lengths after measuring actual printed joint stack and motor base | Allowance only, not an exact selected kit. Use motor-screw length that cannot contact windings; add battery restraint and abrasion protection. Kit may include unsuitable lengths/materials. |

**Candidate total:** **$255.88** before shipping/tax, using 4 motors, 2 prop packs, one battery, one transmitter, two cells, charger, and a $15 hardware allowance. This leaves **$44.12** against the $300 target before delivery/tax and any added equipment. The margin is narrow; consolidate orders and refresh delivered prices before checkout. No purchases are authorized or recorded by this document.

This total retains the prior **$14.07/motor** price snapshot. A later official-store page check displays $15.99 per motor, but the 3000KV variant price and availability still need confirmation; see [the motor trade study](reports/MOTOR_TRADE_0702_1404.md) for the provisional updated subtotal.

A motor-class comparison of the BETAFPV 0702 II 30000KV Amazon candidate and iFlight XING2 1404 3000KV is recorded in [MOTOR_TRADE_0702_1404.md](reports/MOTOR_TRADE_0702_1404.md). The 0702 is not compatible with this 3-inch, 3S candidate architecture; XING2 remains a candidate pending exact prop retention and propulsion-margin closure.

## Mass estimate

| Aircraft item | Estimated mass |
|---|---:|
| Four motors | 36.4 g |
| AIO flight controller | 5.6–5.9 g |
| Four installed propellers | 4.7 g |
| Battery | 60–64 g |
| Printed frame, current concept | 20–45 g planning range |
| Fasteners, straps, capacitor/connectors, wiring | 10–20 g planning allowance |
| **Estimated all-up mass** | **137–176 g** |

The printed-frame range is an engineering estimate, not slicer output. The CAD solids have roughly 35 cm³ of geometric material envelope; at PLA density near 1.24 g/cm³ that is about 43 g if fully dense. Wall count, infill, holes, slicer settings, and geometry refinements can lower or raise the actual result. Before releasing prints, export the selected parts to the Prusa slicer and record estimated filament mass, then weigh the printed parts. After assembly, weigh the complete flight configuration with the chosen battery and determine CG. No thrust-to-weight or flight-time claim is made until propulsion data is measured for this exact combination.

## CAD-critical package dimensions

| Part | Dimensions to place in CAD | Current Rev A comparison / action |
|---|---|---|
| BETAFPV AIO | Hole pitch 26 × 26 mm; exact board outline and height not established by published candidate specs | CAD has 26 mm pattern. Do not freeze center stack or wire exits until actual board is measured or a controlled mechanical drawing is obtained. Inspect USB access, capacitor, motor connectors, and underside components. |
| iFlight motors | Ø19.9 × 18.4 mm envelope; M2 pattern on 9 × 9 mm; shaft Ø1.5 mm; lead length 120 mm | CAD uses nominal 9 mm square pattern and 22 mm pad. Add motor-body clearance, screw-depth check, wire bend/exit paths, and verify prop attachment style. |
| Props | Ø76.49 mm swept disc; 5.5 mm hub; Ø1.5 mm bore; 1.18 g | CAD prop diameter is 76.5 mm. Check inter-prop/frame clearance in the complete assembly and vertical clearance to frame, wiring, and battery. |
| Battery | 64 × 28 × 20 mm; 62 g ±2 g; XT30 and 3S balance lead | Existing CAD placeholder is 63 × 30 × 16 mm. It is too thin by 4 mm and shorter by 1 mm relative to seller data; revise packaging after measuring the delivered pack, plus wire exit/strap allowance. |
| Radio | 156.6 × 65.1 × 125.3 mm folded | Ground station only; provide hand/antenna clearance, not aircraft CAD. |
| Charger | 92 × 58 × 36 mm | Ground station only; provide bench space and access to 3S balance connector. |
| Cells | 2 × 18650 format; approx. Ø18 × 65 mm; 46.22 g each | Ground station only; verify terminal type and retention in radio. |

## Key interfaces before purchase or CAD release

1. **Propeller-to-motor interface:** XING2 documentation identifies a 1.5 mm shaft and motor-bell screw pattern, while the selected prop is a 1.5 mm bore prop. Confirm retention hardware and that this is a supported use before operation; do not assume motor bell pattern and prop bore are interchangeable.
2. **Electrical margin:** Confirm actual FC 3S voltage limit and measure/obtain current and thrust for XING2 1404 3000KV + Gemfan 3016-3 + exact battery. A 20 A ESC rating does not establish motor current suitability.
3. **Battery geometry:** Existing CAD’s 63 × 30 × 16 mm placeholder does not match listed 64 × 28 × 20 mm pack. Reconcile actual pack dimensions and harness exit before modifying the CAD.
4. **Printed structure:** Set print material/profile, orientation, walls, infill, fastener inserts/through-bolts, and proof-check load case before flight. PLA is not assumed flight-qualified.
5. **Budget:** Add actual shipping, tax, and any required laptop cable/USB adapter or small consumables before approving orders. The $15 hardware line is an allowance; this is not yet a checkout-ready cart.

## Sources and price basis

Manufacturer/vendor sources checked 2026-12-20: [BETAFPV AIO](https://betafpv.com/products/f4-2-3s-20a-aio-fc-v1), [iFlight XING2 1404](https://shop.iflight.com/product-cat123/xing2-1404-toothpick-ultralight-build-unibell-pro1482), [Gemfan prop listing](https://www.racedayquads.com/products/gemfan-hurricane-3016-durable-tri-blade-3-prop-4-pack-1-5mm-choose-your-color), [RDQ battery](https://www.racedayquads.com/products/rdq-series-11-1v-3s-650mah-80c-lipo-micro-battery-square-type-xt30), [RadioMaster Pocket](https://radiomasterrc.com/products/pocket-radio-controller-m2), [RadioMaster cells](https://radiomasterrc.com/collections/battery/products/18650-3200mah-3-7v-battery-2pcs-for-tx16s-boxer-tx12-mt12-radios), and [SkyRC e3S product data](https://www.skyrc.com/e3S). Recheck stock, selected variant, and delivered cost before ordering.
