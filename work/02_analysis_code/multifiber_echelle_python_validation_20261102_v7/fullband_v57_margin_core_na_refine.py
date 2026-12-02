from __future__ import annotations
import json,hashlib,sys
from pathlib import Path
import numpy as np
CODE=Path(__file__).resolve().parent;ROOT=CODE.parents[2];RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
sys_path=str(CODE)
import sys;sys.path.insert(0,sys_path);import wavefront_huygens_pilot as w
SRC=json.loads((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_text(encoding='utf-8'))['nodes']
FIBER=int(sys.argv[1]) if len(sys.argv)>1 else 5;ORDER=int(sys.argv[2]) if len(sys.argv)>2 else 43;CENTER=float(sys.argv[3]) if len(sys.argv)>3 else 510.;HALFSPAN=float(sys.argv[4]) if len(sys.argv)>4 else 10.;STEP=float(sys.argv[5]) if len(sys.argv)>5 else .5;NODES=sorted([x for x in SRC if x['fiber']==FIBER],key=lambda x:x['node']);LAM=np.arange(CENTER-HALFSPAN,CENTER+HALFSPAN+STEP/2,STEP);NA=w.CFG['na'];DET=w.SURF['Fixed_8192_detector'];HALF=w.DET_HALF
# Four equal-area radial representative rings x 16 azimuths, plus exact-axis and NA-boundary diagnostic directions.
rhos=[float(np.sqrt((k+.5)/4)) for k in range(4)];angles=np.arange(16)*2*np.pi/16
D=[]
for ir,rho in enumerate(rhos):
 for ia,phi in enumerate(angles):D.append((rho,phi,1/64,False))
D.append((0.,0.,0.,False))
for phi in angles:D.append((1.,float(phi),0.,True))

def ap_margin(local,s):
 a=s['aperture'];v=np.asarray(local[:2],float)-np.array([a.get('dx',0),a.get('dy',0)])
 if a['type']=='circle':return float(a['radius']-np.linalg.norm(v))
 return float(np.min(np.asarray(a['half'],float)-np.abs(v)))

def trace(node,direction,lam):
 origin=np.array([node['field_x_mm'],node['field_y_mm'],0.])
 try:q=w.trace_path(origin,direction,lam/1000.,ORDER)
 except Exception as e:return {'status':'trace_exception','first_loss':'trace_exception','error':str(e)}
 if q['status']!='ok':
  loss=q.get('at');margin=None
  if loss in w.SURF and q.get('local') is not None:margin=ap_margin(q['local'],w.SURF[loss])
  return {'status':q['status'],'first_loss':loss,'first_loss_margin_mm':margin}
 mar=[ap_margin(h['local'],w.SURF[h['surface']]) for h in q['hits']]
 den=float(DET['R'][:,2]@q['direction']);t=float((DET['P']-q['p'])@DET['R'][:,2]/den) if abs(den)>1e-12 else -1.
 if t<=0:return {'status':'behind_or_parallel_detector','first_loss':'detector_plane','min_surface_aperture_margin_mm':min(mar)}
 xy=(DET['R'].T@(q['p']+t*q['direction']-DET['P']))[:2];dm=HALF-max(abs(xy[0]),abs(xy[1]))
 return {'status':'detector_plane','first_loss':None if dm>=0 else 'active_detector_edge','min_surface_aperture_margin_mm':min(mar),'detector_xy_mm':xy.tolist(),'detector_margin_mm':float(dm),'inside_active_square':bool(dm>=0)}
records=[]
for lam in LAM:
 for node in NODES:
  for rho,phi,aw,boundary in D:
   u=NA*rho*np.cos(phi);v=NA*rho*np.sin(phi);dire=[u,v,float(np.sqrt(max(0,1-u*u-v*v)))]
   q=trace(node,dire,float(lam));records.append((float(lam),int(node['node']),float(rho),float(phi),float(aw),bool(boundary),q))
loss_names=sorted(set((r[6].get('first_loss') or 'none') for r in records));loss_code={k:i for i,k in enumerate(loss_names)}
arrays={'wavelength_nm':np.asarray([r[0] for r in records]),'node':np.asarray([r[1] for r in records],np.int16),'rho':np.asarray([r[2] for r in records]),'phi_rad':np.asarray([r[3] for r in records]),'angular_weight':np.asarray([r[4] for r in records]),'boundary_diagnostic':np.asarray([r[5] for r in records],bool),'first_loss_code':np.asarray([loss_code[r[6].get('first_loss') or 'none'] for r in records],np.int16),'detector_margin_mm':np.asarray([r[6].get('detector_margin_mm',np.nan) for r in records]),'min_surface_margin_mm':np.asarray([r[6].get('min_surface_aperture_margin_mm',r[6].get('first_loss_margin_mm',np.nan)) for r in records]),'inside_array':np.asarray([r[6].get('inside_active_square',False) for r in records],bool),'detector_x_mm':np.asarray([r[6].get('detector_xy_mm',[np.nan,np.nan])[0] for r in records]),'detector_y_mm':np.asarray([r[6].get('detector_xy_mm',[np.nan,np.nan])[1] for r in records])}
CASE=f'f{FIBER}_m{ORDER}_{LAM[0]:g}_{LAM[-1]:g}'.replace('.','p');npz=RES/f'v57_{CASE}_core_NA_geometry.npz';np.savez_compressed(npz,**arrays)
rows=[]
for lam in LAM:
 rr=[r for r in records if abs(r[0]-lam)<1e-9];wt=np.asarray([r[4]*next(x['area_weight'] for x in NODES if x['node']==r[1]) for r in rr]);good=np.asarray([r[6].get('inside_active_square',False) for r in rr]);has=[r for r in rr if r[6].get('detector_margin_mm') is not None]
 loss={}
 for r in rr:
  k=r[6].get('first_loss') or 'none';loss[k]=loss.get(k,0)+1
 rows.append({'wavelength_nm':float(lam),'ray_count':len(rr),'weighted_geometric_acceptance':float(wt[good].sum()),'unweighted_inside_sample_count':int(good.sum()),'min_detector_margin_mm':None if not has else min(r[6]['detector_margin_mm'] for r in has),'min_detector_margin_node_rho_phi':None if not has else (lambda x:{'node':x[1],'rho':x[2],'phi_rad':x[3],'margin_mm':x[6]['detector_margin_mm']})(min(has,key=lambda r:r[6]['detector_margin_mm'])),'first_loss_counts':loss})
inputs={'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'v57_zmx':'DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB','v53_surface_table':'66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5','v60_source_nodes':hashlib.sha256((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_bytes()).hexdigest().upper(),'trace_code':hashlib.sha256((CODE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper()}
out={'identity':f'v57 candidate fiber{FIBER} order{ORDER} local core+NA geometry around {CENTER:g}nm','wavelength_nm':LAM.tolist(),'wavelength_step_nm':STEP,'fiber':FIBER,'order':ORDER,'source_positions':f'all {len(NODES)} equal-area source nodes from bound table','angular_rule':'4 equal-area radial midpoint rings ×16 azimuth, weight 1/64 per direction; exact-axis and rho=1 NA-boundary rays are diagnostic, zero weight','NA':NA,'ray_count':len(records),'active_detector_half_width_mm':HALF,'detector_pixel_um':9.,'physical_limits':'models sequential clear apertures only; BODIES={} and no mirror/detector package or coating/polarization; geometry stress test only','weighted_acceptance_by_wavelength':rows,'loss_codebook':loss_code,'input_sha256':inputs,'result_npz_sha256':hashlib.sha256(npz.read_bytes()).hexdigest().upper(),'status':'LOCAL CORE+NA GEOMETRY ONLY; no wavelength-wide or PSF/LSF qualification'}
js=RES/f'v57_{CASE}_core_NA_geometry.json';js.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({'rays':len(records),'min_margin_nm':min(LAM),'weighted_acceptance_min':min(x['weighted_geometric_acceptance'] for x in rows),'weighted_acceptance_max':max(x['weighted_geometric_acceptance'] for x in rows),'outputs':[str(npz),str(js)]},ensure_ascii=False),flush=True)
