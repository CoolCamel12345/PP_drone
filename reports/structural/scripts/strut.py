import sys,json; sys.path.insert(0,'.')
from fe import *
E,NU=2300.0,0.36
H=float(sys.argv[1]) if len(sys.argv)>1 else 0.8
NAME=sys.argv[2] if len(sys.argv)>2 else 'CB07_LandingStrut'
os.makedirs('run/strut',exist_ok=True)
p='m/%s_%g.inp'%(NAME,H)
if not os.path.exists(p): mesh_step(os.path.abspath('step/%s.step'%NAME+''),os.path.abspath(p),H)
X,T=read_inp(p); nn=len(X); bf=boundary_faces(T)
ZT=33.6; ZC=ZT-3.6+2.0   # flange top; nut-trap ceiling
top=[n for n in range(nn) if abs(X[n][2]-ZT)<1e-6]
bolts=[(3.5,0),(-3.5,0)]
ceil=[n for n in range(nn) if abs(X[n][2]-ZC)<1e-3 and any(math.hypot(X[n][0]-bx,X[n][1]-by)<=2.9 for bx,by in bolts)]
print('top nodes',len(top),'ceiling nodes',len(ceil))
foot=select_faces(bf,X,lambda q:abs(q[2])<1e-6)
res={}
cases={'Fz':(0,0,1.0),'Fx':(1.0,0,0),'Fy':(0,1.0,0),'Fzneg':(0,0,-1.0),'Fxneg':(-1.0,0,0)}
def solve(cn,F,mode):
    fl,A=face_force(foot,X,F)
    rel=set()
    for it in range(6):
        fixed=[]
        for n in top:
            fixed.append((n,(1,2) if n in rel else (1,2,3)))
        if mode=='bolt':   # active set: contact only in compression + bolt ceiling holds
            fixed+=[(n,(3,)) for n in ceil]
        elif mode=='full': pass
        job=os.path.abspath('run/strut/%s_%s_%s_%g'%(NAME,mode,cn,H))
        write_deck(job+'.inp',X,T,E,NU,fixed=fixed,cloads=fl)
        run_ccx(job); r=read_frd(job+'.frd',nn); RF=get_RF(r,nn)
        if mode=='full': break
        # contact plate is above: reaction must be downward on the flange? compression means plate pushes flange DOWN (RF_z<0 for support). release nodes with RF_z>1e-9
        new={n for n in top if n not in rel and RF[n,2]>1e-6}
        if not new: break
        rel|=new
    return r,rel,RF
for mode in ('full','bolt'):
    for cn,F in cases.items():
        r,rel,RF=solve(cn,F,mode); S=stress_arrays(r,nn); w=principal(S)[:,2]; v=vm(S); U=get_U(r,nn); szz=S[:,2]
        # stress excluding nodes on flange top face constraint edge (z>32.6) to avoid constraint singularities, and also all
        mask=X[:,2]<32.4
        i=np.argmax(np.where(mask,w,-1e9)); k=np.argmax(np.where(mask,szz,-1e9))
        ftn=np.where(X[:,2]<0.01)[0]
        res['%s_%s'%(mode,cn)]=dict(s1_all=float(w.max()),s1_leg=float(w[i]),at=[round(float(a),1) for a in X[i]],szz_leg=float(szz[k]),vm_leg=float(v[mask].max()),foot_u=[float(a) for a in U[foot and nodes_of(foot)].mean(axis=0)],released=len(rel))
        print(mode,cn,'s1 all %.2f leg %.2f at %s szz %.2f vm %.2f foot u %s rel %d'%(w.max(),w[i],X[i].round(1),szz[k],v[mask].max(),U[nodes_of(foot)].mean(axis=0).round(4),len(rel)),flush=True)
json.dump(res,open('results/strut_%s_%g.json'%(NAME,H),'w'),indent=1)
