"""Independent physical segment laws and finite-body/finite-surface obstruction audit."""
import sys,json,csv,math,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name;IN=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v16'
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v8')))
from native_common import index,refract
TASK='TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01';REPORT='REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01'
def unit(x):return x/np.linalg.norm(x)
def angle(a,b):return float(np.arctan2(np.linalg.norm(np.cross(a,b)),np.dot(a,b)))
def plane_inside(q,p):
 a=q['aperture'];x,y=p[:2]-[a.get('dx',0),a.get('dy',0)]
 return x*x+y*y<=a['radius']**2 if a['type']=='circle' else abs(x)<=a['half'][0] and abs(y)<=a['half'][1]
def intersects(q,a,b):
 R=np.array(q['R']);P=np.array(q['P']);o=R.T@(a-P);v=R.T@(b-a);rad=q['radius'];roots=[]
 if rad is None:
  if abs(v[2])>1e-13:roots=[-o[2]/v[2]]
 else:
  A=(v[0]**2+v[1]**2)/(2*rad);B=(o[0]*v[0]+o[1]*v[1])/rad-v[2];D=(o[0]**2+o[1]**2)/(2*rad)-o[2]
  if abs(A)<1e-14:
   if abs(B)>1e-14:roots=[-D/B]
  elif B*B-4*A*D>=0:roots=[(-B+s*np.sqrt(B*B-4*A*D))/(2*A) for s in [-1,1]]
 return any(1e-7<t<1-1e-7 and plane_inside(q,o+t*v) for t in roots)
def volume_hit(eq,a,b):
 lo,hi=0.,1.;d=b-a
 for face in eq:
  f=face[:3]@a+face[3];v=face[:3]@d
  if abs(v)<1e-12:
   if f>1e-6:return False
  elif v>0:hi=min(hi,-f/v)
  else:lo=max(lo,-f/v)
 return min(hi,1-1e-7)-max(lo,1e-7)>1e-7
def main():
 r=json.loads((IN/'native_p1_seed_report.json').read_text(encoding='utf-8'));tab=json.loads((IN/'surface_table.json').read_text(encoding='utf-8'))
 if r['task_id']!=TASK or r['report_id']!=REPORT:raise ValueError('identity mismatch')
 T={q['name']:q for q in tab};names=[q['name'] for q in tab];Rs=np.array(r['geometry']['source_local_to_physical_rotation']);bodies=[]
 for p in r['geometry']['prism_bodies']:
  vs=np.array(p['vertices_mm_physical_frame'])@Rs;bodies.append((p['prism'],ConvexHull(vs).equations))
 rows=[];collisions=[];rays=[]
 for case in r['cases']:
  m=case['order'];w=case['wavelength_um'];n=index(r['geometry']['material'],w)
  for j in range(5):
   ps=[np.array([0.,[-1.6,-.8,0,.8,1.6][j],0])]+[np.array(case['rays'][name][j][3:6]) for name in names]
   raw=np.array([case['rays'][name][j][:3] for name in names]);good=bool(np.all(raw[:,1]==0));work=m==round(2*np.sin(np.deg2rad(63.435))/(w*.079))
   if not good:continue
   rays.append(np.array(ps));seglaw=[]
   for k,name in enumerate(names[:-1],1):
    q=T[name];p=ps[k];incoming=unit(p-ps[k-1]);observed=unit(ps[k+1]-p);R=np.array(q['R']);o=R.T@(p-np.array(q['P']));normal=R[:,2]
    if q['material']=='MIRROR' and name!='Echelle_79lpm':
     nl=unit(np.array([-o[0]/q['radius'],-o[1]/q['radius'],1.]));normal=R@nl;expected=incoming-2*(incoming@normal)*normal
    elif name=='Echelle_79lpm':
     dl=R.T@incoming;t=dl[:2].copy();t[1]+=m*w*.079
     expected=R@np.array([*t,-np.sign(dl[2])*np.sqrt(max(0,1-t@t))])
    elif name.endswith('_entry'):expected=refract(incoming,normal,1,n)
    elif name.endswith('_exit'):expected=refract(incoming,normal,n,1)
    else:expected=incoming
    err=angle(expected,observed);forward=float((ps[k+1]-p)@expected)
    rows.append({'wavelength_nm':w*1000,'order':m,'j':j+1,'working_order':work,'surface':name,'law_error_rad':err,'segment_mm':float(np.linalg.norm(ps[k+1]-p)),'forward_parameter_mm':forward,'optical_path_mm':float(np.linalg.norm(ps[k+1]-p))*(n if name.endswith('_entry') else 1),'native_vignette':int(raw[k-1,2])})
   for k in range(len(ps)-1):
    frm='SOURCE' if k==0 else names[k-1];to=names[k];a,b=ps[k:k+2]
    for name,q in T.items():
     if name in [frm,to] or name.startswith('P'):continue
     if intersects(q,a,b):collisions.append({'wavelength_nm':w*1000,'order':m,'j':j+1,'working_order':work,'segment':f'{frm}->{to}','blocker':name})
    for num,eq in bodies:
     if frm==f'P{num}_entry' and to==f'P{num}_exit':continue
     if volume_hit(eq,a,b):collisions.append({'wavelength_nm':w*1000,'order':m,'j':j+1,'working_order':work,'segment':f'{frm}->{to}','blocker':f'P{num}_body'})
 OUT.mkdir(parents=True,exist_ok=True)
 def writecsv(path,records):
  if records:
   with path.open('w',newline='',encoding='utf-8') as f:wr=csv.DictWriter(f,fieldnames=list(records[0]));wr.writeheader();wr.writerows(records)
 writecsv(OUT/'physical_segment_laws.csv',rows);writecsv(OUT/'physical_collisions.csv',collisions)
 stable=[{'surface':q['name'],'index':next(p['surface'] for p in r['poses'] if p['name']==q['name']),'type':q['type'],'radius_mm':q['radius'],'planar':q['radius'] is None,'conic':q['conic'],'material':q['material'],'origin_source_mm':json.dumps(q['P']),'rotation_source':json.dumps(q['R']),'finite_aperture':json.dumps(q['aperture'])} for q in tab]
 writecsv(OUT/'surface_table.csv',stable)
 summary={'task_id':TASK,'report_id':REPORT,'input_version':'v16','input_report_sha256':hashlib.sha256((IN/'native_p1_seed_report.json').read_bytes()).hexdigest(),'entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'law_comparisons':len(rows),'max_law_error_rad':max(q['law_error_rad'] for q in rows),'min_forward_parameter_mm':min(q['forward_parameter_mm'] for q in rows),'collision_count':len(collisions),
 'working_order_collision_count':sum(q['working_order'] for q in collisions),'collision_blockers':sorted(set(q['blocker'] for q in collisions)),
 'collisions_first30':collisions[:30],'limitations':['Representative chief-ray finite-body/surface checks only.','Mounts, coating thickness, packaging and continuous full bundle not modeled.','A law/geometry pass does not establish final PSF or linewidth.']}
 (OUT/'geometry_audit.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary),flush=True)
 try:
  import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
  fig,axs=plt.subplots(1,2,figsize=(14,6))
  for ps in rays[::5]:
   for ax,(a,b) in zip(axs,[(0,2),(1,2)]):ax.plot(ps[:,a],ps[:,b],alpha=.12)
  for q in tab:
   p=np.array(q['P'])
   for ax,(a,b) in zip(axs,[(0,2),(1,2)]):ax.scatter(p[a],p[b],s=10);ax.text(p[a],p[b],q['name'],fontsize=6)
  for ax,label in zip(axs,['x','y']):ax.set_xlabel(label+' [source frame mm]');ax.set_ylabel('z [source frame mm]');ax.set_aspect('equal',adjustable='datalim');ax.grid()
  fig.tight_layout();fig.savefig(OUT/'native_representative_layout.png',dpi=180);plt.close(fig)
 except Exception as e:(OUT/'layout_plot_error.txt').write_text(str(e),encoding='utf-8')
if __name__=='__main__':main()
