from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
OUT=Path(__file__).resolve().parent;E=OUT.parent/'executor'
a=json.loads((OUT/'fullNA_independent_raw_audit_v1.json').read_text());fine=[r for r in a['rows'] if r['level']==8192]
with np.load(E/'raw/fullNA_8192_fiber3_v1.npz') as z:
 h=z['mirror_hit_parent_xyz_mm'];acc=z['mirror_accepted'];d0=z['source_direction_design'];sp=z['source_position_design_mm'];hit=z['mirror_hit_design_mm'];od=z['mirror_output_direction_design']
 # Transform from the stored paired coordinates by exact known geometry.
 model=json.loads((E/'models/optiland_entrance75_model_v1.json').read_text());en=model['entrance'];B=np.array(en['parent_axes_design_columns']).T;V=np.array(en['vertex_design_mm']);S=(sp-V)@B;D=od@B;pd=json.loads((OUT.parents[3]/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json').read_text());ng=B.T@np.array(pd['grating_normal'])
 good=np.where(acc)[0][::max(1,int(acc.sum()/55))]
fig,(ax,ay)=plt.subplots(1,2,figsize=(12.5,5.5),gridspec_kw={'width_ratios':[1,1.2]})
ax.add_patch(Rectangle((-25,-10),100,160,facecolor='#edf3f8',edgecolor='#416282',ls='--',lw=1.4))
for j in good:
 t=-np.dot(h[j]-np.array([25,0,102.08333333333333]),ng)/np.dot(D[j],ng);end=h[j]+t*D[j];ax.plot([S[j,0],h[j,0],end[0]],[S[j,2],h[j,2],end[2]],color='#2276b8',alpha=.15,lw=.7)
x=np.linspace(12.5,37.5,200);ax.plot(x,x*x/300,color='#333',lw=3);ax.scatter([0],[75],c='#dd6622',s=28,zorder=5);xg=np.array([7,43]);zg=102.08333333333333-(xg-25)*ng[0]/ng[2];ax.plot(xg,zg,color='#8c5c9e',lw=1);ax.text(-17,132,'Grating: y = 0 section',fontsize=8,color='#704880');ax.text(-17,89,'Five-fiber facet',fontsize=9,color='#aa4b16');ax.text(21,10,'OAP: f = 75 mm\nclear D = 25 mm\noffset = 25 mm',fontsize=9);ax.text(-17,-6,'Reserve: 100 x 100 x 160 mm',fontsize=8)
ax.set_aspect('equal');ax.set_xlim(-30,80);ax.set_ylim(-14,154);ax.set_xlabel('Parent X (mm)');ax.set_ylabel('Parent Z (mm)');ax.set_title('Native entrance geometry (XZ projection)',fontsize=11);ax.grid(alpha=.13)
xx=np.arange(5);v1=np.array([r['fraction'] for r in fine])*100;v2=np.array([r['fraction_after_checked_blocking'] for r in fine])*100
ay.bar(xx-.19,v1,width=.38,label='Accepted by entrance mirror',color='#6d9fc4');ay.bar(xx+.19,v2,width=.38,label='Valid front path after checked interceptions',color='#2a7978');ay.axhline(40,color='#c14b44',ls='--',lw=1.5,label='40% entrance target')
for i,v in enumerate(v2):ay.text(i+.19,v+.55,f'{v:.2f}%',ha='center',fontsize=8)
ay.set_xticks(xx,[f'Fiber {i}' for i in range(1,6)]);ay.set_ylim(0,62);ay.set_ylabel('Fraction of complete fiber NA output (%)');ay.grid(axis='y',alpha=.15);ay.set_title('Full-NA native test: 32 core x 8192 directions / fiber',fontsize=11);ay.legend(loc='lower center',fontsize=8)
fig.suptitle('M = 1, NA = 0.22: entrance acceptance exceeds 40% for all five fibers',fontsize=13);fig.text(.5,.015,'Ideal geometric power; finite sampling. Reserved box is an allocation, not mount/connector CAD. Downstream coverage and spectral resolution are separate.',ha='center',fontsize=8);fig.tight_layout(rect=[0,.035,1,.95]);fig.savefig(OUT/'entrance75_independent_review_v3.png',dpi=180);plt.close(fig)
print('Figure saved')
