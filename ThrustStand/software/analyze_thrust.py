#!/usr/bin/env python3
"""Analyse a thrust-stand CSV (from log_thrust.py). For every throttle step take the steady-state window
(HOLD rows, discarding the first --settle seconds of the step), then:
  * fit  T = k * u^n   with u = (cmd_us-1000)/1000   (log-log least squares, u>0)
  * fit  T = kT * rpm^2   (through the origin) and report C_T = T / (rho n^2 D^4) when --rho and --diam are given
  * thrust vs current, efficiency (gf/W) vs thrust, max continuous (user limits)
Writes <out_prefix>_summary.json, _steps.csv, _thrust_curves.png. Prints a block of numbers for the simulation config.
Usage: analyze_thrust.py data.csv --out-prefix ../reports/run1 [--settle 2.0] [--i-limit 12 --t-limit 300]
Everything in the demo run is SYNTHETIC (see gen_synthetic.py); real runs need the stand to be built and calibrated."""
import argparse, csv, json, math, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

def load(path):
    rows = [r for r in csv.reader(l for l in open(path) if not l.startswith("#"))]
    hdr = rows[0]; d = {h: [] for h in hdr}
    for r in rows[1:]:
        for h, v in zip(hdr, r):
            d[h].append(v)
    num = {k: np.array(v, dtype=float) for k, v in d.items() if k not in ("host_utc", "state")}
    num["state"] = np.array(d["state"])
    return num

def steps(d, settle):
    out = []
    for s in sorted(set(d["step"][d["state"] == "HOLD"].astype(int))):
        m = (d["step"] == s) & (d["state"] == "HOLD")
        t = d["t_ms"][m] / 1000.0
        w = m.copy(); w[m] = t >= t[0] + settle
        if w.sum() < 3:
            continue
        sel = lambda k: d[k][w]
        T = sel("thrust_gf")
        out.append(dict(step=s, cmd_us=float(sel("cmd_us").mean()), u=(sel("cmd_us").mean() - 1000) / 1000,
                        thrust_gf=T.mean(), thrust_std=T.std(ddof=1), bus_v=sel("bus_v").mean(), current_a=sel("current_a").mean(),
                        power_w=sel("power_w").mean(), rpm=sel("rpm").mean(), n=int(w.sum())))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv"); ap.add_argument("--out-prefix", required=True)
    ap.add_argument("--settle", type=float, default=2.0)
    ap.add_argument("--rho", type=float, default=1.225); ap.add_argument("--diam", type=float, default=0.0765)
    ap.add_argument("--i-limit", type=float, default=None, help="max allowed motor/ESC/battery current A")
    ap.add_argument("--t-limit", type=float, default=None, help="optional thrust ceiling gf")
    ap.add_argument("--label", default="")
    a = ap.parse_args()
    d = load(a.csv); S = steps(d, a.settle)
    if len(S) < 4:
        sys.exit("fewer than 4 usable steps")
    u = np.array([s["u"] for s in S]); T = np.array([s["thrust_gf"] for s in S])
    I = np.array([s["current_a"] for s in S]); P = np.array([s["power_w"] for s in S]); R = np.array([s["rpm"] for s in S])
    g = 9.80665e-3   # N per gf
    m = (u > 0) & (T > 0)
    n_, lnk = np.polyfit(np.log(u[m]), np.log(T[m]), 1); k = math.exp(lnk)
    pred = k * u ** n_; ss_res = ((T - pred) ** 2).sum(); r2 = 1 - ss_res / ((T - T.mean()) ** 2).sum()
    kT = (R ** 2 * T).sum() / (R ** 4).sum()               # T = kT rpm^2 through origin
    Tn = T * g; nrev = R / 60.0
    CT = Tn / (a.rho * nrev ** 2 * a.diam ** 4) if (R > 0).all() else np.full_like(T, np.nan)
    eff = T / P
    # max continuous: highest step whose current is under the limit (and thrust under t-limit)
    ok = np.ones(len(S), bool)
    if a.i_limit is not None: ok &= I <= a.i_limit
    if a.t_limit is not None: ok &= T <= a.t_limit
    mc = S[int(np.where(ok)[0].max())] if ok.any() else None
    summary = dict(source=a.csv, label=a.label, fit_throttle=dict(k_gf=k, n=n_, r2=r2, definition="thrust_gf = k_gf * u^n, u=(cmd_us-1000)/1000"),
                   fit_rpm=dict(kT_gf_per_rpm2=kT, definition="thrust_gf = kT * rpm^2"),
                   CT_mean=float(np.nanmean(CT)) if np.isfinite(CT).any() else None, CT_rho=a.rho, CT_diam_m=a.diam,
                   max_thrust_gf=float(T.max()), peak_current_a=float(I.max()), best_eff_gf_per_w=float(eff.max()),
                   max_continuous_step=mc, steps=S)
    json.dump(summary, open(a.out_prefix + "_summary.json", "w"), indent=2, default=float)
    with open(a.out_prefix + "_steps.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(S[0])); w.writeheader(); w.writerows(S)
    fig, ax = plt.subplots(2, 2, figsize=(11, 8)); ttl = a.label or a.csv
    uu = np.linspace(0, u.max(), 100)
    ax[0, 0].plot(u * 100, T, "o", label="step means"); ax[0, 0].plot(uu * 100, k * uu ** n_, "-", label="T = %.1f u^%.2f (R2=%.4f)" % (k, n_, r2))
    ax[0, 0].set_xlabel("throttle u (%)"); ax[0, 0].set_ylabel("thrust (gf)"); ax[0, 0].legend(); ax[0, 0].grid(alpha=.3)
    rr = np.linspace(0, R.max(), 100)
    ax[0, 1].plot(R, T, "o"); ax[0, 1].plot(rr, kT * rr ** 2, "-", label="T = %.3e rpm^2" % kT)
    ax[0, 1].set_xlabel("rpm"); ax[0, 1].set_ylabel("thrust (gf)"); ax[0, 1].legend(); ax[0, 1].grid(alpha=.3)
    ax[1, 0].plot(I, T, "o-"); ax[1, 0].set_xlabel("current (A)"); ax[1, 0].set_ylabel("thrust (gf)"); ax[1, 0].grid(alpha=.3)
    if a.i_limit: ax[1, 0].axvline(a.i_limit, color="r", ls="--", label="current limit"); ax[1, 0].legend()
    ax[1, 1].plot(T, eff, "o-"); ax[1, 1].set_xlabel("thrust (gf)"); ax[1, 1].set_ylabel("efficiency (gf/W)"); ax[1, 1].grid(alpha=.3)
    fig.suptitle(ttl); fig.tight_layout(); fig.savefig(a.out_prefix + "_thrust_curves.png", dpi=110)
    print("=== results (%s) ===" % ttl)
    print("T = k u^n :  k = %.2f gf, n = %.3f, R2 = %.5f" % (k, n_, r2))
    print("T = kT rpm^2 : kT = %.4e gf/rpm^2 ; mean C_T = %s" % (kT, "%.4f" % summary["CT_mean"] if summary["CT_mean"] else "n/a"))
    print("max thrust %.1f gf at %.2f A, %.1f W ; best efficiency %.2f gf/W" % (T.max(), I[np.argmax(T)], P[np.argmax(T)], eff.max()))
    if mc: print("highest step within limits: %.0f%% throttle, %.1f gf, %.2f A" % (mc["u"] * 100, mc["thrust_gf"], mc["current_a"]))
    print("per-motor thrust at hover-like throttles is read from the _steps.csv; multiply by 4 for the aircraft.")

if __name__ == "__main__":
    main()
