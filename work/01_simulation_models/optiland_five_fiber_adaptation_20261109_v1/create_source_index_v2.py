from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
RAW_MANIFEST=OUT/'run_manifest.json'
SOURCE_DIR=OUT/'source_index_v2'
EXPECTED_RAW_MANIFEST='91be73f1a7189db4750ce1e183e70a53145a266471d96a35c2db923e29dfbe79'
sys.path.insert(0,str(OUT));import run_stage1 as stage

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def main():
 if SOURCE_DIR.exists() and any(SOURCE_DIR.iterdir()):raise RuntimeError('source_index_v2 already contains files; refusing overwrite')
 if sha(RAW_MANIFEST)!=EXPECTED_RAW_MANIFEST:raise RuntimeError('Original run_manifest changed; refusing repair')
 oldmanifest=json.loads(RAW_MANIFEST.read_text(encoding='utf8'));oldmap={x['path']:x for x in oldmanifest['files']}
 central=sorted((OUT/'central_ray_hits').glob('order_*.npz'));direct=sorted(OUT.glob('direct_worst_order_*.npz'))
 if len(central)!=88 or len(direct)!=2:raise RuntimeError(f'Expected 88 central and 2 direct parents; got {len(central)}, {len(direct)}')
 P,Dp,mat,mapping,intervals=stage.cm.upstream.load_inputs();F=stage.cm.upstream.build_frames(mapping,Dp);D=stage.cm.candidate_detector()
 source_records=[];SOURCE_DIR.mkdir(exist_ok=True)
 parents=central+direct
 for parent in parents:
  rel=parent.relative_to(ROOT).as_posix();parent_sha=sha(parent)
  if rel not in oldmap or oldmap[rel]['sha256']!=parent_sha:raise RuntimeError(f'Parent not bound to original manifest or hash changed: {rel}')
  z=np.load(parent,allow_pickle=False);src=np.asarray(z['source_lmn'],np.float64);n=len(src)
  if parent.parent.name=='central_ray_hits':
   lam=np.asarray(z['wavelengths_nm'],np.float64);core=stage.nodes(4,24,.1);pupil=stage.nodes(4,24,12.5);fiber_id=1;kind='central_full_core'
  else:
   lam=np.asarray([float(z['wavelength_nm'])],np.float64);core=stage.nodes(8,64,.1);pupil=stage.nodes(8,64,12.5);fiber_id=1;kind='direct_critical_pair'
  nl,nc,npup=len(lam),len(core),len(pupil);expected_n=nl*nc*npup
  if n!=expected_n:raise RuntimeError(f'Ray count mismatch for {rel}: {n} != {expected_n}')
  lam_idx=np.repeat(np.arange(nl,dtype=np.uint8),nc*npup)
  core_idx=np.tile(np.repeat(np.arange(nc,dtype=np.uint16),npup),nl)
  pupil_idx=np.tile(np.arange(npup,dtype=np.uint16),nl*nc)
  ray_id=np.arange(n,dtype=np.uint32)
  # Recreate only the input direction-cosine initializer; no optical surfaces are traced.
  seed=stage.cm.make_rays(F,D,P,float(lam[0]),pupil,core)
  one_dir=np.column_stack([np.asarray(seed.L,float),np.asarray(seed.M,float),np.asarray(seed.N,float)])
  field_dirs=one_dir[np.arange(nc,dtype=np.int64)*npup]
  expected_src=field_dirs[core_idx]
  delta=src-expected_src
  max_component=float(np.max(np.abs(delta)));max_vector=float(np.max(np.linalg.norm(delta,axis=1)))
  if max_component>2e-7:raise RuntimeError(f'source_lmn/source-index mismatch {rel}: {max_component}')
  expected_pupil=pupil[pupil_idx]
  saved_pupil=np.asarray(z['pupil_xy_mm'],np.float64)
  pupil_resid=float(np.max(np.abs(saved_pupil-expected_pupil)))
  # The old per-ray core_xy_mm remains untouched but is explicitly checked and deprecated.
  legacy_core=np.asarray(z['core_xy_mm'],np.float64)
  expected_core=core[core_idx]
  legacy_core_resid=float(np.max(np.abs(legacy_core-expected_core)))
  if pupil_resid>1e-6:raise RuntimeError(f'pupil mapping mismatch {rel}: {pupil_resid}')
  side=SOURCE_DIR/(parent.stem+'_source_index_v2.npz')
  np.savez_compressed(side,ray_id=ray_id,wavelength_index=lam_idx,core_index=core_idx,pupil_index=pupil_idx,fiber_id=np.full(n,fiber_id,np.uint8),wavelengths_nm=lam,core_xy_unique_duv_mm=core.astype(np.float64),pupil_xy_unique_mm=pupil.astype(np.float64),parent_npz_sha256=np.asarray(parent_sha),source_lmn_max_abs_component_residual=np.asarray(max_component),source_lmn_max_vector_residual=np.asarray(max_vector),pupil_xy_max_abs_residual=np.asarray(pupil_resid),legacy_core_xy_max_abs_mismatch=np.asarray(legacy_core_resid))
  side_sha=sha(side)
  source_records.append({'parent_npz':rel,'parent_npz_sha256':parent_sha,'sidecar':side.relative_to(ROOT).as_posix(),'sidecar_sha256':side_sha,'kind':kind,'rays':n,'wavelength_count':nl,'core_samples':nc,'pupil_samples':npup,'wavelengths_nm':[float(x) for x in lam],'source_lmn_max_abs_component_residual':max_component,'source_lmn_max_vector_residual':max_vector,'pupil_xy_max_abs_residual':pupil_resid,'legacy_core_xy_max_abs_mismatch':legacy_core_resid})
  if len(source_records)%10==0:print(f'indexed {len(source_records)}/{len(parents)} parents',flush=True)
 if sha(RAW_MANIFEST)!=EXPECTED_RAW_MANIFEST:raise RuntimeError('Original manifest changed during metadata repair')
 for record in source_records:
  if sha(ROOT.joinpath(*record['parent_npz'].split('/')))!=record['parent_npz_sha256']:raise RuntimeError(f'Parent changed while writing sidecar: {record["parent_npz"]}')
 report={'task_id':'TASK_OPTILAND_FIVE_FIBER_ADAPTATION_20261109_01','scope':'Metadata-only source index repair; no optical trace or science npz mutation','original_run_manifest_path':RAW_MANIFEST.relative_to(ROOT).as_posix(),'original_run_manifest_sha256':EXPECTED_RAW_MANIFEST,'original_run_manifest_file_count':len(oldmanifest['files']),'mapping':'ray_id = wavelength_index*(core_count*pupil_count) + core_index*pupil_count + pupil_index; source fields are wavelength-major, core field-major, pupil-minor, matching make_rays. core_xy_unique_duv_mm is before the single -15 degree transform; pupil_xy_unique_mm is in the entrance pupil plane. Exact wavelength is wavelengths_nm[wavelength_index].','legacy_fields_deprecated':['parent core_xy_mm is preserved byte-for-byte but is invalid as a per-ray core coordinate lookup for central_ray_hits and direct_worst_order files; use sidecar unique core coordinates indexed by core_index.','parent pupil_xy_mm remains row-aligned and passed source-index comparison; sidecar stores a unique pupil lookup to make indexing explicit.'],'source_lmn_check':'For each parent, recomputed only the source direction-cosine initializer from the unique core fields and pupil points, with no optical surface trace; compared row-wise against preserved native source_lmn.','parents':source_records}
 dest=OUT/'source_index_v2_manifest.json';dest.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
 print(json.dumps({'sidecars':len(source_records),'manifest':dest.relative_to(ROOT).as_posix(),'manifest_sha256':sha(dest),'max_source_residual':max(x['source_lmn_max_abs_component_residual'] for x in source_records),'max_pupil_residual':max(x['pupil_xy_max_abs_residual'] for x in source_records),'min_legacy_core_mismatch':min(x['legacy_core_xy_max_abs_mismatch'] for x in source_records)},indent=2),flush=True)
if __name__=='__main__':main()
