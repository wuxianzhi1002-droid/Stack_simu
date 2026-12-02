"""Short-array regression of new blocked reconstruction, without disturbing the running task."""
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from run import ROOT, OUT, FullBand, pilot

u=np.array([100.173,.0011,-.0007])
window=FullBand(200.,202.)
p=pilot.config(u,200.,202.)
old_config={**p,'output_step_nm':.04}
key=hashlib.sha256(json.dumps(old_config,sort_keys=True).encode()).hexdigest()[:20]
old_dir=ROOT/'work/04_results_and_datasets/multi_roi_known_film_inverse_20261009_run01'
with np.load(old_dir/('spatial_'+key+'.npz')) as a:
    spline=CubicSpline(a['knots'],a['geometry'],axis=0)
dense=pilot.reconstruct_current(spline(window.w)*pilot.central_factors(window.w,p)[:,None],window.w,p)
blocked=np.empty_like(dense)
# A deliberately smaller test chunk exercises boundary stitching repeatedly.
for first in range(0,len(window.w),127):
    wave=window.w[first:first+127]
    blocked[first:first+len(wave)]=pilot.reconstruct_current(spline(wave)*pilot.central_factors(wave,p)[:,None],wave,p)
raw_error=float(np.max(abs(dense-blocked)))
instrument_error=max(float(np.max(abs(window.response(dense[:,i])-window.response(blocked[:,i])))) for i in range(5))
assert raw_error<1e-12 and instrument_error<1e-12
result=dict(raw_max_difference_R=raw_error,instrument_max_difference_R=instrument_error,
            output_points=len(window.axis),scope='Short-window computational regression only; does not certify fullband physics')
(OUT/'blocked_reconstruction_smoke.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(result)
