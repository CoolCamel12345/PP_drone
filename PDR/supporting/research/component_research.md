# PP Drone PDR — Component Research Report

**Prepared by:** component-research agent | **Research date / access date for all sources:** 2026-12-20 (prices, stock and shipping are volatile; re-check before any order)
**Status:** research evidence for the PDR; no purchases, no account actions. Nothing here is a requirement, approval, or airworthiness claim.

**Basis labels:** `verified-primary` = read directly from the manufacturer's page/drawing/image; `manufacturer-claim` = manufacturer statement that has not been independently measured; `retailer-listing` = retailer-published spec/price/stock; `derived` = arithmetic on published numbers (shown); `not published` = not found.
Source numbers `[S#]` refer to [source_register.md](../sources/source_register.md). Machine-readable data: [component_data.json](component_data.json).

---
## 1. BETAFPV F4 2-3S 20A AIO FC V1 (qty 1) [S1, S2, S3]

**Variants on the order page (verified from retailer variant list):**

| Variant | Price | Availability 2026-12-20 |
|---|---|---|
| ICM42688 / STM32F405 | $54.99 | Sold out |
| **ICM42605 / STM32F405** | $54.99 | **In stock** |
| ICM42605 / AT32F435 | $54.99 | Sold out |

BOM.md does not name a variant. Only ICM42605/STM32F405 can be bought today; the Betaflight target and ELRS firmware below are the manufacturer's text for the product family and were not confirmed per variant.

| Parameter | Value | Basis | Source |
|---|---|---|---|
| MCU | STM32F405RGT6 (168 MHz) (other variant: AT32F435RGT7) | manufacturer-claim | S1 |
| IMU (six-axis) | ICM42688P or ICM42605, SPI | manufacturer-claim | S1 |
| Other onboard | 16 MB blackbox, barometer (BMP280/DSP310), voltage and current sensor | manufacturer-claim | S1 |
| ESC | 4-in-1, "20 A continuous and peak 25 A"; single NMOS; BB51 hardware, Bluejay firmware (C_X_70_48_V0.19.2.hex); factory 48 kHz PWM; D-shot300/600 | manufacturer-claim | S1 |
| ESC input voltage | "2-3S". No numeric maximum-volts figure published | manufacturer-claim | S1 |
| BEC | 5 V 3 A (@8 V supply) and 9 V 2 A (@8 V supply); "output current decreases as temperature increases" | manufacturer-claim | S1 |
| Receiver | Serial ELRS 2.4 GHz (CRSF); shipped firmware "BETAFPV AIO 2400 RX ELRS V3.3.0"; enamelled-wire antenna; onboard RX uses UART3 (SBUS-RX UART5 per note) | manufacturer-claim | S1 |
| FC firmware | "Betaflight_4.4.1_BETAFPVF405" (spec line) / "BETAFVF405" (FAQ line, apparent typo). Betaflight target name to be confirmed in Configurator | manufacturer-claim | S1 |
| Serial ports | 4 UART + 1 SBUS (comparison table); USB SH1.0 4-pin | manufacturer-claim | S1 |
| Mounting | 26 x 26 mm hole spacing. Hole diameter NOT published (package screws are M2x10 + M2 nuts, which suggests M2 but is not stated) | manufacturer-claim / not published | S1 |
| Mass | 5.58 g without motor connectors/power cable; 5.92 g with motor connectors | manufacturer-claim | S1 |
| PCB outline / height | **No dimensioned outline or height published.** The wiring-diagram image (S2) shows a non-square outline with a stepped corner tab carrying the large "+/-" power pads, so a plain 26 x 26 square envelope is not a safe CAD assumption | verified-primary (image), dimensions not published | S2 |
| Pad / connector labels published in the wiring diagram | BUZZ+, BUZZ-, LED, 9V, 5V, GND, SBUS, 5V (SBUS RX), T1/R1, T6/R6, +5V, GND; 6-pin DJI O3 connector (SBUS, GND, RX4, TX4, GND, VCC); power pads shown as "+" and "-" on the tab | verified-primary (image) | S2 |
| **Motor pads M1-M4 labels and motor-numbering / direction diagram** | **Not published on the product page.** The diagram does not label motor pads | not published | S1, S2 |
| Included accessories | 4 x M2x10 machine screw, 4 x M2x10 nylon screw, 4 x M2 nut, 4 x shock-absorbing ball, 1 x SH1.0 4-pin adapter cable, 1 x Type-C to SH1.0 adapter, **1 x XT30 power cord, 1 x filter capacitor**, 30 mm and 50 mm VTX connector wires | manufacturer-claim | S1 |
| Price / shipping | $54.99 displayed; BETAFPV shipping: free standard shipping on orders of $99.99 or more; $5 flat for $20-$99.98; $10 flat under $20; duties/taxes are the customer's | retailer-listing | S1, S4 |

Not found: CLI dump/support article (blocked by a Cloudflare challenge, S5), a PDF manual, a dimensioned drawing.

---
## 2. iFlight XING2 1404 3000KV (qty 4) [S6, S7]

| Parameter | Value | Basis | Source |
|---|---|---|---|
| KV | 3000 | verified-primary (drawing/table) | S7 |
| Mass (with wires) | 9.1 g | manufacturer-claim | S6, S7 |
| Dimensions | Ø19.9 x 18.4 mm | manufacturer-claim | S6, S7 |
| Input | 3-4S (page text "3S-4S") | manufacturer-claim | S6, S7 |
| Interphase resistance | 309 mOhm | manufacturer-claim | S7 |
| Peak current / max power | 13.8 A / 220.8 W (derived: 13.8 A x 16 V = 220.8 W, i.e. the 4S test point) | manufacturer-claim | S7 |
| Mounting holes | 9 x 9 mm, Ø2 mm (4 x M2); drawing also shows "Ø9" and "4-M2" dimensioning on the bell/base views | verified-primary | S7 |
| Shaft | Ø1.5 mm, **protruding length 4 mm** | verified-primary | S7 |
| Rotor / winding | Unibell, N52H curved magnets, 9N12P, NSK bearing Ø5xØ2x2, single-strand copper | manufacturer-claim | S7 |
| Leads | 120 mm / 26 AWG | manufacturer-claim | S6, S7 |
| Package | 1 motor, 4 x M2x5 + 4 x M2x7 screws | manufacturer-claim | S6, S7 |
| Recommended props / cells | **Not published** beyond "3-4S" (the table lists a 4030 prop only) | not published | S6, S7 |
| Prop-mount pattern / retention | **Not published as text.** The drawing shows 4-M2 threaded features and a Ø5 dimension on the rotor (prop-side) view and a 2 mm / 13.5 mm height dimension, but no statement of how a 1.5 mm-bore prop is retained | not published | S7 |
| Price | $14.07 displayed on the 3000KV variant page (struck-through old price $15.99, "Price drop reminder"); in stock | retailer-listing | S6, S8 |
| Shipping | "Free air post shipping over $100, excluding some oversized items." | retailer-listing | S6 |

### Complete manufacturer test table for 3000KV (every row; image on the product page, S7)
Test propeller: **"4030"** (as printed; read as a 4.0 in-diameter, 3.0 in-pitch prop; the table does not name a prop brand/model). Test voltage: **16 V** (4S-equivalent) on every row. Temperature column: 65 C (single value for the table; test duration and measurement conditions not stated).

| Throttle | Voltage | Prop | Load current (A) | Pull (g) | Power (W) | Efficiency (g/W) |
|---:|---:|---|---:|---:|---:|---:|
| 50% | 16 V | 4030 | 2.40 | 186 | 38 | 4.844 |
| 60% | 16 V | 4030 | 3.13 | 215 | 50 | 4.293 |
| 70% | 16 V | 4030 | 4.51 | 269 | 72 | 3.728 |
| 80% | 16 V | 4030 | 6.10 | 307 | 98 | 3.145 |
| 90% | 16 V | 4030 | 9.40 | 362 | 150 | 2.407 |
| 100% | 16 V | 4030 | 13.80 | 489 | 221 | 2.215 |

Notes: the table has no RPM column and no rows below 50% throttle. Efficiency figures are as printed. This is a different prop (4 in) and a different voltage (16 V) from the baseline (Gemfan 3016, 3S = 11.1 V nominal / 12.6 V full). **It cannot be scaled to the baseline.** The 3800KV and 4600KV tables also exist on the same page (S7) and were not needed.

### (c) Search for 3-inch / 3S data for this motor
Searched manufacturer, retailer and community/test-database results (web search 2026-12-20). **No published thrust/current data was found for XING2 1404 3000KV on a 3-inch propeller on 3S (11.1 V).** The only data is the 4030 / 16 V table above. The matched motor+prop+3S thrust, current and temperature remains **UNVERIFIED** and needs a bench test.

---
## 3. Gemfan Hurricane 3016 tri-blade, 1.5 mm bore (qty 2 packs of 4) [S9, S10]

| Parameter | Value | Basis | Source |
|---|---|---|---|
| Blades / material | 3 / PC | retailer-listing | S9, S10 |
| Diameter ("prop disk diameter") | 76.49 mm | retailer-listing | S9, S10 |
| Pitch | 1.6 in ("3016" = 3.0 in diameter) | retailer-listing | S9, S10 |
| Hub (center thickness) | 5.5 mm | retailer-listing | S9, S10 |
| Center bore | 1.5 mm | retailer-listing | S9, S10 |
| Max prop width | 8.84 mm | retailer-listing | S9 |
| Mass | 1.18 g (RaceDayQuads) vs 1.24 g/pc (BETAFPV listing) | retailer-listing (they differ) | S9, S10 |
| Pack | 4 props: 2 CW + 2 CCW | retailer-listing | S9, S10 |
| Mounting style | Press-fit onto a 1.5 mm shaft is implied by the bore; **no retention method (nut, screw, press) is stated** | not published | S9, S10 |
| Listed compatible motors | BETAFPV listing: "1105 / 1106 / 1204 / 1404" | retailer-listing | S10 |
| Price | RDQ: $3.99 (grey, blue, yellow; in stock); purple $2.59, unavailable. BETAFPV listing $2.50-$3.99, out of stock | retailer-listing | S9, S10 |
| Manufacturer (Gemfan) page | No official Gemfan page was found | not found | search |

Observation (derived, not a finding of incompatibility): the prop hub is 5.5 mm thick while the motor shaft protrudes only 4 mm (S7). Whether the hub is recessed/dished so the shaft still engages must be checked on hardware.

---
## 4. RDQ 3S 650 mAh 80C XT30 LiPo (qty 1) [S11]

| Parameter | Value | Basis | Source |
|---|---|---|---|
| Configuration / nominal voltage | 3S1P, 11.1 V | retailer-listing | S11 |
| Capacity | 650 mAh | retailer-listing (title) | S11 |
| Dimensions (H x W x L) | 20 x 28 x 64 mm | retailer-listing | S11 |
| Mass | 62 g (+/-2 g) | retailer-listing | S11 |
| Discharge connector | XT30 | retailer-listing | S11 |
| Balance plug | **Not stated** | not published | S11 |
| Charge rate | "1C to 5C" (derived: 0.65 A to 3.25 A) | retailer-listing | S11 |
| Discharge | "80C" label only (derived burst-style figure 52 A; not accepted as continuous-current evidence) | retailer-listing | S11 |
| Price | $15.49, in stock | retailer-listing | S11 |
| Shipping | RaceDayQuads FAQ: free shipping on USA orders over $199 (some items excluded). Per-order rate for smaller orders not found; the shipping-policy page rendered empty to the research tool. An older RDQ brand page says $99 | retailer-listing | S12 |

Note: charging 650 mAh at the e3S 3S rate of 1.6 A is about 2.5C (derived), inside the listed 1C-5C range.

---
## 5. Ground equipment

### RadioMaster Pocket ELRS (FCC) [S13]
| Parameter | Value | Basis | Source |
|---|---|---|---|
| Variant | Charcoal / ELRS / FCC, SKU HP0157.0054-M2 | retailer-listing | S13 |
| Price | **$71.50**, in stock. (The headline $59.99 on the page is the CC2500 variant, not ELRS.) | retailer-listing | S13 |
| Dimensions | 156.6 x 65.1 x 125.3 mm folded; 156.6 x 73.1 x 154.8 mm unfolded | manufacturer-claim | S13 |
| Mass | 288 g (cells not included) | manufacturer-claim | S13 |
| RF | 2.400-2.480 GHz; ELRS 2.4 GHz internal module; EdgeTX | manufacturer-claim | S13 |
| Supply | 2 x 18650 (not included), operating 6.6-8.4 V DC; USB-C QC3 charging | manufacturer-claim | S13 |

### RadioMaster 18650 3200 mAh 3.7 V cells, 2-pack [S14]
$11.99 (2 pcs), in stock; capacity 3200 mAh, 3.7 V, "Weight: 46.22 g" (page does not say per cell vs per pair; shipping weight 200 g); listed as compatible with the Pocket. **"Batteries can't be shipped separately, please purchase batteries with Radio units"**, so the cells must be in the same order as the radio. Terminal style (button/flat top) not stated.
Shipping (S15): RadioMaster "Shipping & Delivery" page was reached but its body text did not render; a search summary says standard 10-20 working days and weight-based fees, with no free-shipping threshold found. Treat as unverified.

### SkyRC e3S charger [S16, S17]
| Parameter | Value | Basis | Source |
|---|---|---|---|
| Chemistries / cells | LiPo, LiHV, LiFe; 2S and 3S | manufacturer-claim | S16 |
| Charge current | 3S: 1.60 A +/-10% (non-adjustable); 2S: 2.20 A +/-10% | manufacturer-claim | S16 |
| Power / input | 20 W +/-2 W; AC 100-240 V 50/60 Hz | manufacturer-claim | S16 |
| Balance / discharge | balancing 300 mA max; storage-mode discharge 150 mA max | manufacturer-claim | S16 |
| Connector | Charges "via the balance port"; the page does not name the balance connector type or provide an XT30 output | manufacturer-claim | S16 |
| Size / mass | 92 x 58 x 36 mm; approx. 104 g | manufacturer-claim | S16 |
| Manual | e3S_100219 Instruction Manual V.17 (dated 2026-06-21 on the page); not downloaded | manufacturer-claim | S16 |
| Price | BOM's $22.65 comes from a European retailer page (SKU SK-100219-01) that returned a bot-check page and **could not be verified**. No US price found; EU/UK retail prices seen EUR 16.03-21.79 / GBP 15.99-18.99 (search summaries, several marked out of stock) | not verified | S17 |
| Plug version | Retailer SKU suffixes appear region-specific (-01 vs -03 in UK/EU listings). **The US-plug SKU is unidentified** | unresolved | S17 |

---
## 6. Ancillary items not in BOM.md (all CANDIDATE; accessed 2026-12-20; vendor RaceDayQuads unless noted; shipping not shown on item pages)

Included with the AIO per BETAFPV [S1]: XT30 power cord, filter capacitor, Type-C-to-SH1.0 adapter, M2x10 screws/nuts, 4 soft-mount balls. Several candidates below are therefore optional spares.

| Item | Candidate (vendor listing) | Price | Notes | Source |
|---|---|---:|---|---|
| Spare XT30 pigtail with capacitor | "16AWG XT30 Pigtail w/ Capacitor", 16 AWG, 70 mm, 16 V 100 uF, 4.5 g | $3.99 | optional spare (AIO supplies one) | S18 |
| XT30 connectors | "XT30 Connector (1PC) male or female" | $0.99 ea | spare | S19 |
| Silicone wire | "RDQ Silicone Wire 6 Roll Build Kit - Power Pack" (14/16/20 AWG red/black, includes cutter) | $21.99 | oversized for this build; motor leads are supplied. Gauge TBC. A smaller 20-24 AWG-only source was not found | S20 |
| Heat shrink | "Heat Shrink Tube Set (530PC)" | $9.99 | sizes TBC | S21 |
| M2 hardware | "M2 x 6mm Steel Bolt (20PCS)" (and 8, 12, 20, 25 mm variants at $7.49-$7.99); head style not stated | $7.49 | lengths TO BE CONFIRMED against printed joint stack | S22 |
| M2/M3 nylon nuts | "M2 Nylon Nut 4 Pack" / "M3 Nylon Nut 4 Pack" | $1.49 ea | TBC | S23 |
| M3 bolt kit | "M3 Steel Bolt 340 Piece Kit" | $11.99 | head style not stated; TBC | S24 |
| Heat-set inserts (M2/M3) | **No candidate found and priced** | none | unresolved | - |
| Battery strap | "RDQ 180mm Kevlar Micro Battery Strap" 3-pack, 3 g each | $6.99 | length TBC against 28 x 20 mm pack cross-section | S25 |
| LiPo safe bag | "RDQ LiPo Bag", 4.5 x 8 x 5.75 in (listing does not state fire resistance); alternative "Lumenier LiPo Safe Bag" $16.99 (listed as fireproof) | $10.99 | | S26 |
| TPU / foam battery pad | No in-stock pad found (ImpulseRC LiPo pads out of stock). RDQ 1 kg TPU 95A spool $29.99 is poor value for one pad | n/a | print from spare TPU or choose later | S27 |
| 1.5 mm hex driver | "RDQ Hex Driver Tool - 1.5mm" | $3.99 | for M2 socket-head screws (TBC against chosen head style) | S28 |
| USB-C cable (host to adapter) | Not priced. The AIO ships a Type-C-to-SH1.0 adapter, so a standard USB-C data cable is needed | none | user may already own | S1 |
| Spare props | Already in BOM (2nd pack) | - | - | - |
| PLA filament | Prusament PLA 1 kg, $25.49 on prusa3d.com US-warehouse option ("fast & free delivery in the USA" stated; conditions not stated). Third-party 1 kg spools seen near $45-48 | $25.49 | BOM assumes filament supplied by the user | S29 |
| Soldering | AIO and motor wires need soldering (BAT pads, motor pads). Example iron "Sequre SI012 Soldering Iron" $41.99; solder/flux not priced | $41.99 | only if the user has no iron; optional | S30 |

Illustrative ancillary subtotal if bought as listed (spare XT30 pigtail excluded; wire, heat shrink, M2 bolts, M2+M3 nylon nuts, M3 kit, strap, LiPo bag, 1.5 mm driver): 21.99 + 9.99 + 7.49 + 1.49 + 1.49 + 11.99 + 6.99 + 10.99 + 3.99 = **$75.41** before shipping/tax (derived). This exceeds the BOM's $15 hardware allowance and would exceed the $44.12 headroom if all were bought; most items are optional or oversize kits, so the allowance should be rebuilt as a short must-have list.

---
## 7. Shipping and tax (published policies only; tax not estimated)

| Vendor | Published policy | Source |
|---|---|---|
| BETAFPV | Free standard shipping >= $99.99; $5 flat $20-$99.98; $10 flat < $20; expedited (DHL) weight-based; duties and taxes are the customer's | S4 |
| iFlight | Free air post over $100 (excl. some oversized); BNF requires shipping fees | S6 |
| RaceDayQuads | Free shipping on US orders over $199 (FAQ; older page says $99); smaller-order rates not visible | S12 |
| RadioMaster | Standard 10-20 working days, weight-based fees, no US free-shipping threshold found; cells must be ordered with a radio | S14, S15 |
| Prusa (US warehouse) | "Fast & free delivery in the USA" stated on page; conditions not shown | S29 |
| Robitronic / SkyRC US vendor | Not visible | S17 |

---
## 8. (a) Discrepancies: BOM.md / ARCHITECTURE.md / MOTOR_TRADE vs primary sources

1. **Motor price.** The iFlight 3000KV variant page displays **$14.07** (old price $15.99 struck through, "Price drop reminder"), in stock. BOM.md's $14.07 matches. `reports/MOTOR_TRADE_0702_1404.md` says the page "displays $15.99 per motor" and derives $263.56; that figure is the struck-through list price, not the displayed price. The discount is labelled a price drop and may be time-limited, so $15.99 remains a sensible risk case.
2. **The 489 gf point.** MOTOR_TRADE says "4x3 prop at 16 V". The table itself prints the prop as "4030" at 16 V, 13.8 A, 221 W. Same data, but the table never identifies a brand/model.
3. **AIO variant not specified.** The BETAFPV page has three IMU/MCU variants at the same $54.99; only ICM42605/STM32F405 is in stock. BOM.md says only "F405".
4. **AIO outline.** BOM.md says the full outline is not published. True for dimensions, but the manufacturer's wiring image shows a non-square outline with a power-pad tab. The square-plate CAD assumption should not be relied on.
5. **AIO accessories already in the box.** The AIO includes a filter capacitor, XT30 power cord, Type-C adapter, M2x10 screws/nuts and soft-mount balls; BOM.md's mass and cost allowances treat capacitor/connectors as ancillary extras. Mass of these accessories is not published.
6. **AIO ratings.** BOM.md says 20 A; the page gives 20 A continuous and 25 A peak, 2-3S, and no numeric maximum voltage. Also 5.58 g is *without* motor connectors/power cable (5.92 g with motor connectors).
7. **Motor shaft.** BOM.md lists a 1.5 mm shaft. The drawing adds 4 mm shaft protrusion (versus the 5.5 mm prop hub); retention is unpublished.
8. **Props.** BOM.md omits pitch (1.6 in) and shows 1.18 g only; a second retailer lists 1.24 g. Packs are 2 CW + 2 CCW.
9. **Battery.** Retailer lists charge rate 1C-5C; balance plug not stated (BOM.md asks to verify; still open).
10. **Pocket radio price.** $71.50 is correct for Charcoal/ELRS/FCC, but the page headline $59.99 is the non-ELRS CC2500 variant; a wrong variant would not match the onboard ELRS receiver.
11. **Cells.** BOM.md says 46.22 g each; the page does not say per cell or per pair. RadioMaster states the cells cannot be shipped without a radio.
12. **Charger.** BOM.md's $22.65 / SK-100219-01 retailer page could not be verified (bot-check), the SKU suffix may be a non-US plug, and SkyRC's page confirms 1.6 A at 3S and balance-port-only charging.
13. **Budget.** Rebuilt shipping examples: BETAFPV AIO alone would be $5 shipping; most vendors' free thresholds ($99.99-$199) are not reached by individual orders. BOM.md's $44.12 headroom is before shipping/tax, and the ancillary list in section 6 adds items not in the $15 allowance.
14. ARCHITECTURE.md describes "ESC1-ESC4 phase pads" and "BAT+/BAT-"; the product page labels the power pads only as "+" / "-" and does not label the motor pads, so these names are unconfirmed.

## 9. (b) Items that remain UNVERIFIED (not filled with guesses)

- Matched thrust, current, RPM and temperature for XING2 1404 3000KV + Gemfan 3016 on 3S (no published data found; only 4030 @ 16 V).
- Propeller retention method and fit (1.5 mm bore on 1.5 mm shaft; 4 mm shaft protrusion vs 5.5 mm hub; role of the bell's 4-M2 features).
- AIO PCB outline, height, mounting-hole diameter, component keep-outs, motor pad labels and numbering/direction diagram, Betaflight target name actually shipped, ELRS firmware on the delivered unit.
- AIO maximum input voltage (only "2-3S"); BEC behaviour at 3S full charge (12.6 V).
- Battery balance connector type; actual pack dimensions; actual current capability (80C is a seller label).
- Charger US plug version, US price, and balance-connector type compatibility.
- Delivered cost (shipping and tax) for every vendor; RaceDayQuads shipping fees below $199 and RadioMaster fees.
- Heat-set insert source and M2/M3 hardware head style and lengths.
- Whether the iFlight price drop persists; each vendor's stock at order time.
