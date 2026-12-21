#!/usr/bin/env python3
"""Load-cell calibration from known masses (UNTESTED on hardware; tested on the synthetic numbers in --demo).
Input CSV with header mass_g,raw (several raw readings per mass allowed). Output: scale [counts per gf] and offset,
residuals, and the constants to paste into firmware (SCALE_COUNTS_PER_GF, tare is done at run time).
1 gf = 1 g of mass under standard gravity, so mass_g is numerically the force in gf (no g conversion needed).
Usage: calibrate_loadcell.py cal.csv   |   calibrate_loadcell.py --demo"""
import sys, csv, numpy as np

def fit(m, r):
    A = np.vstack([m, np.ones_like(m)]).T
    (k, b), *_ = np.linalg.lstsq(A, r, rcond=None)
    res = r - (k * m + b)
    return k, b, res

def main():
    if "--demo" in sys.argv:
        rng = np.random.default_rng(1)
        m = np.repeat([0, 20, 50, 100, 200, 300, 500], 5).astype(float)
        r = 8_400_000 + 412.0 * m + rng.normal(0, 40, m.size)
        print("DEMO with SYNTHETIC numbers (true scale 412 counts/gf)")
    else:
        d = list(csv.DictReader(open(sys.argv[1])))
        m = np.array([float(x["mass_g"]) for x in d]); r = np.array([float(x["raw"]) for x in d])
    k, b, res = fit(m, r)
    print("scale = %.3f counts/gf   offset = %.1f counts" % (k, b))
    print("rms residual = %.1f counts = %.3f gf ; max |residual| = %.3f gf" % (res.std(), res.std() / k, np.abs(res).max() / k))
    print("firmware: const float SCALE_COUNTS_PER_GF = %.3ff;" % k)
    return 0

if __name__ == "__main__":
    main()
