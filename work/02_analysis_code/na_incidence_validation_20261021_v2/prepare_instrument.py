"""Runs only on cloud inside the locked numerical job; frozen CPU instrument."""
import importlib.util
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
OLD = Path('/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1')
FROZEN = OLD/'payload/dependencies/system_realism_stage01_20261017_v2/frozen_snapshot'


def prepare():
    sys.path.insert(0, str(FROZEN/'work/02_analysis_code/gpu_acc/v16_optimizer'))
    sys.path.insert(0, str(FROZEN/'work/02_analysis_code/gpu_acc'))
    from eq99x_spectrometer import Eq99xNumpyStrictSpectrometerBackend
    config = json.loads((HERE/'config.json').read_text())
    path = FROZEN/'work/04_results_and_datasets/height_identifiability_20260915_inputs/input.npz'
    with np.load(path, allow_pickle=False) as data:
        original = json.loads(data['config_json'].item())
        margin = float(data['margin'])  # already nanometres, per original instrument()
    original['INTERNAL_WAVELENGTH_STEP_NM'] = config['internal_step_nm']
    original['SPECTROMETER']['ILS_FWHM_NM'] = config['ils_fwhm_nm']
    axis = config['reported_start_nm']+np.arange(20001)*config['reported_step_nm']
    model = Eq99xNumpyStrictSpectrometerBackend(axis/1000, original, margin).model
    internal = model.internal_nm
    assert internal[0] > 190 and internal[-1] < 610
    assert np.all(np.isfinite(model.electron_weight))
    left = np.clip(np.searchsorted(internal, axis)-1, 0, len(internal)-2)
    alpha = (axis-internal[left])/(internal[left+1]-internal[left])
    directory = HERE/'data'; directory.mkdir(exist_ok=True)
    np.savez_compressed(directory/'instrument.npz', axis_nm=axis, internal_nm=internal,
        electron_weight=model.electron_weight, left=left, alpha=alpha)
    meta = dict(internal_step_nm=float(model.internal_step_nm), sigma_nm=float(model.ils_sigma_nm),
        truncate_sigma=float(model.ils_truncate_sigma), exposure_ratio=float(model.exposure_ratio),
        source='frozen EQ99X source/QE/throughput/photon weighting',
        original_input=str(path), original_config=original,
        internal_points=len(internal), reported_points=len(axis))
    (directory/'instrument.json').write_text(json.dumps(meta, indent=2))
    return meta

if __name__ == '__main__':
    print(json.dumps(prepare(), indent=2))
