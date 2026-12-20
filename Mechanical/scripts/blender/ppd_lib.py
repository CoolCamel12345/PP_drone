"""PP Drone concept-sprint Blender helpers (PRELIMINARY geometry, units: 1 Blender unit = 1 mm).
Frame: X forward (nose), Y left, Z up. Hardware sizes are candidate/placeholder values (see
Mechanical/design_notes/CONCEPT_SPEC.md). Nothing here is validated or manufacturing-ready."""
import bpy, bmesh, math, os, json
from mathutils import Vector, Matrix

PLA_G_PER_MM3 = 1.24e-3  # 1.24 g/cm3

# ---------------------------------------------------------------- scene / bookkeeping
class Ctx:
    def __init__(self, tag):
        self.tag = tag
        self.parts = []          # dicts: obj, explode(dx,dy,dz), kind('printed'|'hardware'|'fastener'|'prop')
        self.mats = {}
        self.col = None
        self.cache = {}

def reset_scene(tag):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 0.001
    sc.unit_settings.length_unit = 'MILLIMETERS'
    c = Ctx(tag)
    c.col = bpy.data.collections.new(f"{tag}_Assembled")
    sc.collection.children.link(c.col)
    make_materials(c)
    return c

def link(c, obj, col=None):
    (col or c.col).objects.link(obj)
    return obj

def mesh_obj(c, name, bm, mat=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    link(c, ob)
    if mat:
        ob.data.materials.append(c.mats[mat])
    return ob

# ---------------------------------------------------------------- materials
def _mat(c, name, base, metal=0.0, rough=0.5, spec=0.5, coat=0.0, emit=None, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Coat Weight"].default_value = coat
    except KeyError:
        pass
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = 3.0
    c.mats[name] = m

def make_materials(c):
    _mat(c, "graphite", (0.055, 0.058, 0.064), 0.0, 0.52, coat=0.05)      # printed PLA, graphite
    _mat(c, "black", (0.012, 0.012, 0.013), 0.0, 0.6)                    # matte black
    _mat(c, "gunmetal", (0.17, 0.18, 0.2), 1.0, 0.38)                    # muted metallic
    _mat(c, "anodized", (0.10, 0.11, 0.13), 1.0, 0.30)                   # motor / hardware
    _mat(c, "bronze", (0.40, 0.30, 0.17), 1.0, 0.35)                     # fasteners, subtle accent
    _mat(c, "rubber", (0.008, 0.008, 0.009), 0.0, 0.85)
    _mat(c, "prop", (0.02, 0.022, 0.025), 0.0, 0.45, coat=0.1)
    _mat(c, "glass", (0.0, 0.0, 0.0), 0.0, 0.06, coat=1.0)
    _mat(c, "accent", (0.75, 0.24, 0.04), 0.0, 0.5)                      # muted signal orange, tiny areas
    _mat(c, "label", (0.55, 0.57, 0.6), 0.2, 0.5)
    _mat(c, "pcb", (0.02, 0.07, 0.05), 0.2, 0.45)
    _mat(c, "lipo", (0.03, 0.035, 0.05), 0.0, 0.4)

# ---------------------------------------------------------------- primitives
def circle_pts(r, n=48, cx=0.0, cy=0.0, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * i / n), cy + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]

def prism_bm(pts, z0, z1):
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z0)) for x, y in pts]
    f = bm.faces.new(vs)
    ret = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=nv, vec=(0, 0, z1 - z0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm

def prism(c, name, pts, z0, z1, mat="graphite"):
    return mesh_obj(c, name, prism_bm(pts, z0, z1), mat)

def box(c, name, x0, x1, y0, y1, z0, z1, mat="graphite"):
    return prism(c, name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, mat)

def cyl(c, name, r, z0, z1, cx=0, cy=0, n=48, mat="graphite"):
    return prism(c, name, circle_pts(r, n, cx, cy), z0, z1, mat)

def rotate_about(ob, angle_deg, axis='Z', pivot=(0, 0, 0)):
    """Rotate object (mesh data baked) about world axis through pivot."""
    R = Matrix.Rotation(math.radians(angle_deg), 4, axis)
    T = Matrix.Translation(Vector(pivot))
    M = T @ R @ T.inverted()
    ob.data.transform(M)
    ob.data.update()
    return ob

def move(ob, dx=0, dy=0, dz=0):
    ob.data.transform(Matrix.Translation((dx, dy, dz)))
    ob.data.update()
    return ob

def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data
    mats = list(old.materials)
    ob.modifiers.clear()
    ob.data = me
    for m in mats:
        me.materials.append(m)
    bpy.data.meshes.remove(old)

def bevel(ob, w=0.5, seg=2, angle=40):
    m = ob.modifiers.new("bev", 'BEVEL')
    m.width = w
    m.segments = seg
    m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(angle)
    apply_mods(ob)
    return ob

def smooth(ob, angle=38):
    me = ob.data
    for p in me.polygons:
        p.use_smooth = True
    try:
        me.shade_auto_smooth(angle=math.radians(angle))
    except Exception:
        try:
            me.set_sharp_from_angle(angle=math.radians(angle))
        except Exception:
            pass

def bool_op(ob, cutter, op='DIFFERENCE', keep=False):
    m = ob.modifiers.new("b", 'BOOLEAN')
    m.operation = op
    m.object = cutter
    m.solver = 'EXACT'
    apply_mods(ob)
    if not keep:
        bpy.data.objects.remove(cutter, do_unlink=True)
    return ob

def cut(c, ob, cutters, join=False):
    """Subtract cutters. join=True merges NON-overlapping cutters into one boolean (fast, avoids a
    Blender exact-solver crash seen with ~30 sequential cuts); overlapping cutters must use join=False."""
    cutters = [x for x in cutters if x is not None]
    if join and len(cutters) > 1:
        bm = bmesh.new()
        for x in cutters:
            me = x.data.copy()
            me.transform(x.matrix_world)
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
        for x in cutters:
            bpy.data.objects.remove(x, do_unlink=True)
        me2 = bpy.data.meshes.new("cutters")
        bm.to_mesh(me2)
        bm.free()
        base = bpy.data.objects.new("cutters", me2)
        link(c, base)
        return bool_op(ob, base)
    for x in cutters:
        bool_op(ob, x)
    return ob

def union(c, a, b):
    return bool_op(a, b, 'UNION')

def hole_cyl(c, x, y, d, z0, z1, n=24):
    return cyl(c, "hole", d / 2, z0, z1, x, y, n)

def finish(c, ob, mat=None, bev=0.0, seg=2, ang=40, sm=True):
    if bev:
        bevel(ob, bev, seg, ang)
    if mat:
        ob.data.materials.clear()
        ob.data.materials.append(c.mats[mat])
    if sm:
        smooth(ob)
    return ob

def add_part(c, ob, name, explode=(0, 0, 0), kind="printed"):
    ob.name = f"{c.tag}_{name}"
    ob.data.name = ob.name
    c.parts.append(dict(obj=ob, explode=explode, kind=kind))
    return ob

def instance(c, src, name, loc=(0, 0, 0), rotz=0, rotx=0, roty=0, explode=(0, 0, 0), kind="hardware"):
    """Linked-data copy of src placed with a transform (object-level, mesh shared)."""
    ob = bpy.data.objects.new(f"{c.tag}_{name}", src.data)
    link(c, ob)
    ob.location = loc
    ob.rotation_euler = (math.radians(rotx), math.radians(roty), math.radians(rotz))
    c.parts.append(dict(obj=ob, explode=explode, kind=kind))
    return ob

# ---------------------------------------------------------------- hardware templates
def screw_template(c, d=3.0, L=8.0, head_d=None, head_h=None, key="M3"):
    """Socket-head cap screw, axis +Z, head top at z=0, shaft toward -Z. Representative only."""
    k = ("screw", d, L)
    if k in c.cache:
        return c.cache[k]
    head_d = head_d or d * 1.8
    head_h = head_h or d * 0.95
    bm = bmesh.new()
    # head ring + shaft as lathed profile with hex recess modeled by inset
    prof = [(0, 0), (head_d / 2 * 0.92, 0), (head_d / 2, -head_h * 0.15), (head_d / 2, -head_h), (d / 2, -head_h), (d / 2, -head_h - L), (0, -head_h - L)]
    n = 24
    rings = []
    for (r, z) in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)])
    for a in range(len(prof) - 1):
        for i in range(n):
            j = (i + 1) % n
            try:
                bm.faces.new([rings[a][i], rings[a][j], rings[a + 1][j], rings[a + 1][i]])
            except ValueError:
                pass
    # hex socket: dark recess disc slightly below the top
    top = [v for v in rings[0]]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(f"screw_{d}_{L}")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(c.mats["bronze"])
    # socket as separate tiny hex
    bm2 = bmesh.new()
    hx = [bm2.verts.new((d * 0.42 * math.cos(math.pi / 3 * i), d * 0.42 * math.sin(math.pi / 3 * i), 0.02)) for i in range(6)]
    f = bm2.faces.new(hx)
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces[:])
    me2 = bpy.data.meshes.new(f"sock_{d}")
    bm2.to_mesh(me2)
    bm2.free()
    me2.materials.append(c.mats["black"])
    # join socket into screw mesh
    tmp = bpy.data.objects.new("t1", me)
    tmp2 = bpy.data.objects.new("t2", me2)
    bm3 = bmesh.new()
    bm3.from_mesh(me)
    bm3.from_mesh(me2)
    for f in bm3.faces:
        pass
    out = bpy.data.meshes.new(f"screw_{d}_{L}_joined")
    bm3.to_mesh(out)
    bm3.free()
    out.materials.append(c.mats["bronze"])
    out.materials.append(c.mats["black"])
    n1 = len(me.polygons)
    for i, p in enumerate(out.polygons):
        p.material_index = 0 if i < n1 else 1
        p.use_smooth = i < n1
    bpy.data.objects.remove(tmp)
    bpy.data.objects.remove(tmp2)
    c.cache[k] = out
    return out

def add_screw(c, name, d, L, x, y, z, up=True, explode=(0, 0, 0)):
    """Screw with head top at (x,y,z); up=True head above (shaft down)."""
    me = screw_template(c, d, L)
    ob = bpy.data.objects.new(f"{c.tag}_{name}", me)
    link(c, ob)
    ob.location = (x, y, z)
    if not up:
        ob.rotation_euler = (math.pi, 0, 0)
    c.parts.append(dict(obj=ob, explode=explode, kind="fastener"))
    return ob

def _blade_bm(R=38.25, hub_r=6.0, nblades=3, cw=True, base_z=0.0):
    """Tri-blade prop (placeholder geometry loosely sized to 3016: tip Ø76.5)."""
    bm = bmesh.new()
    sgn = -1 if cw else 1
    secs = 9
    for b in range(nblades):
        ang0 = 2 * math.pi * b / nblades
        rings = []
        for i in range(secs):
            t = i / (secs - 1)
            r = hub_r - 1.0 + t * (R - hub_r + 1.0)
            chord = 6.2 * (0.55 + 0.9 * math.sin(math.pi * min(1, t * 0.95 + 0.08))) * (1 - 0.35 * t)
            pitch = math.radians(28 - 22 * t)
            th = 1.3 * (1 - 0.65 * t) + 0.25
            pts = []
            for (u, v) in [(-0.5, -th / 2), (0.5, -th * 0.2), (0.5, th * 0.3), (-0.5, th / 2)]:
                cx_ = u * chord
                # pitch rotation about radial axis
                xx = cx_ * math.cos(pitch) - v * math.sin(pitch)
                zz = cx_ * math.sin(pitch) * sgn + v * math.cos(pitch) + base_z
                # sweep (curved leading edge)
                sweep = 0.12 * t * t * R * sgn
                px = r
                py = xx * sgn + sweep * 0.3
                pts.append((px, py, zz))
            rings.append([bm.verts.new((p[0] * math.cos(ang0) - p[1] * math.sin(ang0), p[0] * math.sin(ang0) + p[1] * math.cos(ang0), p[2])) for p in pts])
        for a in range(secs - 1):
            for i in range(4):
                j = (i + 1) % 4
                try:
                    bm.faces.new([rings[a][i], rings[a][j], rings[a + 1][j], rings[a + 1][i]])
                except ValueError:
                    pass
        try:
            bm.faces.new(rings[0])
            bm.faces.new(list(reversed(rings[-1])))
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm

def prop_template(c, cw=True, R=38.25):
    k = ("prop", cw, R)
    if k in c.cache:
        return c.cache[k]
    bm = _blade_bm(R=R, cw=cw)
    # hub: cylinder 5.5 thick, Ø12 (placeholder)
    hub = prism_bm(circle_pts(6.2, 32), -1.6, 3.9)
    me_h = bpy.data.meshes.new("hub")
    hub.to_mesh(me_h)
    hub.free()
    me_b = bpy.data.meshes.new("blades")
    bm.to_mesh(me_b)
    bm.free()
    bm2 = bmesh.new()
    bm2.from_mesh(me_b)
    bm2.from_mesh(me_h)
    out = bpy.data.meshes.new(f"prop_{'cw' if cw else 'ccw'}")
    bm2.to_mesh(out)
    bm2.free()
    bpy.data.meshes.remove(me_b)
    bpy.data.meshes.remove(me_h)
    out.materials.append(c.mats["prop"])
    for p in out.polygons:
        p.use_smooth = True
    c.cache[k] = out
    return out

def motor_template(c):
    """Candidate 1404-class motor envelope Ø19.9 x 18.4 (placeholder shape), base at z=0."""
    if "motor" in c.cache:
        return c.cache["motor"]
    parts = []
    bm = bmesh.new()
    def add(pts, z0, z1):
        b = prism_bm(pts, z0, z1)
        me = bpy.data.meshes.new("m")
        b.to_mesh(me)
        b.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    add(circle_pts(7.2, 40), 0, 4.0)               # stator base
    add(circle_pts(9.95, 56), 4.0, 17.4)           # bell
    add(circle_pts(8.2, 56), 17.4, 18.4)           # bell top step
    add(circle_pts(0.75, 12), 18.4, 23.4)          # shaft 1.5 mm
    # mounting plate 12x12 foot (M2 9x9 pattern)
    add([(-6, -6), (6, -6), (6, 6), (-6, 6)], -0.8, 0)
    me = bpy.data.meshes.new("motor")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(c.mats["anodized"])
    c.cache["motor"] = me
    return me

def battery_obj(c, name, x0, x1, y0, y1, z0, z1, explode=(0, 0, 0)):
    ob = box(c, "bat", x0, x1, y0, y1, z0, z1, "lipo")
    finish(c, ob, "lipo", bev=1.2, seg=3)
    # label band + lead stub (XT30 placeholder)
    return add_part(c, ob, name, explode, kind="hardware")

def fc_stack(c, name, cx, cy, z0, explode=(0, 0, 0), size=32.0, standoff=5.0):
    """Two-board FC/ESC stack PLACEHOLDER (32 x 32 board, 26 mm hole pattern, ~8 mm height)."""
    h = size / 2
    b1 = box(c, "fc1", cx - h, cx + h, cy - h, cy + h, z0, z0 + 1.6, "pcb")
    b2 = box(c, "fc2", cx - h, cx + h, cy - h, cy + h, z0 + standoff + 1.6, z0 + standoff + 3.2, "pcb")
    chip = box(c, "chip", cx - 5, cx + 5, cy - 5, cy + 5, z0 + standoff + 3.2, z0 + standoff + 4.4, "black")
    bm = bmesh.new()
    for ob in (b1, b2, chip):
        me = ob.data.copy()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        bpy.data.objects.remove(ob, do_unlink=True)
    for sx in (-13, 13):
        for sy in (-13, 13):
            b = prism_bm(circle_pts(1.6, 6), z0 + 1.6, z0 + standoff + 1.6)
            me = bpy.data.meshes.new("s")
            b.to_mesh(me)
            b.free()
            me.transform(Matrix.Translation((cx + sx, cy + sy, 0)))
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
    out = mesh_obj(c, name, bm, "pcb")
    return add_part(c, out, name, explode, kind="hardware")

def place_motor_prop(c, tag, mx, my, base_z, cw, explode_m=(0, 0, 0), explode_p=(0, 0, 0)):
    mm = motor_template(c)
    m = bpy.data.objects.new(f"{c.tag}_motor_{tag}", mm)
    link(c, m)
    m.location = (mx, my, base_z)
    c.parts.append(dict(obj=m, explode=explode_m, kind="hardware"))
    pm = prop_template(c, cw)
    p = bpy.data.objects.new(f"{c.tag}_prop_{tag}", pm)
    link(c, p)
    p.location = (mx, my, base_z + 20.0)       # hub bottom sits on the bell-top/shaft step (placeholder retention)
    c.parts.append(dict(obj=p, explode=explode_p, kind="prop"))
    return m, p

def prism_xz(c, name, pts_xz, y0, y1, mat="graphite"):
    """Prism whose 2D profile is in the XZ plane, extruded over y in [y0,y1]."""
    ob = prism(c, name, pts_xz, -y1, -y0, mat)
    ob.data.transform(Matrix.Rotation(math.radians(90), 4, 'X'))
    ob.data.update()
    return ob

def prism_yz(c, name, pts_yz, x0, x1, mat="graphite"):
    """Prism whose 2D profile is in the YZ plane (y,z), extruded over x in [x0,x1]."""
    ob = prism(c, name, [(z_, y_) for (y_, z_) in pts_yz], x0, x1, mat)
    # currently coords (a=z,b=y,c=x): permute to (x,y,z)
    me = ob.data
    for v in me.vertices:
        a, b, cc = v.co
        v.co = (cc, b, a)
    me.flip_normals() if False else None
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    me.update()
    return ob

def label_text(c, text, x, y, z, size=4.0, rot=(0, 0, 0), depth=0.25, mat="label", name="label"):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = text
    cu.size = size
    cu.extrude = depth
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    ob = bpy.data.objects.new(f"{c.tag}_{name}", cu)
    link(c, ob)
    ob.location = (x, y, z)
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    ob.data.materials.append(c.mats[mat])
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    ob2 = bpy.data.objects.new(f"{c.tag}_{name}", me)
    link(c, ob2)
    ob2.matrix_world = ob.matrix_world
    me.materials.clear()
    me.materials.append(c.mats[mat])
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    c.parts.append(dict(obj=ob2, explode=(0, 0, 0), kind="marking"))
    return ob2

# ---------------------------------------------------------------- checks / metrics
def world_verts(ob):
    M = ob.matrix_world
    return [M @ v.co for v in ob.data.vertices]

def mesh_volume_mm3(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    v = abs(bm.calc_volume())
    bm.free()
    return v

def bbox(ob):
    vs = world_verts(ob)
    return [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]

def check_concept(c, motors, prop_r=38.25, gap_min=8.0, vert_min=3.0):
    """motors: list of (x,y,blade_z_min). Prop-to-prop gap and printed-structure vs prop-disc clearance."""
    rep = {"prop_gap_mm": None, "vertical_clearance_mm": None, "prop_overlap": False}
    gaps = []
    for i in range(len(motors)):
        for j in range(i + 1, len(motors)):
            d = math.hypot(motors[i][0] - motors[j][0], motors[i][1] - motors[j][1])
            gaps.append(d - 2 * prop_r)
    rep["prop_gap_mm"] = round(min(gaps), 2)
    rep["prop_overlap"] = min(gaps) < 0
    # printed structure sitting inside any prop disc footprint must be below blade plane
    worst = 1e9
    for p in c.parts:
        if p["kind"] != "printed":
            continue
        for v in world_verts(p["obj"]):
            for (mx, my, zb) in motors:
                if math.hypot(v.x - mx, v.y - my) < prop_r + 1.0 and v.z < zb + 40:
                    # above blade plane -> counts as clearance violation if above zb - vert_min
                    worst = min(worst, zb - v.z)
    rep["vertical_clearance_mm"] = None if worst == 1e9 else round(worst, 2)
    rep["pass"] = (not rep["prop_overlap"]) and rep["prop_gap_mm"] >= gap_min and (worst == 1e9 or worst >= vert_min)
    return rep

def part_report(c):
    rows = []
    tot = 0.0
    for p in c.parts:
        ob = p["obj"]
        if p["kind"] in ("printed",):
            v = mesh_volume_mm3(ob)
            tot += v
            rows.append(dict(name=ob.name, kind=p["kind"], volume_mm3=round(v, 1), mass_100pct_g=round(v * PLA_G_PER_MM3, 2)))
        else:
            rows.append(dict(name=ob.name, kind=p["kind"]))
    return rows, tot

# ---------------------------------------------------------------- exploded collection
def build_exploded(c):
    sc = bpy.context.scene
    ex = bpy.data.collections.new(f"{c.tag}_Exploded")
    sc.collection.children.link(ex)
    for p in c.parts:
        ob = p["obj"]
        n = ob.copy()
        n.name = ob.name + "_x"
        n.location = ob.location + Vector(p["explode"])
        ex.objects.link(n)
        # leader line for exploded view (thin line along the explode vector)
    return ex

# ---------------------------------------------------------------- export
def export_stl(c, outdir, subset=("printed",)):
    os.makedirs(outdir, exist_ok=True)
    n = 0
    for p in c.parts:
        if p["kind"] not in subset:
            continue
        ob = p["obj"]
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        # export through a baked, world-space copy to guarantee mm coordinates
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
        me.transform(ob.matrix_world)
        tmp = bpy.data.objects.new("tmp_export", me)
        bpy.context.scene.collection.objects.link(tmp)
        tmp.select_set(True)
        bpy.context.view_layer.objects.active = tmp
        fn = os.path.join(outdir, ob.name + ".stl")
        bpy.ops.wm.stl_export(filepath=fn, export_selected_objects=True, global_scale=1.0, apply_modifiers=False)
        bpy.data.objects.remove(tmp)
        bpy.data.meshes.remove(me)
        n += 1
    return n

# ---------------------------------------------------------------- studio + render
def studio(c, size=900):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.006, 0.007, 0.009, 1)
    bg.inputs[1].default_value = 1.0
    sc_col = bpy.data.collections.new("Studio")
    sc.collection.children.link(sc_col)
    # floor: dark glossy disc
    bm = prism_bm(circle_pts(size, 96), -0.2, 0.0)
    me = bpy.data.meshes.new("floor")
    bm.to_mesh(me)
    bm.free()
    fl = bpy.data.objects.new("floor", me)
    sc_col.objects.link(fl)
    m = bpy.data.materials.new("floor")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.012, 0.013, 0.015, 1)
    b.inputs["Roughness"].default_value = 0.32
    b.inputs["Metallic"].default_value = 0.0
    fl.data.materials.append(m)
    return sc_col, fl

def add_light(col, name, kind, loc, target, energy, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    if kind == 'AREA':
        ld.shape = 'RECTANGLE'
        ld.size = size
        ld.size_y = size * 0.6
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    col.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob

def add_camera(col, name, loc, target, lens=70, ortho=None, dof_dist=None, fstop=None):
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho
    else:
        cd.lens = lens
        cd.sensor_width = 36
    cd.clip_start = 1
    cd.clip_end = 20000
    if dof_dist:
        cd.dof.use_dof = True
        cd.dof.focus_distance = dof_dist
        cd.dof.aperture_fstop = fstop or 4.0
    ob = bpy.data.objects.new(name, cd)
    col.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    up = 'Y'
    ob.rotation_euler = d.to_track_quat('-Z', up).to_euler()
    return ob

def setup_render(res=(1920, 1080), samples=96):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.samples = samples
    cy.use_denoising = True
    try:
        cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    try:
        pref = bpy.context.preferences.addons['cycles'].preferences
        pref.compute_device_type = 'METAL'
        pref.get_devices()
        for d in pref.devices:
            d.use = (d.type == 'METAL')
        cy.device = 'GPU'
    except Exception as e:
        print("GPU setup failed:", e)
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = 0.0

def set_stamp(text):
    sc = bpy.context.scene
    r = sc.render
    r.use_stamp = True
    for a in ("use_stamp_date", "use_stamp_time", "use_stamp_render_time", "use_stamp_frame", "use_stamp_frame_range",
              "use_stamp_memory", "use_stamp_hostname", "use_stamp_camera", "use_stamp_lens", "use_stamp_scene",
              "use_stamp_marker", "use_stamp_filename", "use_stamp_sequencer_strip"):
        setattr(r, a, False)
    r.use_stamp_note = True
    r.stamp_note_text = text
    r.stamp_font_size = max(12, int(sc.render.resolution_x / 85))
    r.stamp_foreground = (0.82, 0.85, 0.88, 1)
    r.stamp_background = (0.0, 0.0, 0.0, 0.0)
    try:
        r.use_stamp_labels = False
    except Exception:
        pass

def render_to(path, cam):
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

def show(col_show, col_hide):
    col_show.hide_render = False
    col_show.hide_viewport = False
    col_hide.hide_render = True
    col_hide.hide_viewport = True
