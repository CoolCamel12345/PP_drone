import sys,json; sys.path.insert(0,'.')
from fe import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT='/Users/warrenschindler/Documents/PP_drone/PP_drone/reports/structural/'
os.makedirs(OUT,exist_ok=True)
def field(inp,frd):
    X,T=read_inp(inp); r=read_frd(frd,len(X)); S=stress_arrays(r,len(X)); return X,principal(S)[:,2]
def scat(ax,X,s,i,j,title,vmax,mask=None,sz=1.2):
    m=np.ones(len(X),bool) if mask is None else mask
    o=np.argsort(s[m]); P=X[m]
    sc=ax.scatter(P[o,i],P[o,j],c=s[m][o],s=sz,cmap='viridis',vmin=0,vmax=vmax,linewidths=0)
    ax.set_aspect('equal'); ax.set_title(title,fontsize=9); return sc
fig,axs=plt.subplots(2,3,figsize=(15,9))
# bottom plate BP1, bottom face
X,s=field('m/CB01_BottomPlate_0.8.inp','run/CB01/BP1_tray_vs_flange_0.8.frd'); m=X[:,2]<0.01
sc=scat(axs[0,0],X,s,0,1,'CB01 bottom plate, BP1 tray/flange case\\n(max principal, MPa per 1 N total, underside)',1.0,m)
X,s=field('m/CB01_BottomPlate_0.8.inp','run/CB01/BP2_arm_couple_vertical_0.8.frd'); m=X[:,2]>2.39
scat(axs[0,1],X,s,0,1,'CB01 bottom plate, BP2 arm-root couple\\n(MPa per 1 N bolt force, top face)',1.5,m)
X,s=field('m/CB02_TopPlate_0.8.inp','run/CB02/TP2_arm_couple_vertical_0.8.frd'); m=X[:,2]>2.39
scat(axs[0,2],X,s,0,1,'CB02 top plate, TP2 arm-root couple\\n(MPa per 1 N bolt force, top face)',1.1,m)
X,s=field('m/CB09_BatteryTray_0.8.inp','run/CB09/T1_floor_down_0.8.frd'); m=X[:,2]<0.01
scat(axs[1,0],X,s,0,1,'CB09 tray, T1 battery on floor\\n(MPa per 1 N, underside)',0.55,m)
X,s=field('m/CB04_Arm_0.8.inp','run/arm/A_Fz_0.8.frd'); m=X[:,2]<0.01
scat(axs[1,1],X,s,0,1,'CB04 arm, 1 N up at motor (plate-band clamp)\\n(MPa, underside; peak at clamp edge is a BC artefact)',1.0,m,sz=3)
X,s=field('m/CB07_LandingStrut_0.8.inp','run/strut/full_Fx_0.8.frd')
scat(axs[1,2],X,s,0,2,'CB07 strut (as built), 1 N horizontal at foot\\n(side view, max principal, MPa; corner is singular)',2.0,None,sz=3)
for a in axs.flat: a.set_xlabel('x (mm)'); a.set_ylabel('y or z (mm)')
fig.colorbar(sc,ax=axs.ravel().tolist(),shrink=0.5,label='max principal stress (MPa), scale clipped per panel')
fig.savefig(OUT+'stress_maps_unit_loads.png',dpi=130,bbox_inches='tight')
# margins chart
S=json.load(open('results/summary.json')); rows=S['rows']
sel=[r for r in rows if not any(k in r['case'] for k in ('side:','1-leg'))]
fig,ax=plt.subplots(figsize=(11,max(6,0.28*len(sel))))
lab=['%s | %s'%(r['part'],r['case'][:70]) for r in sel]; mos=[min(r['MoS'],60) for r in sel]
cols=['#c0392b' if v<0 else '#e6a100' if v<1 else '#2e8b57' for v in mos]
ax.barh(range(len(sel)),mos,color=cols); ax.set_yticks(range(len(sel))); ax.set_yticklabels(lab,fontsize=6); ax.invert_yaxis()
ax.axvline(0,color='k',lw=0.8); ax.axvline(1,color='grey',ls=':'); ax.set_xscale('symlog',linthresh=1); ax.set_xlabel('margin of safety MoS = allowable/SF / stress - 1 (symlog)')
ax.set_title('Screening margins by part and load case (SF = 2 included; red < 0, amber < 1)')
fig.savefig(OUT+'margins_by_case.png',dpi=130,bbox_inches='tight')
# modal
M=json.load(open('results/arm_modal.json'))
fig,ax=plt.subplots(figsize=(7,3.6))
for k,(n,f) in enumerate(M.items()): ax.plot([f[0]]*2,[k,k+0.8],lw=6,label=n+' mode 1')
H=json.load(open('results/hand.json')); lo=min(H['hover_rev_Hz_Ct0.10'],H['hover_rev_Hz_Ct0.15']); hi=max(H['hover_rev_Hz_Ct0.10'],H['hover_rev_Hz_Ct0.15'])
ax.axvspan(lo,hi,color='orange',alpha=0.3,label='1x prop rev at hover (estimate)')
ax.set_xlim(200,500); ax.set_yticks([]); ax.set_xlabel('Hz'); ax.legend(fontsize=7); ax.set_title('Arm first bending mode vs estimated hover prop frequency')
fig.savefig(OUT+'arm_mode_vs_hover.png',dpi=130,bbox_inches='tight')
print('ok')
