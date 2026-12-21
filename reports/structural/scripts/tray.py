import sys,json; sys.path.insert(0,'.')
from fe import *
E,NU=2300.0,0.36
H=float(sys.argv[1]); os.makedirs('run/CB09',exist_ok=True)
p='m/CB09_BatteryTray_%g.inp'%H
if not os.path.exists(p): mesh_step(os.path.abspath('step/CB09_BatteryTray.step'),os.path.abspath(p),H)
X,T=read_inp(p); nn=len(X); bf=boundary_faces(T); print('tray',H,nn,len(T),flush=True)
ZT=27.6; posts=[(sx*36.4,sy*9.0) for sx in(1,-1) for sy in(1,-1)]
top=[n for n in range(nn) if abs(X[n][2]-ZT)<1e-3 and any(math.hypot(X[n][0]-c[0],X[n][1]-c[1])<=3.9 for c in posts)]
print('post-top support nodes',len(top))
fixed=[(n,(1,2,3)) for n in top]
floor=select_faces(bf,X,lambda q:abs(q[2]-1.2)<1e-3 and abs(q[0])<32.5 and abs(q[1])<14.5)
sy_=17.45; slots=[(sx*12.0,s*sy_) for sx in(1,-1) for s in(1,-1)]
slotf=select_faces(bf,X,lambda q:any(abs(q[0]-cx)<=5.35 and abs(q[1]-cy)<=1.3 for cx,cy in slots) and -1e-3<=q[2]<=1.2+1e-3)
wallx=select_faces(bf,X,lambda q:abs(q[0]-32.5)<1e-3 and abs(q[1])<14.5 and 1.2<q[2]<11.2)
wally=select_faces(bf,X,lambda q:abs(q[1]-14.5)<1e-3 and abs(q[0])<32.5 and 1.2<q[2]<11.2)
print('faces floor/slot/wallx/wally',len(floor),len(slotf),len(wallx),len(wally))
cases={'T1_floor_down':[(floor,(0,0,-1.0))],'T2_strap_pull':[(slotf,(0,0,-1.0))],'T3_wall_x':[(wallx,(1.0,0,0))],'T4_wall_y':[(wally,(0,1.0,0))]}
res={}
for cn,g in cases.items():
    cl={}
    for faces,F in g:
        assert faces
        f,A=face_force(faces,X,F)
        for n,v in f.items(): cl[n]=cl.get(n,0)+v
    job=os.path.abspath('run/CB09/%s_%g'%(cn,H))
    write_deck(job+'.inp',X,T,E,NU,fixed=fixed,cloads=cl); run_ccx(job)
    r=read_frd(job+'.frd',nn); S=stress_arrays(r,nn); w=principal(S)[:,2]; v=vm(S); U=get_U(r,nn); RF=get_RF(r,nn)
    # exclude support singularity: z<25
    mask=X[:,2]<25.5
    i=int(np.argmax(np.where(mask,w,-1e9)))
    res[cn]=dict(s1_all=float(w.max()),s1=float(w[i]),at=[round(float(a),2) for a in X[i]],vm=float(v[mask].max()),umax=float(np.abs(U).max()),Rz=float(RF[top,2].sum()),Rx=float(RF[top,0].sum()))
    print(cn,'s1 all %.3f masked %.3f at %s vm %.3f umax %.4f mm Rz %.3f Rx %.3f'%(w.max(),w[i],X[i].round(1),v[mask].max(),np.abs(U).max(),RF[top,2].sum(),RF[top,0].sum()),flush=True)
# modal: battery 64 g lumped rigidly on floor top
fl=nodes_of(floor)
job=os.path.abspath('run/CB09/modal_%g'%H)
write_deck(job+'.inp',X,T,E,NU,fixed=fixed,rigid=[dict(nodes=fl,ref=(0,0,10.0))],analysis='freq',nmodes=6,point_mass=64e-3*1e-3); run_ccx(job)
res['modal_Hz']=read_freqs(job); print('modal',res['modal_Hz'])
json.dump(res,open('results/CB09_%g.json'%H,'w'),indent=1)
