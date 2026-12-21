"""PDR simulation figures. Re-plots logged simulation data (reports/scenarios, scenario_results.mat
exported to CSV by extract_sim_data.m, pilot-validation run). SIMULATION ONLY.
Usage: python make_sim_figures.py <data_dir> <repo_root>"""
import sys, json, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

D = sys.argv[1]; ROOT = sys.argv[2]
OUT = os.path.join(ROOT, 'PDR', 'figures', 'sim'); os.makedirs(OUT, exist_ok=True)
BG, PANEL, TXT, MUT, GRID = '#0d0f12', '#14171c', '#e6e8eb', '#8b9199', '#2a2f36'
CY, AM, GR, RD = '#3fd0e0', '#f2a93b', '#4cc38a', '#e5534b'
plt.rcParams.update({'font.family': ['Helvetica', 'Arial', 'DejaVu Sans'], 'font.size': 12,
    'figure.facecolor': BG, 'axes.facecolor': PANEL, 'axes.edgecolor': GRID, 'axes.labelcolor': TXT,
    'axes.titlecolor': TXT, 'xtick.color': MUT, 'ytick.color': MUT, 'text.color': TXT,
    'grid.color': GRID, 'grid.linewidth': 0.8, 'axes.grid': True, 'legend.facecolor': PANEL,
    'legend.edgecolor': GRID, 'legend.labelcolor': TXT, 'axes.titlesize': 13, 'axes.labelsize': 12,
    'legend.fontsize': 11, 'savefig.facecolor': BG, 'axes.titleweight': 'bold'})
FOOT = 'SIMULATION ONLY \u2014 assumed plant, not validated against hardware'
M = {}   # metrics for the summary document

def fig(title, sub=None, nrows=1, ncols=1, **kw):
    f, ax = plt.subplots(nrows, ncols, figsize=(1600/150, 900/150), dpi=150, **kw)
    f.text(0.02, 0.965, title, fontsize=17, fontweight='bold', color=TXT, va='center')
    if sub: f.text(0.02, 0.925, sub, fontsize=11, color=MUT, va='center')
    f.text(0.02, 0.018, FOOT, fontsize=10.5, color=AM, va='center')
    f.text(0.98, 0.018, 'PP Drone PDR  |  sim figure', fontsize=10.5, color=MUT, va='center', ha='right')
    return f, ax

def save(f, name, rect=(0.05, 0.05, 0.98, 0.9)):
    f.tight_layout(rect=rect)
    f.savefig(os.path.join(OUT, name), dpi=150); plt.close(f)

def ld(n): return np.loadtxt(os.path.join(D, n), delimiter=',')
def run(n):
    a = ld(f'run_{n}.csv')
    return dict(t=a[:,0], pos=a[:,1:4], vel=a[:,4:7], eul=a[:,7:10], aref=a[:,10:13], om=a[:,13:16],
                u=a[:,16:20], rpm=a[:,20:24], thr=a[:,24:28], ibat=a[:,28], T=a[:,29], rpos=a[:,30:33], ryaw=a[:,33])
def lastout(t, x, band, t0=0.0):
    k = np.where((np.abs(x) > band) & (t >= t0))[0]
    return None if len(k) == 0 else t[k[-1]]

# ---------------- 1. hover / altitude
h = run('hover'); t = h['t']; z = h['pos'][:,2]
sel = t <= 15
f, ax = fig('1 m altitude acquisition and hover', 'Scenario "hover": start on ground, setpoint 1.0 m from t = 0 (scenario_results.mat, same run as log_hover.csv)', 3, 1, sharex=True)
ax[0].plot(t[sel], h['rpos'][sel,2], color=AM, ls='--', lw=1.8, label='setpoint')
ax[0].plot(t[sel], z[sel], color=CY, lw=2, label='altitude')
ax[0].axhspan(0.95, 1.05, color=GR, alpha=0.12, label='\u00b15 cm band')
ax[0].set_ylabel('altitude [m]'); ax[0].legend(loc='lower right', ncol=3); ax[0].set_xlim(0, 15)
i10 = np.argmax(z >= 0.1); i90 = np.argmax(z >= 0.9)
rise = t[i90] - t[i10]; ov = (z.max() - 1.0)
ts5 = lastout(t, z - 1.0, 0.05); ts26 = lastout(t, z - 1.0, 0.026)
band10 = np.max(np.abs(z[t >= 10] - 1.0))
M['hover'] = dict(rise_10_90_s=rise, overshoot_m=ov, settle_5cm_s=ts5, settle_2p6cm_s=ts26, band_after_10s_m=band10,
                  final_err_m=float(abs(z[-1]-1)), max_vz=float(h['vel'][:,2].max()), t_first_liftoff_s=float(t[np.argmax(z>0.001)]))
ax[0].annotate(f'10-90% rise {rise:.2f} s\novershoot {ov*100:.1f} cm\nwithin \u00b15 cm from {ts5:.2f} s',
               xy=(0.98, 0.52), xycoords='axes fraction', ha='right', va='center', color=TXT, fontsize=11.5,
               bbox=dict(fc=BG, ec=GRID, boxstyle='round,pad=0.4'))
cols = [CY, AM, GR, '#c792ea']; ls = ['-', '--', ':', '-.']
for k, n in enumerate(['FL', 'FR', 'RR', 'RL']):
    ax[1].plot(t[sel], h['u'][sel,k], color=cols[k], ls=ls[k], lw=2, label=n)
ax[1].axhline(0.427, color=MUT, lw=1, ls=':')
ax[1].text(14.9, 0.44, 'hover trim command 0.427', color=MUT, ha='right', fontsize=11)
ax[1].set_ylabel('motor cmd [0-1]'); ax[1].legend(loc='upper right', ncol=4, title='commands identical by symmetry (traces overlap)', title_fontsize=10.5)
ax[2].plot(t[sel], h['vel'][sel,2], color=GR, lw=2)
ax[2].set_ylabel('v_z [m/s]'); ax[2].set_xlabel('time [s]')
ax[2].axhline(0, color=MUT, lw=0.8)
save(f, 'sim_hover_and_altitude.png')

# ---------------- 2. attitude tracking (combined step)
c = run('combined_step'); fm = np.isfinite(c['aref']).all(1); c = {k: v[fm] for k, v in c.items()}; t = c['t']
f, ax = fig('Attitude tracking: desired vs actual', 'Scenario "combined_step": +0.25 m E, +0.25 m N, +1.2 m up, +15 deg yaw at t = 2 s; "desired" = attitude reference from the position/attitude cascade', 2, 2, sharex=True)
rd, pd, yd = c['aref'][:,0], c['aref'][:,1], c['aref'][:,2]   # already in deg (exported with rad2deg)
ra, pa, ya = c['eul'][:,0], c['eul'][:,1], c['eul'][:,2]
ax[0,0].plot(t, rd, color=CY, ls='--', lw=1.8, label='roll desired'); ax[0,0].plot(t, ra, color=CY, lw=2, label='roll actual')
ax[0,0].plot(t, pd, color=AM, ls='--', lw=1.8, label='pitch desired'); ax[0,0].plot(t, pa, color=AM, lw=2, label='pitch actual')
ax[0,0].set_ylabel('roll / pitch [deg]'); ax[0,0].legend(loc='lower right', ncol=2, fontsize=10.5); ax[0,0].set_xlim(0, 10)
ax[1,0].plot(t, yd, color=GR, ls='--', lw=1.8, label='yaw desired'); ax[1,0].plot(t, ya, color=GR, lw=2, label='yaw actual')
ax[1,0].set_ylabel('yaw [deg]'); ax[1,0].set_xlabel('time [s]'); ax[1,0].legend(loc='lower right')
ax[0,1].plot(t, rd-ra, color=CY, lw=2, label='roll error'); ax[0,1].plot(t, pd-pa, color=AM, lw=2, label='pitch error')
ax[0,1].set_ylabel('tracking error [deg]'); ax[0,1].legend(loc='upper right')
ax[1,1].plot(t, yd-ya, color=GR, lw=2, label='yaw error'); ax[1,1].set_ylabel('yaw error [deg]'); ax[1,1].set_xlabel('time [s]'); ax[1,1].legend(loc='upper right')
ye = yd - ya; k2 = t >= 2
M['attitude_tracking'] = dict(max_abs_roll_err_deg=float(np.abs(rd-ra).max()), max_abs_pitch_err_deg=float(np.abs(pd-pa).max()),
    max_roll_deg=float(np.abs(ra).max()), max_pitch_deg=float(np.abs(pa).max()),
    yaw_final_deg=float(ya[-50:].mean()), yaw_peak_deg=float(ya.max()),
    yaw_settle_0p5deg_s=float(lastout(t, ye, 0.5, 2.0)-2.0), yaw_err_peak_deg=float(np.abs(ye[k2]).max()))
ax[0,1].text(0.97, 0.78, f"peak error: roll {M['attitude_tracking']['max_abs_roll_err_deg']:.2f} deg, pitch {M['attitude_tracking']['max_abs_pitch_err_deg']:.2f} deg",
             transform=ax[0,1].transAxes, ha='right', fontsize=10.5, color=MUT)
ax[1,1].text(0.97, 0.45, f"yaw within 0.5 deg of command\nafter {M['attitude_tracking']['yaw_settle_0p5deg_s']:.2f} s", transform=ax[1,1].transAxes,
             ha='right', fontsize=11, color=TXT)
save(f, 'sim_attitude_tracking.png')

# ---------------- 3. disturbance response
rr = run('roll_disturbance'); pp = run('pitch_disturbance'); aa = run('altitude_disturbance')
def kick(r, col):
    t = r['t']; e = r['eul'][:,col]; k = t >= 2
    pk = np.abs(e[k]).max(); tpk = t[k][np.argmax(np.abs(e[k]))] - 2
    tr = lastout(t, e, 0.2, 2.0) - 2.0
    t2 = lastout(t, e, 2.0, 2.0)
    return pk, tpk, tr, t2
pkr, tpr, trr, _ = kick(rr, 0); pkp, tpp, trp, _ = kick(pp, 1)
excr = np.hypot(rr['pos'][:,0], rr['pos'][:,1]).max()
t_ = aa['t']; za = aa['pos'][:,2]; k = t_ >= 2
dip = 1 - za[k].min(); tdip = t_[k][np.argmin(za[k])] - 2
ta1 = lastout(t_, za - 1, 0.01, 2.0) - 2.0; ta2 = lastout(t_, za - 1, 0.005, 2.0) - 2.0
M['disturbance'] = dict(roll_peak_deg=pkr, roll_time_to_peak_s=tpr, roll_recover_0p2deg_s=trr, roll_horizontal_excursion_m=float(excr),
    pitch_peak_deg=pkp, pitch_recover_0p2deg_s=trp, alt_dip_m=dip, alt_time_to_dip_s=tdip, alt_recover_1cm_s=ta1, alt_recover_5mm_s=ta2,
    alt_final_err_m=float(abs(za[-1]-1)), roll_final_deg=float(rr['eul'][-1,0]), roll_peak_vs_pitch_diff=float(abs(pkr-pkp)))
f, ax = fig('Disturbance recovery (injected rate and velocity kicks)', 'Roll/pitch: +0.25 rad/s body-rate kick at t = 2 s.  Altitude: -0.25 m/s vertical-velocity kick at t = 2 s.  Gain set v2.', 2, 3, sharex=True)
for j, (r, col, nm, c_) in enumerate([(rr, 0, 'Roll kick', CY), (pp, 1, 'Pitch kick', AM)]):
    t = r['t']; pk, tp, trc, _ = kick(r, col)
    a = ax[0, j]; a.plot(t, r['eul'][:,col], color=c_, lw=2)
    a.axhspan(-0.2, 0.2, color=GR, alpha=0.15); a.axvline(2, color=RD, lw=1.2, ls='--')
    a.set_title(nm); a.set_ylabel(('roll' if col == 0 else 'pitch') + ' angle [deg]'); a.set_ylim(-2.2, 3.9)
    a.annotate(f'peak {pk:.2f} deg at +{tp:.2f} s\nwithin 0.2 deg after +{trc:.2f} s', xy=(0.97, 0.97), xycoords='axes fraction', ha='right', va='top', fontsize=10.5,
               bbox=dict(fc=BG, ec=GRID, boxstyle='round,pad=0.35'))
    b = ax[1, j]; b.plot(t, r['om'][:,col], color=c_, lw=2); b.set_ylabel('body rate [rad/s]'); b.set_xlabel('time [s]')
    b.axvline(2, color=RD, lw=1.2, ls='--')
a = ax[0, 2]; a.plot(t_, za, color=GR, lw=2); a.axvline(2, color=RD, lw=1.2, ls='--'); a.axhline(1, color=MUT, lw=0.8)
a.set_title('Altitude kick'); a.set_ylabel('altitude [m]'); a.set_ylim(0.97, 1.012)
a.annotate(f'dip {dip*100:.1f} cm at +{tdip:.2f} s\nwithin 1 cm after +{ta1:.2f} s', xy=(0.97, 0.04), xycoords='axes fraction', ha='right', va='bottom', fontsize=10.5,
           bbox=dict(fc=BG, ec=GRID, boxstyle='round,pad=0.35'))
b = ax[1, 2]; b.plot(t_, aa['vel'][:,2], color=GR, lw=2, label='vertical velocity'); b.axvline(2, color=RD, lw=1.2, ls='--')
b.set_ylabel('v_z [m/s]'); b.set_xlabel('time [s]')
ax[1,0].set_xlim(0, 10)
save(f, 'sim_disturbance_response.png')

# ---------------- 4. poles + stability tables
P = ld('closed_poles_blocks.csv')
f, ax = fig('Closed-loop stability at hover, gain set v2', 'Linearised implemented controller + plant (analyze_linear_model), eigenvalues of 27-state map; discretisation artefacts (|s| > 1000) omitted', 1, 2, gridspec_kw={'width_ratios': [1.0, 1.2]})
a = ax[0]; names = {1: ('Pitch / north loop', AM), 2: ('Roll / east loop', CY), 3: ('Altitude loop', GR), 4: ('Yaw loop', '#c792ea')}
mk = {1: 'o', 2: 'x', 3: 's', 4: 'D'}
for b in (4, 3, 1, 2):
    q = P[(P[:,0] == b) & np.isfinite(P[:,1]) & (np.abs(P[:,1]) < 1000)]
    a.scatter(q[:,1], q[:,2], s=70 if b != 2 else 110, marker=mk[b], facecolors='none' if b != 2 else None, edgecolors=names[b][1] if b != 2 else None,
              color=names[b][1] if b == 2 else None, linewidths=1.8, label=names[b][0])
a.axvline(0, color=RD, lw=1.5)
a.set_xlim(-60, 3); a.set_ylim(-12, 12); a.set_xlabel('Re(s) [1/s]'); a.set_ylabel('Im(s) [rad/s]')
a.legend(loc='lower left', fontsize=10.5)
ins = a.inset_axes([0.07, 0.58, 0.52, 0.38]); ins.set_facecolor(BG)
for b in (4, 3, 1, 2):
    q = P[(P[:,0] == b) & np.isfinite(P[:,1]) & (np.abs(P[:,1]) < 1000)]
    ins.scatter(q[:,1], q[:,2], s=40 if b != 2 else 60, marker=mk[b], facecolors='none' if b != 2 else None, edgecolors=names[b][1] if b != 2 else None,
                color=names[b][1] if b == 2 else None, linewidths=1.4)
ins.axvline(0, color=RD, lw=1.2); ins.set_xlim(-3, 0.3); ins.set_ylim(-4.5, 4.5); ins.tick_params(labelsize=9.5); ins.set_title('zoom: slow poles', fontsize=10.5, color=MUT)
# tables
a2 = ax[1]; a2.axis('off'); a2.set_facecolor(BG)
def stats(b):
    q = P[(P[:,0] == b) & np.isfinite(P[:,1]) & (np.abs(P[:,1]) < 1000)]
    slow = q[np.argmax(q[:,1])]; cx = q[np.abs(q[:,2]) > 1e-6]; ld_ = cx[np.argmin(cx[:,3])]
    return slow, ld_
tab = []; M['loops'] = {}
marg = {1: 4.418, 2: 4.418, 3: 23.418, 4: 9.113}   # from extract.m output (motor-lag multiplier to instability)
for b in (1, 2, 3, 4):
    s, l = stats(b)
    tab.append([names[b][0].replace(' loop', ''), f'{s[1]:.3f}', f'{l[3]:.2f}', f'x{marg[b]:.1f}'])
    M['loops'][names[b][0]] = dict(slowest_pole=float(s[1]), least_damped_zeta=float(l[3]), least_damped_pole=[float(l[1]), float(l[2])], tau_margin_multiplier=marg[b])
a2.text(0.0, 0.99, 'Loop summary (v2 gains)', fontsize=13, fontweight='bold', va='top', transform=a2.transAxes)
tb = a2.table(cellText=tab, colLabels=['loop', 'slowest pole\n[1/s]', 'least-damped\nzeta', 'motor-lag\nmargin*'], cellLoc='center', bbox=[0, 0.60, 1, 0.34])
rob = ld_cmp = None
import csv
rows = list(csv.DictReader(open(os.path.join(ROOT, 'reports/scenarios/controller_comparison_6dof.csv'))))
tab2 = []
for r in rows:
    def tf(x): return 'stable' if float(x) < 0 else 'unstable'
    tab2.append([r['set'].replace('_original', '').replace('baseline_', ''), tf(r['max_Re_s']), tf(r['maxRe_tau_x3']), tf(r['maxRe_inertia_x0p7']), tf(r['maxRe_inertia_x1p3'])])
a2.text(0.0, 0.52, 'Robustness to assumed-parameter error (all four gain sets)', fontsize=12, fontweight='bold', va='top', transform=a2.transAxes)
tb2 = a2.table(cellText=tab2, colLabels=['set', 'nominal', 'lag x3', 'I x0.7', 'I x1.3'], cellLoc='center', bbox=[0, 0.14, 1, 0.34])
for T_ in (tb, tb2):
    T_.auto_set_font_size(False); T_.set_fontsize(10.5)
    for (r_, c_), cell in T_.get_celld().items():
        cell.set_facecolor(PANEL if r_ else BG); cell.set_edgecolor(GRID)
        cell.get_text().set_color(TXT if r_ else MUT)
        if r_ and 'unstable' in cell.get_text().get_text(): cell.get_text().set_color(RD); cell.get_text().set_fontweight('bold')
        elif r_ and cell.get_text().get_text() == 'stable': cell.get_text().set_color(GR)
a2.text(0.0, 0.10, '* factor on the assumed 40 ms motor lag at which the linearised loop first loses\nstability, other parameters nominal (computed here, not a hardware margin).\nv1 = original gains (found unstable, superseded). Plant values are assumptions.', fontsize=9.8, color=MUT, va='top', transform=a2.transAxes)
save(f, 'sim_poles_stability.png')

# ---------------- 5. gain sets
sets = ['v1_original', 'gentle', 'baseline_v2', 'aggressive']; colr = {'v1_original': RD, 'gentle': GR, 'baseline_v2': CY, 'aggressive': AM}
lab = {'v1_original': 'v1 original (unstable)', 'gentle': 'gentle', 'baseline_v2': 'baseline v2', 'aggressive': 'aggressive'}
cmpr = {r['set']: r for r in rows}
f, ax = fig('Gain-set comparison on the 6-DOF model', 'Same plant, four PID sets.  Top: combined step, north position (setpoint +0.25 m at t = 2 s).  Bottom: roll response to 0.25 rad/s kick at t = 2 s.', 2, 1, sharex=False)
M['gain_sets'] = {}
for s in sets:
    g = ld(f'gs_comb_{s}.csv'); t = g[:,0]; n = g[:,2]
    ov = max(0.0, n.max() - 0.25); k = lastout(t, n - 0.25, 0.02, 2.0)
    st = 'did not settle' if (k is None or k > t[-1] - 0.05) else f'2 cm settle {k-2:.1f} s'
    rrl = ld(f'gs_roll_{s}.csv'); tr = rrl[:,0]; e = rrl[:,1]
    pk = np.abs(e[tr >= 2]).max(); ks = lastout(tr, e, 0.2, 2.0); kst = 'no settle' if ks is None or ks > tr[-1]-0.05 else f'{ks-2:.1f} s'
    M['gain_sets'][s] = dict(north_overshoot_m=float(ov), north_settle_2cm_s=None if (k is None or k > t[-1]-0.05) else float(k-2), roll_kick_peak_deg=float(pk),
        roll_kick_settle_0p2deg_s=None if ks is None or ks > tr[-1]-0.05 else float(ks-2), csv_pos_settle_2cm_s=float(cmpr[s]['pos_settle_2cm_s']), csv_roll_peak_deg=float(cmpr[s]['roll_kick_peak_deg']),
        csv_max_tilt_deg=float(cmpr[s]['max_tilt_deg']))
    ax[0].plot(t, n, color=colr[s], lw=2, label=f'{lab[s]}: overshoot {ov*100:.1f} cm, {st}')
    ax[1].plot(tr, e, color=colr[s], lw=2, label=f'{lab[s]}: peak {pk:.2f} deg, {kst}')
ax[0].axhline(0.25, color=MUT, ls='--', lw=1); ax[0].axhspan(0.23, 0.27, color=GR, alpha=0.1)
ax[0].set_ylabel('north position [m]'); ax[0].set_xlabel('time [s]'); ax[0].set_xlim(0, 20); ax[0].set_ylim(-0.19, 0.36); ax[0].legend(loc='lower right', fontsize=10.5)
ax[1].set_ylabel('roll angle [deg]'); ax[1].set_xlabel('time [s]'); ax[1].set_xlim(0, 20); ax[1].set_ylim(-10, 30); ax[1].legend(loc='upper right', fontsize=10.5)
save(f, 'sim_gain_sets_comparison.png')

# ---------------- 6. pilot-mode trace (takeoff / landing)
a = ld('pilot9.csv'); t = a[:,0]; pos = a[:,1:4]; vel = a[:,4:7]; eul = a[:,7:10]; u = a[:,10:14]; tilt = a[:,14]
stick = 1.0*((t >= 1) & (t < 2.5)) - 0.7*((t >= 9) & (t < 12))
f, ax = fig('Pilot mode validation trace: take-off, hold, landing', 'Scripted throttle stick through the same ppdr.sim_step path as the interactive app (altitude mode: stick = climb rate, max 1.0 m/s; ground idle below 3 cm)', 3, 1, sharex=True)
ax[0].plot(t, pos[:,2], color=CY, lw=2, label='altitude'); ax[0].set_ylabel('altitude [m]')
a0 = ax[0].twinx(); a0.step(t, stick, color=AM, lw=1.6, where='post'); a0.set_ylabel('throttle stick [-1..1]', color=AM); a0.grid(False); a0.tick_params(colors=AM); a0.set_ylim(-1.2, 1.2)
ax[1].plot(t, vel[:,2], color=GR, lw=2); ax[1].set_ylabel('v_z [m/s]'); ax[1].set_xlim(0, 18); ax[1].axhline(0, color=MUT, lw=0.8)
for k_, n in enumerate(['FL','FR','RR','RL']): ax[2].plot(t, u[:,k_], color=cols[k_], ls=ls[k_], lw=1.8, label=n)
ax[2].set_ylabel('motor cmd [0-1]'); ax[2].set_xlabel('time [s]'); ax[2].set_ylim(0, 0.75); ax[2].legend(ncol=4, loc='upper right', title='identical by symmetry', title_fontsize=10)
kk = np.where((pos[:,2] < 0.1) & (t > 9))[0][0]
M['pilot_takeoff'] = dict(max_altitude_m=float(pos[:,2].max()), touchdown_vz_at_0p1m_mps=float(vel[kk,2]), min_vz_mps=float(vel[:,2].min()), final_alt_m=float(pos[-1,2]), max_tilt_deg=float(tilt.max()), max_climb_mps=float(vel[:,2].max()))
ax[1].text(0.98, 0.52, f"max altitude {pos[:,2].max():.2f} m, max tilt {tilt.max():.2f} deg\nvz at 0.1 m height {vel[kk,2]:.2f} m/s (the repo's touchdown check)\nminimum vz in run {vel[:,2].min():.2f} m/s (ground-idle cut at 3 cm)", transform=ax[1].transAxes, ha='right', fontsize=10.5,
           bbox=dict(fc=BG, ec=GRID, boxstyle='round,pad=0.35'))
save(f, 'sim_pilot_mode_trace.png')

# ---------------- 7. propulsion map
tbl = np.loadtxt(os.path.join(ROOT, 'Simulation/MATLAB/data/propulsion_reference_4s.csv'), delimiter=',', skiprows=1)
thr, rpm, tg, ia = tbl.T
u0 = 0.42699971905511; Th = 0.350*9.81/4/9.80665*1000   # gf per motor at hover (sim mass)
Tth_hover = np.interp(u0*100, np.r_[0, thr], np.r_[0, tg])  # direct throttle->thrust, informational
# model path: throttle->rpm->thrust (as ppdr.propulsion)
rh = np.interp(u0*100, np.r_[0, thr], np.r_[0, rpm]); Th_m = np.interp(rh, np.r_[0, rpm], np.r_[0, tg]); Ih = np.interp(rh, np.r_[0, rpm], np.r_[0, ia])
M['propulsion'] = dict(hover_cmd=u0, hover_rpm=float(rh), hover_thrust_gf_per_motor=float(Th_m), hover_current_A_per_motor=float(Ih), hover_current_A_total=float(4*Ih),
    weight_per_motor_gf_350g=float(Th), full_thrust_gf=float(tg[-1]), full_current_A=float(ia[-1]),
    TW_sim=float(4*tg[-1]/350.0), TW_0p176=float(4*tg[-1]/176.0), TW_0p137=float(4*tg[-1]/137.0))
f, ax = fig('REFERENCE DATA \u2014 NOT the candidate 1404 3000KV / 3S propulsion', 'Table used by the simulator: 1606 3900KV + Gemfan 3016-3, 4S (14.8 V), per motor (propulsion_reference_4s.csv)', 1, 2)
a = ax[0]; a.plot(thr, tg, 'o-', color=CY, lw=2, ms=6, label='thrust (measured table)')
a.axhline(Th, color=AM, ls='--', lw=1.4); a.text(58, Th+8, f'hover need {Th:.1f} gf (350 g / 4)', color=AM, fontsize=10.5)
a.axhline(176/4, color=MUT, ls=':', lw=1.4); a.text(58, 176/4-25, '44 gf (176 g / 4, arithmetic)', color=MUT, fontsize=10.5)
a.plot([u0*100], [Th_m], marker='*', ms=22, color=AM, mec=TXT, mew=0.8, ls='none', label=f'model hover point: {u0*100:.1f}% command, {rh:.0f} RPM')
a.set_xlabel('throttle command [%]'); a.set_ylabel('thrust per motor [gf]'); a.set_xlim(0, 105); a.set_ylim(0, 500)
a.legend(loc='upper left', fontsize=10)
b = ax[1]; b.plot(thr, ia, 'o-', color=GR, lw=2, ms=6, label='current per motor (measured table)')
b.plot([u0*100], [Ih], marker='*', ms=22, color=AM, mec=TXT, mew=0.8, ls='none', label=f'model hover: {Ih:.2f} A per motor ({4*Ih:.2f} A total)')
b.set_xlabel('throttle command [%]'); b.set_ylabel('current per motor [A]'); b.set_xlim(0, 105); b.legend(loc='upper left', fontsize=10.5)
b.text(0.03, 0.70, f'full throttle: {tg[-1]:.0f} gf, {ia[-1]:.2f} A per motor\nT/W at 0.350 kg = {M["propulsion"]["TW_sim"]:.2f}', transform=b.transAxes, ha='left', va='top', fontsize=10.5,
       bbox=dict(fc=BG, ec=GRID, boxstyle='round,pad=0.35'))
f.text(0.5, 0.885, 'Not measured on the PP Drone hardware; no voltage scaling, sag or thermal limit in the model.', ha='center', color=RD, fontsize=11.5)
save(f, 'sim_propulsion_map.png', rect=(0.05, 0.05, 0.98, 0.88))

json.dump(M, open(os.path.join(D, 'metrics.json'), 'w'), indent=1)
print(json.dumps(M, indent=1))
