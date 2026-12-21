import sys,json; sys.path.insert(0,'.')
from fe import *
E,NU=2300.0,0.36
H=float(sys.argv[1]) if len(sys.argv)>1 else 0.8
os.makedirs('run/arm',exist_ok=True)
p='m/CB04_Arm_%g.inp'%H
if not os.path.exists(p): mesh_step(os.path.abspath('step/CB04_Arm.step'),os.path.abspath(p),H)
X,T=read_inp(p); nn=len(X); bf=boundary_faces(T)
def fixset(variant):
    if variant=='A':   # plate-band contact on both faces
        pr=lambda q:(abs(q[2])<1e-6 or abs(q[2]-6)<1e-6) and 20<=q[0]<=41 and abs(q[1])<=5.5
        return [n for n in range(nn) if pr(X[n])]
    bolt=[(29,0),(36,0)]  # B: washer footprints only (r=2.75)
    return [n for n in range(nn) if (abs(X[n][2])<1e-6 or abs(X[n][2]-6)<1e-6) and any(math.hypot(X[n][0]-bx,X[n][1]-by)<=2.75 for bx,by in bolt)]
patch=[n for n in range(nn) if abs(X[n][2]-6)<1e-6 and 48.04<=X[n][0]<=84.04]
ref=(66.04,0,11.0)
res={}
cases={'Fz':dict(force=(0,0,1.0)),'Fy':dict(force=(0,1.0,0)),'Fx':dict(force=(1.0,0,0)),'Mz':dict(moment=(0,0,1.0))}
for var in ('A','B'):
    fx=[(n,(1,2,3)) for n in fixset(var)]
    for cn,c in cases.items():
        if var=='B' and cn in('Fx','Mz'): continue
        job=os.path.abspath('run/arm/%s_%s_%g'%(var,cn,H))
        write_deck(job+'.inp',X,T,E,NU,fixed=fx,rigid=[dict(nodes=patch,ref=ref,**c)])
        run_ccx(job); r=read_frd(job+'.frd',nn); S=stress_arrays(r,nn); w=principal(S)[:,2]; v=vm(S)
        U=get_U(r,nn)
        # tip deflection of ref node approximated via patch mean uz
        uz=U[patch,2].mean(); uy=U[patch,1].mean(); ux=U[patch,0].mean()
        fixed_n=np.array(fixset(var)); 
        d=np.min(np.linalg.norm(X[:,None,:2]-X[fixed_n][None,:,:2],axis=2),axis=1) if False else None
        # away-from-constraint mask: x>43.5 (>2.5mm past plate edge at 41) for variant A
        mask=X[:,0]>43.5 if var=='A' else (np.abs(X[:,0]-32.5)>7.0)
        i=np.argmax(np.where(mask,w,-1e9)); iv=np.argmax(np.where(mask,v,-1e9))
        res['%s_%s'%(var,cn)]=dict(s1_max_all=float(w.max()),s1_max_far=float(w[i]),at_far=[round(float(a),2) for a in X[i]],vm_far=float(v[iv]),vm_all=float(v.max()),u_mean_patch=[float(ux),float(uy),float(uz)],nodes=nn,elems=len(T))
        print(var,cn,'s1 all %.3f far %.3f at %s vm far %.3f ; patch u %.4g %.4g %.4g mm per unit'%(w.max(),w[i],X[i].round(1),v[iv],ux,uy,uz),flush=True)
# modal with tip mass
fx=[(n,(1,2,3)) for n in fixset('A')]
job=os.path.abspath('run/arm/modal_%g'%H)
write_deck(job+'.inp',X,T,E,NU,fixed=fx,rigid=[dict(nodes=patch,ref=ref)],analysis='freq',nmodes=6,point_mass=13.5e-3*1e-3)
run_ccx(job); f=read_freqs(job); print('modes Hz',f); res['modal_Hz']=f
json.dump(res,open('results/arm_%g.json'%H,'w'),indent=1)
