"""Usage: Blender -b --python run_concept.py -- <A|B|C|D> [lowres] [norender]
Builds the concept, runs clearance checks, saves .blend + STL + report and renders 5 views."""
import sys, os, math, json, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
import ppd_lib as L
importlib.reload(L)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TAG = argv[0]
LOW = "lowres" in argv
NOREND = "norender" in argv
ONLY = None
for a_ in argv:
    if a_.startswith("only="):
        ONLY = [int(x) for x in a_[5:].split(",")]
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
mod = importlib.import_module(f"concept_{TAG}")

c = L.reset_scene(TAG)
meta = mod.build(c)
rows, tot = L.part_report(c)
chk = L.check_concept(c, meta["motors"])
ex = L.build_exploded(c)
sc_col, floor = L.studio(c)

# ---- extents
allv = [v for p in c.parts for v in L.world_verts(p["obj"])]
mn = Vector((min(v.x for v in allv), min(v.y for v in allv), min(v.z for v in allv)))
mx = Vector((max(v.x for v in allv), max(v.y for v in allv), max(v.z for v in allv)))
ctr = (mn + mx) / 2
span = (mx - mn)
exv = [v.copy() + Vector(p["explode"]) for p in c.parts for v in [Vector(b) for b in (L.bbox(p["obj"])[0], L.bbox(p["obj"])[1])]]
emn = Vector((min(v.x for v in exv), min(v.y for v in exv), min(v.z for v in exv)))
emx = Vector((max(v.x for v in exv), max(v.y for v in exv), max(v.z for v in exv)))
ectr = (emn + emx) / 2
espan = emx - emn

meta_out = dict(concept=TAG, title=meta["title"], span_mm=[round(x, 1) for x in span], parts=rows,
                printed_volume_mm3=round(tot, 0), printed_mass_100pct_upper_bound_g=round(tot * L.PLA_G_PER_MM3, 1),
                checks=chk, assumptions=meta.get("assumptions", []))
bdir = os.path.join(ROOT, "blender"); os.makedirs(bdir, exist_ok=True)
rdir = os.path.join(ROOT, "renders", f"concept_{TAG}"); os.makedirs(rdir, exist_ok=True)
sdir = os.path.join(ROOT, "stl", f"concept_{TAG}"); os.makedirs(sdir, exist_ok=True)
cdir = os.path.join(ROOT, "comparison"); os.makedirs(cdir, exist_ok=True)

def lights_and_cams(center, span_v, view):
    R = max(span_v.x, span_v.y) * 0.5
    D = max(span_v.x, span_v.y, span_v.z)
    for o in list(sc_col.objects):
        if o.type == 'LIGHT':
            bpy.data.objects.remove(o, do_unlink=True)
    k = D * 1.8
    cen = center
    f = lambda e, d: e * d * d   # W; Cycles treats 1 BU as 1 m, so energy scales with distance^2
    L.add_light(sc_col, "key", 'AREA', (cen.x + k * 0.6, cen.y - k * 0.9, cen.z + k * 1.1), cen, f(13, k), D * 1.4, (1.0, 0.97, 0.93))
    L.add_light(sc_col, "rim", 'AREA', (cen.x - k * 1.0, cen.y + k * 0.5, cen.z + k * 0.7), cen, f(34, k), D * 0.8, (0.72, 0.84, 1.0))
    L.add_light(sc_col, "fill", 'AREA', (cen.x + k * 0.9, cen.y + k * 0.9, cen.z + k * 0.35), cen, f(2.5, k), D * 1.6, (1.0, 1.0, 1.0))
    L.add_light(sc_col, "top", 'AREA', (cen.x, cen.y, cen.z + k * 1.4), cen, f(4, k), D * 1.2, (1.0, 1.0, 1.0))

views = {}
def cams():
    D = max(span.x, span.y, span.z)
    ED = max(espan.x, espan.y, espan.z)
    c1 = L.add_camera(sc_col, "cam_hero", (ctr.x + D * 2.05, ctr.y - D * 2.15, ctr.z + D * 1.4), ctr + Vector((0, 0, -span.z * 0.05)), lens=62)
    c2 = L.add_camera(sc_col, "cam_top", (ctr.x, ctr.y, ctr.z + D * 6), (ctr.x, ctr.y, ctr.z), ortho=max(span.x * 1.3, span.y * 1.25 * 16 / 9))
    c3 = L.add_camera(sc_col, "cam_side", (ctr.x, ctr.y - D * 6, ctr.z), ctr, ortho=max(span.x * 1.3, span.z * 1.3 * 16 / 9))
    c4 = L.add_camera(sc_col, "cam_expl", (ectr.x + ED * 2.5, ectr.y - ED * 2.85, ectr.z + ED * 1.15), ectr, lens=62)
    dt = meta["detail"]
    tgt = Vector(dt["target"]); loc = Vector(dt["loc"])
    c5 = L.add_camera(sc_col, "cam_detail", loc, tgt, lens=dt.get("lens", 95), dof_dist=(loc - tgt).length, fstop=dt.get("fstop", 5.6))
    return c1, c2, c3, c4, c5

L.setup_render((1280, 720) if LOW else (1920, 1080), samples=24 if LOW else 112)
camlist = cams()
names = ["01_perspective", "02_top", "03_side", "04_exploded", "05_detail"]
labels = ["THREE-QUARTER", "TOP VIEW", "SIDE VIEW", "EXPLODED ASSEMBLY", "MECHANICAL DETAIL"]
title = meta["title"]

# floor z per view
def set_floor(z):
    floor.location.z = z

if not NOREND:
    EXPO = [0.0, 0.7, 1.3, 0.3, 1.0]
    for i, (cam, nm, lab) in enumerate(zip(camlist, names, labels)):
        if ONLY and (i + 1) not in ONLY:
            continue
        bpy.context.scene.view_settings.exposure = EXPO[i]
        exploded = (i == 3)
        L.show(ex, c.col) if exploded else L.show(c.col, ex)
        if exploded:
            set_floor(emn.z - 4); lights_and_cams(ectr, espan, i)
        else:
            set_floor(mn.z - 0.2); lights_and_cams(ctr, span, i)
        # re-create cams? lights recreation removed cameras: rebuild
        camlist = cams() if False else camlist
        if i == 4:
            dt_ = meta['detail']; tg_ = Vector(dt_['target']); lc_ = Vector(dt_['loc'])
            kk = (lc_ - tg_).length
            L.add_light(sc_col, 'detail_key', 'AREA', tuple(tg_ + Vector((0.6, -0.5, 0.9)).normalized() * kk * 1.1), tuple(tg_), 8 * (kk * 1.1) ** 2 / 10, kk * 0.7, (1.0, 0.97, 0.92))
        L.set_stamp(f"PP DRONE  |  {title}  |  {lab}  |  PRELIMINARY")
        L.render_to(os.path.join(rdir, f"concept_{TAG}_{nm}.png"), cam)

# restore for saved file
L.show(c.col, ex); ex.hide_render = False; ex.hide_viewport = False
set_floor(mn.z - 0.2)
ex.hide_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(bdir, f"PPDrone_Concept_{TAG}.blend"))
n = L.export_stl(c, sdir)
meta_out["stl_files"] = n
json.dump(meta_out, open(os.path.join(cdir, f"metrics_concept_{TAG}.json"), "w"), indent=1)
print("DONE", TAG, "parts", len(c.parts), "printed g (100%)", meta_out["printed_mass_100pct_upper_bound_g"], "checks", chk)
