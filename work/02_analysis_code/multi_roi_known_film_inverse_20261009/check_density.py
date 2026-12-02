"""Additional pupil/ROI integration refinement for this generation geometry."""
import json
import numpy as np
from run import OUT, config, direct_grams

truth=np.array(json.loads((OUT/'generation.json').read_text(encoding='utf-8'))['truth_parameters'])
rows=[]
for wave in [200.26,599.13]:
    p=config(truth,200,600)
    _,coarse=direct_grams(wave,p)
    for name,delta in [('pupil',dict(pupil_radial=256,pupil_azimuthal=1024)),
                       ('ROI',dict(roi_radial=48,roi_azimuthal=192))]:
        _,fine=direct_grams(wave,{**p,**delta})
        rows.append(dict(check=name,wavelength_nm=wave,per_roi_difference_R=abs(coarse-fine).tolist(),max_abs_R=float(np.max(abs(coarse-fine)))))
        print(rows[-1],flush=True)
result=dict(checks=rows,threshold_R=2e-5,max_abs_R=max(r['max_abs_R'] for r in rows),
            scope='Two monochromatic pupil/ROI refinement checks at fixed W,N, not exhaustive convergence certification')
result['pass']=result['max_abs_R']<result['threshold_R']
(OUT/'integration_density_gate.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
