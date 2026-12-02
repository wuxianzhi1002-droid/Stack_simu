"""Mechanical isolated orchestration repair; preserve failed v2 snapshot."""
from pathlib import Path
import shutil
SOURCE=Path(__file__).parent;TARGET=SOURCE.with_name('multi_roi_stage3_expanded_20261014_v3')
TARGET.mkdir(exist_ok=False)
for p in SOURCE.iterdir():
    if p.is_file() and p.suffix in ('.py','.json','.sbatch') and p.name not in ('submission.json','freeze_manifest.json','prepare_v3.py'):
        shutil.copyfile(p,TARGET/p.name)
p=TARGET/'run_batch.py';s=p.read_text(encoding='utf-8')
s=s.replace('def main(out):','def main(out,case_id=None):')
s=s.replace("    for index,case in enumerate(design['cases']):", "    selected=[c for c in design['cases'] if case_id is None or c['id']==case_id]\n    if not selected:raise ValueError('Unknown case id')\n    for index,case in enumerate(selected):")
s=s.replace("    subprocess.run([sys.executable,str(HERE/'run_noise.py')", "    if case_id is None:subprocess.run([sys.executable,str(HERE/'run_noise.py')")
s=s.replace("parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);main(parser.parse_args().output)","parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);parser.add_argument('--case');args=parser.parse_args();main(args.output,args.case)")
p.write_text(s,encoding='utf-8',newline='\n')
p=TARGET/'wide_backend.py';s=p.read_text(encoding='utf-8')
s=s.replace('    def configuration(self,u):', '''    def node(self,wavelength_nm,u,normalized=True):
        import json,os
        if self.gpu:
            free,total=self.xp.cuda.runtime.memGetInfo()
            print(json.dumps(dict(stage='node_preflight',pid=os.getpid(),wavelength_nm=float(wavelength_nm),
                free_VRAM=int(free),total_VRAM=int(total),pool_used=int(self.xp.get_default_memory_pool().used_bytes()),
                pool_reserved=int(self.xp.get_default_memory_pool().total_bytes()))),flush=True)
        value=super().node(wavelength_nm,u,normalized)
        self.synchronize()
        return value
    def configuration(self,u):''')
p.write_text(s,encoding='utf-8',newline='\n')
p=TARGET/'remote_batch.sbatch';s=p.read_text(encoding='utf-8').replace('--time=12:00:00','--time=01:00:00').replace('multi_roi_stage3_expanded_20261014_v2','multi_roi_stage3_expanded_20261014_v3')
s=s.replace('"$PYTHON" "$CODE/run_batch.py" --output "$PWD/work/04_results_and_datasets/multi_roi_stage3_expanded_${SLURM_JOB_ID}"',
 '"$PYTHON" -u -X faulthandler "$CODE/run_chunk.py" --output "$PWD/work/04_results_and_datasets/multi_roi_stage3_expanded_resume_v3"')
p.write_text(s,encoding='utf-8',newline='\n')
print('Prepared fresh-process / one-hour v3; unchanged physical and inverse kernels')
