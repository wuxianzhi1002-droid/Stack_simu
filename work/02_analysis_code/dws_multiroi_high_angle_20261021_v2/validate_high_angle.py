"""Check high-angle local ROI derivative against half/double finite steps."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
import high_angle as m

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args()
    if a.output.exists():raise SystemExit('Preserve prior output')
    manifest=json.loads((m.ROOT/'work/04_results_and_datasets/tmm_only_1688228/gpu/manifest.json').read_text(encoding='utf-8'))
    b=m.old.SpatialBackend(manifest['configuration'],backend='numpy-diagnostic')
    u=np.array([m.C['truth_gap_um'],*m.C['truth_angles_deg']]); scales=np.array([.001,.001,.001])
    base=np.array([1e-4,1e-5,1e-5]); rows=[]
    for f in [.5,1.,2.]:
        step=base*f
        J=np.column_stack([((b.host(b.proxy_device(u+np.eye(3)[j]*step[j]))-
                            b.host(b.proxy_device(u-np.eye(3)[j]*step[j])))/(2*step[j])*scales[j]).ravel()
                           for j in range(3)])
        sv=np.linalg.svd(J,compute_uv=False)
        cov=np.linalg.inv(J.T@J)
        rows.append({'step_multiplier':f,'singular_values':sv.tolist(),
                     'sigma_nrad_for_white_1e_minus4':(np.sqrt(np.diag(cov))[1:]*1e-4*scales[1:]*m.DEG_TO_NRAD).tolist()})
    arr=np.array([r['sigma_nrad_for_white_1e_minus4'] for r in rows])
    result={'rows':rows,'max_relative_spread':float(np.max(np.ptp(arr,axis=0)/arr[1])),
            'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    a.output.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
