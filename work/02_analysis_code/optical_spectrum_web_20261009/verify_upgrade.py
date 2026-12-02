"""Regression, explicit-sum receiver and persisted narrow-band API checks."""
from types import SimpleNamespace
import importlib.util
import json
import time
import hashlib
import numpy as np
from simulator import DEFAULT, ROOT, simulate, validate, direct_gram
from continuous_receiver import disk, gram

OUT = ROOT/'work/04_results_and_datasets/optical_spectrum_web_20261009'


def explicit_receiver():
    n=24; side=.0016; dx=side/n; k=2*np.pi/400e-9; nr=1.46
    x,y=np.meshgrid((np.arange(n)-n//2)*dx,(np.arange(n)-n//2)*dx)
    axis=np.array([k*np.sin(np.deg2rad(.1)),0.])
    incident=np.array([np.exp(-(x*x+y*y)/(2e-4)**2),.1j*np.exp(-(x*x+y*y)/(2e-4)**2)])
    incident*=np.exp(1j*(axis[0]*x+axis[1]*y))
    paths=np.array([(.31+.12j)*incident,incident*np.exp(1j*1200*x)[None]])
    c=SimpleNamespace(incident=incident,x=x,y=y,kcentral=axis,side=side,dx=dx,k=k,nr=nr)
    rows=[]
    for center,focus in [((0.,0.),0.),((50e-6,-30e-6),0.),((0.,0.),80e-6),((50e-6,-30e-6),80e-6)]:
        tested=gram(c,paths,.0003,8,32,8,32,200e-6,center,focus)
        fields=np.concatenate((paths,incident[None]))*np.exp(-1j*(axis[0]*x+axis[1]*y))[None,None]
        qx,qy,qw=disk(k*.0003,8,32)
        spectra=(fields.reshape(6,-1)@np.exp(-1j*(x.ravel()[:,None]*qx+y.ravel()[:,None]*qy))).reshape(3,2,-1)*dx**2
        kx,ky=qx+axis[0],qy+axis[1]; kz=np.sqrt((k*nr)**2-kx*kx-ky*ky)
        spectra*=np.exp(-1j*(np.sqrt(k*k-kx*kx-ky*ky)-k)*focus)
        ez=(kx*spectra[:,0]+ky*spectra[:,1])/kz
        dual=np.stack(((kz*spectra[:,0]+kx*ez)/k,(kz*spectra[:,1]+ky*ez)/k),axis=1)
        rx,ry,rw=disk(100e-6,8,32); rx+=center[0]; ry+=center[1]
        inverse=np.exp(1j*(qx[:,None]*rx+qy[:,None]*ry))
        e=((spectra*qw/(2*np.pi)**2).reshape(6,-1)@inverse).reshape(3,2,-1)
        u=((dual*qw/(2*np.pi)**2).reshape(6,-1)@inverse).reshape(3,2,-1)
        cross=np.einsum('icq,jcq,q->ij',e,u.conj(),rw); flux=(cross+cross.conj().T)/2
        direct=flux[:-1,:-1]/flux[-1,-1].real
        error=float(np.max(abs(tested-direct))/np.max(abs(direct)))
        assert error<1e-10
        rows.append(dict(center_m=center,focus_m=focus,relative_gram_error=error))
    return rows


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    protected=[ROOT/'work/02_analysis_code/optical_spectrum_web_20261008/simulator.py',
               ROOT/'work/02_analysis_code/open_optics_accuracy_20261008/receiver.py']
    before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    rows=[dict(test='explicit_receiver_offsets_and_focus',cases=explicit_receiver())]
    spec=importlib.util.spec_from_file_location('reference_receiver',protected[1])
    reference=importlib.util.module_from_spec(spec);spec.loader.exec_module(reference)
    from spatial import Cavity
    c=Cavity(400.,n=256,beta_deg=(.0008,.0006),beam_profile='hard')
    paths=c.paths()
    a=gram(c,paths,.0125,64,256,12,48)
    b=reference.gram(c,paths,.0125,64,256,12,48)
    error=float(np.max(abs(a-b)))
    assert error<1e-14
    rows.append(dict(test='continuous_receiver_vs_validated_module',max_complex_error=error))
    from paired import Platform
    observed=simulate(dict(DEFAULT,mode='plane'))
    error=float(np.max(abs(np.asarray(observed['spectrum'])-Platform().predict(np.array([100000.,30.,10.,40.,40.])))))
    assert error<1e-12
    rows.append(dict(test='strict_plane_regression',max_abs_R=error))
    sparse=simulate(dict(DEFAULT,mode='plane',output_step_nm=.04))
    error=float(np.max(abs(np.asarray(sparse['spectrum'])-np.asarray(observed['spectrum'])[::2])))
    assert error<1e-10
    rows.append(dict(test='output_004_vs_002_decimation',max_abs_R=error,count=len(sparse['spectrum'])))
    p=dict(DEFAULT,grid=256,pupil_radial=32,pupil_azimuthal=128,roi_radial=12,roi_azimuthal=48)
    _,baseline=direct_gram(400.,p)
    for field,value in [('theta_deg',.15),('hsq_nm',35.),('beta_x_deg',.002),('roi_x_um',50.),('focus_um',80.),('window_mm',2.4)]:
        _,actual=direct_gram(400.,dict(p,**{field:value}))
        delta=abs(actual-baseline)
        assert delta>1e-13,(field,delta)
        rows.append(dict(test='physical_parameter_'+field,abs_R_change=delta))
    for field,value in [('grid',128),('pupil_radial',1),('roi_azimuthal',False),('node_step_nm',0),('window_mm',float('nan')),('output_step_nm',.03),('check_level','unchecked')]:
        try: validate(dict(DEFAULT,**{field:value}))
        except ValueError: continue
        raise AssertionError('Invalid setting accepted: '+field)
    rows.append(dict(test='invalid_numerical_settings_rejected',cases=7))
    from app import app
    client=app.test_client()
    assert client.get('/').status_code==200
    archived=client.get('/api/reference').json
    assert archived['parameters']['pupil_radial']==64
    assert archived['parameters']['profile']=='hard'
    assert client.post('/api/jobs',json=dict(DEFAULT,grid=128)).status_code==400
    request=dict(DEFAULT,start_nm=400.,stop_nm=402.,output_step_nm=.04)
    created=client.post('/api/jobs',json=request)
    assert created.status_code==202
    job_id=created.json['id']; deadline=time.monotonic()+900
    while True:
        job=client.get('/api/jobs/'+job_id).json
        print(job['state'],job['progress'],job['message'],flush=True)
        if job['state']=='done': break
        assert job['state']!='error',job
        assert time.monotonic()<deadline
        time.sleep(2)
    result=client.get('/api/jobs/'+job_id+'/result').json
    assert result['kernel_version']=='continuous-pupil-20261009'
    assert len(result['spectrum'])==51
    assert result['checks']['pupil_check_count']==1
    assert result['checks']['roi_check_count']==1
    assert result['checks']['spatial_check_count']==2
    assert all(np.isfinite(result['spectrum']))
    for kind in ['csv','json','npz']:
        response=client.get('/api/jobs/'+job_id+'/download/'+kind)
        assert response.status_code==200 and len(response.data)>100
    saved=json.loads((OUT/job_id/'result.json').read_text(encoding='utf-8'))
    assert saved['parameters']==request
    rows.append(dict(test='narrowband_async_job_and_exports',job_id=job_id,
                     checks=result['checks'],elapsed_seconds=result['elapsed_seconds']))
    assert before=={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    report=dict(passed=True,checks=rows,protected_hashes=before,
                scope='Adapter and integration tests, 400–402 nm job; not full-band or arbitrary-parameter scientific certification.')
    (OUT/'adapter_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)


if __name__=='__main__':main()
