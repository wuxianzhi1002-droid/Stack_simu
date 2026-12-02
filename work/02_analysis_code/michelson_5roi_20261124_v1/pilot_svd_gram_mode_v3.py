"""One saved node/mode, low-rank 13-path five-core scan Gram and PEC reference.
Deterministic local engineering approximation; each polarization checkpointed.
No claim of fullband reconstruction or real apparatus qualification.
"""
import argparse,json,hashlib,time,sys
from pathlib import Path
import numpy as np,finufft
from scipy.interpolate import CubicSpline
from p0_operator_v1 import P0Operator
from fast_relay_operator_v1 import FastRelay
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';sys.path.insert(0,str(B/'code'));sys.path.insert(0,str(B/'frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010'))
from source_bridge import build_equations,FROZEN
from model import base_cavity,mode_cavity,source_field
p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--mode',required=True);p.add_argument('--jones-run',required=True);p.add_argument('--run',required=True);p.add_argument('--resume',action='store_true');p.add_argument('--refine-from',required=True);args=p.parse_args();O=R/args.run
if O.exists() and not args.resume:raise FileExistsError(O)
O.mkdir(parents=True,exist_ok=args.resume)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
meta_path=D/f'field_{args.wavelength:.6f}.json';meta=json.loads(meta_path.read_text(encoding='utf8'));field_path=D/meta['file'];assert sha(field_path)==meta['sha256'];cfgpath=B/'code/config.json';cfg=json.loads(cfgpath.read_text(encoding='utf8'));point=next(q for q in meta['source_tables']['5'] if q['id']==args.mode);jones=R/args.jones_run/'transfer.npz'
inputs=[meta_path,field_path,cfgpath,jones,R/'return_geometry_03/geometry.json',R/'p0_support_scan_02/report.json',R/'unified_geometry_02/geometry.json',R/'folded_layout_02/layout.json',R/'folded_plate_mapping_02/mapping.json',Path(__file__),Path(__file__).with_name('p0_operator_v1.py'),Path(__file__).with_name('fast_relay_operator_v1.py'),R/args.refine_from/'manifest.json',R/args.refine_from/'pol0.npz',R/args.refine_from/'pol1.npz',R/args.refine_from/'pol0.json',R/args.refine_from/'pol1.json',B/'code/model.py',B/'frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010/source_bridge.py']+[B/'frozen_snapshot/work/02_analysis_code'/q for q in FROZEN];manifest={'wavelength_nm':args.wavelength,'mode':args.mode,'refine_from':args.refine_from,'inputs':{str(f.relative_to(ROOT)).replace(chr(92),'/'):sha(f) for f in inputs}}
mp=O/'manifest.json'
if args.resume:
 if not mp.exists() or json.loads(mp.read_text(encoding='utf8'))!=manifest:raise ValueError('Resume manifest mismatch')
 if (O/'report.json').exists():raise ValueError('Already complete')
else:
 with mp.open('x',encoding='utf8') as f:json.dump(manifest,f,indent=2)
with np.load(field_path) as z:envelope=z['envelope'].copy()
eq=build_equations(np,finufft,False);base=base_cavity(eq,np,args.wavelength,meta['carrier'],cfg);envfft=np.fft.fft2(envelope);P0=P0Operator(meta);relay=FastRelay(meta,jones);slow=np.linspace(-.008,.008,9);checks=np.linspace(-.007,.007,8);k=2*np.pi/(args.wavelength*1e-9);t0=time.perf_counter();summary=[]
def gram(A,B):
 out=[]
 for mask in relay.masks:
  aa=A[:,:,mask];bb=B[:,:,mask];out.append(np.einsum('icp,jcp->ij',aa,bb.conj())*relay.factor)
 return np.array(out)
def full(G,U):return np.einsum('ia,rab,jb->rij',U,G,U.conj())
for pol in range(2):
 checkpoint=O/f'pol{pol}.npz';record=O/f'pol{pol}.json'
 if checkpoint.exists() and record.exists():summary.append(json.loads(record.read_text(encoding='utf8')));print('reused polarization',pol,flush=True);continue
 if checkpoint.exists() or record.exists():raise ValueError('Partial checkpoint: preserve and investigate')
 inc=source_field(np,base,envfft,point,pol);c=mode_cavity(base,np,point['carrier'],inc);paths=c.paths(returns=12);P=paths.reshape(13,-1);norm=np.linalg.norm(P);Q=P/norm;vals,U=np.linalg.eigh(Q@Q.conj().T);order=np.argsort(vals)[::-1];vals=np.maximum(vals[order],0);U=U[:,order];basis=(U.conj().T@P);v=np.exp(1j*np.arange(13)*c.phi);target=v@P
 rank=None
 for z in range(1,14):
  residual=np.sqrt(max(0,float(np.sum(vals[z:]))/float(np.sum(vals))));err=np.linalg.norm((v@U[:,:z])@basis[:z]-target)/np.linalg.norm(target)
  if residual<=1e-6 and err<=1e-6:rank=z;break
 if rank is None:raise ValueError('SVD rank selection failed')
 coeff=U[:,:rank];residual_paths=P-coeff@basis[:rank];path_relative=(np.linalg.norm(residual_paths,axis=1)/np.maximum(np.linalg.norm(P,axis=1),1e-300)).tolist();del residual_paths;p0basis=[];fa=[];fb=[];A=[]
 for j in range(rank):
  E=P0.apply(basis[j].reshape(2,512,512));p0basis.append(E);aa,bb=relay.spectral(E);fa.append(aa);fb.append(bb);A.append(relay.apply(aa));print('basis',args.wavelength,args.mode,pol,j,'seconds',round(time.perf_counter()-t0,2),flush=True)
 A=np.array(A);fb=np.array(fb);p0sample=np.einsum('j,jcyx->cyx',v@coeff,np.array(p0basis));power=np.sum(abs(p0sample)**2);border=np.ones(p0sample.shape[-2:],bool);border[16:-16,16:-16]=False;edge=float(np.sum(abs(p0sample[:,border])**2)/power)
 GA=full(gram(A,A),coeff);old=np.load(R/args.refine_from/f'pol{pol}.npz');oldslow=old['slow_opd_m'];
 if not np.allclose(oldslow,slow[::2],rtol=0,atol=1e-15):raise ValueError('prior slow nodes differ')
 vref=np.einsum('i,rij,j->r',v,GA,v.conj()).real;GB=[];GC=[]
 for ix,s in enumerate(slow):
  if ix%2==0:GB.append(old['gram_b'][ix//2]);GC.append(old['gram_cross_slow'][ix//2]);continue
  BB=np.array([relay.apply(fb[j]*np.exp(1j*k*relay.qz*s)) for j in range(rank)]);GB.append(full(gram(BB,BB),coeff));GC.append(full(gram(A,BB)*np.exp(1j*k*s),coeff));print('added slow',pol,float(s),'seconds',round(time.perf_counter()-t0,2),flush=True)
 GB=np.array(GB);GC=np.array(GC);interp=CubicSpline(slow,GC,axis=0);samplefb=np.einsum('j,jcyx->cyx',v@coeff,fb);sampleA=np.einsum('j,jcyx->cyx',v@coeff,A);errs=[]
 for s in checks:
  sampleB=relay.apply(samplefb*np.exp(1j*k*relay.qz*s));direct=relay.crosses(sampleA,sampleB)*np.exp(1j*k*s);pred=np.einsum('i,rij,j->r',v,interp(s),v.conj());errs.append(float(np.max(abs(direct-pred)/np.maximum(vref,1e-300))))
 refE=P0.apply(-inc);rfa,rfb=relay.spectral(refE);refA=relay.apply(rfa);ref_pa=relay.powers(refA);ref_pb=[];ref_cross=[]
 for ix,s in enumerate(slow):
  if ix%2==0:ref_pb.append(old['reference_arm_b'][ix//2]);ref_cross.append(old['reference_cross_slow'][ix//2]);continue
  refB=relay.apply(rfb*np.exp(1j*k*relay.qz*s));ref_pb.append(relay.powers(refB));ref_cross.append(relay.crosses(refA,refB)*np.exp(1j*k*s))
 ref_interp=CubicSpline(slow,np.array(ref_cross),axis=0);ref_errs=[]
 for s in checks:
  refB=relay.apply(rfb*np.exp(1j*k*relay.qz*s));direct=relay.crosses(refA,refB)*np.exp(1j*k*s);ref_errs.append(float(np.max(abs(direct-ref_interp(s))/np.maximum(ref_pa,1e-300))))
 with checkpoint.open('xb') as f:np.savez_compressed(f,gram_a=GA,gram_b=GB,gram_cross_slow=GC,phi=c.phi,U=U,rank=rank,slow_opd_m=slow,reference_arm_a=ref_pa,reference_arm_b=np.array(ref_pb),reference_cross_slow=np.array(ref_cross))
 rec={'polarization':pol,'rank':rank,'svd_frobenius_relative_estimate':float(residual),'svd_sample_relative':float(err),'per_path_relative_errors':path_relative,'reference_slow_cross_check_errors':ref_errs,'p0_edge_E2_fraction':edge,'slow_cross_check_errors':errs,'source_weight_including_polarization':float(point['weight']*.5),'checkpoint_sha256':sha(checkpoint)}
 with record.open('x',encoding='utf8') as f:json.dump(rec,f,indent=2)
 summary.append(rec);print('saved polarization',pol,'seconds',round(time.perf_counter()-t0,2),flush=True)
report={'scope':'Nine-node refinement of existing five-node checkpoint, one GH5 mode, two polarizations separately; 13-path low-rank slow Gram on fixed approximate physical optics and ideal PEC reference. Upstream sampling not qualified. No first ghost, bulk absorption, measured mirror/coatings, full mode/fullband qualification or real hardware claims.','wavelength_nm':args.wavelength,'mode':args.mode,'seconds_this_session':time.perf_counter()-t0,'slow_opd_m':slow.tolist(),'check_opd_m':checks.tolist(),'summary':summary}
with (O/'report.json').open('x',encoding='utf8') as f:json.dump(report,f,indent=2)
print(json.dumps(report,indent=2))
