"""Read-only collection of CLOSED mode groups during a running job.

Never submits or schedules. Complete group/cache files are immutable; open
progress/partial caches are deliberately excluded. This is an interim physical
result, not a terminal-job/fullband/mode-convergence certificate.
"""
from pathlib import Path
import argparse
import csv
import datetime
import hashlib
import importlib.util
import json
import shlex
import subprocess
import sys
import tarfile
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCIENCE = ROOT/'work/02_analysis_code/system_realism_stage2_modes_run_20261019_v1'
RESULTS = ROOT/'work/04_results_and_datasets'/HERE.name

REMOTE = r'''
from pathlib import Path
import hashlib,io,json,subprocess,sys,tarfile,time
root=Path(DEST);out=root/'output'
paths={'output/configuration.json','output/frozen_pilot_control.json',
       'deployment_manifest.json','code_hashes.sha256'}
groups=[]
for p in sorted((out/'groups').glob('*.json')):
    g=json.loads(p.read_text())
    if g['order']>MAX_ORDER:continue
    groups.append(g['group']);paths.add(str(p.relative_to(root)))
    for mode in g['modes']:
        key=mode['cache_key']
        assert len(key)==64 and all(c in '0123456789abcdef' for c in key)
        for name in ['inputs.json','result.json','response.npz']:
            paths.add('output/mode_cache/'+key+'/'+name)
for name in [f'runtime_{JOB}.json',f'environment_{JOB}.txt',f'started_{JOB}.json']:
    if (out/name).is_file():paths.add('output/'+name)
for p in out.glob('failure_*.json'):paths.add(str(p.relative_to(root)))
assert groups,'No closed groups yet'
digests={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sorted(paths)}
run=subprocess.run(['timeout','20s','sacct','-j',JOB,'-X','-n','-P','-o','JobID,State,ExitCode,Elapsed'],capture_output=True,timeout=25)
manifest=dict(job_id=JOB,remote=DEST,groups=groups,files=digests,
              accounting=run.stdout.decode(errors='replace'),accounting_returncode=run.returncode,
              collected_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
              scope='closed immutable groups only; not a terminal-job collection')
with tarfile.open(fileobj=sys.stdout.buffer,mode='w|') as archive:
    for relative in sorted(paths):
        path=root/relative;archive.add(path,arcname=relative,recursive=False)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digests[relative],'File changed during collection'
    data=json.dumps(manifest,indent=2).encode();entry=tarfile.TarInfo('checkpoint_manifest.json');entry.size=len(data)
    archive.addfile(entry,io.BytesIO(data))
'''


def read(path):return json.loads(path.read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def canon(value):return json.dumps(value,sort_keys=True,allow_nan=False,separators=(',',':'))


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


def audit(snapshot):
    manifest=read(snapshot/'checkpoint_manifest.json');out=snapshot/'output'
    for relative,expected in manifest['files'].items():assert sha(snapshot/relative)==expected
    deployment=read(snapshot/'deployment_manifest.json')
    local_deployment=ROOT/'work/04_results_and_datasets'/SCIENCE.name/'deployment_manifest.json'
    assert sha(snapshot/'deployment_manifest.json')==sha(local_deployment)
    for relative,expected in deployment['files'].items():
        assert sha(ROOT/deployment['local_origins'][relative])==expected
    config=read(out/'configuration.json');assert canon(config)==canon(read(SCIENCE/'config.json'))
    base_path=ROOT/'work/02_analysis_code/system_realism_stage2_gpu_pilot_20261019_v2/config.json'
    assert sha(base_path)==config['base_pilot_config_sha256'];base=read(base_path)
    control=read(out/'frozen_pilot_control.json')
    assert control['passed'] and control['maximum_relative_error']<=config['closure_max_abs']
    assert not list(out.glob('failure_*.json')),'Execution failure exists; inspect, do not claim success'
    runner=load('frozen_mode_definition',SCIENCE/'mode_run.py')
    modes=load('frozen_source_metadata',ROOT/'work/02_analysis_code/system_realism_stage2_modes_20261019_v1/mode_tables.py')
    cache={};times=[];groups=[];gram_error=0.
    for label in manifest['groups']:
        group=read(out/'groups'/(label+'.json'))
        case,design,wave,order=group['case'],group['design'],group['wavelength_nm'],group['order']
        assert case in config['cases'] and design in config['designs'] and wave in config['wavelengths_nm'] and order in config['orders']
        assert label==f'{case}_{design["id"]}_{wave:g}nm_q{order}'
        expected_modes=[]
        for point in runner.points(config,order,modes.source_points):
            for pol in (0,1):
                direction=modes.ideal_direction(point['source_xy_m'],design['focal_length_mm'],config['relay_magnification'],config['chief_direction_deg_xy'])
                inputs=runner.mode_input(config,base,case,design,wave,point['source_xy_m'],pol,direction);key=runner.cache_key(inputs)
                expected_modes.append(dict(cache_key=key,weight=point['source_probability']*.5,source_xy_m=point['source_xy_m'],polarization=pol))
                if key in cache:continue
                directory=out/'mode_cache'/key;meta=read(directory/'result.json')
                assert canon(read(directory/'inputs.json'))==canon(inputs)
                assert meta['key']==key and meta['inputs_sha256']==sha(directory/'inputs.json')
                assert meta['npz_sha256']==sha(directory/'response.npz')
                with np.load(directory/'response.npz',allow_pickle=False) as z:
                    assert z['raw_gram'].shape==(5,13,13) and z['raw_gram'].dtype==np.complex128
                    assert z['sample'].shape==z['reference'].shape==(5,) and z['carrier'].shape==(13,)
                    assert all(np.isfinite(z[name]).all() for name in z.files)
                    assert np.all(z['sample']>=0) and np.all(z['reference']>0)
                    rebuilt=np.einsum('i,rij,j->r',z['carrier'],z['raw_gram'],z['carrier'].conj()).real
                    error=float(np.max(abs(rebuilt-z['sample'])))/float(np.max(z['reference']))
                    assert error<=config['closure_max_abs'];gram_error=max(gram_error,error)
                    cache[key]={name:z[name].copy() for name in ['sample','reference','post_stop_input_flux']}
                times.append(meta['elapsed_seconds'])
        assert canon(group['modes'])==canon(expected_modes)
        weights=np.array([row['weight'] for row in expected_modes]);assert abs(weights.sum()-1)<1e-12
        sample=sum(row['weight']*cache[row['cache_key']]['sample'] for row in expected_modes)
        reference=sum(row['weight']*cache[row['cache_key']]['reference'] for row in expected_modes)
        ratio=sample/reference
        assert max(np.max(abs(sample-np.array(group['sample']))),np.max(abs(reference-np.array(group['reference']))))/np.max(reference)<=1e-9
        assert np.max(abs(ratio-np.array(group['ratio'])))<=1e-9
        assert group['instrument_applied'] is False and group['fullband_qualified'] is False
        if order:
            center=read(out/'groups'/f'{case}_{design["id"]}_{wave:g}nm_q0.json')
            assert np.max(abs(ratio-np.array(center['ratio'])-np.array(group['extended_minus_point_ratio'])))<=1e-12
        if order in [5,7,9]:
            prior_order={5:3,7:5,9:7}[order]
            prior=read(out/'groups'/f'{case}_{design["id"]}_{wave:g}nm_q{prior_order}.json')
            error=float(np.max(abs(ratio-np.array(prior['ratio']))))
            assert abs(error-group['mode_delta_max_abs'])<=1e-12
            assert group['sampled_mode_step_passed']==(error<=config['mode_quadrature_max_abs'])
        groups.append(group)
    result=dict(job_id=manifest['job_id'],passed=True,closed_groups=len(groups),exact_mode_entries=len(cache),
                raw_gram_reconstruction_max_relative=gram_error,control=control,
                median_mode_seconds=float(np.median(times)),accounting=manifest['accounting'],
                mode_convergence_failures=[g['group'] for g in groups if g.get('sampled_mode_converged') is False],
                fullband_qualified=False,terminal_collection=False,source_sha256=sha(Path(__file__)))
    with (snapshot/'checkpoint_readback.json').open('x',encoding='utf-8') as stream:json.dump(result,stream,indent=2,allow_nan=False)
    return groups,result


def analyze(snapshot,groups,readback):
    target=snapshot/'physical_results';target.mkdir()
    rows=[]
    for g in groups:
        for roi in range(5):
            rows.append(dict(case=g['case'],design=g['design']['id'],wavelength_nm=g['wavelength_nm'],order=g['order'],roi=roi,
                sample_relative_flux=g['sample'][roi],reference_relative_flux=g['reference'][roi],ratio=g['ratio'][roi],
                extended_minus_matched_point_ratio=g.get('extended_minus_point_ratio',[None]*5)[roi],
                sampled_mode_converged=g.get('sampled_mode_converged',False),instrument_applied=False))
    with (target/'actual_sample_reference_ratio.csv').open('x',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    findings=[]
    for case,design,wave in sorted({(g['case'],g['design']['id'],g['wavelength_nm']) for g in groups}):
        available=[g for g in groups if g['case']==case and g['design']['id']==design and g['wavelength_nm']==wave and g['order']>0]
        if not available:continue
        g=max(available,key=lambda x:x['order'])
        findings.append(dict(case=case,design=design,wavelength_nm=wave,order=g['order'],
            central_point_ratio=g['ratio'][0]-g['extended_minus_point_ratio'][0],central_extended_ratio=g['ratio'][0],
            central_delta=g['extended_minus_point_ratio'][0],max_delta_5roi=max(abs(x) for x in g['extended_minus_point_ratio']),
            sampled_mode_converged=g.get('sampled_mode_converged',False),mode_step_max_abs=g.get('mode_delta_max_abs'),
            failure_reason=g.get('failure_reason')))
    comparison=dict(readback=readback,physical_findings=findings,not_absolute_source_collection_efficiency=True,
                    source_and_ideal_collimator_are_design_assumptions=True,experimental_precision_not_evaluated=True)
    with (target/'physical_comparison.json').open('x',encoding='utf-8') as stream:json.dump(comparison,stream,indent=2,allow_nan=False)
    if findings:
        import matplotlib;matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        figure,axes=plt.subplots(3,2,figsize=(10,10),constrained_layout=True)
        for iw,wave in enumerate([200.,400.,600.]):
            for ic,case in enumerate(['interior_A','zero_tilt']):
                axis=axes[iw,ic]
                for g in findings:
                    if g['case']==case and g['wavelength_nm']==wave and g['design'].endswith('_D1'):
                        axis.scatter([float(g['design'].split('_')[0][1:])],[g['central_delta']],label=f"q{g['order']}; mode convergence pending" if not g['sampled_mode_converged'] else f"q{g['order']}; converged")
                if axis.collections:axis.legend(fontsize=7)
                axis.axhline(0,color='grey',linewidth=.6);axis.set_title(f'{case}, {wave:g} nm, D=1 mm')
                axis.set_xlabel('Focal length / mm');axis.set_ylabel('Extended - matched point ratio')
        figure.suptitle('Actual calculated discrete wavelengths; no fullband / absolute-throughput claim')
        figure.savefig(target/'actual_focal_length_effect.png',dpi=160);plt.close(figure)
    print(json.dumps(comparison,indent=2))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--max-order',type=int,default=9);args=parser.parse_args()
    receipt=read(args.receipt);assert str(receipt['job_id']).isdigit()
    assert receipt['remote']=='/data/run01/scxl838/'+SCIENCE.name
    RESULTS.mkdir(exist_ok=True);stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    prefix=RESULTS/('checkpoint_'+stamp);prefix.mkdir()
    body='DEST='+repr(receipt['remote'])+'\nJOB='+repr(receipt['job_id'])+'\nMAX_ORDER='+repr(args.max_order)+'\n'+REMOTE
    ssh=['ssh','-n','-T','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8',
         '-o','ServerAliveInterval=5','-o','ServerAliveCountMax=2','Paratera-scxl838']
    command='/data/home/scxl838/.conda/envs/tmm5090/bin/python -c '+shlex.quote(body)
    archive=prefix/'closed_groups.tar'
    with archive.open('xb') as stream:
        run=subprocess.run(ssh+[command],stdout=stream,stderr=subprocess.PIPE,timeout=145)
    (prefix/'collect.stderr').write_bytes(run.stderr)
    with (prefix/'collection.json').open('x',encoding='utf-8') as stream:json.dump(dict(returncode=run.returncode,archive_sha256=sha(archive),receipt_sha256=sha(args.receipt),source_sha256=sha(Path(__file__))),stream,indent=2)
    assert run.returncode==0,'UNKNOWN/incomplete collection preserved; no resubmit or qualification'
    unpacker=ROOT/'work/02_analysis_code/system_realism_stage0_fullgrid_20261017_v1/unpack_longpaths.py'
    snapshot=prefix/'unpacked'
    unpack=subprocess.run([sys.executable,str(unpacker),'--archive',str(archive),'--target',str(snapshot)],capture_output=True,timeout=60)
    (prefix/'unpack.stdout').write_bytes(unpack.stdout);(prefix/'unpack.stderr').write_bytes(unpack.stderr)
    assert unpack.returncode==0,'Safe extraction failed; preserve archive'
    groups,readback=audit(snapshot);analyze(snapshot,groups,readback)
    print('CHECKPOINT='+str(snapshot),flush=True)


if __name__=='__main__':main()
