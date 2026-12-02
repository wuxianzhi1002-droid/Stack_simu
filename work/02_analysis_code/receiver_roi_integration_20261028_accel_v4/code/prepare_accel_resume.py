#!/usr/bin/env python3
"""Prepare a read-only r17 node-cache index for the independent accelerator run."""
import argparse,hashlib,json,os,shutil,tempfile
from pathlib import Path
import numpy as np
TASK='TASK_RECEIVER_ROI_INTEGRATION_20261027_01'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def atomic(p,obj):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf-8');os.replace(t,p)
def preserve_selection(source,destination):
 source=Path(source);destination=Path(destination)
 if not source.is_file():raise FileNotFoundError('legacy selection missing')
 source_hash=sha(source);destination.parent.mkdir(parents=True,exist_ok=True)
 if destination.exists():
  if sha(destination)!=source_hash:raise RuntimeError('new output selection exists and differs; preserve it')
 else:shutil.copy2(source,destination)
 if sha(destination)!=source_hash:raise RuntimeError('copied selection SHA mismatch')
 return source_hash
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--new-root',type=Path,required=True);ap.add_argument('--old-root',type=Path,required=True);ap.add_argument('--run-id',default='run_20261027_01');a=ap.parse_args()
 newroot=a.new_root.resolve();oldroot=a.old_root.resolve()
 if not newroot.is_dir() or not oldroot.is_dir():raise FileNotFoundError('both version roots must already exist')
 ni=read(newroot/'receiver_package_identity.json');nm=read(newroot/'receiver_package_manifest.json')
 oi=read(oldroot/'receiver_package_identity.json');om=read(oldroot/'receiver_package_manifest.json')
 if ni.get('task_id')!=TASK or ni.get('package_version')!=nm.get('version') or oi.get('task_id')!=TASK or oi.get('package_version')!='v4r17' or om.get('version')!='v4r17':raise RuntimeError('package lineage mismatch')
 for rel,r in om['files'].items():
  q=oldroot/rel
  if not q.is_file() or q.stat().st_size!=r['size_bytes'] or sha(q)!=r['sha256']:raise RuntimeError('old package file changed: '+rel)
 for rel in ('data/native_input_manifest.json','code/config.json','receiver_config.json'):
  if sha(oldroot/rel)!=sha(newroot/rel):raise RuntimeError('physics input differs between versions: '+rel)
 oldout=oldroot/'runs'/a.run_id/'output';newout=newroot/'runs'/a.run_id/'output'
 selection=oldout/'p2_calibration'/'selection.json';destination=newout/'p2_calibration'/'selection.json'
 if not selection.is_file():raise FileNotFoundError('r17 selected-case record missing')
 oldconts={};cases={}
 for caseid in ('A_D47','B0','A_Yp'):
  pf=oldout/'spectra'/caseid/'continuation.json'
  if not pf.is_file():continue
  cont=read(pf);oldconts[caseid]={'path':str(pf),'sha256':sha(pf),'signature':cont.get('signature'),'status':cont.get('status')}
  records={}
  for wavelength in cont.get('completed_knots_nm',[]):
   w=float(wavelength);npz=oldout/'spectra'/caseid/'nodes'/f'node_{w:09.3f}.npz';mf=npz.with_suffix('.json')
   if not npz.is_file() or not mf.is_file():raise RuntimeError(f'listed cache node lacks complete pair: {caseid} {w}')
   m=read(mf)
   if m.get('signature')!=cont.get('signature') or m.get('case_id')!=caseid or float(m.get('wavelength_nm'))!=w or m.get('array_sha256')!=sha(npz):raise RuntimeError(f'cache node identity/SHA mismatch: {caseid} {w}')
   for key,rel in (('native_manifest_sha256','data/native_input_manifest.json'),('receiver_config_sha256','receiver_config.json'),('model_config_sha256','code/config.json')):
    if m.get(key)!=sha(newroot/rel):raise RuntimeError(f'cache input binding mismatch: {caseid} {w} {key}')
   if m.get('selection_sha256')!=sha(selection):raise RuntimeError(f'cache selection binding mismatch: {caseid} {w}')
   with np.load(npz,allow_pickle=False) as z:
    if not all(k in z.files for k in ('gram','reference','base_phi','wavelength_nm')):raise RuntimeError(f'cache arrays missing fields: {caseid} {w}')
    g=z['gram'];ref=z['reference'];phi=np.asarray(z['base_phi']);nw=np.asarray(z['wavelength_nm'])
    if g.shape!=(5,13,13) or g.dtype!=np.complex128 or ref.shape!=(5,) or phi.shape!=() or nw.shape!=() or not np.isfinite(g).all() or not np.isfinite(ref).all() or not np.isfinite(phi).all() or not np.isfinite(nw).all() or float(nw)!=w or float(m.get('wavelength_nm'))!=w:raise RuntimeError(f'invalid cache arrays or wavelength binding: {caseid} {w}')
   records[f'{w:.3f}']={'source_npz':str(npz),'source_json':str(mf),'source_npz_sha256':sha(npz),'source_json_sha256':sha(mf),'source_signature':cont['signature']}
  cases[caseid]=records
 newout.mkdir(parents=True,exist_ok=True)
 selection_hash=preserve_selection(selection,destination)
 index={'task_id':TASK,'new_package_version':ni['package_version'],'source_package_version':'v4r17','source_package_manifest_sha256':sha(oldroot/'receiver_package_manifest.json'),'source_package_identity_sha256':sha(oldroot/'receiver_package_identity.json'),'source_run_id':a.run_id,'source_output':str(oldout),'source_selection_sha256':sha(selection),'source_continuations':oldconts,'selection_sha256':selection_hash,'cache_policy':'read-only imported NPZ/JSON; old metadata is never rewritten; per-node hashes and physics-input identities are checked on each use','cases':cases}
 atomic(newout/'accel_cache_import_index.json',index)
 print(json.dumps({'index_path':str(newout/'accel_cache_import_index.json'),'index_sha256':sha(newout/'accel_cache_import_index.json'),'imported_nodes':{k:len(v) for k,v in cases.items()},'selection_sha256':sha(destination)},indent=2))
if __name__=='__main__':main()
