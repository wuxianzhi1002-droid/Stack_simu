"""Non-destructive explicit allowlist bundle; excludes environments/big datasets."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile
from source_bridge import ROOT, ANALYSIS, verify_sources


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--output',type=Path,required=True); args=parser.parse_args()
    if args.output.exists(): raise ValueError('Bundle exists; use a fresh filename')
    verify_sources()
    files=set()
    def add(p):
        p=Path(p)
        if not p.is_file(): raise FileNotFoundError(p)
        files.add(p)
    own=Path(__file__).parent
    for pattern in ['*.py','*.txt','*.sbatch']:
        for p in own.glob(pattern): add(p)
    for relative in [
        'open_optics_validation_20261002/interfaces.py','open_optics_validation_20261002/run_validation.py',
        'open_optics_validation_20261002/fullband_limit.py','open_optics_tilt_relay_20261002/spatial.py',
        'optical_spectrum_web_multi_roi_20261009/simulator.py',
        'optical_spectrum_web_multi_roi_20261009/continuous_receiver.py',
        'multi_roi_known_film_fullband_20261009/run.py','tmm_joint_inversion_v10.py',
        'gpu_acc/v16_optimizer/eq99x_spectrometer.py','gpu_acc/v10_gpu/__init__.py']:
        add(ANALYSIS/relative)
    for folder in ['gpu_acc/v10_gpu/backend','gpu_acc/v10_gpu/spectrometer']:
        for p in (ANALYSIS/folder).glob('*.py'): add(p)
    add(ROOT/'work/04_results_and_datasets/height_identifiability_20260915_inputs/input.npz')
    original=ROOT/'work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01'
    generation=json.loads((original/'generation.json').read_text(encoding='utf-8'))
    config={**generation['configuration'],'gap_um':generation['truth_parameters'][0],
            'beta_x_deg':generation['truth_parameters'][1],'beta_y_deg':generation['truth_parameters'][2]}
    key=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()[:20]
    reference=original/f'spatial_{key}.npz'
    add(reference); add(original/f'nodes_{key}/configuration.json'); add(original/'observations.npz')
    # Never includes generation.json or truth metadata in inversion inputs.
    manifest={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(args.output,'w',zipfile.ZIP_DEFLATED) as archive:
        for p in sorted(files): archive.write(p,str(p.relative_to(ROOT)).replace('\\','/'))
        archive.writestr('deployment_manifest.json',json.dumps(dict(files=manifest,
            reference_cache=str(reference.relative_to(ROOT)).replace('\\','/'),
            scope='Explicit code/dependency/input/CPU-reference allowlist; originals unchanged'),indent=2))
    print(json.dumps(dict(bundle=str(args.output),bytes=args.output.stat().st_size,files=len(files),reference_cache=str(reference))))


if __name__=='__main__': main()
