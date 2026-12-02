"""Run unchanged local mode readback and require a new-account GPU control."""
from pathlib import Path
import argparse
import json
import subprocess
import sys


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--snapshot',type=Path,required=True);ap.add_argument('--job',required=True)
    args=ap.parse_args();out=args.snapshot/'output'
    assert args.job.isdigit()
    control=json.loads((out/f'migration_control_{args.job}.json').read_text(encoding='utf-8'))
    assert control['passed'] and control['job_id']==args.job and control['unchanged_scientific_inputs']
    assert not list(out.glob('migration_failure_*.json'))
    root=Path(__file__).resolve().parents[3]
    verifier=root/'work/02_analysis_code/system_realism_stage2_modes_run_20261019_v1/verify_modes.py'
    subprocess.run([sys.executable,str(verifier),'--snapshot',str(args.snapshot)],check=True)
    report=json.loads((args.snapshot/'mode_readback.json').read_text())
    assert report['mode_cache_entries']>=control['seed_cache'] and len(report['groups'])>=control['seed_groups']
    target=args.snapshot/'migration_readback.json'
    with target.open('x',encoding='utf-8') as stream:
        json.dump(dict(passed=True,job_id=args.job,migration_control=control,mode_cache_entries=report['mode_cache_entries'],
                       completed_groups=len(report['groups']),continuation=report['continuation'],
                       fullband_qualified=False,production_release=False),stream,indent=2)


if __name__=='__main__':main()
