from pathlib import Path
import numpy as np,json,math,hashlib,sys
from scipy.spatial.transform import Rotation
T=Path(__file__).resolve().parents[1];p=T/"executor/results"/sys.argv[1];D=np.load(p);M=json.loads(p.with_suffix('.json').read_text(encoding='utf-8'));P=json.loads((T/"executor/stageB_seed40_native_parameters_v1.json").read_text(encoding='utf-8'));f=P['fcol_mm'];ps=D['positions'];ds=D['directions'];v=D['valid'];a=D['accepted_branch'];w=D['source_weight'];N=len(a)
def unit(q):return q/np.linalg.norm(q,axis=-1,keepdims=True)
def ref(d,n):return d-2*np.sum(d*n,axis=1)[:,None]*n
rows=[]
for j in range(1,ps.shape[1]):
 delta=ps[:,j]-ps[:,j-1];tt=np.sum(delta*ds[:,j-1],axis=1);r=np.linalg.norm(delta-tt[:,None]*ds[:,j-1],axis=1)
 rows.append(dict(stage=M['stages'][j-1]['name'],accepted_alive=int(v[a,j].sum()),min_t_mm=float(tt[a].min()),max_line_residual_mm=float(r[a].max()),geometric_fraction_each_fiber=[float(w[(D['fiber_id']==k)&v[:,j]].sum()) for k in range(1,6)]))
res={}
for j,name in [(1,'first_primary'),(3,'return_primary')]:
 q=ps[a,j];n=unit(np.column_stack([-q[:,0]/(2*f),-q[:,1]/(2*f),np.ones(len(q))]));res[name+'_sag_mm']=float(np.max(np.abs(q[:,2]-(q[:,0]**2+q[:,1]**2)/(4*f))));res[name+'_reflection_direction']=float(np.max(np.abs(ds[a,j]-ref(ds[a,j-1],n))))
a0=math.radians(P['blaze_deg']);rot=Rotation.from_euler('x',math.radians(P['echelle_fixed_rx_global_deg'])).as_matrix();ng=rot@np.array([math.sin(a0),0,math.cos(a0)]);tg=rot@np.array([math.cos(a0),0,-math.sin(a0)]);G=np.array([P['parent_oap_offset_mm'],0,P['parent_oap_offset_mm']**2/(4*f)+P['echelle_distance_mm']]);res['grating_plane_mm']=float(np.max(np.abs((ps[a,2]-G)@ng)));di=ds[a,1];do=ds[a,2];dt=do-di;trans=dt-(dt@ng)[:,None]*ng;shift=(D['echelle_order'][a]*D['source_lambda_nm'][a]*P['echelle_density_per_mm']*1e-6)[:,None]*tg;res['grating_tangential_phase_direction']=float(np.max(np.abs(trans-shift)))
nf=np.array(M['fold']['normal_global']);cf=np.array(M['fold']['center_mm']);res['fold_plane_mm']=float(np.max(np.abs((ps[a,4]-cf)@nf)));res['fold_reflection_direction']=float(np.max(np.abs(ds[a,4]-ref(ds[a,3],np.broadcast_to(nf,(a.sum(),3))))))
B=np.array(M['relay_oap']['frame_global']);V=np.array(M['relay_oap']['vertex_mm']);q=(ps[a,5]-V)@B;n=unit(np.column_stack([-q[:,0]/(2*f),-q[:,1]/(2*f),np.ones(len(q))]))@B.T;res['relay_sag_mm']=float(np.max(np.abs(q[:,2]-(q[:,0]**2+q[:,1]**2)/(4*f))));res['relay_reflection_direction']=float(np.max(np.abs(ds[a,5]-ref(ds[a,4],n))));res['unit_direction_max']=float(np.max(np.abs(np.linalg.norm(ds[a],axis=2)-1)))
passed=all(x['min_t_mm']>0 and x['max_line_residual_mm']<1e-8 and x['accepted_alive']==int(a.sum()) for x in rows) and all(value<1e-8 for value in res.values()) and not v[~a].any()
out=dict(task_id=P['task_id'],raw_file=str(p.relative_to(T)),raw_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),source_records=N,accepted_records=int(a.sum()),rows=rows,residuals=res,pass_upstream_surface_and_source_weight_subset=bool(passed),scope='Actual executor raw upstream surface/reflect/phase/forward/weight subset audit only; no downstream/grism/camera/full-band/global-body/physical efficiency pass. Raw angle metadata misnamed in v4 remains an erratum requiring source producer fix.')
(T/'review'/sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
