"""Mass / CG / inertia scenarios for Concept_B_CAD_LW (2026-12-21).
Input : data/rebaseline_2026-12-21/cad_solids_raw.json (FreeCAD, STEP CAD/Concept_B_Lightweight assembly)
Output: data/rebaseline_2026-12-21/mass_inertia_scenarios.json
Units : CAD mm, mm^3; output kg, m, kg m^2.  CAD frame: x assumed forward, z up (ASSUMPTION).
Per-solid MatrixOfInertia is about the solid's own CoM at unit density (verified by a box test), mm^5.
"""
import json, re, numpy as np
D="data/rebaseline_2026-12-21/"
raw=[r for r in json.load(open(D+"cad_solids_raw.json")) if r["label"]!="PPDrone_ConceptB_Assembly"]
assert len(raw)==104, len(raw)
RHO_PLA=1.24e-3; RHO_STEEL=7.85e-3; RHO_NYLON=1.14e-3   # g/mm^3 (PLA 1.24 per CAD docs; steel/nylon textbook assumptions)
def cls(l):
    b=re.sub(r"\d+$","",l) if not re.match(r"^(CB|PH|HW)\d",l) else l
    if l.startswith("CB"): return "printed"
    if l.startswith("PH01"): return "motor"
    if l.startswith("PH03"): return "battery"
    if l.startswith("PH04"): return "aio"
    if l.startswith("PH05"): return "xt30"
    if l.startswith("PH06"): return "cap"
    if l.startswith("HW"): return "hw"
    if l.startswith("XING2") : return "motor"
    return "other:"+l
for r in raw:
    r["cls"]=cls(r["label"])
    if r["label"].startswith("PH01") or "XING2" in r["label"]: r["cls"]="motor"
from collections import Counter
print(Counter(r["cls"] for r in raw))
print("printed solid volume mm3",sum(r["vol"] for r in raw if r["cls"]=="printed"), "-> g @100%", sum(r["vol"] for r in raw if r["cls"]=="printed")*RHO_PLA)
hw_vol=sum(r["vol"] for r in raw if r["cls"]=="hw"); print("hardware volume mm3",hw_vol,"steel g",hw_vol*RHO_STEEL,"nylon g",hw_vol*RHO_NYLON)
# prop point masses: 4 props at motor xy, z = motor_base + 17.9 + 2.75 (prop bottom 0.5 mm into 18.4 mm motor; hub CoM 2.75 above prop bottom)  ASSUMPTION
motors=[r for r in raw if r["cls"]=="motor"]; assert len(motors)==4
props=[]
for m in motors:
    base=m["com"][2]-9.26
    props.append(dict(label="prop",com=[m["com"][0],m["com"][1],base+18.4-0.5+2.75]))
def build(name,fill,hw_kind,hw_allow_g,wire_g,aio_g,prop_g=1.18,motor_g=9.1,batt_g=62.0):
    bodies=[]  # (mass_g, com mm, I about com in g*mm^2 (3x3)) 
    def solid(r,mass):
        dens=mass/r["vol"]; return (mass,np.array(r["com"]),np.array(r["I"])*dens)
    for r in raw:
        c=r["cls"]
        if c=="printed": bodies.append(solid(r,r["vol"]*RHO_PLA*fill))
        elif c=="motor": bodies.append(solid(r,motor_g))
        elif c=="battery": bodies.append(solid(r,batt_g))
        elif c=="aio": bodies.append(solid(r,aio_g))
        elif c=="xt30" or c=="cap": pass   # lead/cap mass carried in wiring allowance (pack mass 62 g is the seller figure; assumed to include lead)
        elif c=="hw":
            if hw_kind=="steel": bodies.append(solid(r,r["vol"]*RHO_STEEL))
            elif hw_kind=="nylon": bodies.append(solid(r,r["vol"]*RHO_NYLON))
    if hw_kind=="allowance":
        hwr=[r for r in raw if r["cls"]=="hw"]; tv=sum(r["vol"] for r in hwr)
        for r in hwr: bodies.append(solid(r,hw_allow_g*r["vol"]/tv))
    for p in props: bodies.append((prop_g,np.array(p["com"]),np.zeros((3,3))))
    # wiring/strap/cap/XT30 lumped: spread 50% at battery CoM-ish & 50% at plate centre (ASSUMPTION), point masses
    batt=[r for r in raw if r["cls"]=="battery"][0]
    bodies.append((wire_g/2,np.array([0.0,0.0,2.0]),np.zeros((3,3))))
    bodies.append((wire_g/2,np.array(batt["com"]),np.zeros((3,3))))
    M=sum(b[0] for b in bodies); com=sum(b[0]*b[1] for b in bodies)/M
    I=np.zeros((3,3))
    for m,c,Ic in bodies:
        d=c-com; I+=Ic+m*((d@d)*np.eye(3)-np.outer(d,d))
    by={}
    return dict(name=name,mass_g=M,com_mm=com.tolist(),I_gmm2=I.tolist(),
        I_kgm2_diag=[I[0,0]*1e-9,I[1,1]*1e-9,I[2,2]*1e-9],
        I_kgm2_offdiag=[I[0,1]*1e-9,I[0,2]*1e-9,I[1,2]*1e-9],
        printed_g=sum(b[0] for b in bodies[:0]))
sc=[
 build("A_optimistic_25pct_infill_BOMhw6g",0.25,"allowance",6.0,6.0,5.58),
 build("B_nominal_40pct_infill_BOMhw8g",0.40,"allowance",8.0,9.0,5.58),
 build("C_100pct_infill_BOMhw8g",1.00,"allowance",8.0,9.0,5.58),
 build("D_100pct_infill_nylonCADhw",1.00,"nylon",0,9.0,5.92),
 build("E_100pct_infill_steelCADhw_pessimistic",1.00,"steel",0,12.0,5.92),
 build("F_40pct_infill_steelCADhw",0.40,"steel",0,9.0,5.58),
]
pm=sum(r["vol"] for r in raw if r["cls"]=="printed")*RHO_PLA
out=dict(date="2026-12-21",printed_100pct_g=pm,hardware_volume_mm3=hw_vol,hw_steel_g=hw_vol*RHO_STEEL,hw_nylon_g=hw_vol*RHO_NYLON,scenarios=sc,
   geometry=dict(motor_xy_mm=[m["com"][:2] for m in motors]))
json.dump(out,open(D+"mass_inertia_scenarios.json","w"),indent=1)
for s in sc: print(s["name"],round(s["mass_g"],1),"g  CoMz",round(s["com_mm"][2],2),"I kgm2",[f"{x:.3e}" for x in s["I_kgm2_diag"]],[f"{x:.1e}" for x in s["I_kgm2_offdiag"]])
print(out["geometry"])
