"""One-wavelength resident GPU worker, adaptive 13-path/PEC checkpoints per mode."""
import argparse,json,hashlib,time,sys
from pathlib import Path
import numpy as host,cupy as cp,cufinufft
from scipy.interpolate import CubicSpline
from p0_operator_gpu_v2 import P0OperatorGPU
from fast_relay_operator_gpu_v4 import FastRelayGPU
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';sys.path.insert(0,str(B/'code'));sys.path.insert(0,str(B/'frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010'));from source_bridge import build_equations;from model import base_cavity,mode_cavity,source_field
p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--jones-run',required=True);p.add_argument('--run',required=True);p.add_argument('--modes',nargs='*');p.add_argument('--resume',action='store_true');a=p.parse_args();a.cpu_run=None;WORK_DIR=ROOT/'output'/a.run
if WORK_DIR.exists() and not a.resume:raise FileExistsError(WORK_DIR)
WORK_DIR.mkdir(parents=True,exist_ok=a.resume)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
mp=D/f'field_{a.wavelength:.6f}.json';meta=json.loads(mp.read_text());fp=D/meta['file'];fieldsha=sha(fp)
if fieldsha!=meta['sha256']:raise ValueError('frozen input hash mismatch')
cfgpath=B/'code/config.json';cfg=json.loads(cfgpath.read_text());jones=R/a.jones_run/'transfer.npz';local=Path(__file__).parent;inputs=[mp,fp,cfgpath,jones,Path(__file__),local/'p0_operator_gpu_v2.py',local/'fast_relay_operator_gpu_v4.py',local/'gpu_zoom_v1.py',B/'code/model.py',R/'return_geometry_03/geometry.json',R/'p0_support_scan_02/report.json',R/'unified_geometry_02/geometry.json',R/'folded_layout_02/layout.json',R/'folded_plate_mapping_02/mapping.json'];common={str(x):sha(x) for x in inputs}
with host.load(fp) as z:env=cp.asarray(z['envelope'])
eq=build_equations(cp,cufinufft,True);base=base_cavity(eq,cp,a.wavelength,meta['carrier'],cfg);envfft=cp.fft.fft2(env);P0=P0OperatorGPU(meta);relay=FastRelayGPU(meta,jones);k=relay.k
points=meta['source_tables']['5'];allowed=set(a.modes) if a.modes else None
if allowed is not None and not allowed.issubset({x['id'] for x in points}):raise ValueError('unknown mode')
def gram(A,B):return cp.stack([cp.einsum('icp,jcp->ij',A[:,:,mask],B[:,:,mask].conj())*relay.factor for mask in relay.masks])
def full(G,U):return cp.einsum('ia,rab,jb->rij',U,G,U.conj())
def sample(G,v):return cp.einsum('i,rij,j->r',v,G,v.conj())
for point in points:
 mode=point['id']
 if allowed is not None and mode not in allowed:continue
 O=WORK_DIR/mode;manifest={'wavelength_nm':a.wavelength,'mode':mode,'sha256':common,'dtype':'float64/complex128','gpu_devices':1};mf=O/'manifest.json'
 if (O/'report.json').exists():
  if not a.resume:raise FileExistsError(O)
  if not mf.exists() or json.loads(mf.read_text())!=manifest:raise ValueError('completed mode manifest mismatch')
  for pol in (0,1):
   rec=json.loads((O/f'pol{pol}.json').read_text());ck=O/f'pol{pol}.npz'
   if sha(ck)!=rec['checkpoint_sha256']:raise ValueError('completed checkpoint mismatch')
  print('completed mode hash verified and reused',mode,flush=True);continue
 O.mkdir(exist_ok=a.resume)
 if mf.exists():
  if not a.resume or json.loads(mf.read_text())!=manifest:raise ValueError('resume hash mismatch')
 else:
  with mf.open('x') as f:json.dump(manifest,f,indent=2)
 t0=time.perf_counter();summary=[]
 for pol in (0,1):
  ck=O/f'pol{pol}.npz';record=O/f'pol{pol}.json'
  if ck.exists() and record.exists():
   r=json.loads(record.read_text());
   if sha(ck)!=r['checkpoint_sha256']:raise ValueError('checkpoint hash mismatch')
   summary.append(r);continue
  if ck.exists() or record.exists():raise ValueError('incomplete checkpoint; preserve and inspect')
  inc=source_field(cp,base,envfft,point,pol);c=mode_cavity(base,cp,point['carrier'],inc);P=c.paths(returns=12).reshape(13,-1);norm=cp.linalg.norm(P);Q=P/norm;vals,U=cp.linalg.eigh(Q@Q.conj().T);order=cp.argsort(vals)[::-1];vals=cp.maximum(vals[order],0);U=U[:,order];basis=U.conj().T@P;v=cp.exp(1j*cp.arange(13)*c.phi);target=v@P;rank=None
  for j in range(1,14):
   residual=float(cp.sqrt(cp.sum(vals[j:])/cp.sum(vals)));serr=float(cp.linalg.norm((v@U[:,:j])@basis[:j]-target)/cp.linalg.norm(target))
   if residual<=1e-6 and serr<=1e-6:rank=j;break
  if rank is None:raise ValueError('SVD rank selection failed')
  coeff=U[:,:rank];relpath=cp.linalg.norm(P-coeff@basis[:rank],axis=1)/cp.maximum(cp.linalg.norm(P,axis=1),1e-300);weights=v@coeff;A=[];FB=[];sample_p0=None
  for j in range(rank):
   e=P0.apply(basis[j].reshape(2,512,512));sample_p0=weights[j]*e if sample_p0 is None else sample_p0+weights[j]*e;fa,fb=relay.spectral(e);A.append(relay.apply(fa));FB.append(fb)
  A=cp.stack(A);FB=cp.stack(FB);edge=cp.ones((1024,1024),bool);edge[16:-16,16:-16]=False;edgefrac=float(cp.sum(abs(sample_p0[:,edge])**2)/cp.sum(abs(sample_p0)**2));GA=full(gram(A,A),coeff);sample_pa=sample(GA,v).real
  refE=P0.apply(-inc);rfa,rfb=relay.spectral(refE);refA=relay.apply(rfa);refpa=relay.powers(refA);cache={}
  def evaluate(tick):
   if tick in cache:return cache[tick]
   s=tick*1e-9;phase=cp.exp(1j*k*relay.qz*s);BB=cp.stack([relay.apply(FB[j]*phase) for j in range(rank)]);gb=full(gram(BB,BB),coeff);gc=full(gram(A,BB)*cp.exp(1j*k*s),coeff);refB=relay.apply(rfb*phase);rb=relay.powers(refB);rc=relay.crosses(refA,refB)*cp.exp(1j*k*s);cache[tick]=(gb,gc,rb,rc);return cache[tick]
  attempts=[];selected=None
  for count in (5,9,17,33):
   ticks=host.rint(host.linspace(-8000000,8000000,count)).astype(host.int64);mids=((ticks[:-1]+ticks[1:])//2).astype(host.int64);trained=[evaluate(int(x)) for x in ticks];tested=[evaluate(int(x)) for x in mids];W=cp.asarray(CubicSpline(ticks.astype(float),host.eye(count),axis=0)(mids.astype(float)));gm=cp.stack([x[1] for x in trained]);gp=cp.stack([x[0] for x in trained]);rc=cp.stack([x[3] for x in trained]);rp=cp.stack([x[2] for x in trained]);gpred=cp.einsum('ij,jrab->irab',W,gm);ppred=cp.einsum('ij,jrab->irab',W,gp);rpred=cp.einsum('ij,jr->ir',W,rc);rppred=cp.einsum('ij,jr->ir',W,rp);errs=[]
   for i,z in enumerate(tested):
    errs.append([float(cp.max(abs(sample(gpred[i],v)-sample(z[1],v))/cp.maximum(sample_pa,1e-300))),float(cp.max(abs(sample(ppred[i],v).real-sample(z[0],v).real)/cp.maximum(sample_pa,1e-300))),float(cp.max(abs(rpred[i]-z[3])/cp.maximum(refpa,1e-300))),float(cp.max(abs(rppred[i]-z[2])/cp.maximum(refpa,1e-300)))])
   worst=max(max(x) for x in errs);attempts.append({'nodes':count,'check_ticks_nm':mids.tolist(),'errors_sample_cross_sample_power_ref_cross_ref_power':errs,'max_error':worst});print('pol',pol,'nodes',count,'max_error',worst,'elapsed_s',time.perf_counter()-t0,flush=True)
   if worst<1e-3:selected=(ticks,trained);break
  if selected is None:raise ValueError('adaptive scan exceeds 33-node limit')
  ticks,trained=selected;gb=cp.stack([x[0] for x in trained]);gc=cp.stack([x[1] for x in trained]);rb=cp.stack([x[2] for x in trained]);rc=cp.stack([x[3] for x in trained]);cpu_comparison=None
  if a.cpu_run:
   with host.load(R/a.cpu_run/f'pol{pol}.npz') as z:cpu={key:z[key].copy() for key in z.files}
   idx=[int(host.flatnonzero(ticks==int(round(s*1e9)))[0]) for s in cpu['slow_opd_m']];ga0=cp.asarray(cpu['gram_a']);gb0=cp.asarray(cpu['gram_b']);gc0=cp.asarray(cpu['gram_cross_slow']);rr0=cp.asarray(cpu['reference_arm_a']);rc0=cp.asarray(cpu['reference_cross_slow']);cpv=cp.exp(1j*cp.arange(13)*float(cpu['phi']));cpu_comparison={'cpu_path':a.cpu_run,'phi_abs_diff':float(abs(float(c.phi)-float(cpu['phi']))),'gram_a_relative_frobenius':float(cp.linalg.norm(GA-ga0)/cp.linalg.norm(ga0)),'sample_arm_a_max_abs_over_cpu':float(cp.max(abs(sample(GA,v)-sample(ga0,cpv))/cp.maximum(abs(sample(ga0,cpv)),1e-300))),'sample_cross_max_abs_over_cpu_arm_a':float(cp.max(cp.abs(cp.stack([sample(gc[i],v) for i in idx])-cp.stack([sample(gc0[i],cpv) for i in range(len(idx))]))/cp.maximum(abs(sample(ga0,cpv))[None,:],1e-300))),'reference_arm_a_max_relative':float(cp.max(abs(refpa-rr0)/cp.maximum(rr0,1e-300))),'reference_cross_max_abs_over_cpu_arm_a':float(cp.max(abs(rc[idx]-rc0)/cp.maximum(rr0[None,:],1e-300)))}
  with ck.open('xb') as f:host.savez_compressed(f,gram_a=cp.asnumpy(GA),gram_b=cp.asnumpy(gb),gram_cross_slow=cp.asnumpy(gc),phi=float(c.phi),rank=rank,slow_opd_m=ticks.astype(host.float64)*1e-9,reference_arm_a=cp.asnumpy(refpa),reference_arm_b=cp.asnumpy(rb),reference_cross_slow=cp.asnumpy(rc))
  cp.cuda.Stream.null.synchronize();used,total=cp.cuda.runtime.memGetInfo();r={'polarization':pol,'rank':rank,'svd_frobenius_relative_estimate':residual,'svd_sample_relative':serr,'per_path_relative_errors':cp.asnumpy(relpath).tolist(),'p0_edge_E2_fraction':edgefrac,'attempts':attempts,'cpu_comparison':cpu_comparison,'source_weight_including_polarization':float(point['weight']*.5),'checkpoint_sha256':sha(ck),'observed_used_gpu_bytes':int(total-used)}
  with record.open('x') as f:json.dump(r,f,indent=2)
  summary.append(r);print('saved pol',pol,'elapsed',time.perf_counter()-t0,flush=True)
 r={'scope':'One GH5 mode, two polarizations, 13 coherent paths and PEC; adaptive scan with per-channel normalizations. Fixed 13mm numerical pupil and q<=.006, no ghost; upstream frozen engineering not qualified.','wavelength_nm':a.wavelength,'mode':mode,'elapsed_s':time.perf_counter()-t0,'summary':summary}
 with (O/'report.json').open('x') as f:json.dump(r,f,indent=2)
 print(json.dumps(r,indent=2))
