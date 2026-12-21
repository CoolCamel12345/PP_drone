import json,math
g=9.81; m=0.210; W=m*g
out={}
# bolt bearing / creep
Ah=math.pi/4*(5.5**2-3.4**2); Aw=math.pi/4*(7.0**2-3.4**2)
out['head_area_mm2']=Ah; out['washer_area_mm2']=Aw
for F in (100,150,300):
    out['bearing_MPa_F%d'%F]=dict(head=F/Ah,washer=F/Aw,torque_Nmm=0.2*3.0*F)
out['preload_for_15MPa_head_N']=15.3*Ah; out['preload_for_15MPa_washer_N']=15.3*Aw
# clamp friction against arm slip: mu=0.3 assumption, 2 interfaces, preload F per bolt x2 bolts, effective radius ~ bolt spacing/2 + width -> conservative 3.5 mm
for F in (100,150):
    out['slip_torque_Nm_F%d'%F]=2*0.3*(2*F)*3.5/1000.0
# arm demand about z at bolts: Fy*lever + Q ; Tmax 1 N: 1*33.5 + 10 N.mm
out['yaw_demand_Nmm']=1.0*33.5+10
# drop: n g over stop distance s ; h=(n/2-1)*s  (linear spring, mass m, F_peak=n m g)
rows=[]
for n in (3,5,7,10,20):
    for s in (1.0,2.0,5.0):
        h=(n/2-1)*s; rows.append(dict(n=n,s_mm=s,h_mm=h,v_mps=math.sqrt(2*g*h/1000)))
out['drop']=rows
# prop 1x frequency at hover (momentum/Ct estimate)
rho=1.2; D=0.07649
for Ct in (0.10,0.12,0.15):
    for T in (W/4,):
        n=math.sqrt(T/(Ct*rho*D**4)); out['hover_rev_Hz_Ct%.2f'%Ct]=n
json.dump(out,open('results/hand.json','w'),indent=1); print(json.dumps(out,indent=1)[:2500])
