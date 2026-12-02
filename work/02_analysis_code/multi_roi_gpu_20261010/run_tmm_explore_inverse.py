"""Unqualified-config TMM fitting, separate from the frozen qualified route."""
import argparse
import hashlib
import json
from pathlib import Path
import time
import numpy as np
from scipy.optimize import least_squares
from backend import SpatialBackend
from inverse import search
from source_bridge import availability, verify_sources, gpu_source_hashes


def execute(config, observations, output, qualification):
    gate=json.loads(Path(qualification).read_text())
    if not (gate.get('inverse_qualified') and gate['sources']==verify_sources()
            and gate['gpu_sources']==gpu_source_hashes() and gate['runtime']==availability()):
        raise RuntimeError('Pinned inverse core/runtime mismatch')
    out=Path(output)
    if out.exists():raise ValueError('Choose fresh output; preserve original results')
    out.mkdir(parents=True); began=time.perf_counter()
    def notify(stage,*values):
        row=dict(stage=stage,values=list(values),elapsed_seconds=time.perf_counter()-began)
        (out/'progress.json').write_text(json.dumps(row));print(json.dumps(row),flush=True)
    try:
        notify('initializing');b=SpatialBackend(config)
        with np.load(observations,allow_pickle=False) as a:
            if not np.array_equal(a['wavelength_nm'],b.axis):raise ValueError('Wavelength mismatch; no automatic resampling')
            b.set_observations(a['spectra'])
        def forbidden(*args,**kwargs):raise RuntimeError('Exploration inverse must remain TMM-only')
        b.node=forbidden;b.predict_device=forbidden
        # A single numerical smoke check, explicitly NOT a config qualification.
        cpu=SpatialBackend(config,backend='numpy-diagnostic')
        smoke=[100.,.0003,-.0002]
        diff=float(np.max(abs(b.host(b.proxy_device(smoke))-cpu.proxy_device(smoke))))
        if diff>1e-9:raise RuntimeError('Exploration callback CPU/GPU smoke failed: '+str(diff))
        del cpu
        b.synchronize();setup=time.perf_counter()-began; started=time.perf_counter()
        if len(b.centers)>1:
            candidates,rows,grid,cost=search(b,notify)
            estimated=['L_um','beta_x_deg','beta_y_deg']; assumption=None
        else:
            # One ROI cannot supply an independent signed two-dimensional wedge.
            # No generated angles are used; fix both to zero as an explicit model.
            grid=np.linspace(95,105,501);cost=[]
            for i in range(0,501,4):
                u=np.column_stack([grid[i:i+4],np.zeros((len(grid[i:i+4]),2))])
                cost.extend(b.host(b.xp.mean((b.proxy_batch_device(u)-b.observed[None])**2,axis=(1,2))))
            cost=np.asarray(cost)
            minima=[i for i in range(1,500) if cost[i]<=cost[i-1] and cost[i]<=cost[i+1]]+[0,500]
            starts=[grid[i] for i in sorted(minima,key=lambda i:cost[i])[:8]]+[95.2,97.4,99.6,100.4,102.6,104.8]
            rows=[]
            for i,start in enumerate(starts):
                def fun(x):return b.host((b.proxy_device([float(x[0])*.1,0.,0.])-b.observed).ravel())
                fit=least_squares(fun,[start/.1],bounds=([950.],[1050.]),diff_step=1e-5,max_nfev=65,
                                  ftol=1e-11,xtol=1e-11,gtol=1e-10)
                rows.append(dict(start=[start,0.,0.],parameters=[float(fit.x[0])*.1,0.,0.],
                                 nfev=int(fit.nfev),success=bool(fit.success),RMSE=float(np.sqrt(np.mean(fun(fit.x)**2)))))
                notify('L_only_fit',i+1,len(starts))
            rows.sort(key=lambda r:r['RMSE']);candidates=[np.array(r['parameters']) for r in rows]
            estimated=['L_um'];assumption='Single ROI: beta_x=beta_y=0 ASSUMED, not estimated; tilted observations may bias L'
        u=candidates[0];pred=b.proxy_device(u);res=pred-b.observed;b.synchronize()
        elapsed=time.perf_counter()-started
        validation=dict(status='unverified',configuration_qualified=False,convergence_checks_performed=False,
                        cpu_gpu_smoke_max_abs=diff,description='探索TMM反演：单点CPU/GPU检查通过，但配置、模型偏差和可辨识性未认证')
        summary=dict(joint=dict(parameters=u.tolist(),RMSE=float(b.xp.sqrt(b.xp.mean(res**2))),
                               max_abs_R=float(b.xp.max(abs(res))),optimizer_success=rows[0]['success'],
                               nfev=rows[0]['nfev']),elapsed_seconds=elapsed,setup_seconds=setup,
                     total_seconds=time.perf_counter()-began,validation=validation,estimated_parameters=estimated,
                     angle_assumption=assumption,spatial_forward_calls=0,
                     scope='Known supplied films/instrument; no noise/uniqueness/experimental accuracy certification')
        np.savez_compressed(out/'joint_spectra.npz',wavelength_nm=b.axis,observed=b.host(b.observed),
                            predicted=b.host(pred),residual=b.host(res))
        np.savez_compressed(out/'global_profile.npz',L_um=grid,proxy_MSE=cost)
        (out/'search.json').write_text(json.dumps(dict(rows=rows,candidates=[v.tolist() for v in candidates]),indent=2))
        manifest=dict(configuration=b.p,sources=verify_sources(),gpu_sources=gpu_source_hashes(),runtime=availability(),
                      validation=validation,runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                      observation_sha256=hashlib.sha256(Path(observations).read_bytes()).hexdigest(),
                      initialization='fresh 501-point profile + independent starts; supplied geometry not used',precision='float64/complex128')
        (out/'manifest.json').write_text(json.dumps(manifest,indent=2));(out/'summary.json').write_text(json.dumps(summary,indent=2))
        notify('completed');return summary
    except Exception as exc:notify('failed',type(exc).__name__,str(exc));raise


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ['config','observations','output','qualification']:parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--checkpoint-dir',type=Path)
    a=parser.parse_args();execute(json.loads(a.config.read_text()),a.observations,a.output,a.qualification)
