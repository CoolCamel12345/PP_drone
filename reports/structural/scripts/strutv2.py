import Part
from FreeCAD import Vector as V
D='/private/tmp/claude-501/s/211838393208/scratchpad/struct/step/'
s=Part.read(D+'CB07_LandingStrut.step')
def prism_xz(pts,y0,y1):
    w=Part.makePolygon([V(x,y0,z) for x,z in pts]+[V(pts[0][0],y0,pts[0][1])])
    return Part.Face(w).extrude(V(0,y1-y0,0))
leg=[(6,0),(18,0),(18,3),(14.5,3),(12.5,31.8),(7.5,31.8),(9.5,3),(6,3)]
new=s.fuse(prism_xz(leg,-5,5))
g_in=[(7.62,30.0),(4.12,30.0),(7.85,26.5)]
g_out=[(12.62,30.0),(16.12,30.0),(12.85,26.5)]
new=new.fuse(prism_xz(g_in,-5,5)).fuse(prism_xz(g_out,-5,5))
# extend flange outward 13 -> 16.5 to carry the outer gusset
new=new.fuse(Part.makeBox(3.5,10,3.6,V(13,-5,30.0)))
new=new.removeSplitter()
print('valid',new.isValid(),'vol',new.Volume,'mass g',new.Volume*1.24e-3,'orig',s.Volume,flush=True)
new.exportStep(D+'CB07_strut_v2.step')
