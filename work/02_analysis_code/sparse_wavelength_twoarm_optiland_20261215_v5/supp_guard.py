from certify import *
def verify():
 frozen=read(O/'inputs_before_run.json')
 assert all(sha(R/k)==v for k,v in frozen.items())
 return frozen
if __name__=='__main__':
 from shutil import copyfile
 current=verify()
 if sys.argv[1]=='before':
  original=O/'manifest_sha256.json'
  assert sha(original)=='639196d9c3e9356a03d3fcc8a850858826cdafa53775bbd59d6b105d745550ef'
  mismatches=[k for k,v in read(original).items() if sha(R/k)!=v]
  print(mismatches)
  assert not [k for k in mismatches if not k.startswith('wiki/')]
  save(O/'supp_before.json',current)
  for p in [original,report,D/'REPRODUCE.md']:
   dest=O/('prior_'+p.name)
   assert not dest.exists()
   copyfile(p,dest)
 else:
  assert current==read(O/'supp_before.json')
  assert not set(inputs())-set(current)
  save(O/'frozen_input_hashes.json',dict(count=len(current),before=current,after={k:sha(R/k) for k in current},changes=0))
  manifest=O/'manifest_sha256.json'
  paths=[report,*D.rglob('*'),*O.rglob('*'),R/'wiki/log.md',R/'wiki/sources.md',R/'wiki/05_CodeNotes/Analysis_Code_Function_Index.md']
  save(manifest,{p.relative_to(R).as_posix():sha(p) for p in paths if p.is_file() and p!=manifest})
  assert all(sha(R/k)==v for k,v in read(manifest).items())
  print(len(current),len(read(manifest)),sha(manifest),sha(O/'frozen_input_hashes.json'),sha(report))
