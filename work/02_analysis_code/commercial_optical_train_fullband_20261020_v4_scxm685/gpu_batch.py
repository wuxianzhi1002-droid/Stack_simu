"""Single-GPU, one-hour, exact-input cached engineering node groups.

No CPU fallback. Each mode keeps its own carrier; incoherent raw powers are
summed before the common-carrier Gram interpolation and strict detector.
"""
import argparse,gc,hashlib,json,os,time,traceback
from pathlib import Path
import numpy as np
from gpu_runtime import initialize,sha,save,state
from model import evaluate
class SoftBudget(Exception):pass
def main(data,inputs,out,budget):
    if not os.environ.get('SLURM_JOB_ID'):raise RuntimeError('Compute-node only')
    out.mkdir(parents=True,exist_ok=True);job=os.environ['SLURM_JOB_ID'];started=time.perf_counter();stop=started+budget
    xp,eq,transform,receiver,FixedReceiver,power,Spline,device=initialize()
    config_path=Path(__file__).parent/'config.json';config=json.loads(config_path.read_text());plan=json.loads(inputs.read_text())
    fingerprint=sha(Path(__file__).parent.parent/'code.sha256');cache=out/'node_cache';cache.mkdir(exist_ok=True)
    ledger={'job_id':job,'input_manifest':str(inputs),'input_sha256':sha(inputs),'device':device,'finished':[],'failed':[],
            'all_requested_finished':False,'full_spectrum_generated':False,'configuration_sha256':sha(config_path),'code_fingerprint':fingerprint}
    try:
        for row in plan['records']:
            metadata_path=data/row['metadata'];file=data/row['file']
            if sha(metadata_path)!=row['metadata_sha256'] or sha(file)!=row['sha256']:raise ValueError('Input checksum changed')
            metadata=json.loads(metadata_path.read_text())
            with np.load(file,allow_pickle=False) as d:envelope=xp.asarray(d['envelope'],dtype=xp.complex128)
            orders=list(plan.get('orders',[3,5]))
            if metadata['wavelength_nm'] in (200.,400.,600.) and 7 not in orders:orders.append(7)
            for order in orders:
                exact={'wave':metadata['wavelength_nm'],'order':order,'field_sha256':row['sha256'],'metadata_sha256':row['metadata_sha256'],
                       'config_sha256':sha(config_path),'code_fingerprint':fingerprint}
                key=hashlib.sha256(json.dumps(exact,sort_keys=True).encode()).hexdigest();folder=cache/key;folder.mkdir(exist_ok=True)
                done=folder/'complete.json'
                if done.exists():
                    record=json.loads(done.read_text())
                    if record['inputs']!=exact or sha(folder/record['array_file'])!=record['array_sha256']:raise ValueError('Cache mismatch')
                    ledger['finished'].append({'w':exact['wave'],'order':order,'key':key,'reused_exact_forward':True});continue
                if time.perf_counter()>stop-60:raise SoftBudget()
                print(f'NODE {exact["wave"]:.6f}nm GH{order}',flush=True);begin=time.perf_counter()
                def progress(p):
                    if time.perf_counter()>stop:raise SoftBudget()
                result=evaluate(eq,xp,transform,envelope,metadata,config,order,receiver,FixedReceiver,power,
                                synchronize=lambda:xp.cuda.get_current_stream().synchronize(),progress=progress)
                arrayfile=f'node_job_{job}.npz'
                host={k:xp.asnumpy(v) if hasattr(v,'get') else v for k,v in result.items()}
                with (folder/arrayfile).open('xb') as stream:np.savez_compressed(stream,**host)
                record={'inputs':exact,'array_file':arrayfile,'array_sha256':sha(folder/arrayfile),'seconds':time.perf_counter()-begin,
                        'job_id':job,'mode_count':2*order*order,'ratio':host['ratio'].tolist(),'raw_Gram_rephase_closure':float(host['closure'])}
                save(done,record);ledger['finished'].append({'w':exact['wave'],'order':order,'key':key,'seconds':record['seconds']})
                state(out/f'continuation_{job}.json',ledger);print(json.dumps(ledger['finished'][-1]),flush=True)
                gc.collect();xp.get_default_memory_pool().free_all_blocks()
            del envelope;gc.collect();xp.get_default_memory_pool().free_all_blocks()
        ledger['all_requested_finished']=True
    except SoftBudget:
        ledger['soft_budget_stop']=True;print('One-hour block budget reached; preserve exact completed nodes',flush=True)
    except Exception:
        ledger['failed'].append({'error':traceback.format_exc()});print(ledger['failed'][-1]['error'],flush=True)
    ledger['seconds']=time.perf_counter()-started;state(out/f'continuation_{job}.json',ledger)
    return 1 if ledger['failed'] else 0
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--inputs',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--budget-seconds',type=float,default=3180.)
    a=p.parse_args();raise SystemExit(main(a.data,a.inputs,a.output,a.budget_seconds))
