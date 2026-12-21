"""Build ESTIMATED 3S / XING2 1404 3000KV + Gemfan 3016-3 propulsion tables (NOT DATA) from the
1606/4S reference CSV by rpm scaling. See reports/propulsion_margin_2026-12-21.md for the method.
 rpm_new(thr)=rpm_ref(thr)*r ; thrust_new=thrust_ref*r^2 (C_T const) ; current_new=current_ref*r^3*(14.8/V) (P ~ n^3, same efficiency)
 r = rpm100_new / 47913.
"""
import csv
ref=[tuple(map(float,r)) for r in list(csv.reader(open("Simulation/MATLAB/data/propulsion_reference_4s.csv")))[1:]]
cases={
 "Pa_VsqD4_11p1V":(47913*(75.6/406.0)**0.5,11.1),
 "Plow_10p5V_KVeff2250":(2250*10.5,10.5),
 "Pnom_11p1V_KVeff2490":(0.83*3000*11.1,11.1),
 "Phigh_12p6V_KVeff2640":(0.88*3000*12.6,12.6),
}
for n,(r100,V) in cases.items():
    r=r100/47913.0
    with open(f"Simulation/MATLAB/data/propulsion_estimate_{n}_ESTIMATE_NOT_DATA.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["throttle_percent","rpm","thrust_g","current_a"])
        for thr,rpm,T,I in ref: w.writerow([int(thr),round(rpm*r,0),round(T*r*r,2),round(I*r**3*14.8/V,3)])
    print(n,"rpm100",round(r100),"thrust100 gf",round(406*r*r,1),"I100 A",round(12.61*r**3*14.8/V,2))
