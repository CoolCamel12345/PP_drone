import sys,json; sys.path.insert(0,'.')
from fe import *
E,NU=2300.0,0.36
name=sys.argv[1]; H=float(sys.argv[2])   # CB01_BottomPlate / CB02_TopPlate
tag=name[:4]; os.makedirs('run/'+tag,exist_ok=True)
p='m/%s_%g.inp'%(name,H)
if not os.path.exists(p): mesh_step(os.path.abspath('step/%s.step'%name),os.path.abspath(p),H)
X,T=read_inp(p); nn=len(X); bf=boundary_faces(T); print(name,H,nn,len(T),flush=True)
S2=math.sqrt(0.5)
def inplane(q): return q[0],q[1]
clampB={(sx,sy,r):(sx*r*S2,sy*r*S2) for sx in(1,-1) for sy in(1,-1) for r in(29.0,36.0)}
tray=[(sx*36.4,sy*9.0) for sx in(1,-1) for sy in(1,-1)]
lug=[(sx*24.0,0.0) for sx in(1,-1)]
fcp=[(sx*13.0,sy*13.0) for sx in(1,-1) for sy in(1,-1)]
ztop=2.4
def annulus(centers,ri,ro,z):
    return select_faces(bf,X,lambda q:abs(q[2]-z)<1e-3 and any(ri-0.06<=math.hypot(q[0]-cx,q[1]-cy)<=ro+0.06 for cx,cy in centers))
def capsule(z,u0,u1,hv):
    out=[]
    for sx in(1,-1):
        for sy in(1,-1):
            out+=select_faces(bf,X,lambda q,sx=sx,sy=sy:abs(q[2]-z)<1e-3 and u0<=(sx*q[0]+sy*q[1])*S2<=u1 and abs((-sy*sx*q[0]*0)+(sx*sy)*0+ ( (sy*q[1]-sx*q[0])*S2 ))<=hv)
    return out
def holefaces(c,r,dirv):
    return select_faces(bf,X,lambda q:abs(math.hypot(q[0]-c[0],q[1]-c[1])-r)<0.08 and ((q[0]-c[0])*dirv[0]+(q[1]-c[1])*dirv[1])>0.3*r and 0<q[2]<ztop+1e-6)
def near(pt,z):
    d=np.linalg.norm(X-np.array([pt[0],pt[1],z]),axis=1); return int(np.argmin(d))
rb=[(near((0,0),ztop/2),(1,2,3)),(near((30,0),ztop/2),(2,3)),(near((0,20),ztop/2),(3,))]
def load_nodes(groups):
    cl={}
    for faces,F in groups:
        f,A=face_force(faces,X,F)
        for n,v in f.items(): cl[n]=cl.get(n,0)+v
    return cl
def zface(faces,fz,total):
    return (faces,(0,0,fz*total))
cases={}
if tag=='CB01':
    ann=lambda cs: annulus(cs,1.7,2.75,ztop)
    # BP1 landing/hang: down P/4 at each tray hole (head bearing, top face), up P/4 on each flange footprint (bottom face)
    g=[]
    for c in tray: g.append((annulus([c],1.7,2.75,ztop),(0,0,-0.25)))
    for sx in(1,-1):
        for sy in(1,-1):
            ff=select_faces(bf,X,lambda q,sx=sx,sy=sy:abs(q[2])<1e-3 and 25.5<=(sx*q[0]+sy*q[1])*S2<=41.0 and abs((sy*q[1]-sx*q[0])*S2)<=5.0)
            g.append((ff,(0,0,0.25)))
    cases['BP1_tray_vs_flange']=g
    # BP2 arm-root couple: unit tip load -> P=1 N pair at r=29 (up) / r=36 (down) on top-face annuli
    g=[]
    for sx in(1,-1):
        for sy in(1,-1):
            c1=(sx*29*S2,sy*29*S2); c2=(sx*36*S2,sy*36*S2)
            g.append((annulus([c1],1.7,2.75,ztop),(0,0,1.0))); g.append((annulus([c2],1.7,2.75,ztop),(0,0,-1.0)))
    cases['BP2_arm_couple_vertical']=g
    # BP3 in-plane (yaw) couple: tangential +/- 1 N at the two bolts of each arm
    g=[]
    for sx in(1,-1):
        for sy in(1,-1):
            tdir=(-sy*S2*sx*0+(-sy)*S2, sx*S2)  # tangent direction (ccw) for this arm
            tdir=(-sy*S2, sx*S2); alt=1 if sx*sy>0 else -1
            for r,s in((29.0,alt),(36.0,-alt)):
                c=(sx*r*S2,sy*r*S2)
                g.append((holefaces(c,1.7,(s*tdir[0],s*tdir[1])),(s*tdir[0],s*tdir[1],0)))
    cases['BP3_arm_couple_inplane']=g
else:
    g=[]
    for c in lug: g.append((annulus([c],1.7,3.0,ztop),(0,0,-0.5)))
    for sx in(1,-1):
        for sy in(1,-1):
            ff=select_faces(bf,X,lambda q,sx=sx,sy=sy:abs(q[2])<1e-3 and 20.0<=(sx*q[0]+sy*q[1])*S2<=41.0 and abs((sy*q[1]-sx*q[0])*S2)<=5.0)
            g.append((ff,(0,0,0.25)))
    cases['TP1_hatch_vs_arm']=g
    g=[]
    for sx in(1,-1):
        for sy in(1,-1):
            c1=(sx*29*S2,sy*29*S2); c2=(sx*36*S2,sy*36*S2)
            g.append((annulus([c1],1.7,2.75,ztop),(0,0,1.0))); g.append((annulus([c2],1.7,2.75,ztop),(0,0,-1.0)))
    cases['TP2_arm_couple_vertical']=g
    g=[]
    for sx in(1,-1):
        for sy in(1,-1):
            tdir=(-sy*S2, sx*S2); alt=1 if sx*sy>0 else -1
            for r,s in((29.0,alt),(36.0,-alt)):
                c=(sx*r*S2,sy*r*S2)
                g.append((holefaces(c,1.7,(s*tdir[0],s*tdir[1])),(s*tdir[0],s*tdir[1],0)))
    cases['TP3_arm_couple_inplane']=g
res={}
for cn,g in cases.items():
    for faces,F in g:
        assert len(faces)>0,(cn,F)
    cl=load_nodes(g)
    job=os.path.abspath('run/%s/%s_%g'%(tag,cn,H))
    write_deck(job+'.inp',X,T,E,NU,fixed=rb,cloads=cl)
    run_ccx(job); r=read_frd(job+'.frd',nn); S=stress_arrays(r,nn); w=principal(S)[:,2]; v=vm(S); RF=get_RF(r,nn); U=get_U(r,nn)
    i=int(np.argmax(w)); sz=np.argmax(S[:,2])
    tot=np.zeros(3)
    for n,f in cl.items(): tot+=f
    res[cn]=dict(s1=float(w.max()),at=[round(float(a),2) for a in X[i]],vm=float(v.max()),szz=float(S[:,2].max()),umax=float(np.abs(U).max()),RFmax=float(np.abs(RF[[n for n,_ in rb]]).max()),Fsum=[float(a) for a in tot],nloaded=len(cl))
    print(cn,'s1 %.3f at %s vm %.3f szz %.3f umax %.4f mm RFmax %.3g loadnodes %d Fsum %s'%(w.max(),X[i].round(1),v.max(),S[:,2].max(),np.abs(U).max(),res[cn]['RFmax'],len(cl),tot.round(3)),flush=True)
json.dump(res,open('results/%s_%g.json'%(tag,H),'w'),indent=1)
