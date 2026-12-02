"""New GPU power-only and full-composite checks for prior CPU Gram reuse."""
import json,argparse,hashlib,time,sys
from pathlib import Path
import numpy as host,cupy as cp,cufinufft
from scipy.interpolate import CubicSpline
from p0_operator_gpu_v2 import P0OperatorGPU
from fast_relay_operator_gpu_v4 import FastRelayGPU
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';sys.path.insert(0,str(B/'code'));sys.path.insert(0,str(B/'frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010'));from source_bridge import build_equations;from model import base_cavity,mode_cavity,source_field
p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,required=True);p.add_argument('--jones-run',required=True);p.add_argument('--run',required=True);p.add_argument('--resume',action='store_true');a=p.parse_args();O=ROOT/'output'/a.run
if O.exists() and not a.resume:raise FileExistsError(O)
O.mkdir(parents=True,exist_ok=a.resume)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
meta=json.loads((D/f'field_{a.wavelength:.6f}.json').read_text());fp=D/meta['file']
if sha(fp)!=meta['sha256']:raise ValueError('field hash mismatch')
cfg=json.loads((B/'code/config.json').read_text());tag=('%09.3f'%a.wavelength).replace('.','p');path=ROOT/'input/reuse_cpu_01'/tag
if not path.exists():raise FileNotFoundError('no candidates')
with host.load(fp) as z:env=cp.asarray(z['envelope'])
eq=build_equations(cp,cufinufft,True);base=base_cavity(eq,cp,a.wavelength,meta['carrier'],cfg);envfft=cp.fft.fft2(env);P0=P0OperatorGPU(meta);relay=FastRelayGPU(meta,R/a.jones_run/'transfer.npz');k=relay.k;rows=[];start=time.perf_counter();jones_sha=sha(R/a.jones_run/'transfer.npz');script_sha=sha(Path(__file__))
for folder in sorted(path.iterdir()):
 if not folder.is_dir():continue
 dest=O/(folder.name+'.json')
 if dest.exists():
  if a.resume:
   oldrow=json.loads(dest.read_text());expected=[sha(folder/f'pol{pol}.npz') for pol in (0,1)]
   if oldrow['wavelength_nm']!=a.wavelength or oldrow['mode']!=folder.name or oldrow['jones_sha256']!=jones_sha or oldrow['gpu_check_script_sha256']!=script_sha or [x['checkpoint_sha256'] for x in oldrow['polarizations']]!=expected:raise ValueError('reuse audit resume hash mismatch')
   rows.append(oldrow);continue
  raise FileExistsError(dest)
 point=next(x for x in meta['source_tables']['5'] if x['id']==folder.name);polrows=[]
 for pol in (0,1):
  rec=json.loads((folder/f'pol{pol}.json').read_text());ck=folder/f'pol{pol}.npz'
  if sha(ck)!=rec['checkpoint_sha256']:raise ValueError('CPU candidate checkpoint mismatch')
  with host.load(ck) as z:old={k:z[k].copy() for k in z.files}
  inc=source_field(cp,base,envfft,point,pol);c=mode_cavity(base,cp,point['carrier'],inc);v=cp.exp(1j*cp.arange(13)*c.phi);paths=c.paths(returns=12).reshape(13,-1);field=(v@paths).reshape(2,512,512);p0=P0.apply(field);fa,fb=relay.spectral(p0);aa=relay.apply(fa);pa=relay.powers(aa);g=cp.asarray(old['gram_a']);vcpu=cp.exp(1j*cp.arange(13)*float(old['phi']));pa0=cp.einsum('i,rij,j->r',vcpu,g,vcpu.conj()).real;sample_a=float(cp.max(abs(pa-pa0)/cp.maximum(abs(pa0),1e-300)));rf=P0.apply(-inc);rfa,rfb=relay.spectral(rf);raa=relay.apply(rfa);rpa=relay.powers(raa);rpa0=cp.asarray(old['reference_arm_a']);ref_a=float(cp.max(abs(rpa-rpa0)/cp.maximum(abs(rpa0),1e-300)));slow=old['slow_opd_m'];mid=.5*(slow[:-1]+slow[1:]);W=cp.asarray(CubicSpline(slow,host.eye(len(slow)),axis=0)(mid));gb=cp.asarray(old['gram_b']);rb=cp.asarray(old['reference_arm_b']);gp=cp.einsum('ij,jrab->irab',W,gb);rp=W@rb;sample_errors=[];ref_errors=[]
  for i,s in enumerate(mid):
   phase=cp.exp(1j*k*relay.qz*float(s));bp=relay.powers(relay.apply(fb*phase));br=relay.powers(relay.apply(rfb*phase));pred=cp.einsum('i,rij,j->r',vcpu,gp[i],vcpu.conj()).real;sample_errors.append(float(cp.max(abs(bp-pred)/cp.maximum(abs(pa0),1e-300))));ref_errors.append(float(cp.max(abs(br-rp[i])/cp.maximum(abs(rpa0),1e-300))))
  polrows.append({'polarization':pol,'checkpoint_sha256':sha(ck),'sample_full13_arm_a_relative':sample_a,'reference_arm_a_relative':ref_a,'sample_power_check_errors':sample_errors,'reference_power_check_errors':ref_errors,'phi_abs_difference':abs(float(c.phi)-float(old['phi']))})
 worst=max(max([x['sample_full13_arm_a_relative'],x['reference_arm_a_relative']]+x['sample_power_check_errors']+x['reference_power_check_errors']) for x in polrows);row={'wavelength_nm':a.wavelength,'mode':folder.name,'cpu_candidate_path':str(folder),'jones_run':a.jones_run,'jones_sha256':jones_sha,'gpu_check_script_sha256':script_sha,'polarizations':polrows,'max_error':worst,'power_gate_0p001_pass':bool(worst<1e-3)}
 with dest.open('x') as f:json.dump(row,f,indent=2)
 rows.append(row);print('candidate',folder.name,'max_error',worst,'pass',row['power_gate_0p001_pass'],'elapsed_s',time.perf_counter()-start,flush=True)
summary=O/'summary.json'
if not summary.exists():
 with summary.open('x') as f:json.dump({'wavelength_nm':a.wavelength,'candidate_count':len(rows),'passed':sum(r['power_gate_0p001_pass'] for r in rows),'failed':sum(not r['power_gate_0p001_pass'] for r in rows),'elapsed_s':time.perf_counter()-start},f,indent=2)
