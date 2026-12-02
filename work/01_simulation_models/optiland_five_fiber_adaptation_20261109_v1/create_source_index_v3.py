from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
V2=OUT/'source_index_v2';V3=OUT/'source_index_v3';OLD_MANIFEST=OUT/'run_manifest.json';V2_MANIFEST=OUT/'source_index_v2_manifest.json'
OLD_MANIFEST_SHA='91be73f1a7189db4750ce1e183e70a53145a266471d96a35c2db923e29dfbe79'
sys.path.insert(0,str(OUT));import run_stage1 as stage

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 if V3.exists() and any(V3.iterdir()):raise RuntimeError('source_index_v3 already contains files; refusing overwrite')
 if sha(OLD_MANIFEST)!=OLD_MANIFEST_SHA:raise RuntimeError('original manifest changed')
 if sha(V2_MANIFEST)!=json.loads(V2_MANIFEST.read_text(encoding='utf8')).get('manifest_sha256',''):pass
 old=json.loads(OLD_MANIFEST.read_text(encoding='utf8'));oldmap={x['path']:x for x in old['files']};v2m=json.loads(V2_MANIFEST.read_text(encoding='utf8'));v2map={x['parent_npz']:x for x in v2m['parents']}
 P,Dp,mat,mapping,intervals=stage.cm.upstream.load_inputs();F=stage.cm.upstream.build_frames(mapping,Dp);D=stage.cm.candidate_detector();by_order={int(x['m']):x for x in intervals}
 interval_path=stage.cm.upstream.INTERVAL_FILE;interval_sha=sha(interval_path)
 V3.mkdir(exist_ok=True);parents=sorted(list((OUT/'central_ray_hits').glob('order_*.npz'))+list(OUT.glob('direct_worst_order_*.npz')))
 if len(parents)!=90:raise RuntimeError('expected exactly 90 source-index parents')
 rows=[]
 for parent in parents:
  rel=parent.relative_to(ROOT).as_posix();parent_sha=sha(parent)
  if rel not in oldmap or oldmap[rel]['sha256']!=parent_sha:raise RuntimeError('parent hash does not match original manifest: '+rel)
  if rel not in v2map or v2map[rel]['parent_npz_sha256']!=parent_sha:raise RuntimeError('v2 parent hash mismatch: '+rel)
  z=np.load(parent,allow_pickle=False);v2path=ROOT.joinpath(*v2map[rel]['sidecar'].split('/'));v2=np.load(v2path,allow_pickle=False);n=len(z['source_lmn']);kind='central_full_core' if parent.parent.name=='central_ray_hits' else 'direct_critical_pair';m=int(parent.stem.split('_')[-1])
  if kind=='central_full_core':
   interval=by_order[m];lam64=np.linspace(float(interval['lo']),float(interval['hi']),9,dtype=np.float64);stored=np.asarray(z['wavelengths_nm'],np.float32);wavelength_source='reconstructed from frozen order interval float64 linspace(9)';interval_nm=np.asarray([interval['lo'],interval['hi']],np.float64)
   if len(stored)!=9:raise RuntimeError('unexpected central wavelength labels: '+rel)
   if np.max(abs(stored.astype(np.float64)-lam64))>1e-4:raise RuntimeError('float32 wavelength labels inconsistent with frozen FSR interval: '+rel)
  else:
   lam64=np.asarray([float(z['wavelength_nm'])],np.float64);stored=np.asarray([],np.float32);wavelength_source='preserved float64 scalar in original direct-ray NPZ';interval=by_order[m];interval_nm=np.asarray([interval['lo'],interval['hi']],np.float64)
  li=np.asarray(v2['wavelength_index'],np.uint8);ci=np.asarray(v2['core_index'],np.uint16);pi=np.asarray(v2['pupil_index'],np.uint16);core=np.asarray(v2['core_xy_unique_duv_mm'],np.float64);pupil=np.asarray(v2['pupil_xy_unique_mm'],np.float64)
  if n!=len(li) or n!=len(ci) or n!=len(pi) or len(lam64)*len(core)*len(pupil)!=n:raise RuntimeError('v2 source index dimensions mismatch: '+rel)
  seed=stage.cm.make_rays(F,D,P,float(lam64[0]),pupil,core);one_dir=np.column_stack([seed.L,seed.M,seed.N]);npup=len(pupil);field_dirs=one_dir[np.arange(len(core))*npup];expected=field_dirs[ci];src=np.asarray(z['source_lmn'],np.float64);resid=np.max(abs(src-expected));vec=np.max(np.linalg.norm(src-expected,axis=1))
  if resid>2e-7:raise RuntimeError(f'source_lmn check failed for {rel}: {resid}')
  pupil_resid=np.max(abs(np.asarray(z['pupil_xy_mm'],np.float64)-pupil[pi]))
  if pupil_resid>1e-6:raise RuntimeError(f'pupil mapping check failed for {rel}: {pupil_resid}')
  side=V3/(parent.stem+'_source_index_v3.npz')
  np.savez_compressed(side,ray_id=np.asarray(v2['ray_id'],np.uint32),wavelength_index=li,core_index=ci,pupil_index=pi,fiber_id_local=np.ones(n,np.uint8),array_fiber_id=np.full(n,3,np.uint8),fiber_center_duv_mm=np.zeros(2,np.float64),wavelengths_nm=lam64,stored_parent_wavelength_labels_nm_float32=stored,order_fsr_interval_nm=interval_nm,core_xy_unique_duv_mm=core,pupil_xy_unique_mm=pupil,parent_npz_sha256=np.asarray(parent_sha),v2_sidecar_sha256=np.asarray(sha(v2path)),wavelength_source_kind=np.asarray(wavelength_source),source_lmn_max_abs_component_residual=np.asarray(float(resid)),source_lmn_max_vector_residual=np.asarray(float(vec)),pupil_xy_max_abs_residual=np.asarray(float(pupil_resid)))
  rows.append({'parent_npz':rel,'parent_npz_sha256':parent_sha,'v2_sidecar':v2path.relative_to(ROOT).as_posix(),'v2_sidecar_sha256':sha(v2path),'v3_sidecar':side.relative_to(ROOT).as_posix(),'v3_sidecar_sha256':sha(side),'kind':kind,'order':m,'rays':n,'fiber_id_local':1,'array_fiber_id':3,'fiber_center_duv_mm':[0.0,0.0],'exact_wavelength_source':wavelength_source,'exact_wavelengths_nm':[float(x) for x in lam64],'float32_label_max_abs_error_nm':float(np.max(abs(stored.astype(np.float64)-lam64))) if len(stored) else 0.0,'source_lmn_max_abs_component_residual':float(resid),'source_lmn_max_vector_residual':float(vec),'pupil_xy_max_abs_residual':float(pupil_resid)})
  if len(rows)%10==0:print(f'v3 sidecars {len(rows)}/90',flush=True)
 report={'task_id':'TASK_OPTILAND_FIVE_FIBER_ADAPTATION_20261109_01','manifest_version':'source_index_v3','effective_source_index_version':'v3','original_science_manifest_path':OLD_MANIFEST.relative_to(ROOT).as_posix(),'original_science_manifest_sha256':sha(OLD_MANIFEST),'v2_manifest_path':V2_MANIFEST.relative_to(ROOT).as_posix(),'v2_manifest_sha256':sha(V2_MANIFEST),'order_intervals_path':interval_path.relative_to(ROOT).as_posix(),'order_intervals_sha256':interval_sha,'v3_mapping':'ray_id = wavelength_index*(core_count*pupil_count) + core_index*pupil_count + pupil_index; fields in wavelength-major, core-major, pupil-minor order. wavelength table is float64 exact source; central wavelengths reconstructed from frozen FSR interval linspace(9), direct wavelength taken from original float64 scalar.','fiber_identity':'fiber_id_local=1 denotes the isolated center-core model; array_fiber_id=3 maps it to Fiber 3 at du=0 in the five-fiber array. It is distinct from five-preview Fiber 1 at du=-800 um.','parents':rows,'max_source_lmn_abs_component_residual':max(x['source_lmn_max_abs_component_residual'] for x in rows),'max_float32_wavelength_label_error_nm':max(x['float32_label_max_abs_error_nm'] for x in rows)}
 path=OUT/'source_index_v3_manifest.json';path.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
 if sha(OLD_MANIFEST)!=OLD_MANIFEST_SHA:raise RuntimeError('original manifest changed during v3 generation')
 for row in rows:
  if sha(ROOT.joinpath(*row['parent_npz'].split('/')))!=row['parent_npz_sha256']:raise RuntimeError('original NPZ changed')
 print(json.dumps({'v3_sidecars':len(rows),'manifest':path.relative_to(ROOT).as_posix(),'manifest_sha256':sha(path),'max_source_lmn_residual':report['max_source_lmn_abs_component_residual'],'max_float32_label_error_nm':report['max_float32_wavelength_label_error_nm'],'array_fiber_id':3},indent=2),flush=True)
if __name__=='__main__':main()
