from certify import *
import runpy,importlib.machinery as machinery
initial=O/'inputs_before_run.json'
if sys.argv[1]=='prepare':
 d=inputs()
 for p in [D.parent/'external_fts_high_throughput_optiland_20261208_v3/polarized_paths.py',O.parent/'external_fts_high_throughput_optiland_20261208_v3/spectral_transfer_v3.npz',D.parent/'external_fts_high_throughput_optiland_20261208_v2/geometry_solids.py',D.parent/'external_fts_high_throughput_optiland_20261208_v2/audit_v1.py']:
  d[p.relative_to(R).as_posix()]=sha(p)
 assert all(sha(R/k)==v for k,v in d.items())
 save(initial,d)
 print(len(d))
 sys.exit()
snapshot=read(initial)
assert all(sha(R/k)==v for k,v in snapshot.items())
# Bypass cached bytecode only for project modules.
loader=machinery.SourceFileLoader
old=loader.get_code
def code(self,name):
 if self.path.startswith(str(R)) and '06_environment' not in self.path:
  return self.source_to_code(self.get_data(self.path),self.path)
 return old(self,name)
loader.get_code=code
mode=sys.argv[1]
sys.argv=[str(D/('validate_'+mode+'.py'))]
from base import op,ko,history,dump
original=(op.trace_flat_plate,op.trace_flat_mirror,op.trace_oap45,ko.launch_eq99x_rays,ko.trace_flat_plate)
for stage in {'0':['fast'],'1':['fast'],'tools':['illum','mechanics','envelopes','tolerance','diffraction','ghost','wedge','control','dispersion'],'final':['flux','review','plots']}[mode]:
 print(stage,flush=True)
 if stage=='fast':sys.argv.append(mode)
 runpy.run_path(str(D/(stage+'.py')),run_name='__main__')
 op.trace_flat_plate,op.trace_flat_mirror,op.trace_oap45,ko.launch_eq99x_rays,ko.trace_flat_plate=original
assert not (set(history)-set(snapshot)),set(history)-set(snapshot)
assert all(sha(R/k)==v for k,v in snapshot.items())
dump('verified_'+mode+'.json',dict(before_after_identical=True,read_count=len(history)))
