from pathlib import Path
import csv,json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize

base=Path(__file__).resolve().parent
rows=[]
for line in (base/'evaluate_prism_fullband_v1_stdout.log').read_text(encoding='utf-8',errors='replace').splitlines():
 if line.startswith('RAY,'):
  vals=line.split(',')
  if len(vals)!=13: raise ValueError('Unexpected input row')
  rows.append([float(s) for s in vals[1:]])
a=np.asarray(rows,dtype=float)
if a.shape!=(32760,12) or not np.isfinite(a).all(): raise ValueError(f'Invalid input {a.shape}')
ref=a[(a[:,0]==9)&(a[:,1]==1)][0];p0=ref[9:12];d0=ref[9:12]-ref[6:9];d0/=np.linalg.norm(d0)
cross=np.array([-d0[2],0.,d0[0]]);cross/=np.linalg.norm(cross)
main=np.cross(d0,cross);main/=np.linalg.norm(main)
if main[1]<0:main=-main
d=a[:,9:12]-a[:,6:9];norm=np.linalg.norm(d,axis=1)
if np.any(norm<1e-9):raise ValueError('Stationary ray')
d/=norm[:,None];den=d@d0
if np.any(np.abs(den)<1e-6):raise ValueError('Ray parallel to plane')
t=((p0-a[:,9:12])@d0)/den
uv=(a[:,9:12]+d*t[:,None]-p0)@np.stack([main,cross],axis=1)
orders=a[:,0].astype(int)+59;samples=a[:,1].astype(int)%3
with (base/'fullband_all_rays_virtual_plane_v1.csv').open('w',encoding='utf8',newline='') as f:
 w=csv.writer(f);w.writerow(['order','ray_index','sample_index','wavelength_nm','main_mm','cross_mm','projection_from_last_mm'])
 for i in range(len(a)):w.writerow([orders[i],int(a[i,1]),samples[i],a[i,2],uv[i,0],uv[i,1],t[i]])
plt.rcParams.update({'font.size':10,'axes.titlesize':12})
fig=plt.figure(figsize=(15,15),constrained_layout=True)
gs=fig.add_gridspec(2,2,width_ratios=[1.4,1],height_ratios=[1,1])
axes=[fig.add_subplot(gs[:,0]),fig.add_subplot(gs[0,1]),fig.add_subplot(gs[1,1])]
cm=plt.get_cmap('turbo'); normcolor=Normalize(200,600,clip=True)
for ax in axes:
 ax.set_aspect('equal',adjustable='box');ax.grid(alpha=.2)
 ax.set_xlabel('Main-dispersion coordinate (mm)');ax.set_ylabel('Cross-dispersion coordinate (mm)')
 ax.scatter(uv[:,0],uv[:,1],c=a[:,2],cmap=cm,norm=normcolor,s=1.0,alpha=.5,rasterized=True,linewidths=0)
axes[0].set_title('All sampled rays: orders 60–179')
axes[0].set_xlim(-6.8,6.8);axes[0].set_ylim(-23.3,1.1)
axes[1].set_title('Detail: long wavelengths (orders 60–72)')
q=(orders>=60)&(orders<=72);axes[1].set_xlim(-6.0,6.0);axes[1].set_ylim(uv[q,1].min()-.18,uv[q,1].max()+.18)
axes[2].set_title('Detail: short wavelengths (orders 165–179)')
q=(orders>=165)&(orders<=179);axes[2].set_xlim(-6.0,6.0);axes[2].set_ylim(uv[q,1].min()-.3,uv[q,1].max()+.3)
for m in [60,68,80,100,120,140,160,179]:
 idx=np.flatnonzero((orders==m)&(a[:,1]==1))[0]; axes[0].annotate(f'm={m}  {a[idx,2]:.1f} nm',uv[idx],xytext=(8,0),textcoords='offset points',fontsize=8)
cbar=fig.colorbar(plt.cm.ScalarMappable(norm=normcolor,cmap=cm),ax=axes,shrink=.5,pad=.015,label='Wavelength (nm), display colors')
fig.suptitle('120 orders on a common virtual plane — geometrical ray footprints',fontsize=16)
fig.text(.5,.004,'3 discrete wavelengths/order; 91 rays/wavelength. Equal scales within each panel. No detector, focusing, intensity, diffraction or absorption.',ha='center',fontsize=9)
fig.savefig(base/'fullband_all_orders_virtual_plane_v1.png',dpi=200,bbox_inches='tight')
fig.savefig(base/'fullband_all_orders_virtual_plane_v1.pdf',bbox_inches='tight')
summary={'rays':len(a),'orders':len(np.unique(orders)),'wavelength_groups':len(set(zip(orders,samples))),'min_wavelength_nm':float(a[:,2].min()),'max_wavelength_nm':float(a[:,2].max()),'uv_min_mm':uv.min(axis=0).tolist(),'uv_max_mm':uv.max(axis=0).tolist(),'plane_point_mm':p0.tolist(),'plane_normal':d0.tolist(),'main_axis':main.tolist(),'cross_axis':cross.tolist(),'x_outside_overview_count':int(np.sum((uv[:,0]<-6.8)|(uv[:,0]>6.8))),'y_outside_overview_count':int(np.sum((uv[:,1]<-23.3)|(uv[:,1]>1.1)))}
(base/'fullband_all_orders_plot_metadata_v1.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
print(json.dumps(summary,indent=2))
