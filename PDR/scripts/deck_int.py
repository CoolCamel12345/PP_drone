"""Electronics integration block: component images and renders imposing purchased parts on printed parts."""
import os
from deck_common import *

COMP = os.path.join(PDR, "figures", "components")
INT = os.path.join(PDR, "renders", "integration")


def _fig(name):
    return os.path.join(DIA, name)


def build(deck):
    # ---- component gallery
    s = std(deck, "05  Electronics integration", "Purchased components: product photos for identification only", "mfr",
            "Photos are manufacturer or retailer images downloaded 2026-12-20 for identification only; source URLs, HTTP codes and hashes in supporting/sources/component_image_sources.md. No outline or proportion is to be read from a photo.")
    mark(deck, s, "gallery")
    tiles = [("motor", "MOT-01  iFlight XING2 1404 3000KV", "x4  SELECTED", "Photo shows the 3000KV page image; variant not confirmed from the image"),
             ("prop", "PRP-01  Gemfan Hurricane 3016", "2 packs  SELECTED", "O76.49 mm, 5.5 mm hub, 1.5 mm bore"),
             ("aio_fc", "AIO-01  BETAFPV F4 2-3S 20A AIO", "x1  SELECTED", "26 \u00d7 26 mm pattern; outline, hole size and height not published"),
             ("battery", "BAT-01  RDQ 3S 650 mAh", "x1  SELECTED", "64 \u00d7 28 \u00d7 20 mm (seller); XT30"),
             ("xt30", "XT30 pigtail (spare)", "PROPOSED", "Photo is the spare pigtail, not the baseline lead"),
             ("strap", "Kevlar battery strap", "PROPOSED", "180 mm; thickness not published"),
             ("charger", "SkyRC e3S charger", "PROPOSED (ground)", "92 \u00d7 58 \u00d7 36 mm; US SKU unverified"),
             ("radio", "RadioMaster Pocket (ground)", "SELECTED", "156.6 \u00d7 65.1 \u00d7 125.3 mm folded")]
    tw, th = 2.95, 2.62
    for i, (k, name, st, note) in enumerate(tiles):
        cx = CM + (i % 4) * (tw + 0.177)
        cy = 1.3 + (i // 4) * (th + 0.12)
        s.rect(cx, cy, tw, th, fill=PANEL, line=LINE, r=0.05)
        s.image(os.path.join(COMP, f"{k}_photo.png"), cx + 0.08, cy + 0.08, 1.45, 1.63, fit="contain", crop=(40, 40, 800, 860))
        s.text(cx + 1.6, cy + 0.12, tw - 1.7, 1.5, [dict(text=st, size=8.5, color=GREEN if "SELECTED" == st.split("  ")[-1] or st.endswith("SELECTED") else AMBER, bold=True, after=3),
                                                   dict(text=note, size=8, color=MUTED)], size=8)
        s.text(cx + 0.1, cy + 1.8, tw - 0.2, 0.75, name, size=9.5, color=WHITE, bold=True)
    s.text(CM, 6.7, W - 2 * CM, 0.3, "Only manufacturer-published dimensions are used in the drawings. The motor and AIO photos do not show variant-specific geometry.", size=9, color=MUTED)

    # ---- integration map
    s = std(deck, "05  Electronics integration", "Integration map: each purchased component and the printed part it mates with", "mix",
            "Printed-part IDs follow the drawing sheets (B-01 BottomPlate, B-02 TopPlate, B-03 Hatch, B-04 Arm, B-05 MotorCassette, B-06 Skid). Pattern matches compare the FreeCAD model with published patterns only; they are not fit checks.")
    mark(deck, s, "intmap")
    earlier(s)
    rows = [["Component", "Printed part", "Interface (printed side)", "Published (component side)", "Check", "Status"],
            ["Motor (MOT-01)", "B-05 MotorCassette", "4\u00d7 \u00d82.2 M2 on 9 \u00d7 9 mm, \u00d814 boss, \u00d87 bore", "9 \u00d7 9 mm M2, motor hole 2.0 mm", cell("Pattern matches", GREEN), cell("Access issues, slide {#motorint}", RED)],
            ["Propeller (PRP-01)", "none (on motor shaft)", "prop plane 20.4 mm above datum", "1.5 mm bore, 5.5 mm hub, 4 mm shaft protrusion", cell("Retention unpublished", RED), cell("Open", RED)],
            ["AIO FC (AIO-01)", "B-02 TopPlate", "4 posts \u00d75, 3 mm high, at \u00b113 mm", "26 \u00d7 26 mm pattern; outline, hole size, height unpublished", cell("Pattern matches", GREEN), cell("Outline TBD", AMBER)],
            ["Hatch over FC", "B-03 Hatch", "2\u00d7 \u00d83.4 lugs at \u00b124 mm", "n/a", cell("Placeholder overlaps cavity 1.1 mm\u00b3", RED), cell("Revise hatch", RED)],
            ["Battery (BAT-01)", "B-01 BottomPlate", "2 rails, 30 mm gap; 2 strap slots 3 \u00d7 16 mm", "64 \u00d7 28 \u00d7 20 mm (seller)", cell("1.0 mm per side; param says 3", AMBER), cell("Verify pack", AMBER)],
            ["Strap", "B-01 BottomPlate", "slots 3 \u00d7 16 mm at x = \u00b122", "10 mm wide; thickness unpublished", cell("Unverified", AMBER), cell("Open", AMBER)],
            ["XT30 lead", "B-01 / B-02", "lead exit not designed", "XT30", cell("Not designed", RED), cell("Open", RED)],
            ["Skids (printed)", "B-06 \u2194 B-01", "4 \u00d7 \u00d83.4 at x = \u00b114, y = \u00b127", "internal", cell("Pattern matches", GREEN), cell("Fit-check print", GREEN)]]
    s.table(CM, 1.3, [1.55, 1.75, 3.1, 3.0, 1.75, 1.18], rows, size=8.8, pad=0.055, maxh=5.0)
    s.text(CM, 6.4, W - 2 * CM, 0.6, "Printed hole diameters (3.4 mm and 2.2 mm) are clearance assumptions. No wiring route, strap route or lead exit has been designed. This table is a checklist for hardware in hand, not evidence of fit.", size=9.5, color=AMBER)

    def two_img(title, img_l, img_r, bl, notes, key, note_title="Findings", basis="mix", src="", rcrop=None, rh=None):
        s = std(deck, "05  Electronics integration", title, basis, src)
        mark(deck, s, key)
        s.image(img_l, CM, 1.22, 7.3, 4.11, fit="contain")
        rw = 4.83
        s.image(img_r, 8.0, 1.22, rw, rh or 3.5, fit="contain", crop=rcrop)
        panel(s, CM, 5.45, W - 2 * CM, 1.55, note_title.upper(), tcolor=AMBER)
        bullets(s, CM + 0.14, 5.72, 12.05, 1.3, notes, size=9, after=2)
        return s

    two_img("Motor and propeller on the cassette: the M2 and M3 access questions", os.path.join(INT, "01_motor_prop_cassette.png"), os.path.join(INT, "01b_motor_lift_m2_pattern.png"), None, [
        "Published 9 \u00d7 9 mm M2 pattern matches the cassette holes at \u00b14.5 mm. The M2 holes reach radius 7.46 mm and notch the 7 mm boss by 0.464 mm.",
        "Motor M2 screws: the arm lies directly under the cassette and has no M2 holes, so the screws cannot be reached from below. Printed stack at the holes is 5 mm: an M2\u00d75 screw has no net reach and M2\u00d77 at most 2 mm; motor thread depth is unpublished.",
        "Cassette M3 bolts sit \u00b19.5 mm from the motor axis, inside the 9.95 mm motor radius. Head gap under the motor bell is 2.0 mm against about 3 mm for an M3 socket head (ISO 4762).",
        "Prop: shaft protrudes 4 mm into a 5.5 mm hub and the 1.5 mm gap is assumed; retention is not published, so it is not demonstrated.",
    ], "motorint", "Findings (from the FreeCAD master and published data)", src="Renders: PDR/renders/integration/. Motor and prop are envelope models from published dimensions; hub diameter and disc thickness are illustrative.", rh=2.72)

    two_img("Flight-controller stack under the hatch", os.path.join(INT, "02_fc_stack_hatch.png"), _fig("14b_overlay_topplate_fc.png"), None, [
        "Four posts at \u00b113 mm give a 26.0 mm pitch against the published 26 \u00d7 26 pattern. The AIO outline, hole diameter and stack height are not published: the 32 mm block is a placeholder, not the board.",
        "The placeholder overlaps the hatch cavity by 1.1 mm\u00b3 with zero vertical margin (top of stack and cavity ceiling both at z = 24.5 mm).",
        "Plan clearance from hatch to prop disc is 3.757 mm, and the prop plane (z = 20.4 mm) lies inside the hatch height range (z = 13.5 to 26.1 mm), so that gap is the only separation. It depends on the candidate 76.5 mm prop.",
    ], "fcint", src="Overlay: PDR/figures/diagrams/14b. The photo of the real board shows a non-square outline; none of its geometry is used.", rcrop=(0, 110, 1185, 1000), rh=3.5)

    two_img("Battery between the plates", os.path.join(INT, "03_battery_bay.png"), _fig("14c_overlay_bottomplate_battery.png"), None, [
        "Rail gap is 30 mm for a 28 mm pack: 1.0 mm per side, not the 3 mm per side the batt_clear parameter states. Bay height 21 mm leaves 1 mm over the 20 mm pack for strap and leads.",
        "Strap slots are 3 \u00d7 16 mm for a 10 mm wide strap of unpublished thickness; the strap route is not designed. The arm clamp posts clear the rails by only 0.713 mm.",
        "The XT30 lead exit is not designed. Seller pack dimensions are unverified until a delivered pack is measured.",
    ], "batint", src="Overlay: PDR/figures/diagrams/14c. Battery is an envelope at seller dimensions.", rcrop=(20, 120, 1200, 980), rh=3.5)

    s = std(deck, "05  Electronics integration", "Full assembly with purchased components, printed parts ghosted", "concept",
            "Render from the FreeCAD master geometry. Printed parts grey (ghosted where translucent); electronics cyan; propulsion amber; battery green.")
    mark(deck, s, "assembled")
    earlier(s)
    s.image(os.path.join(INT, "04_full_assembly.png"), CM, 1.22, 8.0, 4.5, fit="contain")
    s.image(os.path.join(INT, "06_skid_interface.png"), 8.7, 1.22, 4.13, 2.32, fit="contain")
    s.image(os.path.join(INT, "07_hatch_lug_interface.png"), 8.7, 3.6, 4.13, 2.32, fit="contain")
    panel(s, CM, 5.85, W - 2 * CM, 1.1, "How to read", tcolor=CYAN)
    s.text(CM + 0.14, 6.12, 12.0, 0.8, [dict(text="Component shapes are envelopes from published dimensions; the cyan block is a placeholder, not the AIO board. Right: skid bolted beneath the bottom plate, and the hatch lug with its top-plate hole.", color=TXT)], size=9.5)

    s = std(deck, "05  Electronics integration", "Exploded view: each purchased component above the printed part it mates with", "concept",
            "Explosion offsets are illustrative, not assembly instructions. Interfaces and fasteners are those of the FreeCAD master.")
    mark(deck, s, "exploded2")
    earlier(s)
    s.image(os.path.join(INT, "05_exploded_purchased_to_printed.png"), CM, 1.22, 8.6, 4.84, fit="contain")
    panel(s, 9.3, 1.3, 3.53, 5.65, "Mates, from the legend")
    bullets(s, 9.43, 1.62, 3.3, 5.3, ["1  Motor to cassette: 4\u00d7 M2 on 9 \u00d7 9 mm.", "2  Prop to motor shaft: 1.5 mm bore; retention unpublished.",
                                       "3  AIO to top plate: 4 posts, 26 \u00d7 26 mm.", "4  Battery to bottom plate: rails and strap slots; XT30 exit TBD.",
                                       "5  Cassette to arm: 2\u00d7 M3, 19 mm pitch.", "6  Arm to plates: 2\u00d7 M3 clamp posts.", "7  Hatch to top plate: 2\u00d7 M3 lugs.", "8  Skid to bottom plate: 2\u00d7 M3."], size=9.5, after=4)

    s = std(deck, "05  Electronics integration", "Plan-view overlay to scale: components imposed on the printed airframe", "concept",
            "Source: PDR/figures/diagrams/14_integration_overlays.png and 14d. Hole diameters are assumptions; AIO outline is a placeholder.")
    mark(deck, s, "overlay")
    earlier(s)
    s.image(_fig("14_integration_overlays.png"), CM, 1.25, 8.3, 4.67, fit="contain")
    panel(s, 8.95, 1.3, 3.88, 4.6, "Numeric checks", tcolor=CYAN)
    bullets(s, 9.08, 1.6, 3.65, 4.2, ["FC posts 26.0 vs 26 published: match.", "Cassette M2 holes 9.0 vs 9 published: match.",
                                         dict(text="Hatch to prop plan gap 3.757 mm.", color=AMBER),
                                         "Prop-to-prop gap 16.91 mm.", dict(text="Side stack-up (vertical clearances): appendix.", color=MUTED)], size=9.8, after=4)
    s.text(CM, 6.05, 8.3, 0.9, "Pattern agreement shows the printed holes sit where the published patterns say they should. It does not show that the parts fit: outlines, hole sizes, heights and lead routes are unpublished.", size=9.5, color=MUTED)

    s = std(deck, "05  Electronics integration", "Interface verification: printed geometry against published component data", "est",
            "Computed by PDR/scripts/integration/integ_geom.py from the FreeCAD dump. MATCH compares patterns only.")
    mark(deck, s, "intverify")
    earlier(s)
    s.image(_fig("14e_interface_table.png"), CM, 1.2, 12.33, 5.78, fit="contain")
    return deck


def build_appendix(deck):
    items = [("aio_fc_photo", "Component card: AIO flight controller"), ("motor_photo", "Component card: motor"), ("prop_photo", "Component card: propeller"),
             ("battery_photo", "Component card: battery"), ("xt30_photo", "Component card: XT30"), ("strap_photo", "Component card: strap"),
             ("charger_photo", "Component card: charger"), ("radio_photo", "Component card: radio")]
    for i, (f, title) in enumerate(items, 1):
        s = std(deck, f"Appendix C{i}", title, "mfr", "Manufacturer or retailer image used for identification only; no dimensions read from it.")
        s.image(os.path.join(COMP, f + ".png"), 1.1, 1.25, 11.1, 6.2, fit="contain")
    s = std(deck, "Appendix C", "Side stack-up: vertical positions of printed parts and purchased components", "concept", "PDR/figures/diagrams/14d_overlay_side_stack.png; hole and component dimensions as published or assumed.")
    s.image(_fig("14d_overlay_side_stack.png"), 0.9, 1.25, 11.5, 6.2, fit="contain")
    for f, title in [("motor_envelope", "Envelope render: motor"), ("prop_envelope", "Envelope render: propeller"), ("aio_fc_placeholder_envelope", "Envelope render: AIO placeholder (outline TBD)"), ("battery_envelope", "Envelope render: battery")]:
        s = std(deck, "Appendix C", title, "concept", "Illustrative render from published dimensions; unpublished features are placeholders.")
        s.image(os.path.join(COMP, f + ".png"), 1.1, 1.25, 11.1, 6.2, fit="contain")
    return deck
