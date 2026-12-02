"""One locked GPU stream: strict smoke -> new nodes -> full spectrum -> blind inverse."""
import argparse,copy,datetime,hashlib,json,os,subprocess,sys,time,traceback
from pathlib import Path
import numpy as np
from cloud_runtime import initialize,Detector,sha,save,state
from model import evaluate,center_carrier

def main(root):
    started=time.monotonic();out=root/'output';out.mkdir(exist_ok=False);data=root/'data';code=root/'code'
    cfg=json.loads((code/'config.json').read_text(encoding='utf-8'));plan=json.loads((code/'initial_plan.json').read_text(encoding='utf-8'))
    waves=np.unique(np.r_[np.arange(*plan['support_nm'],plan['response_step_nm']),plan['support_nm'][1],plan['anchors_nm'],cfg['native_holdout_nm']])
    fingerprint=sha(root/'frozen_forward_manifest/code.sha256');configsha=sha(code/'config.json')
    pending=[400.]+[float(w) for w in waves if w!=400.];rows=[];done=[];qualified=False
    def notify(stage,**kw):
        d={'time':datetime.datetime.now().astimezone().isoformat(),'stage':stage,'seconds':time.monotonic()-started,'completed_nodes':len(done),'finished':done,**kw}
        state(out/'progress.json',d);print(json.dumps({k:v for k,v in d.items() if k!='finished'}),flush=True)
    try:
        xp,eq,transform,receiver,FixedReceiver,power,Spline,device=initialize();detector=Detector(xp,data)
        cache=out/'node_cache';cache.mkdir();notify('waiting_for_new_native_fields',device=device)
        while pending:
            available=[w for w in pending if (data/f'field_{w:.6f}.json').exists()]
            if not qualified:available=[w for w in available if w==400.]
            if not available:
                if time.monotonic()-started>3300:raise TimeoutError('Single one-hour stream budget; no automatic duplicate')
                time.sleep(2.);continue
            w=available[0];meta_path=data/f'field_{w:.6f}.json';meta=json.loads(meta_path.read_text(encoding='utf-8'));file=data/meta['file']
            assert sha(file)==meta['sha256'];assert meta['actual_API_position_error_mm']<1e-9 and meta['actual_API_carrier_error']<1e-11
            with np.load(file) as z:host=z['envelope'].copy()
            envelope=xp.asarray(host,dtype=xp.complex128)
            if not qualified:
                # Independent CPU diagnostic on this cloud host, never a CPU production fallback.
                import finufft
                from source_bridge import build_equations
                cpu_eq=build_equations(np,finufft,False)
                control=copy.deepcopy(meta);control['source_tables']['3']=[control['source_tables']['3'][-1]]
                cpu=evaluate(cpu_eq,np,finufft,host,control,cfg,3,receiver,FixedReceiver,power)
                gpu=evaluate(eq,xp,transform,envelope,control,cfg,3,receiver,FixedReceiver,power,synchronize=lambda:xp.cuda.get_current_stream().synchronize())
                ratio=float(np.max(abs(cpu['ratio']-xp.asnumpy(gpu['ratio']))))
                gram=float(np.max(abs(cpu['gram']/cpu['reference'][:,None,None]-xp.asnumpy(gpu['gram']/gpu['reference'][:,None,None]))))
                q={'pass':max(ratio,gram)<1e-8 and detector.closure<1e-9,'CPU_GPU_ratio_max_abs':ratio,
                   'CPU_GPU_normalized_Gram_max_abs':gram,'strict_detector_closure':detector.closure,
                   'scope':'New native field and physical frame, one off-axis source mode dual polarization; not spatial/source convergence'}
                save(out/'qualification.json',q);assert q['pass'],q;qualified=True;notify('qualified_new_callbacks',qualification=q)
            row={'wavelength_nm':w,'file':file.name,'metadata':meta_path.name,'sha256':sha(file),'metadata_sha256':sha(meta_path)}
            for order in ([3,5,7] if w in (200.,400.,600.) else [3,5]):
                if time.monotonic()-started>3300:raise TimeoutError('One-hour GPU block budget; preserve all nodes')
                exact={'wave':w,'order':order,'field_sha256':row['sha256'],'metadata_sha256':row['metadata_sha256'],'config_sha256':configsha,'code_fingerprint':fingerprint}
                key=hashlib.sha256(json.dumps(exact,sort_keys=True).encode()).hexdigest();folder=cache/key;folder.mkdir()
                begin=time.monotonic()
                result=evaluate(eq,xp,transform,envelope,meta,cfg,order,receiver,FixedReceiver,power,synchronize=lambda:xp.cuda.get_current_stream().synchronize())
                array=folder/'node_stream01.npz';np.savez_compressed(array,**{k:xp.asnumpy(v) if hasattr(v,'get') else v for k,v in result.items()})
                save(folder/'complete.json',{'inputs':exact,'array_file':array.name,'array_sha256':sha(array),'seconds':time.monotonic()-begin,
                    'raw_Gram_rephase_closure':float(result['closure']),'job_id':'stream01'})
                done.append({'w':w,'order':order,'key':key,'seconds':time.monotonic()-begin});notify('native_node_complete',last=done[-1])
                del result;xp.get_default_memory_pool().free_all_blocks()
            rows.append(row);pending.remove(w);del envelope,host;xp.get_default_memory_pool().free_all_blocks()
        inputs=data/'inputs_initial_01.json';save(inputs,{'records':rows,'orders':[3,5]})
        notify('fullband_reconstruction')
        from cloud_finalize import main as finalize
        finalize(data,inputs,out)
        full=out/f'fullband_job_{os.environ["CLOUD_RUN_ID"]}'/'fullband_GH5.npz'
        with np.load(full) as z:
            np.savez_compressed(data/'observations.npz',wavelength_nm=z['wavelength_nm'],spectra=z['roi_spectra'])
            np.savez_compressed(data/'reference_calibration.npz',reference_raw=z['raw_reference'])
        im=json.loads((data/'instrument.json').read_text(encoding='utf-8'))
        # Retained exact detector metadata has extra fields harmless to the inverse.
        known={'roi_um':200.,'centers_nm':[[0.,0.],[-250000.,0.],[250000.,0.],[0.,-250000.],[0.,250000.]],
            'planes':{k:{'R':meta['planes'][k]['R']} for k in ('8','10','13','15')},
            'inverse_model':'13-path TMM + local wedge + uniform disk ROI; not full-spatial inverse',
            'reference_material':'Nominal Corning C79-80','source_quadrature_converged':False,
            'generation_parameters_not_supplied':True,'field_gate_relaxed_for_engineering':True}
        save(data/'known.json',known)
        save(out/'inverse_input_isolation.json',{'observation_sha256':sha(data/'observations.npz'),
            'known_keys':list(known),'reference_arm_only':True,'sample_raw_or_Gram_not_supplied':True,'previous_fit_not_loaded':True,
            'seed':2026102101,'optimizer_bounds_and_calls_unchanged':True})
        notify('inverse_running')
        command=[sys.executable,'-u',str(code/'run_inverse_v2.py'),'--observations',str(data/'observations.npz'),
            '--instrument',str(data/'known.json'),'--output',str(out/'inverse_run01'),'--generations','40','--local-nfev','100','--seed','2026102101']
        save(out/'inverse_command.json',{'argv':command})
        remaining=max(1,int(3450-(time.monotonic()-started)))
        with (out/'inverse.stdout').open('xb') as so,(out/'inverse.stderr').open('xb') as se:
            rc=subprocess.run(command,stdout=so,stderr=se,timeout=remaining).returncode
        assert rc==0,('inverse failed',rc)
        save(out/'engineering_status.json',{'generation_and_inverse_completed':True,'geometric_real_propagation_pass':True,
            'field_complex_L2_engineering_limit':.03,'original_field_sampling_pass':False,'window_sampling_pass':False,
            'actual_apparatus_qualified':False,'old_thresholds_not_rewritten':True})
        notify('completed',all_requested_finished=True,full_spectrum_generated=True,inverse_completed=True)
        return 0
    except Exception:
        error=traceback.format_exc();save(out/'failure.json',{'error':error});notify('failed',error=error);return 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);raise SystemExit(main(p.parse_args().root))
