"""Collect each physical wavelength in one non-destructive SSH tar stream."""
import argparse,hashlib,json,subprocess,time,tarfile,io
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/collected_wave_archives_01';REMOTE='/mnt/stack_simu_data/STACK_simu/michelson_5roi_gpu_20261125_v1/output/gpu_fullband_01';CFG='C:/Users/wuxianzhi/paratera_config';p=argparse.ArgumentParser();p.add_argument('--wavelength',type=float,action='append');a=p.parse_args();O.mkdir(parents=True,exist_ok=True)
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
rows=[]
for mf in sorted(D.glob('field_*.json')):
 w=float(mf.stem.split('_')[1]);
 if a.wavelength and w not in a.wavelength:continue
 tag=('%09.3f'%w).replace('.','p');name='wave_'+tag;archive=O/(name+'.tar');rec={'wavelength_nm':w,'status':'unknown'}
 try:
  if not archive.exists():
   temp=O/(name+'.incoming_'+str(time.time_ns())+'.tar');cmd=['ssh','-F',CFG,'-o','BatchMode=yes','-o','ConnectTimeout=12','-o','StrictHostKeyChecking=yes','GPU-cloud4090','tar -C '+REMOTE+' -cf - '+name]
   with temp.open('xb') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.PIPE)
   if r.returncode:raise RuntimeError('remote tar failure, partial retained: '+str(temp)+' '+r.stderr.decode(errors='replace'))
   temp.rename(archive)
  with tarfile.open(archive,'r') as t:
   members={x.name:x for x in t.getmembers() if x.isfile()};meta=json.loads(mf.read_text(encoding='utf8'));assert len(meta['source_tables']['5'])==25
   for point in meta['source_tables']['5']:
    prefix=name+'/'+point['id']+'/'
    for pol in (0,1):
     r=json.load(t.extractfile(members[prefix+f'pol{pol}.json']));h=hashlib.sha256()
     with t.extractfile(members[prefix+f'pol{pol}.npz']) as q:
      for b in iter(lambda:q.read(1048576),b''):h.update(b)
     assert h.hexdigest()==r['checkpoint_sha256'];assert min(x['max_error'] for x in r['attempts'])<1e-3
    report=json.load(t.extractfile(members[prefix+'report.json']));assert report['mode']==point['id'] and report['wavelength_nm']==w
  rec.update(status='verified',archive=str(archive.relative_to(ROOT)).replace(chr(92),'/'),archive_sha256=sha(archive),modes=25,polarizations=2)
 except Exception as e:rec.update(status='failed_or_incomplete',error=repr(e))
 rows.append(rec);print(json.dumps(rec),flush=True)
with (O/('manifest_'+str(time.time_ns())+'.json')).open('x',encoding='utf8') as f:json.dump({'scope':'Per-wavelength raw checkpoint archives with every source-mode/polarization hash checked; no extraction, no overwrite.','rows':rows},f,indent=2)
