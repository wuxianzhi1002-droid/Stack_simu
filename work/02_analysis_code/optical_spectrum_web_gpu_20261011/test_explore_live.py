"""One narrow-band exploration smoke. Submission and audit are explicit modes."""
import io
import json
from pathlib import Path
import sys
import urllib.request
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/optical_spectrum_web_gpu_20261011'
RECEIPT=OUT/'explore_live_receipt.json';BASE='http://127.0.0.1:8768'
def read(path):
    with urllib.request.urlopen(BASE+path,timeout=30) as r:return r.read()
if sys.argv[1]=='submit':
    if RECEIPT.exists():raise RuntimeError('Smoke already submitted; use audit, do not resubmit')
    p=json.loads(read('/api/gpu/baseline'))['parameters']
    p.update(hsq_nm=32.,pss_nm=12.,soc_nm=41.,tio2_nm=43.,profile='supergaussian8',roi_layout='single',
        roi_um=150.,roi_x_um=35.,roi_y_um=-20.,na=.00625,focus_um=10.,grid=256,
        pupil_radial=16,pupil_azimuthal=64,roi_radial=12,roi_azimuthal=48,node_step_nm=1.,
        start_nm=400.,stop_nm=402.,output_step_nm=.04,ils_nm=.03,check_level='extended')
    req=urllib.request.Request(BASE+'/api/gpu/jobs',data=json.dumps(dict(kind='simulate_explore',parameters=p)).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=30) as r:receipt=json.load(r)
    RECEIPT.write_text(json.dumps(receipt),encoding='utf-8');print(receipt)
elif sys.argv[1]=='audit':
    jid=json.loads(RECEIPT.read_text())['id'];job=json.loads(read('/api/gpu/jobs/'+jid))
    if job['state']!='done':print(job['state'],job.get('slurm_id'),job['message']);sys.exit(2)
    d=json.loads(read('/api/gpu/jobs/'+jid+'/result'));assert d['checks']['status']=='unverified'
    assert d['validation']['configuration_qualified'] is False
    assert d['roi_count']==1 and len(d['wavelength_nm'])==51
    assert d['parameters']['hsq_nm']==32. and d['roi_channels'][0]['x_um']==35.
    raw=read('/api/gpu/jobs/'+jid+'/download/npz')
    with np.load(io.BytesIO(raw),allow_pickle=False) as a:
        assert json.loads(str(a['validation_json'].item()))['status']=='unverified'
        assert a['roi_spectra'].shape==(1,51) and a['roi_centers_um'].tolist()==[[35.,-20.]]
        assert np.array_equal(a['roi_spectra'][0],d['spectrum'])
    csv=read('/api/gpu/jobs/'+jid+'/download/csv').decode();assert csv.startswith('# UNVERIFIED')
    exported=json.loads(read('/api/gpu/jobs/'+jid+'/download/json'));assert exported['validation']['status']=='unverified'
    # Frozen CPU forward smoke, not a convergence or broad configuration qualification.
    import remote_tasks
    sys.path.insert(0,str(ROOT/'work/02_analysis_code/optical_spectrum_web_multi_roi_20261009'))
    from simulator import simulate
    p=dict(d['parameters'],check_level='spectral');cpu=simulate(p)
    error=float(np.max(abs(np.asarray(cpu['spectrum'])-np.asarray(d['spectrum']))))
    assert error<1e-9
    # Qualified baseline inversion must reject an exploration export.
    try:remote_tasks.read_upload(raw)
    except ValueError:rejected=True
    else:rejected=False
    assert rejected
    record=dict(job_id=jid,slurm_id=job['slurm_id'],status='passed',parameters=d['parameters'],
        shape=[1,51],cpu_gpu_smoke_max_abs=error,validation_label_remains='unverified',
        download_npz_json_csv_labels=True,inverse_rejected=True,browser_visual_QA=False,
        elapsed_seconds=d['elapsed_seconds'])
    (OUT/'explore_live_audit.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print(json.dumps(record,indent=2))
else:raise ValueError('submit or audit required')
