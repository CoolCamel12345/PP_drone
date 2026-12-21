"""Write PDR/renders/integration/manifest.json (run with pdrenv python -I)."""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
RD = os.path.join(ROOT, "PDR", "renders", "integration")
views = json.load(open(os.path.join(RD, "manifest_views.json")))
src = {x["id"]: x for x in json.load(open(os.path.join(ROOT, "PDR", "figures", "components", "component_image_sources.json")))}
PARTS = {"BottomPlate": "P1", "TopPlate": "P2", "Hatch": "H1", "Arm": "A1", "MotorCassette": "C1", "Skid": "S1"}
V = {
 "01_motor_prop_cassette": (["A1 Arm", "C1 MotorCassette", "P1 BottomPlate (ghost)", "P2 TopPlate (ghost)"], ["MOT-01 motor envelope", "PRP-01 prop swept-disc envelope"], "Prop hub diameter and disc thickness illustrative; retention unpublished."),
 "01b_motor_lift_m2_pattern": (["A1 Arm", "C1 MotorCassette", "P1 BottomPlate (ghost)"], ["MOT-01 motor envelope (lifted 20 mm)"], "M2 holes notch the dia 14 boss by 0.464 mm; M2 hole dia 2.2 mm is an assumption; thread depth unpublished."),
 "02_fc_stack_hatch": (["P2 TopPlate", "H1 Hatch (ghost)", "P1 BottomPlate (ghost)"], ["AIO-01 PLACEHOLDER 32 x 32 x 8 mm envelope"], "AIO outline, hole dia and height unpublished: block is a placeholder; FC top equals cavity ceiling (0.0 mm); corner overlap 1.1 mm3."),
 "03_battery_bay": (["P1 BottomPlate (ghost)", "P2 TopPlate (ghost)"], ["BAT-01 pack envelope 64 x 28 x 20 mm (ghost)"], "Arms hidden for clarity. Strap and XT30/balance lead routing not designed; pack seen through ghost."),
 "04_full_assembly": (["P1", "P2", "H1", "A1 x4", "C1 x4", "S1 x2 (all ghost)"], ["MOT-01 x4", "PRP-01 x4 disc envelopes", "AIO-01 placeholder", "BAT-01 envelope"], "Props as swept discs (translucent); battery visible only partly; hatch plan clearance 3.757 mm."),
 "05_exploded_purchased_to_printed": (["P1", "P2", "H1", "A1", "C1", "S1"], ["MOT-01", "PRP-01", "AIO-01 placeholder", "BAT-01"], "Explosion offsets illustrative; dashed lines show mating features, not assembly steps."),
 "06_skid_interface": (["S1 Skid x2", "P1 BottomPlate (underside)"], [], "Printed-to-printed interface; S1 lowered 22 mm; fastener length TBD."),
 "07_hatch_lug_interface": (["H1 Hatch", "P2 TopPlate"], [], "Printed-to-printed; hatch lifted 16 mm; retention fastener not designed."),
}
out = dict(generated="2026-12-20", generator="PDR/scripts/integration/ (build_integration.py, annotate_integration.py, overlays.py, component_cards.py, envelope_cards.py)",
           status="PRELIMINARY concept geometry; component geometry = envelopes from published dimensions; no fit verification",
           part_ids_note="P1/P2/H1/A1/C1/S1 are local labels for the FreeCAD bodies BottomPlate/TopPlate/Hatch/Arm/MotorCassette/Skid; align with the mechanical drawing sheet IDs when released.",
           colour_code=dict(printed="neutral grey (translucent = ghosted)", electronics="cyan", motor_propulsion="amber", battery="green", placeholder="amber dashed / amber edges"),
           scene_file="PDR/blender/PDR_Integration_scene.blend", numbers="PDR/supporting/mechanical/integration_numbers.json", findings="PDR/supporting/mechanical/integration_findings.md",
           renders=[], overlays=[], component_cards=[])
for v in views:
    k = os.path.basename(v["image"])[:-4]; pr, co, cv = V[k]
    out["renders"].append(dict(image=v["image"], unannotated=v["base"], shows=v["title"], printed_parts=pr, components=co, caveats=cv, callouts=v["callouts"]))
OV = [("14_integration_overlays.png", "Plan overview: all four motors/props, hatch, FC placeholder, battery, skids to scale", ["P1", "P2", "H1", "A1", "C1", "S1"], ["MOT-01", "PRP-01", "AIO-01 placeholder", "BAT-01"], "3.757 mm hatch-to-prop plan gap; FC square is placeholder"),
      ("14a_overlay_cassette_motor.png", "Cassette C1 with motor dia 19.9 and 9 x 9 M2 pattern; boss notch detail", ["C1", "A1"], ["MOT-01"], "hole dia 2.2 assumed; thread depth unpublished; M2 access and M3 head findings"),
      ("14b_overlay_topplate_fc.png", "Top plate P2 + hatch H1 with 26 x 26 pattern and FC placeholder; corner overlap detail", ["P2", "H1"], ["AIO-01 placeholder"], "AIO outline/hole/height unpublished"),
      ("14c_overlay_bottomplate_battery.png", "Bottom plate P1 with battery footprint, rails, strap slots, skid bolts; lead exit TBD", ["P1", "S1", "A1"], ["BAT-01"], "rail gap 1.0 mm/side vs batt_clear 3; lead exit and strap route TBD"),
      ("14d_overlay_side_stack.png", "XZ stack-up with vertical clearances", ["P1", "P2", "H1", "C1", "A1", "S1"], ["MOT-01", "PRP-01", "AIO-01 placeholder", "BAT-01"], "projection only; prop plane assumed 1.5 mm above motor top"),
      ("14e_interface_table.png", "Interface verification table (printed vs published)", [], [], "pattern match is not a fit verification")]
for f, w, p, c, cv in OV: out["overlays"].append(dict(image="PDR/figures/diagrams/" + f, shows=w, printed_parts=p, components=c, caveats=cv))
for k, s in src.items():
    out["component_cards"].append(dict(image=s["card"], kind="manufacturer/retailer photo (identification only)", publisher=s["publisher"], page=s["page_url"], accessed=s["accessed"], sha256=s["source_sha256"]))
for k in ("motor", "prop", "aio_fc_placeholder", "battery"):
    out["component_cards"].append(dict(image=f"PDR/figures/components/{k}_envelope.png", kind="ILLUSTRATIVE RENDER (envelope from published dimensions)"))
json.dump(out, open(os.path.join(RD, "manifest.json"), "w"), indent=1); print("ok")
