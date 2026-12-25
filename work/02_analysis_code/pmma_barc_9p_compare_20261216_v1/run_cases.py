"""Plan, seal, acquire, and resume per-observation blind fits."""
from solver import *
import argparse
import io
import json
import platform
import subprocess
import time
import traceback

FULL = dict(b1b_tier=1,e2_tier=1,b3_tier=1,d1_tier=1,b2_tier=1,
            pzt_scale_err=.002,pzt_jitter_nm=.2,lamp_fluct_rms=.0015,use_monitor=True)
CLEAN = dict(pzt_scale_err=0.,pzt_jitter_nm=0.,lamp_fluct_rms=0.,use_monitor=False,
             b1b_tier=0,e2_tier=0,b3_tier=0,d1_tier=0,b2_tier=0)
MATCH = dict(A00='C3_free_closedPZT',A01='C3_floor001_closedPZT',A11='C4_prior_closedPZT')
BARC_TRUTH_SEED = 2026121604
BARC_PRIOR_SEED = 2026121605


def path_pair(key):
    return OUT/'observations'/f'{key}.npz',OUT/'solutions'/f'{key}.json'


def plan_cases():
    if (OUT/'plan_seal.json').exists():
        check_plan_seal()
        return
    design = read(OUT/'m1_design.json')
    config = {k:design['metrics']['five'][name]['wave_nm'] for k,name in design['selected'].items()}
    tasks,truth,priors = {},{},{}
    mid = [row for row in read(V4_OUT/'blind_truth_table.json')['cases'] if row['regime_band']=='mid_100um']
    assert [r['case_id'] for r in mid]==list(range(10,20))

    def add(stage,stack,k,case,mode,p,dtemp,seed,settings,variants,prior=None):
        key = f'{stage}__{stack}__K{k}__{mode}__{case:02d}'
        tasks[key]=dict(stage=stage,stack=stack,K=int(k),case=case,mode=mode,seed=seed,
                        wave_nm=config[k],settings=settings,variants=variants)
        truth[key]=dict(theta=p.tolist(),delta_T_K=dtemp)
        if prior is not None:
            priors[key]=prior.tolist()

    def blind(row,stack):
        i=row['case_id']
        rng=np.random.default_rng(np.random.SeedSequence([BARC_TRUTH_SEED,i]))
        barc=rng.uniform(40,60)
        rng_prior=np.random.default_rng(np.random.SeedSequence([BARC_PRIOR_SEED,i]))
        noise=rng_prior.normal(0,.5)
        theta=np.asarray(row['theta_true'])
        prior=np.asarray(row['prior_unbiased_nm'])
        if stack=='five':
            return np.insert(theta,4,barc),np.insert(prior,1,barc+noise)
        return theta,prior

    for stack in ('five','four'):
        for k,idx in [('10',1),('15',7)]:
            row=mid[idx]
            theta,_=blind(row,stack)
            settings=dict(zero_noise=True,include_rf_top=False,t_total_s=1.)
            add('M2',stack,k,row['case_id'],'zero',theta,0.,0,settings,dict(integrated='closure'))
        for k in ('10','15'):
            for i in range(20):
                env=np.random.default_rng(np.random.SeedSequence([v4.MC_SEED_BASE,7777,i]))
                p=dimensions(stack)[0].copy()
                p[-1],dtemp=float(env.uniform(-5,5)),float(env.uniform(-.5,.5))
                prior_rng=np.random.default_rng(np.random.SeedSequence([v4.MC_SEED_BASE,9999,i]))
                prior=dimensions('four')[0][3:-1]+prior_rng.normal(0,.5,4)
                if stack=='five':
                    rng=np.random.default_rng(np.random.SeedSequence([BARC_PRIOR_SEED,9999,i]))
                    prior=np.insert(prior,1,50.+rng.normal(0,.5))
                c1='C1_E1_filt20s'
                c2='C2_S3_B1bE2_T1'
                add('M3',stack,k,i,c1,p,dtemp,i,
                    dict(t_total_s=20.,budget_mode='filtered_eq99x',filter_bw_nm=.05),dict(A00=c1))
                add('M3',stack,k,i,c2,p,dtemp,i,
                    dict(t_total_s=1.,b1b_tier=1,e2_tier=1),dict(A00=c2))
                add('M3',stack,k,i,'full',p,dtemp,i,
                    dict(FULL,t_total_s=20.,budget_mode='filtered_eq99x',eta_mono=.30),MATCH,prior)
        for row in mid:
            i=row['case_id']
            theta,prior=blind(row,stack)
            add('M4',stack,'10',i,'mid',theta,row['delta_T_K'],1000+i,dict(FULL,t_total_s=1.),
                {m:m for m in MATCH},prior)
    assert len(tasks)==264
    write(OUT/'plan.json',tasks)
    write(OUT/'score_truth.json',truth)
    write(OUT/'a11_prior_centers.json',priors)
    write(OUT/'plan_seal.json',{name:cb.file_sha256(OUT/name)
                                for name in ['plan.json','score_truth.json','a11_prior_centers.json']})
    print('Cases planned',len(tasks),flush=True)


def check_plan_seal(solver_only=False):
    seal=read(OUT/'plan_seal.json')
    for name,sha in seal.items():
        if solver_only and name=='score_truth.json':
            continue
        if cb.file_sha256(OUT/name)!=sha:
            raise ValueError(f'Sealed input changed: {name}')
    return seal


def acquire_one(key, task, truth, geometry, rad):
    obs_path,_=path_pair(key)
    opts=dict(CLEAN,include_rf_top=True,linewidth_fwhm_nm=.05)
    opts.update(task['settings'])
    trace={}
    start=time.perf_counter()
    result=acquire(np.asarray(task['wave_nm']),np.asarray(truth['theta']),geometry,rad,
                   stack=task['stack'],seed=task['seed'],delta_T_K=truth['delta_T_K'],
                   trace=trace,**opts)
    evidence={k:v for k,v in trace.items() if v is not None}
    circ=result['circuit']
    buf=io.BytesIO()
    np.savez_compressed(buf, **evidence, **{k:v for k,v in result.items() if k!='circuit'},
                        seconds=time.perf_counter()-start,rf_ohm=circ['rf_ohm'],
                        sigma_tia_e=circ['sigma_tia_e'])
    obs_path.parent.mkdir(parents=True,exist_ok=True)
    cb.atomic_bytes(obs_path,buf.getvalue())


def fit_one(key,task,prior,geometry,obs_seal):
    obs_path,fit_path=path_pair(key)
    expected=obs_seal[key]
    if cb.file_sha256(obs_path)!=expected:
        raise ValueError(f'Observation fingerprint mismatch: {key}')
    with np.load(obs_path,allow_pickle=False) as obs:
        wave,r,sigma=(obs[k] for k in ('wave_nm','r_hat','sigma_r'))
    if not np.array_equal(wave,task['wave_nm']):
        raise ValueError(f'Observation wavelength order mismatch: {key}')
    fit=fit_observation(wave,r,sigma,geometry,task,prior)
    write(fit_path,{'observation_sha256':expected,**fit})
    return fit


def run_shard(phase,index,count,only):
    solver_only=phase=='solve'
    check_plan_seal(solver_only=solver_only)
    tasks=read(OUT/'plan.json')
    if solver_only:
        priors=read(OUT/'a11_prior_centers.json')
        obs_seal=read(OUT/'observation_seal.json')
        geometry=cb.load_frozen_bundle()['geometry']
    else:
        truth=read(OUT/'score_truth.json')
        bundle,rad=initialize()
        geometry=bundle['geometry']
    jobs=[(key,task) for key,task in sorted(tasks.items()) if only is None or key==only]
    status_path=OUT/'runtime'/f'{phase}_{index}.json'
    for key,task in jobs[index::count]:
        obs_path,fit_path=path_pair(key)
        if (fit_path if solver_only else obs_path).exists():
            continue
        start=time.perf_counter()
        write(status_path,dict(key=key,state='running',utc=time.time(),pid=os.getpid()))
        try:
            if solver_only:
                fit=fit_one(key,task,priors.get(key),geometry,obs_seal)
            else:
                acquire_one(key,task,truth[key],geometry,rad)
        except Exception:
            write(OUT/'runtime'/f'{key}.{phase}.error.json',dict(error=traceback.format_exc()))
            raise
        write(status_path,dict(key=key,state='done',utc=time.time(),pid=os.getpid(),
                               seconds=time.perf_counter()-start))
        print(phase,key,round(time.perf_counter()-start,4),flush=True)


def supervise(phase,workers,total_seconds,case_seconds):
    handles=[]
    procs=[]
    launched=time.monotonic()
    try:
        logs=OUT/'runtime'
        logs.mkdir(parents=True,exist_ok=True)
        for i in range(workers):
            h=(logs/f'{phase}_{i}.log').open('a',encoding='utf-8')
            handles.append(h)
            procs.append(subprocess.Popen(
                [sys.executable,'-B',__file__,'shard',phase,str(i),str(workers)],
                stdout=h,stderr=subprocess.STDOUT,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS))
        while any(p.poll() is None for p in procs):
            if time.monotonic()-launched>total_seconds:
                raise TimeoutError(f'{phase} exceeded supervisor budget {total_seconds}s')
            for i,p in enumerate(procs):
                if p.poll() not in (None,0):
                    raise RuntimeError(f'{phase} shard {i} failed, see {logs}')
                status=logs/f'{phase}_{i}.json'
                if p.poll() is None and status.exists():
                    obj=read(status)
                    if obj['pid']==p.pid and obj['state']=='running' and time.time()-obj['utc']>case_seconds:
                        raise TimeoutError(f'{obj["key"]} exceeded per-case budget {case_seconds}s')
            time.sleep(1.)
        if any(p.returncode for p in procs):
            raise RuntimeError(f'Run failed, see {logs}')
    finally:
        for p in procs:
            if p.poll() is None:
                p.terminate()
        for p in procs:
            p.wait()
        for h in handles:
            h.close()


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('command',choices=['plan','seal','bench-acquire','bench','acquire','solve','shard'])
    ap.add_argument('shard_args',nargs='*')
    ap.add_argument('--workers',type=int,default=2)
    ap.add_argument('--seconds',type=int,default=4500)
    ap.add_argument('--case-seconds',type=int,default=120)
    args=ap.parse_args()
    if args.command=='plan':
        plan_cases()
    elif args.command=='shard':
        phase,i,n=args.shard_args
        run_shard(phase,int(i),int(n),None)
    elif args.command in ('bench-acquire','bench'):
        solving=args.command=='bench'
        check_plan_seal(solver_only=solving)
        tasks=read(OUT/'plan.json')
        keys=['M2__five__K15__zero__17','M3__five__K15__full__00']
        path=OUT/'runtime'/'benchmark_acquisition.json'
        if solving:
            priors=read(OUT/'a11_prior_centers.json')
            measurements=read(path)
            geometry=cb.load_frozen_bundle()['geometry']
        else:
            truth=read(OUT/'score_truth.json')
            bundle,rad=initialize()
            geometry=bundle['geometry']
            measurements={}
        for key in keys:
            task=tasks[key]
            obs_path,fit_path=path_pair(key)
            t0=time.perf_counter()
            if solving:
                if not fit_path.exists():
                    fit_one(key,task,priors.get(key),geometry,
                            {key:measurements[key]['observation_sha256']})
                measurements[key]['fit_seconds']=read(fit_path)['seconds']
            else:
                if not obs_path.exists():
                    acquire_one(key,task,truth[key],geometry,rad)
                measurements[key]={'acquisition_seconds':time.perf_counter()-t0,
                                   'observation_sha256':cb.file_sha256(obs_path)}
            print(key,measurements[key],flush=True)
        if solving:
            from threadpoolctl import threadpool_info
            write(OUT/'runtime'/'benchmark.json',dict(cases=measurements,python=sys.version,
                  platform=platform.platform(),cpu_count=os.cpu_count(),thread_pools=threadpool_info()))
        else:
            write(path,measurements)
    elif args.command=='seal':
        check_plan_seal()
        tasks=read(OUT/'plan.json')
        seal={k:cb.file_sha256(path_pair(k)[0]) for k in tasks}
        p=OUT/'observation_seal.json'
        if p.exists() and read(p)!=seal:
            raise ValueError('Observation seal changed')
        if not p.exists():
            write(p,seal)
        print('Sealed observations',len(seal))
    else:
        if not 1<=args.workers<=2:
            raise ValueError('B local job uses at most two processes')
        supervise(args.command,args.workers,args.seconds,args.case_seconds)


if __name__=='__main__':
    main()
