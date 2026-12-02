"""Single-GPU, resumable GH5 generation and two blind M0 searches."""
import argparse,copy,datetime,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
import numpy as np
import cloud_runtime
from cloud_runtime import initialize,Detector,sha,save,state
from model import evaluate,center_carrier
TASK='TASK_OAP_TILT_DEFAULT_20261026_01'
SEEDS=[2026102601,2026102602]

def main(root,run_dir,block_dir,block_index,soft_budget):
    started=time.monotonic();out=run_dir/'output';out.mkdir(parents=True,exist_ok=True)
    data=root/'data';code=root/'code';native_data=Path(os.environ['TILT_NATIVE_DATA'])
    cfg=json.loads((code/'config.json').read_text(encoding='utf-8'))
    plan=json.loads((code/'initial_plan.json').read_text(encoding='utf-8'))
    waves=np.unique(np.r_[np.arange(*plan['support_nm'],plan['response_step_nm']),plan['support_nm'][1],plan['anchors_nm'],cfg['native_holdout_nm']])
    code_fingerprint=sha(root/'frozen_forward_manifest/code.sha256');config_sha=sha(code/'config.json')
    pending=[float(w) for w in waves];done=[];qualified=False
    def notify(stage,**kw):
        d={'time':datetime.datetime.now().astimezone().isoformat(),'stage':stage,'seconds':time.monotonic()-started,
           'completed_nodes':len(done),'finished':done,**kw}
        state(out/'progress.json',d);print(json.dumps({k:v for k,v in d.items() if k!='finished'}),flush=True)
    def pause(stage,**kw):
        state(out/'continuation.json',{'task':TASK,'status':'paused_soft_budget','stage':stage,'block_index':block_index,
            'completed_nodes':done,'pending_nodes':pending,'elapsed_seconds':time.monotonic()-started,
            'code_sha256':code_fingerprint,'config_sha256':config_sha,**kw})
        notify('paused_soft_budget',reason=stage);return 75
    try:
        xp,eq,transform,receiver,FixedReceiver,power,Spline,device=initialize();detector=Detector(xp,data)
        cache=out/'node_cache';cache.mkdir(parents=True,exist_ok=True)
        native_manifest_path=data/'native_input_manifest.json'
        native_manifest=json.loads(native_manifest_path.read_text(encoding='utf-8'))
        native_map={float(r['wavelength_nm']):r for r in native_manifest['records']}
        if len(native_map)!=93 or set(map(float,waves))!=set(native_map):
            raise ValueError('Expected exactly the frozen 93-node GH5 native support')
        for row in native_map.values():
            for fn,key in ((row['file'],'sha256'),(row['metadata'],'metadata_sha256')):
                if sha(native_data/fn)!=row[key]:raise ValueError('Native input hash mismatch: '+fn)
        qfile=out/'qualification.json'
        if qfile.exists():
            q=json.loads(qfile.read_text(encoding='utf-8'))
            qualified=bool(q.get('pass') and q.get('config_sha256')==config_sha and q.get('native_400_sha256')==native_map[400.0]['sha256'] and q.get('source_order')==5)
            if not qualified:raise ValueError('Existing qualification identity mismatch')
        notify('waiting_for_new_native_fields',device=device)
        while pending:
            if time.monotonic()-started>=soft_budget:return pause('native_nodes')
            available=[w for w in pending if w in native_map and (native_data/native_map[w]['metadata']).is_file()]
            if not qualified:available=[w for w in available if w==400.]
            if not available:
                time.sleep(min(2,max(.1,soft_budget-(time.monotonic()-started))))
                continue
            w=available[0];row=native_map[w];meta_path=native_data/row['metadata']
            meta=json.loads(meta_path.read_text(encoding='utf-8'));file=native_data/meta['file']
            if sha(file)!=meta['sha256'] or meta['actual_API_position_error_mm']>=1e-9 or meta['actual_API_carrier_error']>=1e-11:
                raise ValueError('Native field metadata/position/carrier qualification failed: '+file.name)
            with np.load(file,allow_pickle=False) as z:host=z['envelope'].copy()
            envelope=xp.asarray(host,dtype=xp.complex128)
            if not qualified:
                import finufft
                bridge=cloud_runtime.FORWARD_BRIDGE
                if bridge is None or not hasattr(bridge,'build_equations'):raise ImportError('Frozen forward bridge is not bound')
                cpu_eq=bridge.build_equations(np,finufft,False)
                control=copy.deepcopy(meta);modes=control['source_tables']['5']
                control['source_tables']['5']=[min(modes,key=lambda q:sum(float(v)*float(v) for v in q['shift_m']))]
                cpu=evaluate(cpu_eq,np,finufft,host,control,cfg,5,receiver,FixedReceiver,power)
                gpu=evaluate(eq,xp,transform,envelope,control,cfg,5,receiver,FixedReceiver,power,
                    synchronize=lambda:xp.cuda.get_current_stream().synchronize())
                ratio=float(np.max(abs(cpu['ratio']-xp.asnumpy(gpu['ratio']))))
                gram=float(np.max(abs(cpu['gram']/cpu['reference'][:,None,None]-xp.asnumpy(gpu['gram']/gpu['reference'][:,None,None]))))
                q={'pass':max(ratio,gram)<1e-8 and detector.closure<1e-9,'CPU_GPU_ratio_max_abs':ratio,
                   'CPU_GPU_normalized_Gram_max_abs':gram,'strict_detector_closure':detector.closure,
                   'scope':'400 nm native field, central GH5 source mode, dual polarization; implementation check only'}
                q.update({'config_sha256':config_sha,'native_400_sha256':native_map[400.0]['sha256'],
                    'native_400_metadata_sha256':native_map[400.0]['metadata_sha256'],'source_order':5,'mode_count':1,
                    'case_beta_x_deg':cfg['case']['beta_x_deg'],'case_beta_y_deg':cfg['case']['beta_y_deg']})
                state(qfile,q)
                if not q['pass']:raise ValueError('Cloud CPU/GPU smoke failed: '+json.dumps(q))
                qualified=True;notify('qualified_new_callbacks',qualification=q)
            source_row={'wavelength_nm':w,'file':file.name,'metadata':meta_path.name,'sha256':sha(file),'metadata_sha256':sha(meta_path)}
            for order in (5,):
                if time.monotonic()-started>=soft_budget:
                    del envelope,host;xp.get_default_memory_pool().free_all_blocks();return pause('node_before_evaluation')
                exact={'task':TASK,'wave':w,'order':order,'field_sha256':source_row['sha256'],
                       'metadata_sha256':source_row['metadata_sha256'],'config_sha256':config_sha,'code_fingerprint':code_fingerprint}
                key=hashlib.sha256(json.dumps(exact,sort_keys=True).encode()).hexdigest()
                folder=cache/key;folder.mkdir(parents=True,exist_ok=True);complete=folder/'complete.json'
                if complete.exists():
                    cm=json.loads(complete.read_text(encoding='utf-8'));array=folder/cm['array_file']
                    if cm.get('inputs')!=exact or not array.is_file() or sha(array)!=cm.get('array_sha256'):
                        raise ValueError('Existing node cache identity/hash mismatch')
                    with np.load(array,allow_pickle=False) as ar:
                        if not {'gram','reference','ratio','closure'}.issubset(ar.files) or not all(np.isfinite(ar[k]).all() for k in ar.files if np.issubdtype(ar[k].dtype,np.number)):
                            raise ValueError('Cached node arrays incomplete or nonfinite')
                    done.append({'wavelength_nm':w,'order':order,'key':key,'status':'reused_exact_complete_cache'})
                    notify('native_node_reused',last=done[-1]);continue
                leftovers=list(folder.iterdir())
                if leftovers:raise ValueError('Partial unidentified node cache exists; preserve and stop: '+str(folder))
                begin=time.monotonic()
                result=evaluate(eq,xp,transform,envelope,meta,cfg,order,receiver,FixedReceiver,power,
                    synchronize=lambda:xp.cuda.get_current_stream().synchronize())
                array=folder/f'node_block{block_index:02d}.npz'
                np.savez_compressed(array,**{k:xp.asnumpy(v) if hasattr(v,'get') else v for k,v in result.items()})
                state(complete,{'inputs':exact,'array_file':array.name,'array_sha256':sha(array),
                    'seconds':time.monotonic()-begin,'raw_Gram_rephase_closure':float(result['closure']),
                    'task_id':TASK,'block_index':block_index})
                done.append({'wavelength_nm':w,'order':order,'key':key,'seconds':time.monotonic()-begin})
                notify('native_node_complete',last=done[-1]);del result;xp.get_default_memory_pool().free_all_blocks()
                if time.monotonic()-started>=soft_budget:
                    del envelope,host;xp.get_default_memory_pool().free_all_blocks();return pause('node_after_evaluation')
            pending.remove(w);del envelope,host;xp.get_default_memory_pool().free_all_blocks()
        inputs=out/'inputs_tilt_01.json'
        input_payload={'task':TASK,'records':[dict(wavelength_nm=w,file=native_map[w]['file'],metadata=native_map[w]['metadata'],
            sha256=native_map[w]['sha256'],metadata_sha256=native_map[w]['metadata_sha256']) for w in sorted(native_map)],
            'orders':[5],'native_manifest_sha256':sha(native_manifest_path)}
        if inputs.exists():
            if json.loads(inputs.read_text(encoding='utf-8'))!=input_payload:raise ValueError('Existing input manifest mismatch')
        else:state(inputs,input_payload)
        fullstage=out/f'fullband_job_{os.environ["CLOUD_RUN_ID"]}'
        full=fullstage/'fullband_GH5.npz';report_path=fullstage/'fullband_report.json';identity_path=fullstage/'identity.json'
        if identity_path.exists():
            ident=json.loads(identity_path.read_text(encoding='utf-8'))
            valid=(ident.get('task')==TASK and ident.get('config_sha256')==config_sha and
                ident.get('native_manifest_sha256')==sha(native_manifest_path) and ident.get('input_manifest_sha256')==sha(inputs) and
                ident.get('code_fingerprint')==code_fingerprint and full.is_file() and report_path.is_file() and
                sha(full)==ident.get('fullband_sha256') and sha(report_path)==ident.get('report_sha256'))
            if not valid:raise ValueError('Existing fullband identity/hash mismatch; preserve and stop')
        elif full.exists() or report_path.exists():raise ValueError('Unidentified partial fullband output exists; preserve and stop')
        else:
            if time.monotonic()-started>=soft_budget:return pause('before_fullband_finalize')
            notify('fullband_reconstruction')
            from cloud_finalize_tilt import main as finalize
            finalize(native_data,data,inputs,out)
            if not full.is_file() or not report_path.is_file():raise ValueError('Fullband finalize did not produce required files')
            state(identity_path,{'task':TASK,'config_sha256':config_sha,'native_manifest_sha256':sha(native_manifest_path),
                'input_manifest_sha256':sha(inputs),'code_fingerprint':code_fingerprint,'fullband_sha256':sha(full),'report_sha256':sha(report_path)})
        if time.monotonic()-started>=soft_budget:return pause('after_fullband_finalize')
        with np.load(full,allow_pickle=False) as z:
            if z['roi_spectra'].shape!=(5,20001) or z['wavelength_nm'].shape!=(20001,) or not np.isfinite(z['roi_spectra']).all():
                raise ValueError('Fullband output shape/finite gate failed')
            if not np.array_equal(z['wavelength_nm'],detector.axis.get()):raise ValueError('Fullband wavelength axis mismatch')
            obs_target=out/'observations_GH5.npz'
            if obs_target.exists():
                with np.load(obs_target,allow_pickle=False) as old:
                    if old['spectra'].shape!=(5,20001) or not np.array_equal(old['spectra'],z['roi_spectra']) or not np.array_equal(old['wavelength_nm'],z['wavelength_nm']):
                        raise ValueError('Existing observation mismatch; preserve and stop')
            elif (out/'known_GH5.json').exists() or (out/'task_input_manifest.json').exists():
                raise ValueError('Partial task-input files exist without the observation; preserve and stop')
            else:np.savez_compressed(obs_target,wavelength_nm=z['wavelength_nm'],spectra=z['roi_spectra'])
            ref_target=out/'generated_reference_raw_GH5.npz'
            if not ref_target.exists():np.savez_compressed(ref_target,reference_raw=z['raw_reference'])
        known_target=out/'known_GH5.json'
        meta400=json.loads((native_data/native_map[400.0]['metadata']).read_text(encoding='utf-8'))
        known={'roi_um':200.,'centers_nm':[[0.,0.],[-250000.,0.],[250000.,0.],[0.,-250000.],[0.,250000.]],
            'planes':{k:{'R':meta400['planes'][k]['R']} for k in ('8','10','13','15')},
            'inverse_model':'13-path TMM + local wedge + uniform disk ROI; not full-spatial inverse',
            'reference_material':'Nominal Corning C79-80','source_quadrature_converged':False,
            'generation_parameters_not_supplied':True,'field_gate_relaxed_for_engineering':True}
        if known_target.exists():
            if json.loads(known_target.read_text(encoding='utf-8'))!=known:raise ValueError('Existing known-only config mismatch')
        else:state(known_target,known)
        obs_target=out/'observations_GH5.npz'
        payload={'task':TASK,'observation_file':str(obs_target.resolve()),'observation_sha256':sha(obs_target),
            'known_file':str(known_target.resolve()),'known_sha256':sha(known_target),'config_sha256':config_sha,
            'native_manifest_sha256':sha(native_manifest_path),'input_manifest_sha256':sha(inputs),
            'fullband_sha256':sha(full),'fullband_report_sha256':sha(report_path),
            'instrument_sha256':sha(data/'instrument.json'),'instrument_npz_sha256':sha(data/'instrument.npz'),
            'reference_calibration_sha256':sha(data/'reference_calibration.npz'),
            'seeds':SEEDS,'source_order':5,'truth_access':'generation parameters/raw sample/Gram are not passed to optimizer'}
        task_manifest=out/'task_input_manifest.json'
        if task_manifest.exists():
            if json.loads(task_manifest.read_text(encoding='utf-8'))!=payload:raise ValueError('Existing task input manifest identity mismatch')
        else:state(task_manifest,payload)
        state(out/'inverse_input_isolation.json',{'task':TASK,'task_input_manifest_sha256':sha(task_manifest),
            'observation_sha256':payload['observation_sha256'],'known_sha256':payload['known_sha256'],
            'known_keys':list(known),'reference_calibration_sha256':payload['reference_calibration_sha256'],
            'sample_raw_or_Gram_not_supplied':True,'generation_parameters_not_supplied':True,
            'previous_fit_not_loaded':True,'seeds':SEEDS,'optimizer_bounds_and_calls_unchanged':True})
        if time.monotonic()-started>=soft_budget:return pause('before_inverse_pair')
        notify('inverse_running')
        command=[sys.executable,'-u',str(code/'run_inverse_pair.py'),'--root',str(root),'--run-dir',str(run_dir),
            '--block-dir',str(block_dir),'--soft-budget',str(soft_budget),'--started-monotonic',str(started),
            '--observations-path',str(obs_target),'--known-config-path',str(known_target),'--task-input-manifest',str(task_manifest)]
        state(out/'inverse_command.json',{'argv':command,'seeds':SEEDS,'variant':'S_both',
            'observation_sha256':payload['observation_sha256'],'known_sha256':payload['known_sha256']})
        remaining=max(1,int(soft_budget-(time.monotonic()-started)))
        with (block_dir/'inverse_pair.stdout').open('xb') as so,(block_dir/'inverse_pair.stderr').open('xb') as se:
            proc=subprocess.run(command,stdout=so,stderr=se,timeout=remaining)
        if proc.returncode not in (0,75):raise RuntimeError(f'inverse pair stopped: rc={proc.returncode}')
        if proc.returncode==75:
            state(out/'continuation.json',{'task':TASK,'status':'paused_soft_budget_inverse','block_index':block_index,
                'inverse_progress':json.loads((out/'inverse_progress.json').read_text(encoding='utf-8')),
                'code_sha256':code_fingerprint,'config_sha256':config_sha})
            return 75
        report=json.loads(report_path.read_text(encoding='utf-8'))
        state(out/'engineering_status.json',{'generation_and_inverse_completed':True,
            'holdout_gate_pass':report['spectral_checks']['5']['spectral_pass'],'field_complex_L2_engineering_limit':.03,
            'original_field_sampling_pass':False,'window_sampling_pass':False,'actual_apparatus_qualified':False,
            'old_thresholds_not_rewritten':True})
        state(out/'continuation.json',{'task':TASK,'status':'completed','block_index':block_index,
            'code_sha256':code_fingerprint,'config_sha256':config_sha})
        notify('completed',all_requested_finished=True,full_spectrum_generated=True,inverse_completed=True)
        return 0
    except Exception:
        error=traceback.format_exc();state(out/'failure.json',{'task':TASK,'error':error,'block_index':block_index})
        notify('failed',error=error);return 1

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--run-dir',type=Path,required=True)
    p.add_argument('--block-dir',type=Path,required=True);p.add_argument('--block-index',type=int,choices=[1,2],required=True)
    p.add_argument('--soft-budget',type=int,default=3300);a=p.parse_args()
    raise SystemExit(main(a.root,a.run_dir,a.block_dir,a.block_index,a.soft_budget))
