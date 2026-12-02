"""Local-only archival and readback; never launches optical computation."""
import argparse,json,shlex,shutil,subprocess,tarfile,urllib.request
from settings import *

QUALIFICATION=None
def collect_qualification():
    target=OUT/'qualification_collection_01';target.mkdir()
    args=[PYTHON,REMOTE+'/code/remote_control.py','archive',QUALIFICATION]
    archive=target/'results.tar.gz'
    with archive.open('xb') as so,(target/'stderr').open('xb') as se:
        result=subprocess.run(SSH+[' '.join(map(shlex.quote,args))],stdout=so,stderr=se,timeout=120)
    assert result.returncode==0
    with tarfile.open(archive) as t:
        members=t.getmembers();assert sum(m.size for m in members)<500_000_000
        for m in members:
            assert not Path(m.name).is_absolute() and ':' not in m.name and '\\' not in m.name
            assert '..' not in Path(m.name).parts and not m.issym() and not m.islnk()
        t.extractall(target,filter='data')
    manifest=json.loads((target/'completed.json').read_text())
    assert manifest['request_sha256']==sha(OUT/QUALIFICATION/'request.json')
    for name,digest in manifest['files'].items():assert sha(target/name)==digest,name
    save(target/'collection.json',{'time':now(),'job':QUALIFICATION,'archive_sha256':sha(archive),'all_output_hashes_match':True})
    print(json.dumps(json.loads((target/'output/qualification.json').read_text()),indent=2))

def backup_launcher():
    target=OUT/'launcher_backup';target.mkdir()
    original=ROOT/'work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/start.cmd'
    shutil.copy2(original,target/'start.cmd')
    save(target/'backup.json',{'time':now(),'original':str(original),'sha256':sha(original)})

def audit(name='delivery_audit_01.json'):
    import numpy as np
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    def get(url):return json.load(opener.open('http://127.0.0.1:8769'+url,timeout=10))
    report={'time':now(),'status':get('/api/status'),'contract':get('/api/inverse/contract'),'jobs':[]}
    for folder in OUT.glob('cloud_*'):
        if not (folder/'job.json').exists():continue
        job=json.loads((folder/'job.json').read_text(encoding='utf-8'))
        if job.get('test_only'):continue
        assert job['state']=='done',job
        collection=Path(job['collection']);request=json.loads((folder/'request.json').read_text())
        manifest=json.loads((collection/'completed.json').read_text())
        assert manifest['request_sha256']==sha(folder/'request.json')
        for name,digest in manifest['files'].items():assert sha(collection/name)==digest,name
        result=json.loads((folder/'result.json').read_text())
        spectra=np.asarray([c['spectrum'] for c in result['roi_channels']]);axis=np.asarray(result['wavelength_nm'])
        assert spectra.shape==(5,len(axis)) and np.isfinite(spectra).all()
        item={'id':job['id'],'kind':job['kind'],'shape':list(spectra.shape),'all_output_hashes_match':True,
              'remote_status':job.get('remote_status'),'report':json.loads((collection/'output/report.json').read_text())}
        if job['kind']=='simulate':
            numerical=item['report'];assert numerical['generated'] and numerical['full_ILS']
            assert numerical['parameters']==request['parameters']
            assert numerical['device']['available'] and '4090' in numerical['device']['device_name']
            assert numerical['internal_step_nm']==.002
            assert np.allclose(axis,request['parameters']['start_nm']+.02*np.arange(len(axis)),rtol=0,atol=1e-10)
            nodes=[]
            for f in sorted((collection/'output/node_cache').glob('*.npz')):
                metadata=json.loads(f.with_suffix('.json').read_text());assert metadata['array_sha256']==sha(f)
                with np.load(f,allow_pickle=False) as z:
                    for key in z.files:assert np.isfinite(z[key]).all(),(f.name,key)
                nodes.append({'file':f.name,'wave':metadata['wave'],'order':metadata['order'],'sha256':sha(f)})
            assert len(nodes)==numerical['completed_nodes']
            baseline=PRIOR/'collection_20261021_111120/output/fullband_job_stream01/fullband_GH5.npz'
            assert sha(baseline)=='e1d0efb72eb333c9a9605559caddd56ae3fa29435b5721c35bd95d603f7a6646'
            with np.load(baseline,allow_pickle=False) as z:
                index=np.rint((axis-200)/.02).astype(int)
                difference=float(np.max(np.abs(spectra-z['roi_spectra'][:,index])))
            item.update(fresh_nodes_finite_and_hashed=nodes,vs_archived_default_max_abs=difference)
        if job['kind']=='invert_unknown':
            summary=json.loads((collection/'output/inverse_result/summary.json').read_text())
            isolation=json.loads((collection/'output/truth_isolation.json').read_text())
            assert isolation['inverse_bounds']==request['inverse_bounds']
            names=['L_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm']
            bound=np.asarray([request['inverse_bounds'][n] for n in names])
            solver_manifest=json.loads((collection/'output/inverse_result/manifest.json').read_text())
            assert np.array_equal(np.asarray(solver_manifest['bounds']),bound.T)
            with np.load(collection/'output/inverse_result/initialization.npz',allow_pickle=False) as z:
                population=z['population'];grid=z['profile_L_um']
                assert grid.shape==(501,) and grid[0]==bound[0,0] and grid[-1]==bound[0,1]
                assert ((population>=bound[:,0]) & (population<=bound[:,1])).all()
            global_result=json.loads((collection/'output/inverse_result/global.json').read_text())
            population=np.asarray(global_result['population'])
            assert ((population>=bound[:,0]-1e-12) & (population<=bound[:,1]+1e-12)).all()
            candidates=json.loads((collection/'output/inverse_result/local_candidates.json').read_text())
            for row in candidates:
                for key in ('start','parameters'):
                    value=np.asarray(row[key]);assert ((value>=bound[:,0]-1e-10)&(value<=bound[:,1]+1e-10)).all()
            residual=np.asarray(result['residual_spectra']);observed=np.asarray(result['observed_spectra'])
            assert np.max(np.abs(spectra-observed-residual))<1e-12
            item.update(inverse_bounds=request['inverse_bounds'],truth_isolation=isolation,summary=summary,
                        all_initial_DE_local_candidates_inside_user_bounds=True,profile_endpoints=grid[[0,-1]].tolist(),
                        residual_closure_max=float(np.max(np.abs(spectra-observed-residual))))
        report['jobs'].append(item)
    report['local_sources']={str(p.relative_to(HERE)):sha(p) for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
    report['deployed_bundle_sha256']=sha(OUT/'deployment_01.tar')
    assert Path(name).name==name and name.endswith('.json')
    save(OUT/name,report)
    print(json.dumps({'pass':True,'jobs':[{k:j[k] for k in ('id','kind','shape')} for j in report['jobs']]},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['collect-qualification','backup-launcher','audit']);p.add_argument('--id');p.add_argument('--name',default='delivery_audit_01.json');a=p.parse_args();QUALIFICATION=a.id
    if a.action=='collect-qualification' and not QUALIFICATION:p.error('--id required')
    {'collect-qualification':collect_qualification,'backup-launcher':backup_launcher,'audit':lambda:audit(a.name)}[a.action]()
