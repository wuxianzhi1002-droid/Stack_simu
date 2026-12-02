from pathlib import Path
import json,importlib.util,numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
T=Path(__file__).resolve().parents[1];s=importlib.util.spec_from_file_location('geo',T/'review/B3_global_body_controls_v1.py');B=importlib.util.module_from_spec(s);s.loader.exec_module(B);E=B.E
fig=plt.figure(figsize=(12,9));ax=fig.add_subplot(111,projection='3d');allpoints=[]
def line(p,**kw):
 p=np.asarray(p);allpoints.append(p);ax.plot(*p.T,**kw)
def rect(c,fr,hu,hv,color,label=None):
 p=np.array([c+fr@np.array([x,y,0.]) for x,y in [(-hu,-hv),(hu,-hv),(hu,hv),(-hu,hv),(-hu,-hv)]]);line(p,color=color,lw=.8,label=label)
theta=np.linspace(0,2*np.pi,129)
for name,vertex,fr,color in [('Primary / return OAP',np.zeros(3),np.eye(3),'#656b73'),('Pupil relay OAP',B.RV,B.RB,'#656b73')]:
 x=B.off+300*np.cos(theta);y=300*np.sin(theta);z=(x*x+y*y)/(4*B.f);p=np.column_stack([x,y,z])@fr.T+vertex;line(p,color=color,lw=1.1,label=name);center=vertex+fr@np.array([B.off,0,B.off**2/(4*B.f)]);ax.text(*center,name,fontsize=8)
rect(B.G,B.GB,250,100,'#b67528','Echelle 500 x 200 mm');ax.text(*B.G,'Echelle',fontsize=8)
rect(B.C,B.FB,180,10,'#875aaf','Fold 360 x 20 mm');ax.text(*B.C,'Fold / intermediate image',fontsize=8)
nb=np.array(E.GEOM['splitter']['normal_global']);u=E.unit(np.array([1.,0,0])-nb[0]*nb);fr=np.column_stack([u,np.cross(nb,u),nb]);J=np.array(E.GEOM['splitter']['center_mm']);rect(J,fr,250,150,'#449486','Ideal thin splitter');ax.text(*J,'Fixed ideal splitter',fontsize=8)
for arm in E.GEOM['arms']:
 g=E.geometry(arm);v=g['vertices'];color='#2476b9' if arm['name']=='blue' else '#ce4f4f'
 for start in [0,4]:line(v[[start,start+1,start+3,start+2,start]],color=color,lw=1.2,label=arm['name']+' fixed grism' if start==0 else None)
 for j in range(4):line(v[[j,j+4]],color=color,lw=.65)
 ax.text(*g['c2'],arm['name']+' grism',fontsize=8,color=color)
 raw=T/'executor/b3b/raw'/f"B3b_selected_{arm['name']}_q-1_anchor_350_v1.npz";up=T/'executor/b2/results/B2_anchor_350_m070_l350.000000000nm_v5.npz'
 with np.load(raw) as d,np.load(up) as old:
  pick=np.flatnonzero(d['is_geometry_control']&(d['core_id']==-1)&(d['angle_id']==-1))
  for j,i in enumerate(pick):
   assert d['ray_id'][i]==old['ray_id'][i]
   path=np.vstack([old['positions'][i],d['positions'][i,1:]])
   line(path,color=color,lw=.8,alpha=.75,label=arm['name']+' native center rays' if j==0 else None)
pts=np.vstack(allpoints);span=np.ptp(pts,axis=0);ax.set_box_aspect(span);ax.view_init(elev=22,azim=-49);ax.set_xlabel('X (mm)');ax.set_ylabel('Y (mm)');ax.set_zlabel('Z (mm)');ax.set_title('B3b fixed geometry and actual native ray paths at 350 nm',pad=18);ax.legend(loc='upper left',fontsize=7,framealpha=.92)
fig.text(.07,.03,'Clear-aperture wireframes; five fiber-center / angle-center rays per arm. 350 nm in both arms is an overlap diagnostic.\nNo camera or CCD is present. Drawn paths are not a physical power split or full-band separation proof.',fontsize=9,color='#444444')
fig.subplots_adjust(left=.01,right=.98,top=.91,bottom=.11);fig.savefig(T/'review/B3b_native_layout_v1.png',dpi=170);plt.close(fig);print('Saved B3b native layout PNG')
