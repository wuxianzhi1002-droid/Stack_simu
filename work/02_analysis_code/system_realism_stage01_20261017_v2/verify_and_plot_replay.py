"""Validate immutable completed full-band artifacts and plot; no new forward solve."""
from pathlib import Path
import argparse,hashlib,json,platform
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ap=argparse.ArgumentParser();ap.add_argument('--snapshot',type=Path,required=True);a=ap.parse_args()
ROOT=Path(__file__).resolve().parents[3];OUTPUT=a.snapshot/'local_verification';OUTPUT.mkdir(exist_ok=True)
rows=[]
for case in ['interior_A','zero_tilt']:
    p=a.snapshot/'output'/('full_'+case+'.npz');j=p.with_suffix('.json')
    if not p.exists() or not j.exists():continue
    report=json.loads(j.read_text(encoding='utf-8'))
    old=ROOT/f'work/04_results_and_datasets/system_realism_stage01_20261017_v1/frozen_snapshot/work/04_results_and_datasets/multi_roi_stage3_stable_1692389/{case}/observations.npz'
    with np.load(p,allow_pickle=False) as data,np.load(old,allow_pickle=False) as legacy:
        w=data['wavelength_nm'];y=data['spectra'];d=data['difference']
        assert y.shape==(5,20001) and d.shape==y.shape and w.shape==(20001,)
        assert all(np.isfinite(data[k]).all() for k in data.files)
        assert np.array_equal(w,legacy['wavelength_nm']) and w[0]==200 and w[-1]==600
        assert np.max(abs(d-(y-legacy['spectra'])))<1e-15
        maximum=float(abs(d).max());assert maximum<=1e-9 and maximum==report['replay_max_abs']
        fig,axes=plt.subplots(2,1,figsize=(11,6),layout='constrained')
        zoom=(w>=390)&(w<=392)
        for i,label in enumerate(['C','X-','X+','Y-','Y+']):
            axes[0].plot(w[zoom],y[i,zoom],label=label,lw=.8)
            axes[1].plot(w,d[i],lw=.5,label=label)
        axes[0].set(xlabel='Wavelength / nm (display zoom only)',ylabel='Normalized spectrum',title=case+': frozen-model full-band replay')
        axes[0].legend(ncol=5)
        axes[1].set(xlabel='Wavelength / nm (full 200-600 band)',ylabel='New - historical',title=f'All 5 x 20001 values checked; max abs = {maximum:.3e}')
        figure=OUTPUT/(case+'_replay.png');fig.savefig(figure,dpi=160);plt.close(fig)
        rows.append(dict(case=case,full_shape=[5,20001],finite=True,axis_exact=True,residual_closure=True,max_abs=maximum,passed=True,
                         source_npz_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),figure=str(figure)))
result=dict(kind='Local read-back verification only; no new optical simulation',python=platform.python_version(),numpy=np.__version__,matplotlib=matplotlib.__version__,cases=rows,stage0_release=False)
(OUTPUT/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
