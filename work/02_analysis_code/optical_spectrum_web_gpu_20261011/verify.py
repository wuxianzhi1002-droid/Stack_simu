"""API and observation-contract regression, plus actual completed GPU output audit."""
import io
import json
import unittest
import os
import tempfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
os.environ['OPTICS_WEB_NO_RESUME']='1'
import app as service
import remote_tasks as remote

class Contracts(unittest.TestCase):
    def setUp(self):self.client=service.app.test_client()
    def test_page_and_baseline(self):
        with self.client.get('/') as response:self.assertEqual(response.status_code,200)
        with self.client.get('/static/app.js') as response:self.assertEqual(response.status_code,200)
        self.assertEqual(self.client.get('/api/gpu/baseline').json['qualification'],'1686832')
    def test_actual_completed_inverse(self):
        result=self.client.get('/api/gpu/verified-inverse')
        self.assertEqual(result.status_code,200)
        d=result.json
        self.assertEqual(np.asarray(d['residual_spectra']).shape,(5,20001))
        self.assertAlmostEqual(d['inverse_summary']['joint']['parameters'][0],100.173,places=8)
        self.assertLess(d['inverse_summary']['joint']['RMSE'],1e-9)

    def test_actual_tmm_archive(self):
        r=self.client.get('/api/gpu/verified-tmm');self.assertEqual(r.status_code,200)
        d=r.json;self.assertEqual(d['task_kind'],'invert_tmm')
        self.assertEqual(np.asarray(d['residual_spectra']).shape,(5,20001))
        self.assertEqual(d['inverse_summary']['spatial_forward_calls'],0)
        self.assertAlmostEqual(d['parameters']['gap_um'],100.17300207359449,places=10)
    def test_reject_unqualified_setup(self):
        p=dict(remote.BASELINE,grid=1024)
        r=self.client.post('/api/gpu/jobs',json=dict(kind='simulate',parameters=p))
        self.assertEqual(r.status_code,400)
    def test_cross_origin(self):
        self.assertEqual(self.client.post('/api/gpu/jobs',json={},headers={'Origin':'https://example.com'}).status_code,403)
    def test_observation_contract(self):
        data=dict(wavelength_nm=np.linspace(200,600,20001),spectra=np.zeros((5,20001)),roi_ids=remote.CHANNELS,roi_centers_um=remote.CENTERS)
        remote.normalize_observations(data,remote.BASELINE)
        for change in [dict(roi_ids=list(reversed(remote.CHANNELS))),dict(spectra=np.full((5,20001),np.nan)),dict(wavelength_nm=np.linspace(201,600,20001))]:
            with self.assertRaises(ValueError):remote.normalize_observations({**data,**change},remote.BASELINE)
    def test_upload_roundtrip(self):
        stream=io.BytesIO()
        np.savez_compressed(stream,wavelength_nm=np.linspace(200,600,20001),roi_spectra=np.zeros((5,20001)),roi_ids=remote.CHANNELS,roi_centers_um=remote.CENTERS,parameters_json=json.dumps(remote.BASELINE))
        p,(w,s),validation=remote.read_upload(stream.getvalue());self.assertEqual(s.shape,(5,20001))
    def test_no_truth_initialization(self):
        data=dict(parameters=dict(remote.BASELINE,gap_um=103.2,beta_x_deg=.004),wavelength_nm=np.linspace(200,600,20001).tolist(),spectra=np.zeros((5,20001)).tolist(),roi_ids=remote.CHANNELS,roi_centers_um=remote.CENTERS.tolist())
        with patch.dict(service.jobs,{},clear=True), patch.object(service.pool,'submit'):
            r=self.client.post('/api/gpu/jobs',json=dict(kind='invert',parameters=data['parameters'],observations=data))
            jid=r.json['id']; service.jobs[jid].update(state='cancelled',message='API测试：未提交Slurm')
            remote.save_job(service.OUTPUT/jid,service.jobs[jid])
        self.assertEqual(r.status_code,202)
        jid=r.json['id'];folder=service.OUTPUT/jid
        config=json.loads((folder/'config.json').read_text())
        self.assertEqual(config['gap_um'],remote.BASELINE['gap_um'])
        self.assertIsNone(json.loads((folder/'request.json').read_text())['geometry'])
        command=remote.script('invert',remote.REMOTE+'/web_jobs/'+jid)
        self.assertIn('--observations',command)
        self.assertNotIn('--parameters',command)
    def test_upload_inverse_endpoint(self):
        stream=io.BytesIO()
        np.savez_compressed(stream,wavelength_nm=np.linspace(200,600,20001),roi_spectra=np.zeros((5,20001)),roi_ids=remote.CHANNELS,roi_centers_um=remote.CENTERS,parameters_json=json.dumps(dict(remote.BASELINE,gap_um=104.)))
        stream.seek(0)
        with patch.dict(service.jobs,{},clear=True),patch.object(service.pool,'submit'):
            response=self.client.post('/api/gpu/upload-inverse',data={'file':(stream,'observation.npz')},content_type='multipart/form-data')
            self.assertEqual(response.status_code,202)
            jid=response.json['id'];service.jobs[jid].update(state='cancelled',message='文件上传API测试：未提交Slurm')
            remote.save_job(service.OUTPUT/jid,service.jobs[jid])
            config=json.loads((service.OUTPUT/jid/'config.json').read_text())
            self.assertEqual(config['gap_um'],remote.BASELINE['gap_um'])

    def test_tmm_route_and_no_spatial_runner(self):
        data=dict(parameters=dict(remote.BASELINE,gap_um=104.),wavelength_nm=np.linspace(200,600,20001).tolist(),spectra=np.zeros((5,20001)).tolist(),roi_ids=remote.CHANNELS,roi_centers_um=remote.CENTERS.tolist())
        with patch.dict(service.jobs,{},clear=True),patch.object(service.pool,'submit'):
            response=self.client.post('/api/gpu/jobs',json=dict(kind='invert_tmm',parameters=data['parameters'],observations=data))
            self.assertEqual(response.status_code,202)
            jid=response.json['id'];job=service.jobs[jid]
            self.assertEqual(job['kind'],'invert_tmm')
            job.update(state='cancelled',message='TMM API测试：未提交Slurm');remote.save_job(service.OUTPUT/jid,job)
            command=remote.script('invert_tmm',remote.REMOTE+'/web_jobs/'+jid)
            self.assertIn('run_tmm_inverse.py --config',command)
            self.assertNotIn('run_gpu.py',command)
            self.assertNotIn('--parameters',command)
            self.assertIsNone(json.loads((service.OUTPUT/jid/'request.json').read_text())['geometry'])

    def test_tmm_upload(self):
        stream=io.BytesIO()
        np.savez_compressed(stream,wavelength_nm=np.linspace(200,600,20001),roi_spectra=np.zeros((5,20001)),roi_ids=remote.CHANNELS,roi_centers_um=remote.CENTERS,parameters_json=json.dumps(remote.BASELINE))
        stream.seek(0)
        with patch.dict(service.jobs,{},clear=True),patch.object(service.pool,'submit'):
            response=self.client.post('/api/gpu/upload-inverse',data={'file':(stream,'obs.npz'),'kind':'invert_tmm'},content_type='multipart/form-data')
            self.assertEqual(response.status_code,202)
            jid=response.json['id'];job=service.jobs[jid];self.assertEqual(job['kind'],'invert_tmm')
            job.update(state='cancelled',message='TMM上传测试：未提交Slurm');remote.save_job(service.OUTPUT/jid,job)

    def test_explore_keeps_actual_configuration(self):
        p=dict(remote.BASELINE,hsq_nm=32.,roi_layout='single',roi_x_um=35.,roi_um=150.,
               grid=256,start_nm=400.,stop_nm=402.,output_step_nm=.04,na=.00625)
        with patch.dict(service.jobs,{},clear=True),patch.object(service.pool,'submit'):
            r=self.client.post('/api/gpu/jobs',json=dict(kind='simulate_explore',parameters=p))
            self.assertEqual(r.status_code,202);jid=r.json['id'];job=service.jobs[jid]
            job.update(state='cancelled',message='探索API测试：未提交Slurm');remote.save_job(service.OUTPUT/jid,job)
            cfg=json.loads((service.OUTPUT/jid/'config.json').read_text())
            self.assertEqual(cfg['hsq_nm'],32.);self.assertEqual(cfg['roi_layout'],'single')
            command=remote.script('simulate_explore',remote.REMOTE+'/web_jobs/'+jid)
            self.assertIn('run_gpu_explore.py --config',command);self.assertNotIn('run_gpu.py simulate',command)

    def test_explore_safety(self):
        for changes in [dict(mode='plane'),dict(grid=256,window_mm=3.2),dict(hsq_nm=100),
                        dict(roi_baseline_um=800,roi_um=400)]:
            with patch.object(service.pool,'submit'):
                r=self.client.post('/api/gpu/jobs',json=dict(kind='simulate_explore',parameters={**remote.BASELINE,**changes}))
            self.assertEqual(r.status_code,400)

    def test_dynamic_unverified_result(self):
        p=dict(remote.BASELINE,roi_layout='single',roi_x_um=35.,start_nm=400.,stop_nm=402.,output_step_nm=.04)
        with tempfile.TemporaryDirectory(prefix='optics-contract-') as td:
            folder=Path(td);axis=np.linspace(400,402,51)
            np.savez_compressed(folder/'spectrum.npz',wavelength_nm=axis,spectra=np.ones((1,51)))
            (folder/'summary.json').write_text(json.dumps(dict(elapsed_seconds=1,validation=dict(status='unverified',description='未验证'))))
            d=remote.assemble(folder,'simulate_explore',p)
            self.assertEqual(d['roi_count'],1);self.assertEqual(d['roi_channels'][0]['x_um'],35.)
            self.assertEqual(d['checks']['status'],'unverified');self.assertEqual(len(d['wavelength_nm']),51)

    def test_qualified_core_hashes_unchanged(self):
        from source_bridge import verify_sources,gpu_source_hashes
        gate=json.loads((remote.ARCHIVE/'qualification_1686832.json').read_text())
        self.assertEqual(verify_sources(),gate['sources'])
        self.assertEqual(gpu_source_hashes(),gate['gpu_sources'])

    def test_unverified_upload_allowed(self):
        stream=io.BytesIO()
        np.savez_compressed(stream,wavelength_nm=np.linspace(200,600,20001),roi_spectra=np.zeros((5,20001)),roi_ids=remote.CHANNELS,
            roi_centers_um=remote.CENTERS,parameters_json=json.dumps(remote.BASELINE),validation_json=json.dumps(dict(status='unverified')))
        p,pair,v=remote.read_upload(stream.getvalue())
        self.assertTrue(remote.inverse_is_exploratory(p,v));self.assertEqual(pair[1].shape,(5,20001))

    def test_unverified_json_inverse_rejected(self):
        r=self.client.post('/api/gpu/jobs',json=dict(kind='invert_tmm',parameters=remote.BASELINE,
            observations=dict(validation=dict(status='unverified'))))
        self.assertEqual(r.status_code,400)

    def test_explore_inverse_preserves_config_not_truth(self):
        p=dict(remote.BASELINE,hsq_nm=32.,pss_nm=12.,roi_baseline_um=400.,gap_um=103.2,beta_x_deg=.004)
        centers=[[0,0],[-200,0],[200,0],[0,-200],[0,200]]
        data=dict(parameters=p,validation=dict(status='unverified'),wavelength_nm=np.linspace(200,600,20001).tolist(),
                  spectra=np.zeros((5,20001)).tolist(),roi_ids=remote.CHANNELS,roi_centers_um=centers)
        with patch.dict(service.jobs,{},clear=True),patch.object(service.pool,'submit'):
            r=self.client.post('/api/gpu/jobs',json=dict(kind='invert_tmm',parameters=p,observations=data))
            self.assertEqual(r.status_code,202);jid=r.json['id'];job=service.jobs[jid]
            self.assertEqual(job['kind'],'invert_tmm_explore')
            cfg=json.loads((service.OUTPUT/jid/'config.json').read_text())
            self.assertEqual(cfg['hsq_nm'],32.);self.assertEqual(cfg['roi_baseline_um'],400.)
            self.assertEqual(cfg['gap_um'],100.);self.assertEqual(cfg['beta_x_deg'],0.)
            self.assertIn('run_tmm_explore_inverse.py',remote.script(job['kind'],remote.REMOTE+'/web_jobs/'+jid))
            job.update(state='cancelled',message='探索反演API测试：未提交Slurm');remote.save_job(service.OUTPUT/jid,job)

    def test_explore_single_upload(self):
        p=dict(remote.BASELINE,hsq_nm=32.,roi_layout='single',roi_x_um=35.,roi_y_um=-20.,
               grid=256,start_nm=400.,stop_nm=402.,output_step_nm=.04,na=.00625)
        stream=io.BytesIO()
        np.savez_compressed(stream,wavelength_nm=np.linspace(400,402,51),roi_spectra=np.zeros((1,51)),
            roi_ids=['C'],roi_centers_um=[[35,-20]],parameters_json=json.dumps(p),validation_json=json.dumps(dict(status='unverified')))
        stream.seek(0)
        with patch.dict(service.jobs,{},clear=True),patch.object(service.pool,'submit'):
            r=self.client.post('/api/gpu/upload-inverse',data={'file':(stream,'obs.npz'),'kind':'invert_tmm'})
            self.assertEqual(r.status_code,202);jid=r.json['id'];job=service.jobs[jid]
            self.assertEqual(job['kind'],'invert_tmm_explore')
            job.update(state='cancelled',message='探索上传API测试：未提交Slurm');remote.save_job(service.OUTPUT/jid,job)

    def test_explore_inverse_output_keeps_unverified(self):
        p=dict(remote.BASELINE,hsq_nm=32.,roi_layout='single',start_nm=400.,stop_nm=402.,output_step_nm=.04)
        with tempfile.TemporaryDirectory(prefix='explore-inverse-contract-') as td:
            folder=Path(td);axis=np.linspace(400,402,51);pred=np.ones((1,51));obs=pred*.9
            np.savez_compressed(folder/'joint_spectra.npz',wavelength_nm=axis,observed=obs,predicted=pred,residual=pred-obs)
            summary=dict(joint=dict(parameters=[100.2,0.,0.],RMSE=.1,max_abs_R=.1),elapsed_seconds=1,
                         setup_seconds=2,total_seconds=3,validation=dict(status='unverified',description='探索反演'),
                         angle_assumption='zero angles assumed',estimated_parameters=['L_um'])
            (folder/'summary.json').write_text(json.dumps(summary))
            result=remote.assemble(folder,'invert_tmm_explore',p)
            self.assertEqual(result['checks']['status'],'unverified');self.assertEqual(result['roi_count'],1)
            self.assertEqual(result['parameters']['hsq_nm'],32.);self.assertEqual(result['parameters']['gap_um'],100.2)
            self.assertTrue(any('assumed' in w for w in result['warnings']))

if __name__=='__main__':unittest.main(verbosity=2)
