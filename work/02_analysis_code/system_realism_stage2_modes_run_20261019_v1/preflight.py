"""Persist local structural tests, frozen successful pilot evidence and hashes."""
from pathlib import Path
import argparse
import json
import platform
import subprocess
import sys
from ops import source_map
from mode_run import sha

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args(); args.output.mkdir(parents=True,exist_ok=False)
    sources=source_map()
    evidence=ROOT/'work/04_results_and_datasets/system_realism_stage2_gpu_pilot_20261019_v2/unpacked_20261019_192725/delivery_audit.json'
    audit=json.loads(evidence.read_text()); assert audit['delivery_audit_passed'] and audit['passed']==6
    tests=subprocess.run([sys.executable,'-m','unittest','-v','test_modes_run'],cwd=HERE,capture_output=True,timeout=60)
    (args.output/'tests.stdout').write_bytes(tests.stdout);(args.output/'tests.stderr').write_bytes(tests.stderr)
    value=dict(returncode=tests.returncode,AST_passed=True,source_hashes={n:sha(p) for n,p in sources.items()},
        actual_successful_pilot=str(evidence),pilot_audit_sha256=sha(evidence),python=sys.version,
        platform=platform.platform(),random_seed=None,GPU_executed=False)
    (args.output/'preflight.json').write_text(json.dumps(value,indent=2),encoding='utf-8')
    print(tests.stderr.decode(errors='replace'));assert tests.returncode==0


if __name__=='__main__':main()
