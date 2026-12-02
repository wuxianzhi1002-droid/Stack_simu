"""P3/P4 continuation; all optical computation is on the rented GPU."""
import argparse,copy,hashlib,json,math,time,traceback,uuid
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from cloud_runtime import initialize,Detector,sha,state
from receiver_fourf import receiver_power,receiver_power_polar,receiver_path_gram_polar
from receiver_eval import ROI_CENTERS,case_definitions,channel_matrices
from model import base_cavity,mode_cavity,source_field
from run_p1_p2 import TASK,validate_package,binding_hashes,load_native,check_native_all
TASK='TASK_RECEIVER_ROI_INTEGRATION_20261027_01'; PREV='v4r12'
PACKAGE_ROOT=Path(__file__).resolve().parent.parent
VERSION=json.loads((PACKAGE_ROOT/'receiver_package_identity.json').read_text(encoding='utf-8'))['package_version']
PREV_ROOT='receiver_roi_integration_20261027_v4r12'; PREV_RUN='run_20261027_01'
HOLDOUTS={201.113,238.713,287.319,347.137,409.271,473.113,531.731,598.317}
POL_PROB=np.array([.5,.5])
def J(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def atomic(path,obj):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_name(p.name+'.'+uuid.uuid4().hex+'.tmp');t.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf-8');t.replace(p)
def require_roi_power_vector(xp, values, label):
 try: arr=xp.asarray(values,dtype=xp.float64)
 except (TypeError,ValueError) as exc: raise ValueError(f'{label}: expected five finite nonnegative ROI powers') from exc
 if arr.shape!=(5,) or not bool(xp.all(xp.isfinite(arr))) or bool(xp.any(arr<0)):
  raise ValueError(f'{label}: expected five finite nonnegative ROI powers')
 return arr
def case_cfg(cfg,case):
 c=copy.deepcopy(cfg);c['case']={**c['case'],**{k:v for k,v in case.items() if k in ('gap_um','beta_x_deg','beta_y_deg','film_nm')}};return c
def predecessor(root):
 root=Path(root).resolve();pr=root.parent/PREV_ROOT;po=pr/'runs'/PREV_RUN/'output'
 p1=po/'p1_control_report.json';p1c=po/'p1_continuation.json';p2=po/'p2_progress.json';p2c=po/'continuation.json'
 ident=J(pr/'receiver_package_identity.json');manifest=J(pr/'receiver_package_manifest.json')
 if ident.get('package_version')!=PREV or manifest.get('version')!=PREV or ident.get('task_id')!=TASK: raise RuntimeError('P1/P2 predecessor package identity mismatch')
 for rel,r in manifest['files'].items():
  f=pr/rel
  if not f.is_file() or f.stat().st_size!=r['size_bytes'] or sha(f)!=r['sha256']: raise RuntimeError('predecessor package mismatch: '+rel)
 a,b,c,d=map(J,(p1,p1c,p2,p2c))
 if a.get('status')!='passed' or a.get('all_gates_passed') is not True or b.get('status')!='complete' or b.get('return_code')!=0 or b.get('report_sha256')!=sha(p1): raise RuntimeError('P1 predecessor did not pass')
 if d.get('status')!='P2_anchors_complete' or len(c.get('completed_case_nodes',[]))!=39: raise RuntimeError('P2 predecessor incomplete')
 expected={'p1_report_sha256':sha(p1),'package_identity_sha256':sha(pr/'receiver_package_identity.json'),'package_manifest_sha256':sha(pr/'receiver_package_manifest.json'),'checksum_list_sha256':sha(pr/'receiver_package.sha256'),'native_manifest_sha256':sha(root/'data/native_input_manifest.json'),'model_config_sha256':sha(root/'code/config.json'),'receiver_config_sha256':sha(root/'receiver_config.json')}
 for k,v in expected.items():
  if c.get(k)!=v: raise RuntimeError('P2 predecessor input identity mismatch: '+k)
 nodes=po/'p2_nodes';n=0
 for mf in nodes.rglob('*.json'):
  m=J(mf);f=mf.with_suffix('.npz')
  if not f.is_file() or m.get('array_sha256')!=sha(f) or any(m.get(k)!=v for k,v in expected.items()): raise RuntimeError('P2 node identity or SHA mismatch: '+str(mf))
  with np.load(f,allow_pickle=False) as z:
   if any(k not in z.files or z[k].shape!=(5,) or not np.isfinite(z[k]).all() for k in ('sample_raw','reference_raw','ratio_raw','pupil_loss')): raise RuntimeError('P2 node array invalid')
  n+=1
 if n!=39: raise RuntimeError('Expected exactly 39 P2 node records')
 return {'predecessor_version':PREV,'predecessor_output':str(po),'p1_report_sha256':expected['p1_report_sha256'],'p2_progress_sha256':sha(p2),'p2_continuation_sha256':sha(p2c),'p2_node_count':n}
def lagrange(x,w):
 out=np.ones(len(x))
 for i in range(len(x)):
  for j in range(len(x)):
   if i!=j:out[i]*=(w-x[j])/(x[i]-x[j])
 return out
def local4(x,w):
 i=int(np.searchsorted(x,w));lo=max(0,min(len(x)-4,i-2));return np.arange(lo,lo+4)
def interp(v,a):return np.tensordot(np.asarray(a,dtype=np.float64),np.asarray(v,dtype=np.float64),axes=(0,0)).tolist()
class Native:
 def __init__(self,xp,m):
  self.xp=xp;self.manifest=m;self.path=Path(m['remote_readonly_path']);check_native_all(m)
  self.rec=sorted((r for r in m['records'] if float(r['wavelength_nm']) not in HOLDOUTS),key=lambda r:float(r['wavelength_nm']))
  self.w=np.asarray([float(r['wavelength_nm']) for r in self.rec])
  if self.w[0]>199 or self.w[-1]<601:raise RuntimeError('native support does not bracket detector band')
  env=[];meta=[]
  for r in self.rec:
   d=J(self.path/r['metadata'])
   with np.load(self.path/r['file'],allow_pickle=False) as z:e=z['envelope'].copy()
   if e.shape!=(2,2,512,512) or e.dtype!=np.complex128 or not np.isfinite(e).all():raise ValueError('native envelope contract failed')
   env.append(e);meta.append(d)
  self.env=xp.asarray(np.stack(env),dtype=xp.complex128);self.meta=meta
 def at(self,w):
  ix=local4(self.w,w);xx=self.w[ix];ww=lagrange(xx,w);xp=self.xp
  e=xp.zeros_like(self.env[0])
  for j,k in enumerate(ix):e+=float(ww[j])*self.env[int(k)]
  if not bool(xp.all(xp.isfinite(e))):raise ValueError('interpolated envelope nonfinite')
  ms=[self.meta[int(k)] for k in ix];o=copy.deepcopy(ms[1]);o['wavelength_nm']=float(w);o['carrier']=interp([m['carrier'] for m in ms],ww)
  rows=[];rs=[{v['id']:v for v in m['source_tables']['5']} for m in ms]
  for r in ms[1]['source_tables']['5']:
   z=copy.deepcopy(r)
   for key in ('xy_mm','weight','shift_m','carrier','mix_real','mix_imag'):z[key]=interp([q[z['id']][key] for q in rs],ww)
   rows.append(z)
  o['source_tables']={'5':rows};return e,o,{'support_wavelength_nm':xx.tolist(),'weights':ww.tolist()}
 def exact(self,w):
  r=next((r for r in self.manifest['records'] if float(r['wavelength_nm'])==float(w)),None)
  if r is None:raise KeyError('exact holdout missing')
  with np.load(self.path/r['file'],allow_pickle=False) as z:e=z['envelope'].copy()
  return self.xp.asarray(e,dtype=self.xp.complex128),J(self.path/r['metadata']),r

def modes(xp,eq,tr,env,meta,cfg):
 w=float(meta['wavelength_nm']);base=base_cavity(eq,xp,w,meta['carrier'],cfg);fft=xp.fft.fft2(xp.asarray(env,dtype=xp.complex128));out=[]
 for pt in meta['source_tables']['5']:
  for pol,pw in enumerate(POL_PROB):
   field=source_field(xp,base,fft,pt,pol);c=mode_cavity(base,xp,pt['carrier'],field)
   out.append((c.paths(returns=12),c,field,float(pt['weight']*pw)))
 return base,out
def wave_gram(xp,eq,tr,disk,env,meta,cfg,case):
 cconfig=case_cfg(cfg,case);base,rows=modes(xp,eq,tr,env,meta,cconfig);w=float(meta['wavelength_nm'])
 mats=channel_matrices(xp,w,case,cfg['receiver']);G=xp.zeros((5,13,13),dtype=xp.complex128);ref=xp.zeros(5,dtype=xp.float64)
 for paths,c,field,weight in rows:
  gm=receiver_path_gram_polar(xp,tr,disk,c,paths,w,ROI_CENTERS,settings=cfg['receiver'],spatial=cfg['spatial'],channel_jones=mats,
   pupil_diameter_m=case.get('pupil_diameter_m'),fiber_diameter_m=case.get('fiber_diameter_m'),image_offset_xy_m=case.get('offset_xy_m',[0.,0.]),defocus_image_m=case.get('defocus_m',0.),n_phase=float(c.nr))
  delta=xp.exp(1j*xp.arange(13,dtype=xp.float64)*(c.phi-base.phi));G+=weight*gm*delta[None,:,None]*delta.conj()[None,None,:]
  ref+=weight*receiver_power_polar(xp,tr,disk,c,field,w,ROI_CENTERS,settings=cfg['receiver'],spatial=cfg['spatial'],channel_jones=mats,
   pupil_diameter_m=case.get('pupil_diameter_m'),fiber_diameter_m=case.get('fiber_diameter_m'),image_offset_xy_m=case.get('offset_xy_m',[0.,0.]),defocus_image_m=case.get('defocus_m',0.),n_phase=float(c.nr))
 v=xp.exp(1j*xp.arange(13,dtype=xp.float64)*base.phi);S=xp.real(xp.einsum('i,rij,j->r',v,G,v.conj()))
 if not bool(xp.all(xp.isfinite(S))) or not bool(xp.all(xp.isfinite(ref))) or bool(xp.any(S<0)) or bool(xp.any(ref<=0)):raise ValueError('invalid wave gram or reference')
 return xp.asnumpy(G),xp.asnumpy(ref),float(base.phi),xp.asnumpy(S)
def calibration(root,out,manifest,cfg,pred,soft,started):
 xp,eq,tr,_,_,_,_,device=initialize();rr=out/'p2_calibration';done=[];pf=rr/'continuation.json';bind={**binding_hashes(root),**pred}
 if pf.exists():
  old=J(pf)
  if old.get('task_id')!=TASK or any(old.get(k)!=v for k,v in bind.items()):raise RuntimeError('calibration continuation mismatch')
  done=old.get('completed',[])
 cases=case_definitions();maps=rr/'maps';
 for w in (200.,400.,600.):
  _,meta,host,dx=load_native(root,manifest,w);base=base_cavity(eq,xp,w,meta['carrier'],cfg);ctx={'x':base.x,'y':base.y,'side':float(base.side),'dx':float(base.dx),'k':float(base.k),'nr':float(base.nr)}
  x=(xp.arange(512,dtype=xp.float64)-256)*dx;xx,yy=xp.meshgrid(x,x);m=-float(cfg['receiver']['f3_m'])/float(cfg['receiver']['f2_m']);dxi=abs(m)*dx
  ximg=xp.asnumpy(m*xx);yimg=xp.asnumpy(m*yy)
  for case in cases:
   key=f'{w:.3f}:{case["id"]}';fn=maps/f'w{w:06.3f}'/f'{case["id"]}.npz';mf=fn.with_suffix('.json')
   if key in done:
    if not fn.is_file() or not mf.is_file() or J(mf).get('array_sha256')!=sha(fn):raise RuntimeError('invalid calibration cache '+key)
    continue
   if time.monotonic()-started>=soft:
    atomic(pf,{'task_id':TASK,'version':VERSION,'stage':'calibration','status':'paused_soft_budget','completed':done,**bind});return 75
   mats=channel_matrices(xp,w,case,cfg['receiver']);response=xp.zeros((5,5),dtype=xp.float64);pins=np.zeros(5);pupils=np.zeros(5);metric=[]
   for si,center in enumerate(ROI_CENTERS):
    pin=pp=0.;ps=xp.zeros(5,dtype=xp.float64);mapsum=xp.zeros((5,512,512),dtype=xp.float64)
    for pol in (0,1):
     field=xp.zeros((2,512,512),dtype=xp.complex128);ix=int(round(float(center[0])/dx+256));iy=int(round(float(center[1])/dx+256))
     if not(0<=ix<512 and 0<=iy<512):raise ValueError('calibration source out of field')
     field[pol,iy,ix]=1/dx
     fft=receiver_power(xp,field,w,dx,ROI_CENTERS,channel_jones=mats,settings=cfg['receiver'],return_maps=True,
       pupil_diameter_m=case.get('pupil_diameter_m'),fiber_diameter_m=case.get('fiber_diameter_m'),image_offset_xy_m=case.get('offset_xy_m',[0.,0.]),defocus_image_m=case.get('defocus_m',0.),n_phase=float(base.nr))
     polar=receiver_power_polar(xp,tr,eq.disk,ctx,field,w,ROI_CENTERS,settings=cfg['receiver'],spatial=cfg['spatial'],channel_jones=mats,
       pupil_diameter_m=case.get('pupil_diameter_m'),fiber_diameter_m=case.get('fiber_diameter_m'),image_offset_xy_m=case.get('offset_xy_m',[0.,0.]),defocus_image_m=case.get('defocus_m',0.),n_phase=float(base.nr))
     pin+=.5*float(fft['input_power']);pp+=.5*float(fft['pupil_power']);ps+=.5*polar;mapsum+=.5*fft['flux_maps']
    response[:,si]=ps/pin;pins[si]=pin;pupils[si]=pp
    mc=xp.asnumpy(mapsum);expected=m*np.asarray(center)+np.asarray(case.get('offset_xy_m',[0.,0.]));row=[]
    for ch in range(5):
     flux=np.asarray(mc[ch]);pos=np.maximum(flux,0.);total=float(pos.sum())
     if total<=0:raise ValueError('calibration map empty')
     cx=float((pos*ximg).sum()/total);cy=float((pos*yimg).sum()/total)
     sx=float(np.sqrt((pos*(ximg-cx)**2).sum()/total));sy=float(np.sqrt((pos*(yimg-cy)**2).sum()/total))
     radius=float(case.get('fiber_diameter_m',cfg['receiver'].get('fiber_core_diameter_m',50e-6)))/2
     outside=((ximg-expected[0])**2+(yimg-expected[1])**2)>radius**2
     vals=np.sort(pos.ravel())[::-1];csum=np.cumsum(vals);n90=int(np.searchsorted(csum,.9*csum[-1])+1)
     row.append({'channel':ch,'centroid_image_m':[cx,cy],'expected_center_image_m':expected.tolist(),'centroid_error_m':[cx-expected[0],cy-expected[1]],
       'rms_sigma_image_m':[sx,sy],'outside_core_positive_flux_fraction':float(pos[outside].sum()/total),'positive_flux_area_90_m2':n90*dxi*dxi,'negative_pixel_count':int(np.count_nonzero(flux<0))})
    metric.append(row)
   data={'task_id':TASK,'case':case,'wavelength_nm':w,'source_positions':ROI_CENTERS.tolist(),'response_matrix_relative_to_input':xp.asnumpy(response).tolist(),
     'input_power_by_source':pins.tolist(),'pupil_power_by_source':pupils.tolist(),'spatial_map_metrics':metric,
     'method':'point-source calibration; 5x5 polar receiver matrix; raster maps reported separately as centroid/leakage diagnostics'}
   fn.parent.mkdir(parents=True,exist_ok=True);tmp=fn.with_name(fn.stem+'.'+uuid.uuid4().hex+'.partial.npz');np.savez_compressed(tmp,response=xp.asnumpy(response),input_power=pins,pupil_power=pupils);tmp.replace(fn)
   atomic(mf,{**data,'array_sha256':sha(fn),**bind});done.append(key);atomic(pf,{'task_id':TASK,'version':VERSION,'stage':'calibration','status':'running','completed':done,'device':device,**bind})
   print(json.dumps({'stage':'calibration_case_complete','node':key,'elapsed_seconds':time.monotonic()-started}),flush=True)
 summary=select_cases(rr,cases);atomic(rr/'selection.json',{**summary,**bind});atomic(pf,{'task_id':TASK,'version':VERSION,'stage':'calibration','status':'complete','completed':done,'selection_sha256':sha(rr/'selection.json'),'device':device,**bind});return 0

def flatten_spatial_metrics(spatial_map_metrics):
 if len(spatial_map_metrics)!=5 or any(len(source_rows)!=5 for source_rows in spatial_map_metrics):
  raise ValueError('spatial_map_metrics must contain 5 source positions by 5 receiver channels')
 entries=[entry for source_rows in spatial_map_metrics for entry in source_rows]
 centroid=np.asarray([entry['centroid_error_m'] for entry in entries],dtype=np.float64).reshape(25,2)
 leakage=np.asarray([entry['outside_core_positive_flux_fraction'] for entry in entries],dtype=np.float64).reshape(25)
 if not np.isfinite(centroid).all() or not np.isfinite(leakage).all():
  raise ValueError('spatial_map_metrics contains nonfinite values')
 return centroid,leakage

def select_cases(rr,cases):
 rows=[]
 for c in cases:
  rec=[]
  for w in (200.,400.,600.):
   d=J(rr/'maps'/f'w{w:06.3f}'/f'{c["id"]}.json');m=np.asarray(d['response_matrix_relative_to_input']);off=m.copy();np.fill_diagonal(off,0)
   cent,leak=flatten_spatial_metrics(d['spatial_map_metrics'])
   na=min(float(c.get('pupil_diameter_m',5.08e-3))/(2*.2032),.25*.05)
   rec.append({'wave_nm':w,'mean_diagonal_throughput':float(np.diag(m).mean()),'cross_talk_fraction':float(off.sum()/max(m.sum(),1e-300)),
    'max_offdiagonal_over_input':float(off.max()),'mean_outside_core_fraction':float(leak.mean()),'max_centroid_error_um':float(np.linalg.norm(cent,axis=1).max()*1e6),
    'effective_pupil_na_object':na,'na_mismatch_from_0p0125':abs(na-.0125),'total_channel_throughput':float(m.sum())})
  rows.append({'case_id':c['id'],'kind':c['kind'],'wavelength_metrics':rec})
 A=[r for r in rows if r['kind']=='A'];B=[r for r in rows if r['kind'] in ('B0','B1')]
 def scoreA(r):
  q=r['wavelength_metrics'];return(max(x['na_mismatch_from_0p0125'] for x in q),-np.mean([x['mean_diagonal_throughput']-x['cross_talk_fraction'] for x in q]),np.mean([x['max_centroid_error_um']+100*x['mean_outside_core_fraction'] for x in q]),r['case_id'])
 def scoreB(r):
  q=r['wavelength_metrics'];return(-np.mean([x['mean_diagonal_throughput']-x['cross_talk_fraction'] for x in q]),np.mean([x['max_centroid_error_um']+100*x['mean_outside_core_fraction'] for x in q]),r['case_id'])
 bad=[x for x in A if x['case_id'] in ('A_D47','A_D53','A_Xm','A_Xp','A_Ym','A_Yp')]
 def badscore(r):
  dc=dl=0.
  for w in (200.,400.,600.):
   a=J(rr/'maps'/f'w{w:06.3f}'/'A00.json')['spatial_map_metrics'];b=J(rr/'maps'/f'w{w:06.3f}'/f'{r["case_id"]}.json')['spatial_map_metrics']
   ca,la=flatten_spatial_metrics(a);cb,lb=flatten_spatial_metrics(b)
   dc=max(dc,float(np.linalg.norm(cb-ca,axis=1).max()*1e6));dl=max(dl,float(np.abs(lb-la).max()))
  return dc+100*dl
 aa=sorted(A,key=scoreA)[0];bb=sorted(B,key=scoreB)[0];ab=sorted(bad,key=lambda r:(badscore(r),r['case_id']),reverse=True)[0]
 return {'task_id':TASK,'method':'calibration-only frozen ranking before truth scoring; not hardware qualification','A_star':aa['case_id'],'B_star':bb['case_id'],'A_bad':ab['case_id'],
  'A_star_rule':'minimum NA mismatch, then maximum mean(diagonal throughput minus crosstalk), then lowest centroid/leakage metric',
  'B_star_rule':'maximum mean(diagonal throughput minus crosstalk), then lowest centroid/leakage metric',
  'A_bad_rule':'among A_D47/A_D53/A_Xm/A_Xp/A_Ym/A_Yp, maximum centroid-shift change in micrometres plus 100x change in outside-core positive-flux fraction across all 25 source-channel responses',
  'A_bad_scores':{x['case_id']:badscore(x) for x in bad},'ranked_A':sorted(A,key=scoreA),'ranked_B':sorted(B,key=scoreB)}
def cached(node,w,signature,imports=None,expected=None,case_id=None):
 fn=node/f'node_{w:09.3f}.npz';mf=fn.with_suffix('.json')
 if fn.exists() or mf.exists():
  if not fn.is_file() or not mf.is_file():raise RuntimeError('partial spectral node exists; preserve '+str(fn))
  m=J(mf)
  if m.get('array_sha256')!=sha(fn) or m.get('signature')!=signature:raise RuntimeError('spectral cache binding mismatch')
 elif imports and f'{w:.3f}' in imports:
  entry=imports[f'{w:.3f}'];fn=Path(entry['source_npz']);mf=Path(entry['source_json'])
  if not fn.is_file() or not mf.is_file() or sha(fn)!=entry['source_npz_sha256'] or sha(mf)!=entry['source_json_sha256']:
   raise RuntimeError('read-only imported spectral cache changed after indexing')
  m=J(mf)
  if m.get('signature')!=entry['source_signature'] or m.get('array_sha256')!=entry['source_npz_sha256']:
   raise RuntimeError('imported historical node identity mismatch')
  if expected:
   for key,value in expected.items():
    if key not in ('version','cache_import_index_sha256') and m.get(key)!=value:raise RuntimeError('imported cache physics/input binding mismatch: '+key)
 else:return None
 if case_id is not None and (m.get('case_id')!=case_id or float(m.get('wavelength_nm',float('nan'))) != float(w)):
  raise RuntimeError('cached spectral node case/wavelength binding mismatch')
 with np.load(fn,allow_pickle=False) as z:
  if not all(k in z.files for k in ('gram','reference','base_phi','wavelength_nm')):raise RuntimeError('cached spectral node missing required arrays')
  G=z['gram'].copy();r=z['reference'].copy();phi_array=np.asarray(z['base_phi']);node_wave=np.asarray(z['wavelength_nm'])
 if G.shape!=(5,13,13) or G.dtype!=np.complex128 or r.shape!=(5,) or phi_array.shape!=() or node_wave.shape!=() or not np.isfinite(G).all() or not np.isfinite(r).all() or not np.isfinite(phi_array).all() or not np.isfinite(node_wave).all() or float(node_wave)!=float(w):raise RuntimeError('cached spectral node invalid')
 phi=float(phi_array)
 return G,r,phi
def exact_wave(xp,eq,tr,disk,native,w,case,cfg):
 env,meta,record=native.exact(w);G,r,phi,s=wave_gram(xp,eq,tr,disk,env,meta,cfg,case);return G,r,phi,s,record
def spectrum_gap_m(cfg):
 gap=float(cfg['case']['gap_um'])
 if not math.isfinite(gap) or gap<=0:raise ValueError('invalid generated sample gap')
 return gap*1e-6
def run_spectrum(root,out,manifest,cfg,caseid,pred,soft,started):
 xp,eq,tr,_,_,_,_,device=initialize();native=Native(xp,manifest)
 selpath=out/'p2_calibration'/'selection.json'
 if not selpath.is_file():raise RuntimeError('P2 calibration selection missing')
 selection=J(selpath);selected={selection['A_star'],selection['B_star'],selection['A_bad']}
 if caseid not in selected:raise ValueError('case was not calibration-selected')
 case=next(x for x in case_definitions() if x['id']==caseid);cr=out/'spectra'/caseid;nodes=cr/'nodes';nodes.mkdir(parents=True,exist_ok=True)
 import_file=out/'accel_cache_import_index.json';import_doc=J(import_file) if import_file.is_file() else None
 imports={}
 if import_doc:
  if import_doc.get('task_id')!=TASK or import_doc.get('new_package_version')!=VERSION or import_doc.get('selection_sha256')!=sha(selpath):raise RuntimeError('cache import index identity mismatch')
  legacy_root=Path(import_doc['source_output']).parents[2]
  if sha(legacy_root/'receiver_package_manifest.json')!=import_doc.get('source_package_manifest_sha256') or sha(legacy_root/'receiver_package_identity.json')!=import_doc.get('source_package_identity_sha256'):
   raise RuntimeError('historical package identity changed after cache indexing')
  for case_record in import_doc.get('source_continuations',{}).values():
   if sha(case_record['path'])!=case_record['sha256']:raise RuntimeError('historical continuation changed after cache indexing')
  if sha(Path(import_doc['source_output'])/'p2_calibration'/'selection.json')!=import_doc.get('source_selection_sha256'):
   raise RuntimeError('historical selection changed after cache indexing')
  imports=import_doc.get('cases',{}).get(caseid,{})
 sig={'task_id':TASK,'version':VERSION,'case':case,'native_manifest_sha256':sha(root/'data/native_input_manifest.json'),'receiver_config_sha256':sha(root/'receiver_config.json'),
  'model_config_sha256':sha(root/'code/config.json'),'selection_sha256':sha(selpath),'p1_report_sha256':pred['p1_report_sha256'],'p2_continuation_sha256':pred['p2_continuation_sha256'],
  'cache_import_index_sha256':sha(import_file) if import_doc else None}
 signature=hashlib.sha256(json.dumps(sig,sort_keys=True).encode()).hexdigest(); knots=np.arange(199.,601.,.625);pf=cr/'continuation.json';done=[]
 if pf.exists():
  old=J(pf)
  if old.get('signature')!=signature:raise RuntimeError('spectrum continuation mismatch')
  done=list(old.get('completed_knots_nm',[]))
 else:done=[float(k) for k in imports if float(k) in set(map(float,knots))]
 Gs=[];rs=[];phis=[]
 for i,w in enumerate(knots):
  if float(w) in done:
   result=cached(nodes,float(w),signature,imports=imports,expected=sig,case_id=caseid)
   if result is None:raise RuntimeError('continuation lists missing knot')
   G,r,phi=result
  else:
   if time.monotonic()-started>=soft:
    atomic(pf,{'task_id':TASK,'version':VERSION,'case_id':caseid,'stage':'P3','status':'paused_soft_budget','completed_knots_nm':done,'total_knots':len(knots),'signature':signature,**sig});return 75
   env,meta,interp=native.at(float(w));G,r,phi,s=wave_gram(xp,eq,tr,eq.disk,env,meta,cfg,case)
   fn=nodes/f'node_{float(w):09.3f}.npz';mf=fn.with_suffix('.json');tmp=fn.with_name(fn.stem+'.'+uuid.uuid4().hex+'.partial.npz')
   np.savez_compressed(tmp,gram=G,reference=r,base_phi=np.asarray(phi),wavelength_nm=np.asarray(w));tmp.replace(fn)
   atomic(mf,{'signature':signature,'case_id':caseid,'wavelength_nm':float(w),'array_sha256':sha(fn),'interpolation':interp,**sig});done.append(float(w))
   atomic(pf,{'task_id':TASK,'version':VERSION,'case_id':caseid,'stage':'P3','status':'running','completed_knots_nm':done,'total_knots':len(knots),'signature':signature,**sig})
   if abs(w-round(w/5)*5)<1e-9:print(json.dumps({'stage':'P3_knot','case_id':caseid,'index':i+1,'total':len(knots),'wave_nm':float(w),'elapsed_seconds':time.monotonic()-started}),flush=True)
  Gs.append(np.asarray(G));rs.append(np.asarray(r));phis.append(float(phi))
  stop_file=out/'STOP_AFTER_NODE'
  if stop_file.is_file():
   stop_sha=sha(stop_file)
   atomic(pf,{'task_id':TASK,'version':VERSION,'case_id':caseid,'stage':'P3','status':'stopped_at_node_boundary','completed_knots_nm':done,'total_knots':len(knots),'signature':signature,'stopped_at_wavelength_nm':float(w),'stop_request_sha256':stop_sha,**sig})
   consumed=out/f'STOP_AFTER_NODE.consumed.{int(time.time())}'
   stop_file.rename(consumed)
   return 76
 Gs=np.asarray(Gs);rs=np.asarray(rs);phis=np.asarray(phis);sg=CubicSpline(knots,Gs,axis=0);sr=CubicSpline(knots,rs,axis=0)
 sp=[]
 for w in sorted(HOLDOUTS):
  G,r,phi,s,rec=exact_wave(xp,eq,tr,eq.disk,native,w,case,cfg);gi=sg(w);ri=sr(w);v=np.exp(1j*np.arange(13)*phi);actual=np.asarray(s)/np.asarray(r);predicted=np.real(np.einsum('i,rij,j->r',v,gi,v.conj()))/ri;d=np.abs(actual-predicted)
  row={'wavelength_nm':w,'per_roi_abs_R':d.tolist(),'max_abs_R':float(d.max()),'native_field_sha256':rec['sha256']};sp.append(row);print(json.dumps({'stage':'P3_holdout','case_id':caseid,'wave_nm':w,'max_abs_R':float(d.max())}),flush=True)
 maxhold=max(x['max_abs_R'] for x in sp);det=Detector(xp,root/'data');wi=xp.asnumpy(det.internal);raws=np.empty((5,len(wi)));rawr=np.empty_like(raws)

 # Evaluate the carrier phase analytically at every detector-internal wavelength;
 # only the smooth receiver Gram/reference terms are interpolated on 0.625 nm knots.
 carrier=np.asarray([m['carrier'] for m in native.meta],dtype=np.float64)
 hi=np.searchsorted(native.w,wi);lo=np.clip(hi-2,0,len(native.w)-4);ix=lo[:,None]+np.arange(4)[None,:]
 xx=native.w[ix];ww=np.ones_like(xx)
 for a in range(4):
  for b in range(4):
   if a!=b:ww[:,a]*=(wi-xx[:,b])/(xx[:,a]-xx[:,b])
 cxy=np.sum(ww[:,:,None]*carrier[ix],axis=1)
 if not np.isfinite(cxy).all() or np.any(np.sum(cxy*cxy,axis=1)>=1):raise ValueError('interpolated central carrier invalid')
 gap=spectrum_gap_m(cfg);k0=2*np.pi/(wi*1e-9);phii=2*gap*k0*np.sqrt(1-np.sum(cxy*cxy,axis=1))
 gi=sg(wi);ri=sr(wi);v=np.exp(1j*np.arange(13)[None,:]*phii[:,None])
 raws=np.real(np.einsum('ni,nrij,nj->nr',v,gi,v.conj(),optimize=True)).T
 rawr=np.asarray(ri.T,dtype=np.float64)
 if not np.isfinite(raws).all() or not np.isfinite(rawr).all() or np.any(raws< -1e-12) or np.any(rawr<=0):raise ValueError('invalid interpolated raw spectral powers')
 raws=np.maximum(raws,0.)
 sample_det=xp.asnumpy(det.apply(xp.asarray(raws,dtype=xp.float64)))
 reference_det=xp.asnumpy(det.apply(xp.asarray(rawr,dtype=xp.float64)))
 ratio=sample_det/reference_det
 if ratio.shape!=(5,20001) or not np.isfinite(ratio).all():raise ValueError('full spectrum shape/finite gate failed')
 fn=cr/'full_spectrum.npz';tmp=cr/('full_spectrum.'+uuid.uuid4().hex+'.partial.npz')
 np.savez_compressed(tmp,wavelength_nm=xp.asnumpy(det.axis),spectra=ratio,sample_detector=sample_det,reference_detector=reference_det,
  sample_raw=raws,reference_raw=rawr,internal_wavelength_nm=wi,holdout_max_abs_R=np.asarray(maxhold),holdout_wavelength_nm=np.asarray([x['wavelength_nm'] for x in sp]))
 tmp.replace(fn)
 report={'task_id':TASK,'version':VERSION,'case_id':caseid,'stage':'P3','status':'complete' if maxhold<=2e-5 else 'complete_holdout_gate_failed',
  'wavelength_nm':[200.,600.],'output_points_per_roi':20001,'roi_count':5,'internal_points':int(len(wi)),'native_input_support_count':int(len(native.w)),
  'gram_knots_nm':knots.tolist(),'holdout_gate_abs_R':2e-5,'holdout_max_abs_R':float(maxhold),'holdouts':sp,
  'sample_reference_detector_applied_separately':True,'normalization_order':'ratio after frozen detector on sample and reference separately',
  'spectral_fullband_sha256':sha(fn),'selection_sha256':sha(selpath),'signature':signature,'imported_cache_node_count':len(imports),'imported_cache_source_version':import_doc.get('source_package_version') if import_doc else None,**sig,
  'interpolation_note':'Native complex envelopes and source metadata use local four-node wavelength Lagrange interpolation; receiver Gram/reference are cubic-spline interpolated on 0.625 nm knots; central cavity carrier phase is evaluated analytically at every instrument-internal wavelength. This is not a newly generated native field at every 0.002 nm.'}
 atomic(cr/'spectrum_report.json',report);atomic(pf,{'task_id':TASK,'version':VERSION,'case_id':caseid,'stage':'P3','status':report['status'],'completed_knots_nm':[float(x) for x in knots],'total_knots':len(knots),'signature':signature,'full_spectrum_sha256':sha(fn),'spectrum_report_sha256':sha(cr/'spectrum_report.json'),'imported_cache_node_count':len(imports),**sig})
 return 0

def compare_receiver_accel(root,manifest,cfg,block,pred,started):
 from receiver_fourf import receiver_path_gram_polar,channel_jones_are_common
 from receiver_eval import case_definitions,channel_matrices,coherent_return_field
 xp,eq,tr,_,_,_,_,device=initialize();native=Native(xp,manifest)
 specs=[]
 for caseid,waves in (('A_D47',(200.,400.,600.)),('B0',(400.,)),('A_Yp',(400.,)),('B1',(400.,))):
  points=native.meta[0]['source_tables']['5'];center=next(i for i,q in enumerate(points) if q['id']=='1_1');off=next(i for i,q in enumerate(points) if q['id']!='1_1')
  for w in waves:
   for source_index in (center,off):
    for pol in (0,1):specs.append((caseid,w,source_index,pol))
 results=[];max_rel=0.;max_closure=0.;peak_pool=0
 for caseid,w,source_index,pol in specs:
  _,meta,env,dx=load_native(root,manifest,w);case=next(q for q in case_definitions() if q['id']==caseid)
  ccfg=case_cfg(cfg,case);base,rows=modes(xp,eq,tr,xp.asarray(env,dtype=xp.complex128),meta,ccfg)
  source=meta['source_tables']['5'][source_index];paths,c,field,weight=rows[2*source_index+pol]
  mats=channel_matrices(xp,w,case,cfg['receiver'])
  kw=dict(settings=cfg['receiver'],spatial=cfg['spatial'],channel_jones=mats,pupil_diameter_m=case.get('pupil_diameter_m'),fiber_diameter_m=case.get('fiber_diameter_m'),image_offset_xy_m=case.get('offset_xy_m',[0.,0.]),defocus_image_m=case.get('defocus_m',0.),n_phase=float(c.nr))
  xp.cuda.runtime.deviceSynchronize();t0=time.perf_counter();g0=receiver_path_gram_polar(xp,tr,eq.disk,c,paths,w,ROI_CENTERS,**kw,_force_general_transform=True);xp.cuda.runtime.deviceSynchronize();t_general=time.perf_counter()-t0
  t0=time.perf_counter();g1=receiver_path_gram_polar(xp,tr,eq.disk,c,paths,w,ROI_CENTERS,**kw);xp.cuda.runtime.deviceSynchronize();t_opt=time.perf_counter()-t0
  v=xp.exp(1j*xp.arange(13,dtype=xp.float64)*c.phi);rest0=xp.real(xp.einsum('i,rij,j->r',v,g0,v.conj()));rest1=xp.real(xp.einsum('i,rij,j->r',v,g1,v.conj()))
  context={'x':c.x,'y':c.y,'side':float(c.side),'dx':float(c.dx),'k':float(c.k),'nr':float(c.nr)}
  direct=require_roi_power_vector(xp,receiver_power_polar(xp,tr,eq.disk,context,coherent_return_field(xp,paths,c.phi),w,ROI_CENTERS,**kw),'direct sample')
  reference=require_roi_power_vector(xp,receiver_power_polar(xp,tr,eq.disk,context,c.incident,w,ROI_CENTERS,**kw),'direct reference')
  gabs=float(xp.max(xp.abs(g0-g1)));grel=gabs/max(float(xp.max(xp.abs(g0))),1e-300)
  e0=float(xp.max(xp.abs(rest0-direct)/xp.maximum(xp.abs(direct),1e-300)));e1=float(xp.max(xp.abs(rest1-direct)/xp.maximum(xp.abs(direct),1e-300)))
  max_rel=max(max_rel,grel);max_closure=max(max_closure,e0,e1)
  common=channel_jones_are_common(xp,mats);expected=caseid!='B1';pool=int(xp.get_default_memory_pool().total_bytes());peak_pool=max(peak_pool,pool)
  passed=bool(grel<=1e-10 and e0<=1e-10 and e1<=1e-10 and common==expected)
  results.append({'case_id':caseid,'wave_nm':w,'source_id':source['id'],'polarization':pol,'same_jones_all_channels':common,'expected_common':expected,'general_transform_rows':260,'optimized_transform_rows':52 if common else 260,'gram_max_abs_delta':gabs,'gram_max_rel_delta':grel,'direct_gram_closure_general':e0,'direct_gram_closure_optimized':e1,'reference_power_by_roi':xp.asnumpy(reference).tolist(),'general_transform_seconds':t_general,'optimized_transform_seconds':t_opt,'time_ratio_general_over_optimized':t_general/max(t_opt,1e-300),'passed':passed})
 # Recompute one complete historical node; source artifacts remain read-only.
 oldroot=root.parent/'receiver_roi_integration_20261027_v4r17';oldout=oldroot/'runs/run_20261027_01/output';w=256.5;caseid='A_D47'
 old_identity=J(oldroot/'receiver_package_identity.json');old_manifest=J(oldroot/'receiver_package_manifest.json')
 if old_identity.get('package_version')!='v4r17' or old_identity.get('task_id')!=TASK or old_manifest.get('version')!='v4r17':raise RuntimeError('historical cache source identity mismatch')
 for rel,rec in old_manifest['files'].items():
  oldfile=oldroot/rel
  if not oldfile.is_file() or oldfile.stat().st_size!=rec['size_bytes'] or sha(oldfile)!=rec['sha256']:raise RuntimeError('historical source package hash mismatch: '+rel)
 oldnode=oldout/'spectra'/caseid/'nodes'/f'node_{w:09.3f}.npz';oldmeta=J(oldnode.with_suffix('.json'));oldcont=J(oldout/'spectra'/caseid/'continuation.json')
 if float(w) not in oldcont.get('completed_knots_nm',[]) or oldmeta.get('case_id')!=caseid or float(oldmeta.get('wavelength_nm'))!=w or oldmeta.get('array_sha256')!=sha(oldnode) or oldmeta.get('signature')!=oldcont.get('signature'):raise RuntimeError('historical cache node is not a committed matching node')
 with np.load(oldnode,allow_pickle=False) as z:oldG=z['gram'].copy();oldr=z['reference'].copy();oldphi=float(z['base_phi'])
 env,meta,_=native.at(w);case=next(q for q in case_definitions() if q['id']==caseid);ccfg=case_cfg(cfg,case);base,rows=modes(xp,eq,tr,xp.asarray(env,dtype=xp.complex128),meta,ccfg);mats=channel_matrices(xp,w,case,cfg['receiver']);newG=xp.zeros((5,13,13),dtype=xp.complex128);newr=xp.zeros(5,dtype=xp.float64)
 for paths,c,field,weight in rows:
  gm=receiver_path_gram_polar(xp,tr,eq.disk,c,paths,w,ROI_CENTERS,settings=cfg['receiver'],spatial=cfg['spatial'],channel_jones=mats,pupil_diameter_m=case.get('pupil_diameter_m'),fiber_diameter_m=case.get('fiber_diameter_m'),image_offset_xy_m=case.get('offset_xy_m',[0.,0.]),defocus_image_m=case.get('defocus_m',0.),n_phase=float(c.nr))
  delta=xp.exp(1j*xp.arange(13,dtype=xp.float64)*(c.phi-base.phi));newG+=weight*gm*delta[None,:,None]*delta.conj()[None,None,:]
  newr+=weight*require_roi_power_vector(xp,receiver_power_polar(xp,tr,eq.disk,{'x':c.x,'y':c.y,'side':float(c.side),'dx':float(c.dx),'k':float(c.k),'nr':float(c.nr)},field,w,ROI_CENTERS,settings=cfg['receiver'],spatial=cfg['spatial'],channel_jones=mats,pupil_diameter_m=case.get('pupil_diameter_m'),fiber_diameter_m=case.get('fiber_diameter_m'),image_offset_xy_m=case.get('offset_xy_m',[0.,0.]),defocus_image_m=case.get('defocus_m',0.),n_phase=float(c.nr)),'historical-node reference')
 newG=xp.asnumpy(newG);newr=xp.asnumpy(newr);cache_delta=float(np.max(np.abs(newG-oldG)));cache_rel=cache_delta/max(float(np.max(np.abs(oldG))),1e-300);ref_rel=float(np.max(np.abs(newr-oldr)/np.maximum(np.abs(oldr),1e-300)));phi_delta=abs(float(base.phi)-oldphi)
 cache_check={'source_version':'v4r17','source_npz_sha256':sha(oldnode),'source_json_sha256':sha(oldnode.with_suffix('.json')),'old_signature':oldmeta['signature'],'new_optimized_gram_max_abs_delta':cache_delta,'new_optimized_gram_max_rel_delta':cache_rel,'reference_max_rel_delta':ref_rel,'base_phase_abs_delta_rad':phi_delta,'passed':bool(cache_rel<=1e-10 and ref_rel<=1e-10 and phi_delta<=1e-12)}
 report={'task_id':TASK,'version':VERSION,'stage':'receiver_acceleration_compare','device':device,'case_modes':results,'max_mode_gram_relative_delta':max_rel,'max_mode_direct_closure_relative_error':max_closure,'gpu_memory_pool_peak_total_bytes':peak_pool,'historical_cache_check':cache_check,'gate':{'gram_equivalence_relative':1e-10,'direct_gram_closure_relative':1e-10,'reference_relative':1e-10,'phase_absolute_rad':1e-12},'all_passed':all(x['passed'] for x in results) and cache_check['passed'],'elapsed_seconds':time.monotonic()-started,**pred}
 atomic(Path(block)/'receiver_accel_compare.json',report)
 if not report['all_passed']:raise RuntimeError('receiver acceleration or historical cache equivalence gate failed')
 return 0

def smoke(root,manifest,cfg,block,pred):
 xp,eq,tr,_,_,_,_,device=initialize();w=400.;case=next(x for x in case_definitions() if x['id']=='A00')
 _,meta,env,dx=load_native(root,manifest,w);base,rows=modes(xp,eq,tr,xp.asarray(env,dtype=xp.complex128),meta,cfg);paths,c,field,weight=rows[0]
 mats=channel_matrices(xp,w,case,cfg['receiver']);kw=dict(settings=cfg['receiver'],spatial=cfg['spatial'],channel_jones=mats,pupil_diameter_m=case['pupil_diameter_m'],fiber_diameter_m=case['fiber_diameter_m'],image_offset_xy_m=case['offset_xy_m'],defocus_image_m=case['defocus_m'],n_phase=float(c.nr))
 g=receiver_path_gram_polar(xp,tr,eq.disk,c,paths,w,ROI_CENTERS,**kw);v=xp.exp(1j*xp.arange(13,dtype=xp.float64)*c.phi);from receiver_eval import coherent_return_field
 direct=receiver_power_polar(xp,tr,eq.disk,{'x':c.x,'y':c.y,'side':float(c.side),'dx':float(c.dx),'k':float(c.k),'nr':float(c.nr)},coherent_return_field(xp,paths,c.phi),w,ROI_CENTERS,**kw)
 restored=xp.real(xp.einsum('i,rij,j->r',v,g,v.conj()));err=xp.abs(restored-direct)/xp.maximum(direct,1e-300);xp.cuda.runtime.deviceSynchronize()
 result={'task_id':TASK,'version':VERSION,'stage':'P1_additive_gram_smoke','case_id':'A00','wave_nm':w,'mode_source_pol':rows[0][3],'device':device,'gram_direct_relative_error_by_roi':xp.asnumpy(err).tolist(),'max_relative_error':float(xp.max(err)),'pass_threshold':1e-10,'passed':bool(xp.max(err)<=1e-10),**pred}
 atomic(block/'gram_smoke.json',result)
 if not result['passed']:raise RuntimeError('path Gram/direct receiver closure failed: '+json.dumps(result))
 return 0

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--run-dir',type=Path,required=True);ap.add_argument('--block-dir',type=Path,required=True)
 ap.add_argument('--stage',choices=['smoke','calibration','spectrum','compare'],required=True);ap.add_argument('--case-id');ap.add_argument('--soft-budget',type=float,default=3300.)
 a=ap.parse_args();root=a.root.resolve();out=a.run_dir.resolve();block=a.block_dir.resolve();started=time.monotonic()
 if a.soft_budget<=0 or a.soft_budget>3300:raise ValueError('soft budget must be in (0,3300] seconds')
 package=validate_package(root)
 ident=J(root/'receiver_package_identity.json')
 if ident.get('package_version')!=VERSION or package.get('version')!=VERSION:raise RuntimeError('current package identity/version mismatch')
 pred=predecessor(root);manifest=J(root/'data/native_input_manifest.json');cfg=J(root/'code/config.json')
 receiver_cfg=J(root/'receiver_config.json')
 cfg['receiver']=receiver_cfg['receiver'];cfg['roi_centers_object_m']=receiver_cfg['roi_centers_object_m'];cfg['roi_diameter_object_m']=receiver_cfg['roi_diameter_object_m']
 if a.stage=='smoke':return smoke(root,manifest,cfg,block,pred)
 if a.stage=='calibration':return calibration(root,out,manifest,cfg,pred,a.soft_budget,started)
 if a.stage=='compare':return compare_receiver_accel(root,manifest,cfg,block,pred,started)
 if not a.case_id:raise ValueError('--case-id is required for spectrum stage')
 return run_spectrum(root,out,manifest,cfg,a.case_id,pred,a.soft_budget,started)

if __name__=='__main__':raise SystemExit(main())
