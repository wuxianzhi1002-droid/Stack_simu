"""Generate an oracle-free wavelength-residual sample pool with the V18 mechanism."""
from __future__ import annotations
import argparse, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve(); GPU_ROOT=HERE.parents[1]; ANALYSIS=GPU_ROOT.parent; WORK=ANALYSIS.parent
SIM=WORK/"01_simulation_models/01_Lumerical_Workflow"
for entry in (SIM,ANALYSIS,GPU_ROOT):
    if str(entry) not in sys.path: sys.path.insert(0,str(entry))
import main_v10

VERSION="v20_independent_high_order_pool"
COUNT=32
SEED_BASE=202609090000
EXPECTED_MAIN_V10="bc4720702773871b8071e3aa46c73fc581f1f0b499a4aaef3c4788c162baae73"

def sha_bytes(x): return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def sha_file(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def scalar(data,key): return np.asarray(data[key]).item()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input-dir",type=Path,required=True);p.add_argument("--output-dir",type=Path,required=True)
    p.add_argument("--count",type=int,default=COUNT);p.add_argument("--seed-base",type=int,default=SEED_BASE)
    a=p.parse_args(); paths=sorted(a.input_dir.resolve().glob("static_spectrum_combined_in_spec_r*.npz"))
    if len(paths)!=50: raise RuntimeError(f"expected 50 V18 inputs, got {len(paths)}")
    if a.count<2: raise ValueError("pool count must be at least two")
    with np.load(paths[0],allow_pickle=False) as data: axis=np.asarray(data["reported_wavelengths_nm"],dtype=np.float64)
    if axis.shape!=(20001,) or axis[0]!=200.0 or axis[-1]!=600.0: raise RuntimeError("V18 axis contract changed")
    source=SIM/"main_v10.py"; source_hash=sha_file(source)
    if source_hash!=EXPECTED_MAIN_V10: raise RuntimeError("main_v10 generator source changed")
    maximum=float(main_v10.NOISE_LEVELS["in_spec"]["calibration_residual_max_nm"])
    corr=float(main_v10.CONFIG["CALIBRATION_RESIDUAL_CORRELATION_LENGTH_NM"])
    seeds=np.arange(int(a.seed_base),int(a.seed_base)+int(a.count),dtype=np.int64)
    curves=[];peaks=[]
    # Pool is completely generated before any true residual is loaded.
    for seed in seeds:
        rng=np.random.default_rng(int(seed))
        peak=main_v10.positive_level_value(maximum,"in_spec",rng)
        curve=main_v10.smooth_curve_with_peak(axis,peak,corr,rng)
        curves.append(curve);peaks.append(peak)
    curves=np.asarray(curves,dtype=np.float64);peaks=np.asarray(peaks,dtype=np.float64)
    pool_hashes=[sha_bytes(row) for row in curves]
    frozen_pool_hash=sha_bytes(curves)
    # Post-generation exclusion audit only; no rejection/resampling or curve modification.
    true_hashes=[];true_seeds=[];distances=[]
    for path in paths:
        with np.load(path,allow_pickle=False) as data:
            true=np.asarray(data["spectrometer_axis_high_order_error_nm"],dtype=np.float64)
            true_hashes.append(sha_bytes(true));true_seeds.append(int(scalar(data,"random_seed")))
            distances.append(np.sqrt(np.mean((curves-true[None,:])**2,axis=1)))
    distances=np.asarray(distances)
    exact=set(pool_hashes)&set(true_hashes)
    if exact: raise RuntimeError("oracle residual entered independent pool")
    if set(map(int,seeds))&set(true_seeds): raise RuntimeError("pool seeds overlap V18 realization seeds")
    out=a.output_dir.resolve();out.mkdir(parents=True,exist_ok=False)
    weights=np.full(a.count,1.0/a.count,dtype=np.float64)
    np.savez_compressed(out/"v20_independent_residual_pool.npz",
        version=np.asarray(VERSION),reported_wavelengths_nm=axis,nuisance_curves_nm=curves,
        nuisance_seeds=seeds,nuisance_weights=weights,target_peak_nm=peaks,
        noise_level=np.asarray("in_spec"),calibration_residual_max_nm=np.asarray(maximum),
        amplitude_fraction_range=np.asarray([0.8,1.0]),correlation_length_nm=np.asarray(corr),
        mechanism=np.asarray("V18 Gaussian-smoothed random curve; remove constant+linear; peak normalize"),
        pool_generated_before_oracle_audit=np.asarray(True),main_v10_sha256=np.asarray(source_hash),
        pool_bundle_sha256=np.asarray(frozen_pool_hash))
    manifest={"version":VERSION,"created_utc":datetime.now(timezone.utc).isoformat(),"overall":"PASS",
        "count":a.count,"seed_base":int(a.seed_base),"seeds":seeds.tolist(),"weights":"uniform empirical 1/M",
        "band_nm":[200.0,600.0],"points":len(axis),"correlation_length_nm":corr,
        "calibration_residual_max_nm":maximum,"amplitude_fraction_range":[0.8,1.0],
        "actual_peak_nm":{"min":float(peaks.min()),"mean":float(peaks.mean()),"max":float(peaks.max())},
        "mechanism":"unchanged V18 high-order mechanism: normal control noise -> Gaussian smoothing -> interpolation -> remove constant/linear -> peak normalization",
        "pool_generated_before_oracle_audit":True,"no_rejection_or_resampling_after_oracle_audit":True,
        "pool_seed_overlap_with_v18":False,"oracle_hash_match_count":0,
        "minimum_pool_to_oracle_curve_rmse_nm":float(distances.min()),
        "pool_bundle_sha256":frozen_pool_hash,"pool_curve_sha256":pool_hashes,
        "main_v10_path":str(source),"main_v10_sha256":source_hash,
        "input_files_checked":50,"scope_guard":"True realization curves are loaded only after pool freeze for exclusion audit; never used to create, alter, weight, or select pool curves."}
    (out/"v20_independent_residual_pool_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(json.dumps({k:manifest[k] for k in ("overall","count","actual_peak_nm","pool_seed_overlap_with_v18","oracle_hash_match_count","minimum_pool_to_oracle_curve_rmse_nm","pool_bundle_sha256")},indent=2))
if __name__=="__main__": main()
