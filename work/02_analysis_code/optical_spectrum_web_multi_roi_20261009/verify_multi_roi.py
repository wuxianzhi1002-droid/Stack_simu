"""Multi-ROI shared-field regression and narrow-band integration evidence."""
import hashlib
import importlib.util
import io
import json
import time
import numpy as np
from simulator import DEFAULT,ROOT,roi_layout,validate,direct_grams,WebCavity,parameters
from continuous_receiver import gram_many

OUT=ROOT/'work/04_results_and_datasets/optical_spectrum_web_multi_roi_20261009'


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    protected=ROOT/'work/02_analysis_code/optical_spectrum_web_20261009/continuous_receiver.py'
    digest=hashlib.sha256(protected.read_bytes()).hexdigest()
    spec=importlib.util.spec_from_file_location('single_reference_receiver',protected)
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    p=validate(DEFAULT)
    rois=roi_layout(p)
    assert len(rois)==5
    assert abs((rois[2]['center_gap_um']-rois[1]['center_gap_um'])*1000-6.981317008)<1e-6
    assert abs((rois[4]['center_gap_um']-rois[3]['center_gap_um'])*1000-5.235987756)<1e-6
    for a in range(5):
        for b in range(a):
            assert np.hypot(rois[a]['x_um']-rois[b]['x_um'],rois[a]['y_um']-rois[b]['y_um'])>=p['roi_um']
    rows=[dict(test='layout_geometry_nonoverlap',roi_geometry=rois,
               edge_margin_um=150.,nearest_center_um=250.,opposing_center_um=500.)]
    c=WebCavity(400.,n=256,side_m=.0016,beta_deg=(p['beta_x_deg'],p['beta_y_deg']),
                theta_deg=(p['theta_deg'],0.),parameters_nm=parameters(p),beam_profile='hard')
    paths=c.paths()
    centers=[(r['x_um']*1e-6,r['y_um']*1e-6) for r in rois]
    for focus in [0.,80e-6]:
        batched=gram_many(c,paths,.0125,32,128,12,48,200e-6,centers,focus)
        separate=np.array([old.gram(c,paths,.0125,32,128,12,48,200e-6,center,focus) for center in centers])
        error=float(np.max(abs(batched-separate)))
        assert error<1e-10
        rows.append(dict(test='shared_receiver_vs_five_single_receivers',focus_um=focus*1e6,max_complex_error=error))
    q=dict(DEFAULT,grid=256,pupil_radial=32,pupil_azimuthal=128,roi_radial=12,roi_azimuthal=48)
    _,r=direct_grams(400.,q)
    assert abs(r[2]-r[1])>1e-5 and abs(r[4]-r[3])>1e-5
    rows.append(dict(test='tilted_geometry_spectral_channel_contrast',R_at_400_nm=r.tolist(),
                     X_difference=float(r[2]-r[1]),Y_difference=float(r[4]-r[3]),
                     scope='Noise-free forward contrast, not an angle inversion.'))
    _,zero=direct_grams(400.,dict(q,beta_x_deg=0.,beta_y_deg=0.,theta_deg=0.))
    error=max(abs(zero[2]-zero[1]),abs(zero[4]-zero[3]))
    assert error<2e-5
    rows.append(dict(test='normal_incidence_zero_tilt_pair_symmetry',max_pair_difference_R=float(error)))
    for bad in [dict(DEFAULT,roi_baseline_um=300),dict(DEFAULT,roi_baseline_um=800,roi_x_um=100),dict(DEFAULT,beam_mm=.3),dict(DEFAULT,roi_layout='unknown')]:
        try:validate(bad)
        except ValueError:continue
        raise AssertionError('Invalid layout accepted')
    rows.append(dict(test='overlap_and_outside_layout_rejected',cases=4))
    from app import app
    client=app.test_client()
    request=dict(DEFAULT,start_nm=400.,stop_nm=402.,output_step_nm=.04)
    created=client.post('/api/jobs',json=request)
    assert created.status_code==202
    job_id=created.json['id'];deadline=time.monotonic()+1200
    last=None
    while True:
        job=client.get('/api/jobs/'+job_id).json
        if job['message']!=last:
            print(job['state'],job['progress'],job['message'],flush=True);last=job['message']
        if job['state']=='done':break
        assert job['state'] not in ['error','cancelled'],job
        assert time.monotonic()<deadline
        time.sleep(2)
    result=client.get('/api/jobs/'+job_id+'/result').json
    assert result['roi_count']==5 and result['inversion_performed'] is False
    assert len(result['roi_channels'])==5
    assert all(len(r['spectrum'])==51 for r in result['roi_channels'])
    assert result['checks']['status'] in ['sampled_pass','sampled_fail'],result['checks']
    assert len(result['checks']['interpolation_per_roi_max_abs_R'])==5
    downloaded=client.get('/api/jobs/'+job_id+'/download/npz')
    assert downloaded.status_code==200
    with np.load(io.BytesIO(downloaded.data),allow_pickle=False) as saved:
        assert saved['roi_spectra'].shape==(5,51)
        assert np.array_equal(saved['roi_spectra'],[r['spectrum'] for r in result['roi_channels']])
    csv=client.get('/api/jobs/'+job_id+'/download/csv').data.decode('utf-8-sig')
    assert 'ROI_C,ROI_X-,ROI_X+,ROI_Y-,ROI_Y+' in csv
    assert client.get('/api/jobs/'+job_id+'/download/json').status_code==200
    rows.append(dict(test='narrowband_shared_forward_async_and_exports',job_id=job_id,
                     elapsed_seconds=result['elapsed_seconds'],checks=result['checks']))
    assert digest==hashlib.sha256(protected.read_bytes()).hexdigest()
    report=dict(passed=True,checks=rows,protected_source_sha256=digest,
                scope='5 ROI shared-field forward and 400–402 nm sampled gates; no joint inversion, photon-noise model, fullband or global-identifiability certification.')
    (OUT/'multi_roi_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)


if __name__=='__main__':main()
