from pathlib import Path
import numpy as np,json,math,importlib.util
from scipy.spatial.transform import Rotation
T=Path(__file__).resolve().parents[1]
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
E=load('b3expected',T/'review/B3_independent_geometry_v1.py');B=load('body',T/'review/audit_upstream_opaque_bodies_v1.py')
P=json.loads((T/'executor/b2/stageB_b2_parameters_v1.json').read_text(encoding='utf-8'));Q=json.loads((T/'review/native_relay_cross_smoke_v1.json').read_text(encoding='utf-8'))
f=P['fcol_mm'];off=P['parent_oap_offset_mm'];a=math.radians(P['blaze_deg']);rot=Rotation.from_euler('x',math.radians(P['echelle_fixed_rx_global_deg'])).as_matrix();ng=rot@np.array([math.sin(a),0,math.cos(a)]);tg=rot@np.array([math.cos(a),0,-math.sin(a)]);GB=np.column_stack([tg,np.cross(ng,tg),ng]);G=np.array([off,0,off**2/(4*f)+P['echelle_distance_mm']]);C=np.array(Q['fold_center_mm']);nn=E.unit(np.array(Q['fold_normal']));u=E.unit(np.array([1.,0,0])-nn[0]*nn);FB=np.column_stack([u,np.cross(nn,u),nn]);RV=np.array(Q['relay_vertex_mm']);RB=np.array(Q['relay_frame']);GL={arm['name']:E.geometry(arm) for arm in E.GEOM['arms']}
def poly_hit(x,y,eq):
 lo,hi,ok=E.interval(x,y-x,eq);return ok&((np.minimum(hi,1)-np.maximum(lo,0))*np.linalg.norm(y-x,axis=1)>1e-7)
def findings(ps,arm):
 bodies=[('primary',lambda x,y:B.shell_hit(x,y,np.zeros(3),np.eye(3),f,[off,0],300,30)),('echelle',lambda x,y:B.slab_hit(x,y,G,GB,250,100,30)),('fold',lambda x,y:B.slab_hit(x,y,C,FB,180,10,30)),('relay',lambda x,y:B.shell_hit(x,y,RV,RB,f,[off,0],300,30))]
 for name,g in GL.items():bodies.append((name+'_glass',lambda x,y,eq=g['eq']:poly_hit(x,y,eq)))
 out=[]
 for j in range(3):
  for name,fn in bodies:
   if j==2 and name==arm+'_glass':continue
   hit=fn(ps[:,j],ps[:,j+1])
   if hit.any():out.append(dict(segment=j,body=name,records=int(hit.sum()),indices=np.flatnonzero(hit)[:8].tolist()))
 return out
if __name__=='__main__':
 cases=json.loads((T/'executor/b2/case_list_v1.json').read_text(encoding='utf-8'))['cases'];rows=[]
 for c in cases:
  path=T/'executor/b2/results'/f"B2_{c['case_id']}_m{c['order']:03d}_l{c['wavelength_nm']:.9f}nm_v5.npz"
  with np.load(path) as d:sel=d['valid'][:,-1].astype(bool);p=d['positions'][sel,-1];dd=d['directions'][sel,-1]
  for arm in E.GEOM['arms']:
   if not arm['diagnostic_band_nm'][0]-1e-9<=c['wavelength_nm']<=arm['diagnostic_band_nm'][1]+1e-9:continue
   result=E.expected(p,dd,c['wavelength_nm'],arm);rows.append(dict(case=c,arm=arm['name'],unexpected_occupancy=findings(result['positions'],arm['name'])))
 out=dict(task_id=E.GEOM['task_id'],rows=rows,analytic_all_recorded_segments_clear=bool(rows and all(not r['unexpected_occupancy'] for r in rows)),scope='Analytic expected B3 segment intersections with declared finite upstream backings and both glass hulls. Self-glass interior propagation allowed only on intended entry-exit segment. Native comparison still required; no mounts/camera/CCD qualification.')
 (T/'review/B3_analytic_global_body_summary_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(case_arms=len(rows),clear=out['analytic_all_recorded_segments_clear'],bad=[r for r in rows if r['unexpected_occupancy']]),ensure_ascii=False))
