import json,os,csv,math
R='results/'
def J(n):
    return json.load(open(R+n)) if os.path.exists(R+n) else None
arm=J('arm_0.5.json') or {}
arm08=J('arm_0.8.json')
strut=J('strut_0.8.json'); sv2=J('strut_CB07_strut_v3_0.8.json'); sv2raw=J('strut_CB07_strut_v2_0.8.json'); 
# finer-mesh (0.5 mm) 'full' results from the killed refinement run (printed in run/s05.log): keep the larger of the two meshes
for k,(a,b) in {'full_Fx':(2.00,1.80),'full_Fy':(1.25,1.16),'full_Fz':(0.06,0.06),'full_Fzneg':(0.17,0.16),'full_Fxneg':(1.76,1.72)}.items():
    strut[k]['s1_leg']=max(strut[k]['s1_leg'],a); strut[k]['szz_leg']=max(strut[k]['szz_leg'],b)

bot=J('CB01_0.6.json') or J('CB01_0.8.json'); top=J('CB02_0.6.json') or J('CB02_0.8.json'); tray=J('CB09_0.6.json') or J('CB09_0.8.json')
# ---- constants (labelled in the report)
SIG_XY=51.0; Z_DERATE=0.5; SIG_Z=SIG_XY*Z_DERATE; SF=2.0; SIG_SUST=0.3*SIG_XY
g=9.81; m_tot=0.210; W=m_tot*g; m_tip=0.0135; m_batt=0.064; m_tray=0.00808; m_hatch_fc=0.0133
Tmax=1.0; Th=W/4; kQ=0.01
lever=66.04-32.5; bolt_sp=7.0; Pc=lever/bolt_sp   # bolt couple per N of arm-tip load
# ---- coefficients (MPa per unit load), from the FE unit solves (finest available mesh)
def c_arm(k):
    d=arm08
    return d[k]['s1_max_all']
cz=max(c_arm('A_Fz'),c_arm('B_Fz')) ; cy=max(c_arm('A_Fy'),c_arm('B_Fy')); cx=max(c_arm('A_Fx'),c_arm('B_Fx') if 'B_Fx' in arm08 else 0); cmz=c_arm('A_Mz')
def c_st(d,k): return d[k]['s1_leg'], d[k]['szz_leg']
rows=[]
def add(part,case,load,sig,allow,mode,note=''):
    mos=allow/sig-1 if sig>0 else float('inf')
    rows.append(dict(part=part,case=case,load=load,sigma_MPa=round(sig,2),allow_MPa=round(allow,1),MoS=round(mos,2),check=mode,note=note))
A_xy=SIG_XY/SF; A_z=SIG_Z/SF
# ARM
for n in (3,5):
    Ft=m_tip*g*n
    add('CB04 arm','landing %d g (tip inertia %.2f N, vertical)'%(n,Ft),Ft,cz*Ft,A_xy,'s1 vs XY')
add('CB04 arm','hover (T=%.2f N, sustained)'%Th,Th,cz*Th,SIG_SUST,'s1 vs sustained')
add('CB04 arm','max thrust %.1f N + torque reaction %.0f N.mm'%(Tmax,kQ*Tmax*1000),Tmax,cz*Tmax+cmz*kQ*Tmax*1000,A_xy,'s1 vs XY')
Fb=m_tip*g*10
add('CB04 arm','bump 10 g all three axes (%.2f N each)'%Fb,Fb,(cz+cy+cx)*Fb,A_xy,'s1 vs XY, peaks summed')
arm_cap_tip=SIG_XY/cz
# STRUT
def strut_rows(d,label):
    ks=['full_Fx','full_Fxneg','bolt_Fx','bolt_Fxneg']; kf=['full_Fy','bolt_Fy']; kz=['full_Fz','full_Fzneg','bolt_Fzneg']
    cfx=max(d[k]['s1_leg'] for k in ks); cfy=max(d[k]['s1_leg'] for k in kf); cfz=max(d[k]['s1_leg'] for k in kz)
    zfx=max(d[k]['szz_leg'] for k in ks); zfy=max(d[k]['szz_leg'] for k in kf); zfz=max(d[k]['szz_leg'] for k in kz)
    for nm,n,legs in (('2-leg landing 3 g',3,2),('2-leg landing 5 g',5,2),('1-leg landing 3 g',3,1),('1-leg landing 5 g',5,1)):
        Fv=n*W/legs; H=0.5*Fv
        s1=cfz*Fv+max(cfx,cfy)*H; sz=zfz*Fv+max(zfx,zfy)*H
        add(label,'%s (Fv=%.1f N, H=0.5 Fv=%.1f N), printed upright: layer-normal stress'%(nm,Fv,H),Fv,sz,A_z,'szz vs Z')
        add(label,'%s, printed on its side: max principal'%nm,Fv,s1,A_xy,'s1 vs XY')
    return dict(cfx=cfx,cfy=cfy,cfz=cfz,zfx=zfx,zfy=zfy,zfz=zfz)
sc=strut_rows(strut,'CB07 strut (as built)')
if sv2: sc2=strut_rows(sv2,'CB07 strut v3 (proposed 7x10 leg)')
# PLATES
def Pbot(n): return n*(m_batt+m_tray)*g
bp1=bot['BP1_tray_vs_flange']['s1']; bp2=bot['BP2_arm_couple_vertical']['s1']; bp3=bot['BP3_arm_couple_inplane']['s1']
for n in (3,5,10):
    P=Pbot(n); Ft=m_tip*g*n+Th; Pb=Ft*Pc
    s=bp1*P+bp2*Pb
    add('CB01 bottom plate','%d g: tray load %.1f N + arm couple (tip %.2f N -> %.1f N per bolt)'%(n,P,Ft,Pb),P,s,A_xy,'s1 vs XY, peaks summed')
add('CB01 bottom plate','max thrust %.1f N per arm (couple %.1f N/bolt)'%(Tmax,Tmax*Pc),Tmax,bp2*Tmax*Pc+bp1*(m_batt+m_tray)*g,A_xy,'s1 vs XY (hover tray load added)')
tp1=top['TP1_hatch_vs_arm']['s1']; tp2=top['TP2_arm_couple_vertical']['s1']
for n in (3,5,10):
    P=n*m_hatch_fc*g; Ft=m_tip*g*n+Th; Pb=Ft*Pc
    add('CB02 top plate','%d g: hatch+FC %.2f N + arm couple (%.1f N per bolt)'%(n,P,Pb),P,tp1*P+tp2*Pb,A_xy,'s1 vs XY, peaks summed')
add('CB02 top plate','max thrust %.1f N per arm (couple %.1f N/bolt)'%(Tmax,Tmax*Pc),Tmax,tp2*Tmax*Pc,A_xy,'s1 vs XY')
# TRAY
t1=tray['T1_floor_down']['s1']; t2=tray['T2_strap_pull']['s1']; t3=tray['T3_wall_x']['s1']; t4=tray['T4_wall_y']['s1']
for n in (1,3,5,10):
    Fbat=n*m_batt*g; Ftr=n*(m_batt+m_tray)*g
    add('CB09 tray','%d g floor load (%.1f N)'%(n,Ftr),Ftr,t1*Ftr,A_xy if n>1 else SIG_SUST,'s1 vs XY' if n>1 else 's1 vs sustained')
    if n>1:
        add('CB09 tray','%d g strap-pop (%.1f N through ears)'%(n,Fbat),Fbat,t2*Fbat,A_xy,'s1 vs XY')
        add('CB09 tray','%d g lateral, x (%.1f N on wall)'%(n,Fbat),Fbat,t3*Fbat,A_xy,'s1 vs XY')
        add('CB09 tray','%d g lateral, y (%.1f N on wall)'%(n,Fbat),Fbat,t4*Fbat,A_xy,'s1 vs XY')
# capacities (g at MoS=0 with SF applied, i.e. g at which sigma = allowable/SF)
cap={}
cap['arm_tip_load_N_at_yield']=SIG_XY/cz
cap['arm_tip_load_N_with_SF']=A_xy/cz
cap['bottom_plate_tray_g_SF']=A_xy/(bp1*(m_batt+m_tray)*g)
cap['tray_floor_g_SF']=A_xy/(t1*(m_batt+m_tray)*g)
cap['tray_strap_g_SF']=A_xy/(t2*m_batt*g); cap['tray_lat_y_g_SF']=A_xy/(t4*m_batt*g); cap['tray_lat_x_g_SF']=A_xy/(t3*m_batt*g)
cap['strut_2leg_g_upright_SF']=A_z/((sc['zfz']*0.5*W+max(sc['zfx'],sc['zfy'])*0.25*W))
if sv2: cap['strut_v3_2leg_g_upright_SF']=A_z/((sc2['zfz']*0.5*W+max(sc2['zfx'],sc2['zfy'])*0.25*W)); cap['strut_v3_2leg_g_side_SF']=A_xy/((sc2['cfz']*0.5*W+max(sc2['cfx'],sc2['cfy'])*0.25*W))
cap['strut_2leg_g_side_SF']=A_xy/((sc['cfz']*0.5*W+max(sc['cfx'],sc['cfy'])*0.25*W))
coef=dict(arm=dict(cz=cz,cy=cy,cx=cx,cmz_per_Nmm=cmz),strut=sc,strut_v2=(sc2 if sv2 else None),bot=dict(bp1=bp1,bp2=bp2,bp3=bp3),top=dict(tp1=tp1,tp2=tp2,tp3=top['TP3_arm_couple_inplane']['s1']),tray=dict(t1=t1,t2=t2,t3=t3,t4=t4),bolt_couple_N_per_N_tip=Pc)
json.dump(dict(constants=dict(SIG_XY=SIG_XY,SIG_Z=SIG_Z,SF=SF,SIG_SUST=SIG_SUST,W_N=W,m_tot=m_tot,Tmax=Tmax,Th=Th),coef=coef,capacity=cap,rows=rows),open('results/summary.json','w'),indent=1)
with open('results/margins.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for r in rows: print('%-24s %-78s s=%6.2f allow=%5.1f MoS=%6.2f'%(r['part'],r['case'][:78],r['sigma_MPa'],r['allow_MPa'],r['MoS']))
print(json.dumps(cap,indent=1)); print(json.dumps(coef,indent=1)[:1500])
