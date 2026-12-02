"""Web entry: verify frozen seven-parameter kernels before the existing pilot.
Only observations and output paths enter; no generated structure initialization.
"""
import argparse
import hashlib
from pathlib import Path
from types import SimpleNamespace
import run_stage2

EXPECTED = {
    'unknown_backend.py':'0af9e055d9fcf9c4ea3858b007083e58f97d1b92ab0000b1d40653bcd147935d',
    'run_stage2.py':'82a3123b60f207c122746dae62717a692b26a37aa70aed45f7cb016d3ad9bbcd',
}

def main():
    for name,digest in EXPECTED.items():
        if hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()!=digest:
            raise RuntimeError('Seven-parameter source changed: '+name)
    parser=argparse.ArgumentParser()
    parser.add_argument('--observations',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args()
    run_stage2.main(SimpleNamespace(observations=a.observations,output=a.output,generations=40,local_nfev=100))

if __name__=='__main__':main()
