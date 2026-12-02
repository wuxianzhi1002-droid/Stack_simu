from __future__ import annotations
import json,hashlib,sys
from pathlib import Path
import numpy as np
CODE=Path(__file__).resolve().parent; ROOT=CODE.parents[2]; RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'; sys.path.insert(0,str(CODE)); import wavefront_huygens_pilot as w
SRC=json.loads((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_text(encoding='utf-8'))['nodes']
F=int(sys.argv[1]); LAM=float(sys.argv[2]); ORDERS=[int(x) for x in sys.argv[3].split(',')]; NR=int(sys.argv[4]); NP=int(sys.argv[5]); AR=int(sys.argv[6]); AP=int(sys.argv[7]); CORE_R=0.2
s0=next(x for x in SRC if x['fiber']==F); center_x=float(s0['field_x_mm']-s0['offset_x_mm']); center_y=float(s0['field_y_mm']-s0['offset_y_mm']); NA=w.CFG['na']; DET=w.SURF['Fixed_8192_detector']; HALF=w.DET_HALF
# Tensor-product equal-area midpoints on disk: radial bins uniform in r^2; uniform azimuth.
core=[(CORE_R*np.sqrt((ir+.5)/NR)*np.cos(2*np.pi*ip/NP),CORE_R*np.sqrt((ir+.5)/NR)*np.sin(2*np.pi*ip/NP),1/(NR*NP)) for ir in range(NR) for ip in range(NP)]
angles=np.arange(AP)*2*np.pi/AP; dirs=[(float(np.sqrt((ir+.5)/AR)),float(phi),1/(AR*AP)) for ir in range(AR) for phi in angles]
def margin(local,s):
 a=s['aperture'];v=np.asarray(local[:2],float)-np.array([a.get('dx',0),a.get('dy',0)])
 return float(a['radius']-np.linalg.norm(v)) if a['type']=='circle' else float(np.min(np.asarray(a['half'],float)-np.abs(v)))
def tr(x,y,rho,phi,m):
 origin=np.array([center_x+x,center_y+y,0.]);u=NA*rho*np.cos(phi);v=NA*rho*np.sin(phi);d=np.array([u,v,np.sqrt(max(0,1-u*u-v*v))])
 try:q=w.trace_path(origin,d,LAM/1000.,m)
 except Exception as e:return 'trace_exception',False,None
 if q['status']!='ok':return str(q.get('at') or q['status']),False,None
 den=float(DET['R'][:,2]@q['direction']);t=float((DET['P']-q['p'])@DET['R'][:,2]/den) if abs(den)>1e-12 else -1.
 if t<=0:return 'detector_plane',False,None
 xy=(DET['R'].T@(q['p']+t*q['direction']-DET['P']))[:2];dm=HALF-max(abs(xy[0]),abs(xy[1]));return ('none' if dm>=0 else 'active_detector_edge'),bool(dm>=0),float(dm)
records=[]
for m in ORDERS:
 for ix,iy,wx in core:
  for rho,phi,wa in dirs:
   loss,good,dm=tr(ix,iy,rho,phi,m);records.append((m,ix,iy,rho,phi,wx*wa,loss,good,np.nan if dm is None else dm))
per=[]
for m in ORDERS:
 rr=[r for r in records if r[0]==m]; per.append({'order':m,'weighted_acceptance':float(sum(r[5] for r in rr if r[7])),'ray_count':len(rr),'inside_count':int(sum(r[7] for r in rr)),'loss_counts':{k:sum(r[6]==k for r in rr) for k in sorted(set(r[6] for r in rr))},'min_detector_margin_mm':float(min((r[8] for r in rr if np.isfinite(r[8])),default=np.nan))})
goodkeys={(r[1],r[2],r[3],r[4]) for r in records if r[7]}
union=float(sum(wx*wa for ix,iy,wx in core for rho,phi,wa in dirs if (ix,iy,rho,phi) in goodkeys))
inputs={'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),'v57_zmx':'DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB','v53_surface_table':'66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5','v60_source_nodes':hashlib.sha256((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_bytes()).hexdigest().upper(),'trace_code':hashlib.sha256((CODE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper()}
case=f'f{F}_{LAM:g}_m'+ '-'.join(map(str,ORDERS))+f'_core{NR}x{NP}_na{AR}x{AP}'; npz=RES/f'v57_{case}_joint_dense_geometry.npz'; np.savez_compressed(npz,order=np.asarray([r[0] for r in records],np.int16),core_x_mm=np.asarray([r[1] for r in records]),core_y_mm=np.asarray([r[2] for r in records]),na_rho=np.asarray([r[3] for r in records]),na_phi_rad=np.asarray([r[4] for r in records]),weight=np.asarray([r[5] for r in records]),first_loss=np.asarray([r[6] for r in records]),inside=np.asarray([r[7] for r in records]),detector_margin_mm=np.asarray([r[8] for r in records]))
out={'identity':'v57 fixed model; independent tensor-product dense source-core and NA-direction midpoint quadrature','fiber':F,'wavelength_nm':LAM,'orders':ORDERS,'source_core_radius_mm':CORE_R,'source_core_quadrature':f'{NR} equal-area radial rings x {NP} azimuthal samples, uniform area weight','NA':NA,'NA_quadrature':f'{AR} equal-area radial rings x {AP} azimuths','total_ray_count':len(records),'per_order':per,'weighted_geometric_union_acceptance':float(union),'scope':'Independent quadrature stress estimate; assumes uniform source core and NA-angle power distribution; sequential modeled apertures only, no prism bodies/mounts/package or diffraction efficiency. Discrete estimate, not rigorous bound.','input_sha256':inputs,'raw_npz_sha256':hashlib.sha256(npz.read_bytes()).hexdigest().upper(),'status':'DENSE LOCAL GEOMETRY CHECK; not fullband or LSF qualification'}; js=RES/f'v57_{case}_joint_dense_geometry.json';js.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({'output_json':str(js),'output_npz':str(npz),'rays':len(records),'union':union,'per_order':per},ensure_ascii=False),flush=True)
