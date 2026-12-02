import io
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np
os.environ['OPTICS_WEB_NO_RESUME']='1'
import app as service
import remote_tasks as remote


class Contracts(unittest.TestCase):
    def setUp(self):self.client=service.app.test_client()
    def test_page(self):
        r=self.client.get('/');self.assertEqual(r.status_code,200)
        self.assertIn('8769',r.data.decode());self.assertIn('invert_unknown',r.data.decode())
        r.close()
        with self.client.get('/static/unknown.js') as response:self.assertEqual(response.status_code,200)
    def test_archive(self):
        r=self.client.get('/api/gpu/verified-unknown');self.assertEqual(r.status_code,200)
        self.assertEqual(len(r.json['unknown_film_parameters']),7)
        self.assertEqual(np.asarray(r.json['residual_spectra']).shape,(5,20001))
        self.assertAlmostEqual(r.json['parameters']['hsq_nm'],29.999703493475117)
    def test_observations_not_prediction(self):
        r=self.client.get('/api/gpu/pilot-observations');self.assertEqual(r.status_code,200)
        self.assertNotIn('inverse_summary',r.json)
        with np.load(service.ROOT/'work/04_results_and_datasets/multi_roi_unknown_film_1689113/joint_spectra.npz') as a:
            self.assertTrue(np.array_equal(np.asarray([c['spectrum'] for c in r.json['roi_channels']]),a['observed']))
    def test_truth_isolation_and_runner(self):
        p=dict(remote.BASELINE,gap_um=103.,beta_x_deg=.004,hsq_nm=37.,pss_nm=3.,soc_nm=45.,tio2_nm=31.)
        data=dict(parameters=p,wavelength_nm=np.linspace(200,600,20001).tolist(),spectra=np.zeros((5,20001)).tolist(),
                  roi_ids=remote.CHANNELS,roi_centers_um=remote.CENTERS.tolist())
        with patch.dict(service.jobs,{},clear=True),patch.object(service.pool,'submit'):
            r=self.client.post('/api/gpu/jobs',json=dict(kind='invert_unknown',parameters=p,observations=data))
            self.assertEqual(r.status_code,202);jid=r.json['id'];folder=service.OUTPUT/jid
            cfg=json.loads((folder/'config.json').read_text());self.assertEqual(cfg,remote.BASELINE)
            command=remote.script('invert_unknown',remote.REMOTE+'/web_jobs/'+jid)
            self.assertIn('run_web.py --observations',command);self.assertNotIn('--config',command)
            self.assertNotIn('--parameters',command)
            service.jobs[jid].update(state='cancelled',message='接口测试；没有提交GPU')
            remote.save_job(folder,service.jobs[jid])
    def test_reject_incompatible(self):
        for changes in [dict(roi_layout='single'),dict(output_step_nm=.04),dict(ils_nm=.03)]:
            with self.assertRaises(ValueError):remote.validate_unknown({**remote.BASELINE,**changes})
    def test_upload(self):
        raw=io.BytesIO()
        np.savez_compressed(raw,wavelength_nm=np.linspace(200,600,20001),roi_spectra=np.zeros((5,20001)),
            roi_ids=remote.CHANNELS,roi_centers_um=remote.CENTERS,parameters_json=json.dumps(dict(remote.BASELINE,hsq_nm=35.)),
            validation_json=json.dumps(dict(status='unverified')))
        raw.seek(0)
        with patch.dict(service.jobs,{},clear=True),patch.object(service.pool,'submit'):
            r=self.client.post('/api/gpu/upload-inverse',data={'file':(raw,'obs.npz'),'kind':'invert_unknown'})
            self.assertEqual(r.status_code,202);jid=r.json['id']
            service.jobs[jid].update(state='cancelled',message='上传接口测试；没有提交GPU')
            remote.save_job(service.OUTPUT/jid,service.jobs[jid])
    def test_known_archive_retained(self):
        self.assertEqual(self.client.get('/api/gpu/verified-tmm').status_code,200)

if __name__=='__main__':unittest.main(verbosity=2)
