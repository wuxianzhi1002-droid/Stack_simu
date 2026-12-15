"""Formal validation, isolated source imports, no reliance on existing bytecode."""
from pathlib import Path
import hashlib,sys,json,os,subprocess
D=Path(__file__).resolve().parent
R=D.parents[2]
O=R/'work/04_results_and_datasets'/D.name
O.mkdir(exist_ok=True)
report=R/'wiki/04_Experiments/Sparse_Wavelength_TwoArm_Optiland_Opt250_20261215_v5.md'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,t):p.write_text(json.dumps(t,indent=2,ensure_ascii=False),encoding='utf8')
def read(p):return json.loads(p.read_text(encoding='utf8'))
def inputs():
 d={}
 for p in O.glob('inputs_*.json'):
  for k,y in read(p).items():
   assert d.setdefault(k,y)==y
 return d
def run(name,*args):
 return subprocess.run([sys.executable,'-B','-X','pycache_prefix='+str(O/'no_cache'),str(D/(name+'.py')),*args],check=True)
lock=O/'preflight.json'
if __name__=='__main__':
 action=sys.argv[1]
 if action=='discover':
  run('base')
  run('flux')
  run('mechanics')
  run('dispersion')
  d=inputs()
  assert all(sha(R/k)==v for k,v in d.items())
  save(lock,d)
  print(len(d))
 if action in ['opt','aux','finish']:
  before=read(lock)
  assert all(sha(R/k)==v for k,v in before.items())
  if action=='opt':run('fast',sys.argv[2])
  if action=='aux':
   for name in ['illum','mechanics','envelopes','tolerance','diffraction','ghost','wedge','control','dispersion']:
    print(name,flush=True)
    run(name)
  if action=='finish':
   for name in ['flux','review','plots']:run(name)
 if action=='seal':
  before=read(lock)
  after={k:sha(R/k) for k in before}
  missing=set(inputs())-set(before)
  print('missing',missing)
  assert not missing and before==after
  save(O/'frozen_input_hashes.json',dict(count=len(before),changes=0,before=before,after=after))
  manifest=O/'manifest_sha256.json'
  paths=[report,*D.rglob('*'),*O.rglob('*'),R/'wiki/log.md',R/'wiki/sources.md',R/'wiki/05_CodeNotes/Analysis_Code_Function_Index.md']
  save(manifest,{p.relative_to(R).as_posix():sha(p) for p in paths if p.is_file() and p!=manifest})
  assert all(sha(R/k)==v for k,v in read(manifest).items())
  print(len(before),len(read(manifest)),sha(manifest))
