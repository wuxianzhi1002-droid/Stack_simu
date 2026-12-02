from __future__ import annotations
import json,hashlib,sys
from pathlib import Path
import numpy as np
CODE=Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()
ROOT=CODE.parents[2]
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
sys.path.insert(0,str(CODE))
import wavefront_huygens_pilot as w
SRC=json.loads((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_text(encoding='utf-8'))['nodes']
FIBER=int(sys.argv[1]); LAM=float(sys.argv[2]); ORDERS=[int(x) for x in sys.argv[3].split(',')]
NODES=sorted([x for x in SRC if x['fiber']==FIBER],key=lambda x:x['node'])
NA=w.CFG['na']; DET=w.SURF['Fixed_8192_detector']; HALF=w.DET_HALF
D=[]
for k in range(4):
 rho=float(np.sqrt((k+.5)/4))
 for ia,phi in enumerate(np.arange(16)*2*np.pi/16): D.append((rho,float(phi),1/64))
D.append((0.,0.,0.))
for phi in np.arange(16)*2*np.pi/16: D.append((1.,float(phi),0.))
def ap_margin(local,s):
 a=s['aperture'];v=np.asarray(local[:2],float)-np.array([a.get('dx',0),a.get('dy',0)])
 if a['type']=='circle': return float(a['radius']-np.linalg.norm(v))
 return float(np.min(np.asarray(a['half'],float)-np.abs(v)))
def trace(node,rho,phi,order):
 origin=np.array([node['field_x_mm'],node['field_y_mm'],0.]);u=NA*rho*np.cos(phi);v=NA*rho*np.sin(phi);dire=np.array([u,v,np.sqrt(max(0,1-u*u-v*v))])
 try:q=w.trace_path(origin,dire,LAM/1000.,order)
 except Exception as e:return {'status':'trace_exception','first_loss':'trace_exception','error':str(e)}
 if q['status']!='ok':
  loss=q.get('at'); margin=ap_margin(q['local'],w.SURF[loss]) if loss in w.SURF and q.get('local') is not None else None
  return {'status':q['status'],'first_loss':loss,'first_loss_margin_mm':margin}
 mar=[ap_margin(h['local'],w.SURF[h['surface']]) for h in q['hits']]
 den=float(DET['R'][:,2]@q['direction']);t=float((DET['P']-q['p'])@DET['R'][:,2]/den) if abs(den)>1e-12 else -1.
 if t<=0:return {'status':'behind_or_parallel_detector','first_loss':'detector_plane','min_surface_aperture_margin_mm':min(mar)}
 xy=(DET['R'].T@(q['p']+t*q['direction']-DET['P']))[:2];dm=HALF-max(abs(xy[0]),abs(xy[1]))
 return {'status':'detector_plane','first_loss':None if dm>=0 else 'active_detector_edge','detector_xy_mm':xy.tolist(),'detector_margin_mm':float(dm),'inside_active_square':bool(dm>=0),'min_surface_aperture_margin_mm':min(mar)}
recs=[]
for order in ORDERS:
 for node in NODES:
  aw_node=float(node['area_weight'])
  for rho,phi,awdir in D:
   q=trace(node,rho,phi,order)
   recs.append({'order':order,'node':int(node['node']),'rho':rho,'phi_rad':phi,'sample_weight':aw_node*awdir,'first_loss':q.get('first_loss') or 'none','inside':bool(q.get('inside_active_square',False)),'margin_mm':q.get('detector_margin_mm')})
keys={(r['node'],r['rho'],r['phi_rad']) for r in recs}
weights={}
for n in NODES:
 for rho,phi,aw in D: weights[(int(n['node']),rho,phi)]=float(n['area_weight'])*aw
summary=[]
for m in ORDERS:
 rr=[r for r in recs if r['order']==m];summary.append({'order':m,'weighted_acceptance':sum(r['sample_weight'] for r in rr if r['inside']),'inside_count':sum(r['inside'] for r in rr),'sample_count':len(rr),'loss_counts':{k:sum(r['first_loss']==k for r in rr) for k in sorted(set(x['first_loss'] for x in rr))},'min_inside_or_edge_margin_mm':min([r['margin_mm'] for r in rr if r['margin_mm'] is not None],default=None)})
union=0.; union_count=0
for key,wt in weights.items():
 if wt<=0: continue
 hits=[r for r in recs if (r['node'],r['rho'],r['phi_rad'])==key and r['inside']]
 if hits: union+=wt;union_count+=1
inputs={'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'v57_zmx':'DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB','v53_surface_table':'66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5','v60_source_nodes':hashlib.sha256((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_bytes()).hexdigest().upper(),'trace_code':hashlib.sha256((CODE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper()}
case=f'f{FIBER}_{LAM:g}_m'+ '-'.join(map(str,ORDERS));
out={'identity':'v57 center wavelength multi-order full-core+NA geometric screening','fiber':FIBER,'wavelength_nm':LAM,'orders':ORDERS,'source_nodes':len(NODES),'angular_rule':'4 equal-area radial midpoint rings 脳16 azimuth, weight 1/64; axis and NA-boundary diagnostics zero weight','NA':NA,'active_array_half_width_mm':HALF,'weighted_union_acceptance_at_least_one_candidate_order':union,'union_sample_count':union_count,'per_order':summary,'scope':'Discrete 37-node core and 4x16 representative NA directions; sequential model clear apertures only, no body obstruction or diffraction/order efficiency. Union means geometrical at-least-one-order mapping only, not optical throughput or full-core rigorous bound.','input_sha256':inputs,'status':'LOCAL MULTI-ORDER CORE+NA GEOMETRIC SCREEN; not LSF/fullband qualification'}
npz=RES/f'v57_{case}_joint_core_NA.npz'; np.savez_compressed(npz,order=np.asarray([r['order'] for r in recs],np.int16),node=np.asarray([r['node'] for r in recs],np.int16),rho=np.asarray([r['rho'] for r in recs]),phi_rad=np.asarray([r['phi_rad'] for r in recs]),sample_weight=np.asarray([r['sample_weight'] for r in recs]),inside=np.asarray([r['inside'] for r in recs]),margin_mm=np.asarray([np.nan if r['margin_mm'] is None else r['margin_mm'] for r in recs]),first_loss=np.asarray([r['first_loss'] for r in recs]))
out['npz_sha256']=hashlib.sha256(npz.read_bytes()).hexdigest().upper(); js=RES/f'v57_{case}_joint_core_NA.json';js.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({'output_json':str(js),'output_npz':str(npz),'union_acceptance':union,'per_order':summary},ensure_ascii=False),flush=True)
