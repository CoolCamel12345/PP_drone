import Part, FreeCAD, math, json
from FreeCAD import Vector as V
D='/private/tmp/claude-501/s/211838393208/scratchpad/struct/step/'
out={}
def slice_face(name,z):
    s=Part.read(D+name+'.step')
    ws=s.slice(V(0,0,1),z)
    # build faces: outer = largest wire; others holes
    ws=sorted(ws,key=lambda w:-abs(Part.Face(w).Area))
    f=Part.Face(ws[0])
    for w in ws[1:]:
        f=f.cut(Part.Face(w))
    return f.Faces[0] if len(f.Faces)==1 else f
def opening_loss(f,d):
    try:
        e=f.makeOffset2D(-d,0,False)
        o=e.makeOffset2D(d,0,False)
        lost=f.cut(o)
        # lost pieces
        pcs=[(x.Area,x.CenterOfMass) for x in lost.Faces if x.Area>0.02]
        return pcs
    except Exception as ex:
        return [('err',str(ex))]
for name,z in (('CB01_BottomPlate',1.2),('CB02_TopPlate',1.2),('CB09_BatteryTray',0.6)):
    f=slice_face(name,z); out[name]={'area':f.Area}
    for d in (0.4,0.5,0.6,0.7):
        pcs=opening_loss(f,d)
        pcs=sorted(pcs,key=lambda t:-t[0] if t[0]!='err' else 0)
        out[name]['open_%.1f'%d]=dict(n=len(pcs),total=sum(p[0] for p in pcs if p[0]!='err'),top=[(round(a,2),[round(c.x,1),round(c.y,1)]) for a,c in pcs[:6] if a!='err'])
        print(name,'opening d=%.1f (rib<%.1f mm)'%(d,2*d),out[name]['open_%.1f'%d],flush=True)
# arm: slices at z=0.8 (flange), 3.0 (web), 5.2 (top flange)
for z in (0.8,3.0,5.2):
    f=slice_face('CB04_Arm',z); out['arm_z%.1f'%z]={'area':f.Area}
    for d in (0.4,0.5,0.6,0.7,0.8):
        pcs=opening_loss(f,d); pcs=sorted(pcs,key=lambda t:-t[0] if t[0]!='err' else 0)
        out['arm_z%.1f'%z]['open_%.1f'%d]=dict(n=len(pcs),total=sum(p[0] for p in pcs if p[0]!='err'),top=[(round(a,2),[round(c.x,1),round(c.y,1)]) for a,c in pcs[:6] if a!='err'])
        print('arm z',z,'rib<%.1f'%(2*d),out['arm_z%.1f'%z]['open_%.1f'%d],flush=True)
json.dump(out,open('/private/tmp/claude-501/s/211838393208/scratchpad/struct/results/thin.json','w'),indent=1)
