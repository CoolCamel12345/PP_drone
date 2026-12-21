import sys,json; sys.path.insert(0,'.')
from fe import *
E,NU=2300.0,0.36; H=0.8
X,T=read_inp('m/CB04_Arm_0.8.inp'); nn=len(X)
def fixA(): return [n for n in range(nn) if (abs(X[n][2])<1e-6 or abs(X[n][2]-6)<1e-6) and 20<=X[n][0]<=41 and abs(X[n][1])<=5.5]
def fixB(): return [n for n in range(nn) if (abs(X[n][2])<1e-6 or abs(X[n][2]-6)<1e-6) and any(math.hypot(X[n][0]-bx,X[n][1])<=2.75 for bx in (29,36))]
patchA=[n for n in range(nn) if abs(X[n][2]-6)<1e-6 and 48.04<=X[n][0]<=84.04]
patchC=[n for n in range(nn) if abs(X[n][2]-6)<1e-6 and any(math.hypot(X[n][0]-bx,X[n][1])<=3.5 for bx in (52.04,80.04))]
out={}
for fn,fx,pt in (('A_rigidpatch',fixA,patchA),('B_washer_clamp',fixB,patchA),('C_washer_clamp_bolt_tip',fixB,patchC),('D_plate_clamp_bolt_tip',fixA,patchC)):
    job=os.path.abspath('run/arm/modal_%s'%fn)
    write_deck(job+'.inp',X,T,E,NU,fixed=[(n,(1,2,3)) for n in fx()],rigid=[dict(nodes=pt,ref=(66.04,0,11.0))],analysis='freq',nmodes=4,point_mass=13.5e-6)
    run_ccx(job); f=read_freqs(job); out[fn]=f; print(fn,[round(a) for a in f],flush=True)
json.dump(out,open('results/arm_modal.json','w'))
