"""Explicit diagnostic / CUDA qualification. No silent emulation of CUDA.

Production closure tolerances are backend agreement targets, not noise sigma
or a replacement for the separate physical discretization convergence gate.
"""
import argparse
import json
from pathlib import Path
import time
import faulthandler
import numpy as np
from scipy.interpolate import CubicSpline
from backend import SpatialBackend, NotAKnotSpline
from source_bridge import availability, verify_sources, ROOT, gpu_source_hashes
from run_gpu import fingerprint

TOLERANCE = 1e-9


def error(a, b):
    a,b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape or not np.all(np.isfinite(a)) or not np.all(np.isfinite(b)):
        raise ValueError('Closure shape/finiteness failed')
    return float(np.max(abs(a-b)))


def transform_checks(backend):
    xp = backend.xp; rng = np.random.default_rng(817)
    x,y = rng.uniform(-.5,.5,(2,45)); sx,sy = rng.uniform(-12,12,(2,31))
    coefficients = rng.normal(size=(3,45))+1j*rng.normal(size=(3,45))
    tests=[]
    for sign in [-1,1]:
        direct=coefficients@np.exp(sign*1j*(x[:,None]*sx+y[:,None]*sy))
        calculated=backend.eq.finufft.nufft2d3(xp.asarray(x),xp.asarray(y),xp.asarray(coefficients),
                    xp.asarray(sx),xp.asarray(sy),isign=sign,eps=1e-12,nthreads=2)
        tests.append(error(backend.host(calculated),direct)/np.max(abs(direct)))
    modes=np.arange(-4,4); xx,yy=np.meshgrid(modes,modes,indexing='ij')
    plan=backend.eq.finufft.Plan(1,(8,8),n_trans=3,eps=1e-12,isign=1,dtype='complex128',nthreads=2)
    plan.setpts(xp.asarray(x),xp.asarray(y))
    direct=(coefficients@np.exp(1j*(x[:,None]*xx.ravel()+y[:,None]*yy.ravel()))).reshape(3,8,8)
    tests.append(error(backend.host(plan.execute(xp.asarray(coefficients))),direct)/np.max(abs(direct)))
    return dict(type3_negative=float(tests[0]),type3_positive=float(tests[1]),type1_centered_axis_order=float(tests[2]),
                passed=bool(max(tests)<TOLERANCE))


def diagnostic():
    # Reduced settings isolate code translation, not production convergence.
    config=dict(start_nm=400.,stop_nm=402.,grid=256,pupil_radial=16,pupil_azimuthal=64,
                roi_radial=12,roi_azimuthal=48)
    b=SpatialBackend(config,backend='numpy-diagnostic'); web=b.web
    rows=[]
    for u in [[100.,0.,0.],[100.173,.0011,-.0007]]:
        p=b.configuration(u)
        for wave in [400.5,500.3,599.13]:
            direct,_=web.direct_grams(wave,p)
            tested=b.node(wave,u)
            rows.append(dict(parameters=u,wavelength_nm=wave,max_abs_Gram=error(tested,direct)))
    rng=np.random.default_rng(32)
    x=np.sort(rng.uniform(199,601,31)); y=rng.normal(size=(31,2,3))+1j*rng.normal(size=(31,2,3))
    q=np.linspace(x[0],x[-1],213)
    spline_error=error(NotAKnotSpline(np,x,y)(q),CubicSpline(x,y)(q))
    raw=np.array([.2+.1*np.cos(b.internal*1.7),.4+.2*np.sin(b.internal*2.1)])
    response_error=error(b.response(raw),np.array([b.cpu_response(r) for r in raw]))
    # Full migrated small-band spatial reconstruction against independent CPU spline.
    u=[100.173,.0011,-.0007]; p=b.configuration(u)
    gg=np.array([web.direct_grams(w,p)[0] for w in b.knots_host])
    spline=CubicSpline(b.knots_host,gg/web.central_factors(b.knots_host,p)[:,None],axis=0)
    g=spline(b.internal)*web.central_factors(b.internal,p)[:,None]
    raw_cpu=web.reconstruct_current(g,b.internal,p)
    expected=np.array([b.cpu_response(raw_cpu[:,j]) for j in range(5)])
    spectrum_error=error(b.predict_device(u),expected)
    # Proxy and optimizer mathematics checked separately from exact spatial model.
    # Independently reconstruct the frozen disk proxy, rather than compare with itself.
    from scipy.special import j1
    slope=np.tan(np.deg2rad(u[1:])); local=u[0]*1000+np.asarray(b.centers)@slope
    radius=b.p['roi_um']*500*np.linalg.norm(slope)
    raw=np.repeat(b.correlations[0].real[:,None],5,axis=1)
    for m in range(1,13):
        z=m*b.q*radius; disk=np.divide(2*j1(z),z,out=np.ones_like(z),where=abs(z)>1e-14)
        raw+=2*np.real((b.correlations[m]*disk)[:,None]*np.exp(1j*m*b.q[:,None]*local[None]))
    proxy_error=error(b.proxy_device(u),np.array([b.cpu_response(raw[:,j]) for j in range(5)]))
    candidates=np.array([u,[99.71,-.0017,.0012],[101.31,0.,0.]])
    batch_error=error(b.proxy_batch_device(candidates),np.array([b.proxy_device(row) for row in candidates]))
    transforms=transform_checks(b)
    return dict(adapter_nodes=rows,spline_max_abs=spline_error,response_max_abs=response_error,
                smallband_spectrum_max_abs=spectrum_error,proxy_max_abs=proxy_error,
                proxy_batch_max_abs=batch_error,transforms=transforms,
                cpu_diagnostic_passed=bool(max([r['max_abs_Gram'] for r in rows]+[
                    spline_error,response_error,spectrum_error,proxy_error,batch_error])<TOLERANCE and transforms['passed']),
                gpu_qualified=False,scope='NumPy adapter tests only; not CUDA execution or convergence certification')


def qualify(config, reference_cache=None):
    status=availability()
    if not status['available']: return dict(gpu_qualified=False,status='blocked_no_cuda',runtime=status)
    print('INITIALIZING_BACKEND',flush=True)
    b=SpatialBackend(config); rows=[]
    print('BACKEND_INITIALIZED',flush=True)
    for u in [[100.,0.,0.],[100.173,.0011,-.0007]]:
        for wave in [200.26,351.793,599.13]:
            print(json.dumps(dict(stage='node_begin',parameters=u,wavelength_nm=wave)),flush=True)
            start=time.perf_counter(); gpu=b.node(wave,u); b.synchronize(); gpu_s=time.perf_counter()-start
            print(json.dumps(dict(stage='GPU_node_done',GPU_seconds=gpu_s)),flush=True)
            start=time.perf_counter(); cpu,_=b.web.direct_grams(wave,b.configuration(u)); cpu_s=time.perf_counter()-start
            rows.append(dict(parameters=u,wavelength_nm=wave,max_abs_Gram=error(b.host(gpu),cpu),
                             CPU_seconds=cpu_s,GPU_seconds=gpu_s))
            print(json.dumps(dict(stage='node_closure', **rows[-1])), flush=True)
    transforms=transform_checks(b)
    u=[100.173,.0011,-.0007]; p=b.configuration(u)
    # Full continuous-spectrum closure is mandatory to unlock production.
    # Optional CPU cache must contain precisely matching physical configuration.
    if reference_cache:
        with np.load(reference_cache,allow_pickle=False) as a:
            if not np.array_equal(a['parameters'],u) or not np.array_equal(a['wavelength_nm'],b.axis):
                raise ValueError('CPU reference cache parameters/axis mismatch')
            node_dir=reference_cache.parent/('nodes_'+reference_cache.stem.removeprefix('spatial_'))
            cpu_p=json.loads((node_dir/'configuration.json').read_text(encoding='utf-8'))
            if fingerprint(cpu_p)!=fingerprint(b.p): raise ValueError('CPU reference configuration mismatch')
            cpu=a['observed'].copy()
    else:
        gg=np.array([b.web.direct_grams(w,p)[0] for w in b.knots_host])
        spline=CubicSpline(b.knots_host,gg/b.web.central_factors(b.knots_host,p)[:,None],axis=0)
        raw=np.empty((len(b.internal),5))
        for i in range(0,len(b.internal),2048):
            w=b.internal[i:i+2048]; g=spline(w)*b.web.central_factors(w,p)[:,None]
            raw[i:i+len(w)]=b.web.reconstruct_current(g,w,p)
        cpu=np.array([b.cpu_response(raw[:,j]) for j in range(5)])
    def notify(done,total,wave):
        if done == 1 or done % 20 == 0 or done == total:
            print(json.dumps(dict(stage='full_spectrum_nodes',done=done,total=total,wavelength_nm=wave)),flush=True)
    pointers=b.resident_pointers(); start=time.perf_counter(); gpu=b.predict_device(u,notify); b.synchronize()
    seconds=time.perf_counter()-start; difference=error(b.host(gpu),cpu)
    print(json.dumps(dict(stage='full_spectrum_closure',GPU_seconds=seconds,max_abs=difference)),flush=True)
    # Proxy callbacks are the unchanged default local/global algorithm.
    b.set_observations(cpu)
    cpu_backend=SpatialBackend(config,backend='numpy-diagnostic')
    cpu_backend.set_observations(cpu)
    step=np.array([1e-6,1e-8,1e-8]); points=[np.array(u)]
    for j in range(3):
        positive=np.array(u); negative=np.array(u)
        positive[j]+=step[j]; negative[j]-=step[j]; points.extend([positive,negative])
    cpu_proxy=np.array([cpu_backend.proxy_device(row) for row in points])
    gpu_proxy=b.xp.stack([b.proxy_device(row) for row in points])
    proxy_difference=error(b.host(gpu_proxy),cpu_proxy)
    batch_difference=error(b.host(b.proxy_batch_device(points)),cpu_proxy)
    gpu_jac=b.xp.stack([(gpu_proxy[1+2*j]-gpu_proxy[2+2*j])/(2*step[j]) for j in range(3)])
    cpu_jac=np.array([(cpu_proxy[1+2*j]-cpu_proxy[2+2*j])/(2*step[j]) for j in range(3)])
    jac_relative=error(b.host(gpu_jac),cpu_jac)/max(float(np.max(abs(cpu_jac))),1.)
    cpu_energy=np.mean((cpu_proxy-cpu[None])**2,axis=(1,2))
    gpu_energy=b.host(b.xp.mean((gpu_proxy-b.observed[None])**2,axis=(1,2)))
    rank_same=bool(np.array_equal(np.argsort(cpu_energy),np.argsort(gpu_energy)))
    from inverse import fit_proxy
    start=np.array([100.17,.001,-.0006])
    cpu_fit,cpu_info=fit_proxy(cpu_backend,start); gpu_fit,gpu_info=fit_proxy(b,start)
    endpoint_response=error(b.host(b.proxy_device(gpu_fit)),cpu_backend.proxy_device(cpu_fit))
    report=dict(runtime=status, sources=verify_sources(),config_sha256=fingerprint(b.p),
        node_closure=rows, transforms=transforms, spectrum_max_abs=difference,strict_GPU_seconds=seconds,
        proxy_max_abs=proxy_difference,proxy_batch_max_abs=batch_difference,proxy_jacobian_relative_error=jac_relative,
        proxy_candidate_energy_max_abs=error(gpu_energy,cpu_energy),proxy_ranking_same=rank_same,
        local_proxy_fit=dict(CPU=cpu_info,GPU=gpu_info,endpoint_response_max_abs=endpoint_response),
        exact_spatial_B7_jacobian='Optional interface only; CPU-GPU closure pending; not used by default runner',
        resident_pointers_unchanged=pointers==b.resident_pointers(), tolerance=TOLERANCE,
        scope='GPU physical-forward qualification; optimizer trajectory and global uniqueness not certified')
    report['gpu_qualified']=bool(max([r['max_abs_Gram'] for r in rows]+[difference])<TOLERANCE
                            and transforms['passed'] and report['resident_pointers_unchanged'])
    report['inverse_qualified']=bool(report['gpu_qualified'] and max(proxy_difference,batch_difference)<TOLERANCE
        and jac_relative<1e-6 and rank_same and cpu_info['success'] and gpu_info['success']
        and endpoint_response<TOLERANCE)
    return report


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('command',choices=['selftest','qualify'])
    parser.add_argument('--config',type=Path); parser.add_argument('--reference-cache',type=Path)
    parser.add_argument('--output',type=Path,required=True); args=parser.parse_args()
    if args.output.exists(): raise ValueError('Preserve previous report; choose a fresh filename')
    began=time.perf_counter()
    faulthandler.dump_traceback_later(120, repeat=True)
    try:
        result=diagnostic() if args.command=='selftest' else qualify(
            json.loads(args.config.read_text(encoding='utf-8')) if args.config else {},args.reference_cache)
        result.update(sources=verify_sources(),gpu_sources=gpu_source_hashes(),elapsed_seconds=time.perf_counter()-began)
    except Exception as exc:
        result=dict(gpu_qualified=False,status='failed',error=f'{type(exc).__name__}: {exc}')
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(result,indent=2),encoding='utf-8'); raise
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
    faulthandler.cancel_dump_traceback_later()
    if result.get('status')=='blocked_no_cuda': raise SystemExit(2)
    if args.command=='selftest' and not result.get('cpu_diagnostic_passed'): raise SystemExit(1)
    if args.command=='qualify' and not result.get('gpu_qualified'): raise SystemExit(1)


if __name__=='__main__': main()
