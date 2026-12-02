"""Reproducible strict-TMM bounded height ambiguity search (not a new fitter).

Searches produce feasible witnesses/lower bounds, never certified global upper
bounds. Coverage is conditional local profile-likelihood coverage after a
separate full-range basin search. Calibration modes are bounded probes, not a
probabilistic ensemble. Historical V18 outputs are not reclassified.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,os,platform,sys,time,traceback
from pathlib import Path
import numpy as np
from scipy.optimize import differential_evolution,least_squares,minimize
from scipy.stats import qmc,chi2,norm
from model import Model,BASE,LOW,HIGH,NAMES,ACTIVE,freeze_parameters,ANALYSIS

SCALE=np.array([1,1,1,1,1]+[.0005]*4+[.01,.0005,.01,1]+[.001,10]+[.006]*3+
               [.01,1,100,.5,1,.002,.5])
RHO=2.0

def safe(x):
    if isinstance(x,dict):return {k:safe(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [safe(v) for v in x]
    if isinstance(x,np.ndarray):return safe(x.tolist())
    if isinstance(x,np.generic):return safe(x.item())
    if isinstance(x,float) and not np.isfinite(x):return None
    return x

def dump(path,x):Path(path).write_text(json.dumps(safe(x),ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def csvout(path,rows):
    if not rows:return
    with Path(path).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(safe(rows))
def progress(out,event,**kw):
    row={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'event':event,**safe(kw)}
    with (out/'progress.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
    print(json.dumps(row,ensure_ascii=False),flush=True)

def prepare(args):
    root=ANALYSIS.parents[1]
    data=root/'work/04_results_and_datasets/static_stackrt_v18_combined_in_spec_50_20260907_182712'
    from v18_optimizer.noise_covariance import estimate_diagonal_sigma
    cov=estimate_diagonal_sigma(data/'detector_in_spec_calibration_10x16')
    source=sorted((data/'combined_in_spec').glob('*.npz'))[0]
    with np.load(source,allow_pickle=False) as f:
        config=json.loads(str(f['config_json']))
        margin=float(f['internal_wavelength_margin_nm'])
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    np.savez_compressed(out/'input.npz',axis=cov['wavelengths_nm'],sigma=cov['sigma'],config_json=json.dumps(config),margin=margin)
    manifest={
        'scope':'new bounded identifiability experiment, not V18 combined_in_spec re-run',
        'generator':'strict TMM within-model; extension stresses explicitly separated; no new StackRT truth claim',
        'noise':'conditional independent Gaussian with V18 pooled detector_in_spec diagonal sigma; no fabricated wavelength ensemble',
        'noise_audit':cov['audit'],'config_source':str(source),'config_source_sha256':sha(source),
        'parameters':[{ 'name':n,'lower':float(l),'upper':float(h)} for n,l,h in zip(NAMES,LOW,HIGH)],
        'statistic':{'rho_definition':'sqrt(sum((Fa-Fb)^2 / sigma^2))','rho_max':RHO,
                     'simple_equal_prior_minimum_error_at_boundary':float(norm.cdf(-RHO/2)),
                     'NP_test_power_alpha_0p05_at_boundary':float(norm.cdf(RHO-norm.ppf(.95))),
                     'profile_delta_chi2':float(chi2.ppf(.95,1)),
                     'note':'pairwise rho rule is NOT a 95% confidence statement; profile cutoff checked empirically'},
        'material_probes':'n relative +/-0.0005 and nonzero k relative +/-0.01 inherited in_spec amplitudes, treated as hard stress bounds, not Gaussian priors; Cu included; k=0 remains 0',
        'interface_probe':'0--2nm HSQ/PSS epsilon-average transition replaces half of each adjacent film, preserves total thickness; newly declared design stress',
        'axis_probes':'offset+thermal +/-0.006nm; centered scale +/-10ppm; 3 fixed detrended smooth shapes each +/-0.006nm, combined peak<=0.018nm; a bounded subset, not complete residual class',
        'geometry_probes':'beta 0.001--0.1deg, ROI center +/-2um, width90--210um, half-weight asymmetry +/-0.5, chromatic center +/-0.5um; reference-delay equivalent +/-1nm and amplitude +/-0.2%; design bounds, not measured tolerances',
        'geometry_scope':'incoherent local-gap intensity integral of exact parallel-cavity TMM (all cavity orders). Finite-pupil diffraction, beam walkoff, nonlocal multiple reflection, actual scanner geometry not specified and NOT certified.',
        'truth_isolation':'Known design anchors are allowed for constructive counterexample searches and Jacobians. Blind global search starts use LHS bounds only. Coverage starts are based on independently searched anchor spectra, not generator truth; profile at truth height is evaluation-only.',
        'source_hashes':{str(p.relative_to(root)):sha(p) for p in [ANALYSIS/'tmm_joint_inversion_v10.py',ANALYSIS/'tmm_joint_inversion_v12.py',ANALYSIS/'gpu_acc/v16_optimizer/eq99x_spectrometer.py',ANALYSIS/'gpu_acc/v18_optimizer/noise_covariance.py']}}
    dump(out/'design_manifest.json',manifest)
    print(json.dumps({'prepared':str(out),'sigma_median':float(np.median(cov['sigma'])),'margin':margin},ensure_ascii=False))

def inputs(args):
    with np.load(args.input,allow_pickle=False) as f:
        config=json.loads(str(f['config_json']));axis=f['axis'];sigma=f['sigma'];margin=float(f['margin'])
    return Model(config,axis,sigma,margin,args.device,chunk=args.chunk)

def sanity(m,out):
    rng=np.random.default_rng(2026091501)
    ps=np.repeat(BASE[None,:],3,axis=0)
    ps[:,:5]=LOW[:5]+rng.random((3,5))*(HIGH[:5]-LOW[:5])
    ps=freeze_parameters('structure',ps)
    direct=m.predict(ps,'structure')
    formal=np.vstack([m.formal.predict(np.r_[p[0]/1000,p[1:5],m.alpha]) for p in ps])
    diff=direct-formal
    a={'formal_TMM_source_sha256':sha(ANALYSIS/'tmm_joint_inversion_v10.py'),
       'formal_strict_closure_RMSE':float(np.sqrt(np.mean(diff**2))),
       'formal_strict_closure_max_abs':float(np.max(np.abs(diff)))}
    cpu=Model(m.config,m.axis,m.sigma,m.formal.internal_margin_nm,'cpu',chunk=2)
    gpu_closures=[]
    for stage in ACTIVE:
        p=freeze_parameters(stage,BASE.copy())
        if stage!='structure':p[5:18]=LOW[5:18]+.37*(HIGH[5:18]-LOW[5:18]);p[12]=.8
        if stage=='geometry':p[18:]=[.037,.8,167,.23,.2,.0008,.12]
        yc,j=m.jacobian(p,stage)
        yn,jn=cpu.jacobian(p,stage)
        column_errors=np.linalg.norm(j-jn,axis=0)/np.maximum(np.linalg.norm(jn,axis=0),1e-9)
        gpu_closures.append({'stage':stage,'signal_max_abs':float(np.max(np.abs(yc-yn))),
                             'jacobian_max_column_relative':float(np.max(column_errors))})
    a['cpu_backend_closure']=gpu_closures
    # Independent characteristic matrix with the physical transition layer.
    p=BASE.copy();p[5:18]=LOW[5:18]+.61*(HIGH[5:18]-LOW[5:18]);p[12]=1.1
    cpu.stage='material_axis';raw=cpu.raw(p[None,:])[0]
    w=cpu.formal.internal_um;ns=cpu.formal.n_matrix.copy()
    for j in range(2,6):ns[j]=ns[j].real*(1+p[j+3])+1j*ns[j].imag
    ns[3]=ns[3].real+1j*ns[3].imag*(1+p[9]);ns[6]=ns[6].real*(1+p[10])+1j*ns[6].imag*(1+p[11])
    ni=np.sqrt(.5*(ns[2]**2+ns[3]**2));nn=np.vstack([ns[:3],ni,ns[3:]])
    tangent=nn[0]*np.sin(np.deg2rad(m.alpha));cs=np.sqrt(1-(tangent/nn)**2);q=nn/cs
    M=[np.ones(len(w),complex),np.zeros(len(w),complex),np.zeros(len(w),complex),np.ones(len(w),complex)]
    ds=[p[0],p[1]-p[12]/2,p[12],p[2]-p[12]/2,p[3],p[4]]
    for j,d in enumerate(ds,1):
        delta=2*np.pi/(w*1000)*nn[j]*cs[j]*d;c=np.cos(delta);s=np.sin(delta)
        a11,a12,a21,a22=c,-1j*s/q[j],-1j*s*q[j],c
        o11,o12,o21,o22=M;M=[o11*a11+o12*a21,o11*a12+o12*a22,o21*a11+o22*a21,o21*a12+o22*a22]
    r=(q[0]*M[0]+q[0]*q[-1]*M[1]-M[2]-q[-1]*M[3])/(q[0]*M[0]+q[0]*q[-1]*M[1]+M[2]+q[-1]*M[3])
    a['extended_matrix_closure_max_abs']=float(np.max(np.abs(abs(r)**2-raw)))
    # Independent spatial quadrature, including asymmetric weights.
    p=BASE.copy();p[18:]=[.1,.7,200,.3,.2,.001,.1]
    cpu.stage='geometry';rg=cpu.raw(p[None,:])[0]
    b,aa,ca=cpu.film(p[None,:]);ix=np.arange(0,len(w),733)
    b=b[0,ix];aa=aa[0,ix]*(1+p[23]);ca=ca[0,ix];wv=cpu.formal.internal_nm[ix]
    nodes,weights=np.polynomial.legendre.leggauss(96);rv=np.zeros(len(ix))
    for side,wt in [(-1,.5*(1-p[21])),(1,.5*(1+p[21]))]:
        xx=p[19]+p[24]*(wv-400)/200
        for node,weight in zip(nodes,weights):
            xpos=xx+side*p[20]/4+node*p[20]/4
            gap=p[0]+p[22]+1000*xpos*np.tan(np.deg2rad(p[18]))
            z=b*np.exp(4j*np.pi/wv*ca*gap);rv+=wt*weight/2*abs((aa+z)/(1+aa*z))**2
    a['wedge_quadrature_max_abs']=float(np.max(abs(rv-rg[ix])))
    # Coordinate and reference-delay gauge: exact for this model at all wavelengths.
    p=BASE.copy();p[18]=.1;p[19]=-2;p[22]=-1
    alt=p.copy();alt[19]=2;alt[22]=1
    alt[0]-=4000*np.tan(np.deg2rad(.1))+2
    y=m.predict([p,alt],'geometry');a['coordinate_reference_gauge_max_abs']=float(np.max(abs(y[0]-y[1])))
    a['coordinate_reference_gauge_Dh_nm']=float(abs(p[0]-alt[0]))
    a['pass']=(a['formal_strict_closure_max_abs']<1e-8 and a['extended_matrix_closure_max_abs']<1e-9
               and a['wedge_quadrature_max_abs']<1e-8 and a['coordinate_reference_gauge_max_abs']<1e-9
               and all(v['signal_max_abs']<1e-8 and v['jacobian_max_column_relative']<1e-3 for v in gpu_closures))
    dump(out/'sanity.json',a);progress(out,'sanity',**a)
    if not a['pass']:raise RuntimeError('Sanity gate failed; no production search')

class Fit:
    def __init__(self,m,target,stage,base,active=None):
        self.m=m;self.target=np.asarray(target);self.stage=stage;self.base=base.copy()
        self.active=ACTIVE[stage] if active is None else np.asarray(active)
        self.scale=SCALE[self.active];self.cache={};self.evaluations=0
    def vector(self,u):
        p=self.base.copy();p[self.active]+=u*self.scale;return p
    def evaluate(self,u):
        key=np.asarray(u,dtype=np.float64).tobytes()
        if self.cache.get('key')!=key:
            p=self.vector(u);y,J=self.m.jacobian(p,self.stage,self.active)
            r=(y-self.target)/self.m.sigma;J=J*self.scale/self.m.sigma[:,None]
            self.cache={'key':key,'r':r,'J':J};self.evaluations+=1
        return self.cache['r'],self.cache['J']
    def bounds(self):return (LOW[self.active]-self.base[self.active])/self.scale,(HIGH[self.active]-self.base[self.active])/self.scale
    def solve(self,start=None,nfev=120):
        lo,hi=self.bounds();u=np.zeros(len(lo)) if start is None else (start[self.active]-self.base[self.active])/self.scale
        u=np.clip(u,lo+1e-10,hi-1e-10)
        result=least_squares(lambda x:self.evaluate(x)[0],u,jac=lambda x:self.evaluate(x)[1],
            bounds=(lo,hi),loss='linear',ftol=1e-10,xtol=1e-10,gtol=1e-7,max_nfev=nfev)
        return self.vector(result.x),{'success':bool(result.success),'status':int(result.status),'nfev':int(result.nfev),
                                     'q':float(2*result.cost),'optimality':float(result.optimality)}

def global_search(m,target,stage,seed,out,tag,iterations=40,slab=None):
    active=ACTIVE[stage];lo=LOW[active].copy();hi=HIGH[active].copy()
    if slab is not None:lo[0],hi[0]=slab
    popsize=8;count=popsize*len(active)
    population=qmc.LatinHypercube(len(active),seed=seed).random(count)
    base=freeze_parameters(stage,BASE)
    target_device=m.xp.asarray(target)
    archive=[];tick=time.perf_counter()
    def objective(u):
        vals=np.asarray(u).T
        if vals.ndim==1:vals=vals[None,:]
        ps=np.repeat(base[None,:],len(vals),axis=0);ps[:,active]=lo+vals*(hi-lo)
        energies=m.objective_batch(ps,target_device,stage)
        # Store several candidates from every generation for independent basin ranking.
        for k in np.argsort(energies)[:8]:archive.append((float(energies[k]),ps[k].copy()))
        return energies
    result=differential_evolution(objective,[(0,1)]*len(active),init=population,seed=seed,
        maxiter=iterations,popsize=popsize,mutation=(.5,1),recombination=.7,
        vectorized=True,updating='deferred',polish=False,tol=0,atol=0)
    archive.sort(key=lambda v:v[0]);starts=[]
    for energy,p in archive:
        if all(abs(p[0]-s[1][0])>35 for s in starts):starts.append((energy,p))
        if len(starts)>=4:break
    fitted=[]
    for energy,p in starts:
        f=Fit(m,target,stage,p);best,meta=f.solve(nfev=160)
        # Local fit remains in full original bounds; slab identifies the global seed source.
        fitted.append({'parameters':best,'global_q':energy,**meta})
    fitted.sort(key=lambda r:r['q'])
    info={'tag':tag,'stage':stage,'seed':seed,'slab':slab,'global_seconds':time.perf_counter()-tick,
          'population':count,'generations':int(result.nit),'population_calls':int(result.nfev),
          'strict_candidate_evaluations':int(result.nfev)*count,'vectorized':True,'deferred':True,
          'fresh_LHS':True,'global_converged':bool(result.success),'fits':fitted}
    dump(out/(tag+'_global.json'),info)
    np.savez_compressed(out/(tag+'_global_archive.npz'),q=np.array([a[0] for a in archive]),parameters=np.array([a[1] for a in archive]))
    progress(out,'global_search',tag=tag,best_q=fitted[0]['q'],seconds=info['global_seconds'])
    return fitted

def endpoint(m,target,stage,anchor,sign,out,tag):
    f=Fit(m,target,stage,anchor);lo,hi=f.bounds();aircol=list(f.active).index(0)
    def fun(u):return -sign*u[aircol]
    def grad(u):g=np.zeros(len(u));g[aircol]=-sign;return g
    def con(u):r,J=f.evaluate(u);return RHO**2-float(r@r)
    def cjac(u):r,J=f.evaluate(u);return -2*r@J
    result=minimize(fun,np.zeros(len(lo)),jac=grad,bounds=list(zip(lo,hi)),method='SLSQP',
                    constraints={'type':'ineq','fun':con,'jac':cjac},options={'maxiter':100,'ftol':1e-8})
    p=f.vector(result.x);q=float(np.sum(((m.predict(p,stage)[0]-target)/m.sigma)**2))
    raw_q=q
    if q>RHO**2:
        # Retain a directly verified feasible witness even if the boundary optimizer stops early.
        lower,upper=0.,1.
        for _ in range(32):
            mid=(lower+upper)/2;test=anchor+mid*(p-anchor)
            val=float(np.sum(((m.predict(test,stage)[0]-target)/m.sigma)**2))
            if val<=RHO**2:lower=mid
            else:upper=mid
        p=anchor+lower*(p-anchor);q=float(np.sum(((m.predict(p,stage)[0]-target)/m.sigma)**2))
    info={'tag':tag,'stage':stage,'sign':sign,'parameters':p,'anchor':anchor,
          'Dh_nm':float(abs(p[0]-anchor[0])),'rho':float(np.sqrt(q)),
          'optimizer_success':bool(result.success),'status':int(result.status),'message':str(result.message),
          'iterations':int(result.nit),'unrepaired_q':raw_q,'feasible':q<=4+1e-8,
          'interpretation':'constructive lower bound; no global maximum certificate'}
    dump(out/(tag+'_endpoint.json'),info);progress(out,'endpoint',tag=tag,Dh_nm=info['Dh_nm'],rho=info['rho'],success=info['optimizer_success'])
    return info

def design_anchors(count):
    ps=np.repeat(BASE[None,:],count,axis=0)
    ps[:,:5]=LOW[:5]+qmc.LatinHypercube(5,seed=2026091502).random(count)*(HIGH[:5]-LOW[:5])
    return ps

def save_pair(m,out,name,stage,pa,pb):
    y=m.predict([pa,pb],stage);res=y[1]-y[0];rho=float(np.linalg.norm(res/m.sigma));dh=float(pb[0]-pa[0])
    ca=np.sqrt(1-(5.8284*np.sin(np.deg2rad(m.alpha)))**2)
    order_400=2*ca*dh/400
    row={'name':name,'stage':stage,'Dh_nm':abs(dh),'signed_Air_difference_nm':dh,'rho':rho,
         'feasible':rho<=RHO+1e-8,'spectral_RMSE':float(np.sqrt(np.mean(res**2))),
         'max_abs_residual':float(np.max(abs(res))),
         'propagation_cycles_at400nm':float(order_400),'nearest_order_difference_at400nm':int(np.rint(order_400)),
         'different_fringe_order_at400nm':abs(order_400)>=.5,
         'note':'Broadband fringe order is not a unique integer; this is an explicit 400nm propagation diagnostic.',
         'parameters_a':dict(zip(NAMES,pa)),'parameters_b':dict(zip(NAMES,pb))}
    dump(out/(name+'_pair.json'),row)
    np.savez_compressed(out/(name+'_spectra.npz'),wavelength_nm=m.axis,sigma=m.sigma,spectrum_a=y[0],spectrum_b=y[1],residual=res,whitened_residual=res/m.sigma,parameters_a=pa,parameters_b=pb)
    csvout(out/(name+'_full_residual.csv'),[{'wavelength_nm':float(w),'spectrum_a':float(a),'spectrum_b':float(b),'residual':float(r),'sigma':float(s),'whitened_residual':float(r/s)} for w,a,b,r,s in zip(m.axis,y[0],y[1],res,m.sigma)])
    return row

def run_search(args,m,out):
    results=[];anchors=design_anchors(args.cases)
    for stage in ACTIVE:
        for index,original in enumerate(anchors):
            p=freeze_parameters(stage,original)
            if stage!='structure':p[12]=.8
            if stage=='geometry':p[18]=[.003,.01,.03,.1][index%4];p[20]=100 if index%2==0 else 200
            tag=f'{stage}_{index:02d}';y,J=m.jacobian(p,stage)
            Jw=J/m.sigma[:,None]*SCALE[ACTIVE[stage]]
            U,s,Vt=np.linalg.svd(Jw,full_matrices=False)
            dump(out/(tag+'_svd.json'),{'anchor':p,'parameter_names':[NAMES[k] for k in ACTIVE[stage]],'column_scales':SCALE[ACTIVE[stage]],'singular_values':s,'right_singular_vectors':Vt,'scope':'local diagnostic only'})
            del U
            found=global_search(m,y,stage,2026091600+100*list(ACTIVE).index(stage)+index,out,tag,args.global_iterations)
            # Partitioned full-Air-domain discovery for the first structural anchor.
            if stage=='structure' and index==0 and args.slabs:
                edges=np.linspace(95000,105000,args.slabs+1)
                for j in range(args.slabs):
                    found+=global_search(m,y,stage,2026091800+j,out,tag+f'_slab{j:02d}',args.global_iterations,(edges[j],edges[j+1]))
            candidates=[]
            for sign in [-1,1]:
                ep=endpoint(m,y,stage,p,sign,out,tag+f'_{sign:+d}')
                candidates.append((ep['Dh_nm'],np.asarray(ep['parameters'])))
            for f in found:
                if f['q']<=4:candidates.append((abs(f['parameters'][0]-p[0]),np.asarray(f['parameters'])))
            candidates.sort(key=lambda a:a[0],reverse=True)
            row=save_pair(m,out,tag,stage,p,candidates[0][1]);results.append(row)
            dump(out/'search_summary.json',results)
            # Preserve the independently discovered solution for branch-conditional coverage.
            best=min(found,key=lambda r:r['q'])
            dump(out/(tag+'_coverage_seed.json'),{'parameters':best['parameters'],'q':best['q'],'success':best['success'],'anchor':p})
    # Exact coordinate/reference counterexamples, independent of numerical optimization.
    for beta in [.003,.01,.03,.1]:
        pa=BASE.copy();pa[18]=beta;pa[19]=-2;pa[22]=-1
        pb=pa.copy();pb[19]=2;pb[22]=1;pb[0]-=4000*np.tan(np.deg2rad(beta))+2
        results.append(save_pair(m,out,f'exact_geometry_{beta:g}','geometry',pa,pb))
    dump(out/'search_summary.json',results)
    return results

def coverage(args,m,out):
    rows=[];cut=float(chi2.ppf(.95,1));rng=np.random.default_rng(2026091901)
    # Same noise draws reused across stages. Probability refers to detector noise,
    # not to a fabricated distribution over nuisance bounds.
    draws=rng.standard_normal((args.coverage,len(m.axis)))
    for stage in ACTIVE:
        seed=json.loads((out/(stage+'_00_coverage_seed.json')).read_text(encoding='utf-8'))
        p=np.asarray(seed['anchor']);start=np.asarray(seed['parameters'])
        if seed['q']>1e-3:raise RuntimeError(f'{stage}: blind basin search did not recover the design spectrum; coverage refused')
        mean=m.predict(p,stage)[0]
        for j in range(args.coverage):
            obs=mean+draws[j]*m.sigma
            # A tiny fresh random perturbation is around the independently found
            # basin, never the design truth. This is NOT full-global coverage.
            init=start.copy();active=ACTIVE[stage]
            init[active]+=rng.standard_normal(len(active))*SCALE[active]*.015
            init=np.clip(init,LOW+1e-10*(HIGH-LOW),HIGH-1e-10*(HIGH-LOW))
            init=freeze_parameters(stage,init)
            f=Fit(m,obs,stage,init);best,meta=f.solve(nfev=150)
            fixed=best.copy();fixed[0]=p[0]
            fixedfit=Fit(m,obs,stage,fixed,active[1:]);at_truth,tm=fixedfit.solve(nfev=150)
            lr=max(0.,tm['q']-meta['q'])
            row={'stage':stage,'realization':j,'Air_error_nm':float(best[0]-p[0]),
                 'q_min':meta['q'],'q_at_true_height':tm['q'],'LR_at_true_height':lr,
                 'nominal_95_profile_set_contains_truth':lr<=cut,
                 'unrestricted_success':meta['success'],'fixed_height_success':tm['success'],
                 'negative_unclipped_LR':tm['q']<meta['q']-1e-6,
                 'boundary_hit':bool(np.any((best[active]-LOW[active])/(HIGH[active]-LOW[active])<1e-5) or np.any((HIGH[active]-best[active])/(HIGH[active]-LOW[active])<1e-5)),
                 'parameters':best}
            rows.append(row);dump(out/'coverage_cases.json',rows)
            progress(out,'coverage',stage=stage,index=j+1,count=args.coverage,LR=lr,covered=lr<=cut)
    summary=[]
    for stage in ACTIVE:
        rr=[r for r in rows if r['stage']==stage];valid=[r for r in rr if r['unrestricted_success'] and r['fixed_height_success'] and not r['negative_unclipped_LR']]
        k=sum(r['nominal_95_profile_set_contains_truth'] for r in valid);n=len(valid)
        summary.append({'stage':stage,'requested':len(rr),'valid_terminated_pairs':n,'coverage_count':k,'coverage_fraction':k/n if n else None,
            'empirical_95pct_LR':float(np.quantile([r['LR_at_true_height'] for r in valid],.95)) if n else None,
            'scope':'conditional local profile set at anchor_00; finite nuisance bounds; chi2_1 cutoff is approximate; not global height CI or real-instrument coverage'})
    dump(out/'coverage_summary.json',summary)
    return summary

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['prepare','sanity','search','coverage','all'])
    p.add_argument('--input',type=Path);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--device',choices=['cpu','cpu_numba','gpu'],default='cpu');p.add_argument('--chunk',type=int,default=8)
    p.add_argument('--threads',type=int,default=6)
    p.add_argument('--cases',type=int,default=4);p.add_argument('--global-iterations',type=int,default=40)
    p.add_argument('--slabs',type=int,default=10);p.add_argument('--coverage',type=int,default=50)
    args=p.parse_args()
    if args.device=='cpu_numba':
        from cpu_kernels import configure
        configure(args.threads)
    if args.mode=='prepare':prepare(args);return
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    started=time.perf_counter();m=inputs(args)
    manifest={'status':'running','arguments':{k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()},
              'source_hashes':{f.name:sha(f) for f in Path(__file__).parent.glob('*.py')},
              'formal_v10_sha256':sha(ANALYSIS/'tmm_joint_inversion_v10.py'),'input_sha256':sha(args.input),
              'platform':platform.platform(),'python':sys.version,'job_id':os.environ.get('SLURM_JOB_ID'),'partition':os.environ.get('SLURM_JOB_PARTITION')}
    dump(out/('run_manifest_'+args.mode+'.json'),manifest)
    try:
        if args.mode in ['sanity','all']:sanity(m,out)
        if args.mode in ['search','all']:run_search(args,m,out)
        if args.mode in ['coverage','all']:coverage(args,m,out)
        manifest.update(status='complete',runtime_seconds=time.perf_counter()-started,backend=m.audit())
    except Exception as exc:
        manifest.update(status='failed',error=str(exc),traceback=traceback.format_exc(),runtime_seconds=time.perf_counter()-started,backend=m.audit())
        raise
    finally:dump(out/('run_manifest_'+args.mode+'.json'),manifest)
    progress(out,'complete',mode=args.mode,runtime_seconds=manifest['runtime_seconds'])

if __name__=='__main__':main()
