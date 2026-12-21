#!/usr/bin/env python3
"""Generate a SYNTHETIC thrust-stand log in the firmware line format, to test the analysis chain.
THE NUMBERS ARE INVENTED (not measured, not from the motor/prop). Ground truth used:
  thrust_gf = K * u^N  with K = 130 gf, N = 1.8   (u = (cmd_us-1000)/1000)
  rpm       = 31000 * u^0.9 ;  current = 0.8 + 4.2*u^2.5 A ; voltage = 12.3 - 0.12*I  V
Usage: gen_synthetic.py out_lines.txt   (serial transcript; feed to log_thrust.py --replay)"""
import sys, numpy as np
rng = np.random.default_rng(7)
K, N = 130.0, 1.8
out = ["# SYNTHETIC DATA - invented numbers for software test only"]
t = 0; state_steps = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
for i, u in enumerate(state_steps, start=1):
    for phase, dwell in (("HOLD", 5000),):
        for k in range(dwell // 50):
            ramp = min(1.0, (k * 50) / 800.0)              # first 0.8 s is the transient
            uu = u * (0.6 + 0.4 * ramp) if k * 50 < 800 else u
            thr = K * uu ** N + rng.normal(0, 0.4)
            rpm = 31000 * uu ** 0.9 * (1 + rng.normal(0, 0.003))
            I = 0.8 + 4.2 * uu ** 2.5 + rng.normal(0, 0.03)
            V = 12.3 - 0.12 * I + rng.normal(0, 0.01)
            raw = int(8_400_000 + 412.0 * thr)
            out.append("D,%d,%s,%d,%d,%d,%.2f,%.3f,%.3f,%.0f" % (t, phase, i, round(1000 + 1000 * u), raw, thr, V, I, rpm))
            t += 50
    out.append("D,%d,COOL,%d,1000,8400000,0.00,12.30,0.05,0" % (t, i)); t += 50
out.append("E,%d,DONE" % t)
open(sys.argv[1], "w").write("\n".join(out) + "\n")
print("wrote", sys.argv[1], len(out), "lines (SYNTHETIC)")
