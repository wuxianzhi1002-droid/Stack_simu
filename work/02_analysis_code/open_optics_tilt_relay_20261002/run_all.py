"""Run every test in a NEW output directory; expected failed branches retained.

Use this project validation venv. --resume is explicit; never points to formal
datasets. Independent stages are still run when the coarse spectral branch is
rejected. Refined gates must pass before paired inversion can run.
"""
import argparse,json,subprocess,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);ap.add_argument('--resume',action='store_true');a=ap.parse_args()
    out=Path(a.out).resolve()
    if out.exists() and any(out.iterdir()) and not a.resume:raise RuntimeError('Use a new output directory, or explicitly --resume')
    out.mkdir(parents=True,exist_ok=True)
    def run(script,*args,expected_report=None):
        result=subprocess.run([sys.executable,str(HERE/script),*args,'--out',str(out)],cwd=ROOT)
        if result.returncode:
            if expected_report and (out/expected_report).exists():
                report=json.loads((out/expected_report).read_text())
                if report.get('nominal_pass') is False:
                    print('Rejected branch retained:',expected_report,flush=True);return
            raise RuntimeError(f'{script} failed without a documented rejected branch')
    run('run_tests.py','gates')
    run('run_tests.py','spatial')
    run('run_tests.py','spectral',expected_report='spectral_gate.json')
    run('factor_gate.py',expected_report='spectral_gate_factored.json')
    run('extra_checks.py')
    run('pupil_refine.py')
    run('refine_spectral.py')
    run('refine_grid.py')
    run('smooth_branch.py')
    run('paired.py','fullband')
    run('paired.py','fullband','--variant','smooth')
    run('paired.py','sensitivity')
    subprocess.run([sys.executable,str(HERE/'run_tests.py'),'gates','--out',str(out/'final_kernel_recheck')],cwd=ROOT,check=True)
    run('deliver.py')

if __name__=='__main__':main()
