"""One locked GPU stream: strict smoke -> new nodes -> full spectrum -> blind inverse."""
import argparse,copy,datetime,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
import numpy as np
from cloud_runtime import initialize,Detector,sha,save,state
from model import evaluate,center_carrier

def main(root,run_dir,block_dir,block_index,soft_budget):
    started=time.monotonic();out=run_dir/'output';out.mkdir(parents=True,exist_ok=True);data=root/'data';code=root/'code';native_data=Path(os.environ['TILT_NATIVE_DATA'])
    cfg=json.loads((code/'config.json').read_text(encoding='utf-8'));plan=json.loads((code/'initial_plan.json').read_text(encoding='utf-8'))
    waves=np.unique(np.r_[np.arange(*plan['support_nm'],plan['response_step_nm']),plan['support_nm'][1],plan['anchors_nm'],cfg['native_holdout_nm']])
    fingerprint=sha(root/'frozen_forward_manifest/code.sha256');configsha=sha(code/'config.json')
    pending=[float(w) for w in waves];rows=[];done=[];qualified=False
    def notify(stage,**kw):
        d={'time':datetime.datetime.now().astimezone().isoformat(),'stage':stage,'seconds':time.monotonic()-started,'completed_nodes':len(done),'finished':done,**kw}
        state(out/'progress.json',d);print(json.dumps({k:v for k,v in d.items() if k!='finished'}),flush=True)
    try:
        xp,eq,transform,receiver,FixedReceiver,power,Spline,device=initialize();detector=Detector(xp,data)
        cache=out/'node_cache';cache.mkdir(exist_ok=True);notify('waiting_for_new_native_fields',device=device)
        native_manifest=json.loads((data/'native_input_manifest.json').read_text(encoding='utf-8')); native_map={float(r['wavelength_nm']):r for r in native_manifest['records']}
        if len(native_map)!=93: raise ValueError('Expected exactly 93 native input records')
        for wave,row in native_map.items():
            for fn,key in ((row['file'],'sha256'),(row['metadata'],'metadata_sha256')):
                if sha(native_data/fn)!=row[key]: raise ValueError('Native input hash mismatch: '+fn)
        qfile=out/'qualification.json'
        if qfile.exists():
            q=json.loads(qfile.read_text(encoding='utf-8')); qualified=bool(q.get('pass') and q.get('config_sha256')==configsha and q.get('native_400_sha256')==native_map[400.0]['sha256'])
            if not qualified: raise ValueError('Existing qualification identity mismatch')
        while pending:
            available=[w for w in pending if w in native_map and (native_data/native_map[w]['metadata']).exists()]
            if not qualified:available=[w for w in available if w==400.]
            if not available:
                if time.monotonic()-started>soft_budget:
                    state(out/'continuation.json',{'task':'TASK_OAP_TILT_DEFAULT_20261026_01','status':'paused_soft_budget','block_index':block_index,'completed_nodes':done,'pending_nodes':pending,'code_sha256':fingerprint,'config_sha256':configsha}); notify('paused_soft_budget'); return 75
                time.sleep(2.);continue
            w=available[0];meta_path=native_data/native_map[w]['metadata'];meta=json.loads(meta_path.read_text(encoding='utf-8'));file=native_data/meta['file']
            assert sha(file)==meta['sha256'];assert meta['actual_API_position_error_mm']<1e-9 and meta['actual_API_carrier_error']<1e-11
            with np.load(file) as z:host=z['envelope'].copy()
            envelope=xp.asarray(host,dtype=xp.complex128)
            if not qualified:
                # Independent CPU diagnostic on this cloud host, never a CPU production fallback.
                import finufft
                from source_bridge import build_equations
                cpu_eq=build_equations(np,finufft,False)
                control=copy.deepcopy(meta);modes=control['source_tables']['5'];control['source_tables']['5']=[min(modes,key=lambda q:sum(float(v)*float(v) for v in q['shift_m']))]
                cpu=evaluate(cpu_eq,np,finufft,host,control,cfg,5,receiver,FixedReceiver,power)
                gpu=evaluate(eq,xp,transform,envelope,control,cfg,5,receiver,FixedReceiver,power,synchronize=lambda:xp.cuda.get_current_stream().synchronize())
                ratio=float(np.max(abs(cpu['ratio']-xp.asnumpy(gpu['ratio']))))
                gram=float(np.max(abs(cpu['gram']/cpu['reference'][:,None,None]-xp.asnumpy(gpu['gram']/gpu['reference'][:,None,None]))))
                q={'pass':max(ratio,gram)<1e-8 and detector.closure<1e-9,'CPU_GPU_ratio_max_abs':ratio,
                   'CPU_GPU_normalized_Gram_max_abs':gram,'strict_detector_closure':detector.closure,
                   'scope':'New native field and physical frame, one off-axis source mode dual polarization; not spatial/source convergence'}
                q.update({'config_sha256':configsha,'native_400_sha256':native_map[400.0]['sha256'],'native_400_metadata_sha256':native_map[400.0]['metadata_sha256'],'source_order':5,'mode_count':1,'case_beta_x_deg':cfg['case']['beta_x_deg'],'case_beta_y_deg':cfg['case']['beta_y_deg']});state(out/'qualification.json',q);assert q['pass'],q;qualified=True;notify('qualified_new_callbacks',qualification=q)
            row={'wavelength_nm':w,'file':file.name,'metadata':meta_path.name,'sha256':sha(file),'metadata_sha256':sha(meta_path)}
            for order in (5,):
                if time.monotonic()-started>soft_budget:
                    state(out/'continuation.json',{'task':'TASK_OAP_TILT_DEFAULT_20261026_01','status':'paused_soft_budget','block_index':block_index,'completed_nodes':done,'pending_nodes':pending,'code_sha256':fingerprint,'config_sha256':configsha}); notify('paused_soft_budget'); return 75
                exact={'wave':w,'order':order,'field_sha256':row['sha256'],'metadata_sha256':row['metadata_sha256'],'config_sha256':configsha,'code_fingerprint':fingerprint}
                key=hashlib.sha256(json.dumps(exact,sort_keys=True).encode()).hexdigest();folder=cache/key;folder.mkdir(parents=True,exist_ok=True)
                cache_complete=folder/'complete.json'
                if cache_complete.exists():
                    cm=json.loads(cache_complete.read_text(encoding='utf-8')); arr=folder/cm['array_file']
                    if cm.get('inputs')!=exact or sha(arr)!=cm.get('array_sha256'): raise ValueError('Existing node cache identity/hash mismatch')
                    done.append({'w':w,'order':order,'key':key,'status':'reused_exact_complete_cache'}); notify('native_node_reused',last=done[-1])
                    continue
                begin=time.monotonic()
                result=evaluate(eq,xp,transform,envelope,meta,cfg,order,receiver,FixedReceiver,power,synchronize=lambda:xp.cuda.get_current_stream().synchronize())
                array=folder/f'node_block{block_index:02d}.npz';np.savez_compressed(array,**{k:xp.asnumpy(v) if hasattr(v,'get') else v for k,v in result.items()})
                state(folder/'complete.json',{'inputs':exact,'array_file':array.name,'array_sha256':sha(array),'seconds':time.monotonic()-begin,
                    'raw_Gram_rephase_closure':float(result['closure']),'task_id':'TASK_OAP_TILT_DEFAULT_20261026_01','block_index':block_index})
                done.append({'w':w,'order':order,'key':key,'seconds':time.monotonic()-begin});notify('native_node_complete',last=done[-1])
                del result;xp.get_default_memory_pool().free_all_blocks()
            rows.append(row);pending.remove(w);del envelope,host;xp.get_default_memory_pool().free_all_blocks()
        inputs=data/'inputs_tilt_01.json';state(inputs,{'records':[{**r,'file':native_map[r['wavelength_nm']]['file'],'metadata':native_map[r['wavelength_nm']]['metadata']} for r in [dict(wavelength_nm=w,file=native_map[w]['file'],metadata=native_map[w]['metadata'],sha256=native_map[w]['sha256'],metadata_sha256=native_map[w]['metadata_sha256']) for w in sorted(native_map)]],'orders':[5],'native_manifest_sha256':sha(data/'native_input_manifest.json')})
        notify('fullband_reconstruction')
        from cloud_finalize_tilt import main as finalize
        fullstage=out/f'fullband_job_{os.environ["CLOUD_RUN_ID"]}'
        full=fullstage/'fullband_GH5.npz'; report_path=fullstage/'fullband_report.json'; identity_path=fullstage/'identity.json'
        if identity_path.exists():
            ident=json.loads(identity_path.read_text(encoding='utf-8'))
            if ident.get('config_sha256')!=configsha or ident.get('native_manifest_sha256')!=sha(data/'native_input_manifest.json') or sha(full)!=ident.get('fullband_sha256') or not report_path.is_file():
                raise ValueError('Existing fullband identity mismatch; preserve and stop')
        elif full.exists() or report_path.exists():
            raise ValueError('Unidentified partial fullband output exists; preserve and stop')
        else:
            finalize(native_data,data,inputs,out)
            if not full.is_file() or not report_path.is_file(): raise ValueError('Fullband finalize did not produce required files')
            state(identity_path,{'task':'TASK_OAP_TILT_DEFAULT_20261026_01','config_sha256':configsha,'native_manifest_sha256':sha(data/'native_input_manifest.json'),'code_sha256':fingerprint,'fullband_sha256':sha(full),'report_sha256':sha(report_path)})
        with np.load(full) as z:
            if z['roi_spectra'].shape!=(5,20001) or not np.isfinite(z['roi_spectra']).all(): raise ValueError('Fullband output shape/finite gate failed')
            obs_target=data/'observations_GH5.npz'
            if obs_target.exists():
                with np.load(obs_target,allow_pickle=False) as old:
                    if old['spectra'].shape!=(5,20001) or not np.array_equal(old['spectra'],z['roi_spectra']): raise ValueError('Existing observation mismatch; preserve and stop')
            else: np.savez_compressed(obs_target,wavelength_nm=z['wavelength_nm'],spectra=z['roi_spectra'])
            ref_target=out/'generated_reference_raw_GH5.npz'
            if not ref_target.exists(): np.savez_compressed(ref_target,reference_raw=z['raw_reference'])
        im=json.loads((data/'instrument.json').read_text(encoding='utf-8'))
        # Retained exact detector metadata has extra fields harmless to the inverse.
        known={'roi_um':200.,'centers_nm':[[0.,0.],[-250000.,0.],[250000.,0.],[0.,-250000.],[0.,250000.]],
            'planes':{k:{'R':json.loads((native_data/native_map[400.0]['metadata']).read_text(encoding='utf-8'))['planes'][k]['R']} for k in ('8','10','13','15')},
            'inverse_model':'13-path TMM + local wedge + uniform disk ROI; not full-spatial inverse',
            'reference_material':'Nominal Corning C79-80','source_quadrature_converged':False,
            'generation_parameters_not_supplied':True,'field_gate_relaxed_for_engineering':True}
        state(data/'known.json',known)
        state(out/'inverse_input_isolation.json',{'observation_sha256':sha(data/'observations_GH5.npz'),
            'known_keys':list(known),'reference_arm_only':True,'sample_raw_or_Gram_not_supplied':True,'previous_fit_not_loaded':True,
            'seeds':[2026102601,2026102602],'optimizer_bounds_and_calls_unchanged':True})
        notify('inverse_running')
        remaining=max(1,int(soft_budget-(time.monotonic()-started)))
        command=[sys.executable,'-u',str(code/'run_inverse_pair.py'),'--root',str(root),'--run-dir',str(run_dir),'--block-dir',str(block_dir),'--soft-budget',str(soft_budget),'--started-monotonic',str(started)]
        state(out/'inverse_command.json',{'argv':command,'seeds':[2026102601,2026102602],'variant':'S_both','observation_sha256':sha(data/'observations_GH5.npz'),'known_sha256':sha(data/'known.json')})
        with (block_dir/'inverse_pair.stdout').open('xb') as so,(block_dir/'inverse_pair.stderr').open('xb') as se:
            proc=subprocess.run(command,stdout=so,stderr=se,timeout=max(1,remaining))
        if proc.returncode not in (0,75): raise RuntimeError(f'inverse pair stopped: rc={proc.returncode}')
        if proc.returncode==75:
            state(out/'continuation.json',{'task':'TASK_OAP_TILT_DEFAULT_20261026_01','status':'paused_soft_budget_inverse','block_index':block_index,'inverse_progress':json.loads((out/'inverse_progress.json').read_text()),'code_sha256':fingerprint,'config_sha256':configsha})
            return 75
        state(out/'engineering_status.json',{'generation_and_inverse_completed':True,'holdout_gate_pass':json.loads((out/f'fullband_job_{os.environ["CLOUD_RUN_ID"]}'/'fullband_report.json').read_text(encoding='utf-8'))['spectral_checks']['5']['spectral_pass'],
            'field_complex_L2_engineering_limit':.03,'original_field_sampling_pass':False,'window_sampling_pass':False,
            'actual_apparatus_qualified':False,'old_thresholds_not_rewritten':True})
        state(out/'continuation.json',{'task':'TASK_OAP_TILT_DEFAULT_20261026_01','status':'completed','block_index':block_index,'code_sha256':fingerprint,'config_sha256':configsha});notify('completed',all_requested_finished=True,full_spectrum_generated=True,inverse_completed=True)
        return 0
    except Exception:
        error=traceback.format_exc();state(out/'failure.json',{'error':error,'block_index':block_index});notify('failed',error=error);return 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--run-dir',type=Path,required=True);p.add_argument('--block-dir',type=Path,required=True);p.add_argument('--block-index',type=int,choices=[1,2],required=True);p.add_argument('--soft-budget',type=int,default=3300);a=p.parse_args();raise SystemExit(main(a.root,a.run_dir,a.block_dir,a.block_index,a.soft_budget))
