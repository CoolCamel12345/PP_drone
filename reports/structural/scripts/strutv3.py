import Part
from FreeCAD import Vector as V
D='/private/tmp/claude-501/s/211838393208/scratchpad/struct/step/'
s=Part.read(D+'CB07_LandingStrut.step')
def prism_xz(pts,y0,y1):
    w=Part.makePolygon([V(x,y0,z) for x,z in pts]+[V(pts[0][0],y0,pts[0][1])])
    return Part.Face(w).extrude(V(0,y1-y0,0))
t=3.5
leg=[(6,0),(18,0),(18,3),(12+t,3),(10+t,31.8),(10-t,31.8),(12-t,3),(6,3)]
new=s.fuse(prism_xz(leg,-5,5)).fuse(Part.makeBox(3.5,10,3.6,V(13,-5,30.0))).removeSplitter()
print('valid',new.isValid(),'mass g',new.Volume*1.24e-3,flush=True)
new.exportStep(D+'CB07_strut_v3.step')
