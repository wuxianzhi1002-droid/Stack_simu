"""Repair only local Windows long-path readback; keep v2/failures unchanged.

Reuses the exact v2 immutable-archive audit and physical analysis with an
extended Windows path. No remote operations, numerical propagation or submit.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import os
import platform
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--snapshot',type=Path,required=True)
    args=parser.parse_args();normal=args.snapshot.resolve()
    snapshot=Path('\\\\?\\'+str(normal)) if os.name=='nt' and not str(normal).startswith('\\\\?\\') else normal
    assert (snapshot/'checkpoint_manifest.json').is_file()
    assert not (snapshot/'checkpoint_readback.json').exists(),'Do not overwrite an existing readback'
    source=ROOT/'work/02_analysis_code/system_realism_stage2_modes_analysis_20261019_v2/collect_and_analyze.py'
    spec=importlib.util.spec_from_file_location('frozen_checkpoint_reader_v2',source)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    with (snapshot/'longpath_readback_environment.json').open('x',encoding='utf-8') as stream:
        json.dump(dict(python=sys.version,numpy=np.__version__,platform=platform.platform(),
            working_directory=str(ROOT),snapshot=str(normal),extended_path=str(snapshot),
            prior_reader_sha256=sha(source),repair_wrapper_sha256=sha(Path(__file__)),
            command=sys.argv,scope='Windows path-only local readback repair; scientific files unchanged'),stream,indent=2)
    groups,report=module.audit(snapshot)
    module.analyze(snapshot,groups,report)


if __name__=='__main__':main()
