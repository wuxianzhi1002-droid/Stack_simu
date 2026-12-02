from pathlib import Path
import json, numpy as np, matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.offline import plot
HERE=Path(__file__).resolve().parent
RES=HERE/'results'; RAW=HERE/'raw'; FIG=HERE/'figures'; FIG.mkdir(exist_ok=True)
summary=json.loads((RES/'routeA_full_summary_v6_d25_q+1_v6.json').read_text(encoding='utf-8'))
lims=[-69.984,69.984]; edges=np.linspace(lims[0],lims[1],1401); bins=(edges,edges)
acc=[np.zeros((1400,1400),float) for _ in range(5)]
for rec in summary:
 z=np.load(RAW/rec['raw_file'],allow_pickle=False); uv=z['ccd_uv_mm']; w=z['weight_by_surface'][:,-1]; f=z['fiber_id']; ok=z['ccd_active']&(w>0)&np.isfinite(uv).all(axis=1)
 for i in range(5):
  m=ok&(f==i+1)
  if np.any(m): acc[i]+=np.histogram2d(uv[m,0],uv[m,1],bins=bins,weights=w[m])[0]
fig,axs=plt.subplots(2,3,figsize=(15,10),constrained_layout=True)
allmax=max(float(x.max()) for x in acc)
for i,ax in enumerate(axs.flat):
 if i<5:
  im=ax.imshow(np.log10(np.maximum(acc[i].T,allmax*1e-8)),origin='lower',extent=lims+lims,aspect='equal',vmin=np.log10(allmax*1e-8),vmax=np.log10(allmax),cmap='magma'); ax.set_title(f'Fiber {i+1} | native q=+1')
 else:
  total=np.sum(acc,axis=0); im=ax.imshow(np.log10(np.maximum(total.T,allmax*1e-8)),origin='lower',extent=lims+lims,aspect='equal',vmin=np.log10(allmax*1e-8),vmax=np.log10(allmax),cmap='magma'); ax.set_title('Five fibers total')
 ax.set_xlabel('CCD u (mm)'); ax.set_ylabel('CCD v (mm)')
fig.colorbar(im,ax=axs.ravel().tolist(),label='log10 summed native ray weight per 0.1 mm bin',shrink=.85)
fig.suptitle('Route A sparse native CCD geometry: d=25 lines/mm, q=+1, orders 44-131, 17 FSR nodes/order\nViewing bins are not pixels/PSF; geometric branch weights; no fiber renormalization',fontsize=13)
fig.savefig(FIG/'routeA_d25_qplus1_sparse_CCD_five_fibers_v1.png',dpi=180); plt.close(fig)
raw=RAW/'routeA_formal_v6_d25_q+1_m065_wl08.npz'; z=np.load(raw,allow_pickle=False)
xyz=z['position_design_mm']; fid=z['fiber_id']; core=z['core_id']; pupil=z['pupil_id']; weights=z['weight_by_surface']
fig=go.Figure(); colors=['#e45756','#f2cf5b','#54a24b','#4c78a8','#b279a2']
for fi in range(1,6):
 ids=np.flatnonzero((fid==fi)&(core==0)&(pupil%6==0)&(weights[:,-1]>0))[:8]
 if len(ids)==0: ids=np.flatnonzero((fid==fi)&(weights[:,0]>0))[:4]
 for j,rid in enumerate(ids):
  pts=xyz[rid]; valid=np.isfinite(pts).all(axis=1)
  fig.add_trace(go.Scatter3d(x=pts[valid,0],y=pts[valid,1],z=pts[valid,2],mode='lines+markers',line=dict(color=colors[fi-1],width=3),marker=dict(size=2),name=f'Fiber {fi}',legendgroup=f'f{fi}',showlegend=(j==0),hovertemplate='X=%{x:.2f} mm<br>Y=%{y:.2f} mm<br>Z=%{z:.2f} mm<extra>native ray</extra>'))
labels=['Entrance OAP','Echelle','CaF2 entry','CaF2 exit','Cross grating q=+1','Camera OAP','CCD']
for k,label in enumerate(labels):
 pts=xyz[:,k,:]; ok=np.isfinite(pts).all(axis=1)&(weights[:,k]>0)
 if ok.any():
  c=np.median(pts[ok],axis=0)
  fig.add_trace(go.Scatter3d(x=[c[0]],y=[c[1]],z=[c[2]],mode='markers+text',marker=dict(size=6,color='#111111'),text=[label],textposition='top center',name=label,showlegend=False,hovertemplate=f'{label}<br>median hit position<br>X=%{{x:.3f}} mm Y=%{{y:.3f}} mm Z=%{{z:.3f}} mm<extra></extra>'))
fig.update_layout(title='Route A native ray paths: m=65, wavelength=400 nm, d=25 lines/mm, q=+1<br>Selected rays only; points are traced surface intersections, not a full beam envelope',scene=dict(xaxis_title='X (mm)',yaxis_title='Y (mm)',zaxis_title='Z (mm)',aspectmode='data'),legend_title='Input fiber',margin=dict(l=0,r=0,t=80,b=0))
plot(fig,filename=str(FIG/'routeA_native_ray_paths_m65_400nm_interactive_v1.html'),auto_open=False,include_plotlyjs=True,config={'scrollZoom':True,'displaylogo':False})
print(json.dumps({'png':str(FIG/'routeA_d25_qplus1_sparse_CCD_five_fibers_v1.png'),'html':str(FIG/'routeA_native_ray_paths_m65_400nm_interactive_v1.html'),'raw_conditions':len(summary),'ray_points_per_condition':len(fid)},indent=2))
