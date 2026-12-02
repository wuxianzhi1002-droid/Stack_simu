"""Local API/static tests only; no local CPU optical calculation or SSH launch."""
import ast,io,json,sys
from unittest.mock import patch
import numpy as np
from settings import *
import app as web

def test():
    client=web.app.test_client();checks=[]
    def check(name,value):assert value,name;checks.append(name)
    check('metadata-cloud-only',client.get('/api/status').json['legacy_cluster_enabled'] is False)
    check('page',client.get('/').status_code==200 and b'boundsFields' in client.get('/').data)
    check('old CPU path disabled',client.post('/api/jobs',json=DEFAULT).status_code==410)
    check('cross-origin rejected',client.post('/api/gpu/jobs',json={},headers={'Origin':'https://example.invalid'}).status_code==403)
    for key,value in [('profile','supergaussian8'),('theta_deg',.12),('na',.01),('beta_x_deg',.051)]:
        p=dict(DEFAULT);p[key]=value
        check('reject silent model change '+key,client.post('/api/gpu/jobs',json={'parameters':p}).status_code==400)
    contract=client.get('/api/inverse/contract').json
    check('all seven editable bounds',contract['editable'] and len(contract['default_bounds'])==7)
    for bad in [dict(zip(NAMES,INVERSE_BOUNDS),L_um=[105,95]),dict(zip(NAMES,INVERSE_BOUNDS),beta_x_deg=[-.3,.3]),
                dict(zip(NAMES,INVERSE_BOUNDS),L_um=[.01,1.],beta_x_deg=[-.2,.2])]:
        try:validate_bounds(bad);raise AssertionError('Invalid bounds accepted')
        except ValueError:pass
    check('finite ordered physical bounds',True)
    changed=dict(zip(NAMES,INVERSE_BOUNDS));changed['L_um']=[99.5,100.5]
    check('custom bounds retained',validate_bounds(changed)['L_um']==[99.5,100.5])
    ref=client.get('/api/reference');check('reference explicitly archived',ref.json['checks']['status']=='archived')
    payload=ref.json
    observed={'validation':payload['validation'],'wavelength_nm':payload['wavelength_nm'],
      'spectra':[c['spectrum'] for c in payload['roi_channels']],'roi_ids':CHANNELS,'roi_centers_um':CENTERS}
    # Inspect exactly what would be dispatched, never execute the worker in this test.
    with patch.object(web.pool,'submit') as submit, patch.object(web,'ensure_ready'):
        result=client.post('/api/gpu/jobs',json={'kind':'invert_unknown','observations':observed,'inverse_bounds':changed})
        check('custom inverse accepted',result.status_code==202)
        jid=result.json['id'];folder=OUT/jid;req=json.loads((folder/'request.json').read_text(encoding='utf-8'))
        check('stored custom bounds',req['inverse_bounds']['L_um']==[99.5,100.5])
        check('no truth in inverse request',not set(req)&set(BOUNDS) and 'parameters' not in req)
        check('no duplicate while pending',client.post('/api/gpu/jobs',json={'parameters':DEFAULT}).status_code==400)
        web.update(web.jobs[jid],state='error',message='Offline contract test only: never submitted to cloud',test_only=True)
    data=client.get('/api/gpu/jobs/reference/download/npz').data
    check('downloaded corrected NPZ accepted',web.read_upload(data)[1].shape==(5,20001))
    ref.json['validation']['source_model_id']='old-ideal-kernel'
    observed['validation']={'source_model_id':'old-ideal-kernel'}
    check('old optical model rejected',client.post('/api/gpu/jobs',json={'kind':'invert_unknown','observations':observed}).status_code==400)
    for p in HERE.glob('*.py'):ast.parse(p.read_text(encoding='utf-8-sig'))
    check('all Python syntax',True)
    target=OUT/'contract_test_01.json';save(target,{'time':now(),'checks_pass':True,'checks':checks,'cloud_jobs_created':False})
    print(json.dumps({'checks_pass':True,'checks':len(checks),'cloud_jobs_created':False},indent=2))

if __name__=='__main__':test()
