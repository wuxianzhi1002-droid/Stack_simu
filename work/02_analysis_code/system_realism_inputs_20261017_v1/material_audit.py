"""LOCAL CPU reference diagnostic for material tables/TMM; not production spectra.

No full cavity, spatial field, instrument, inverse, or experimental accuracy.
"""
from pathlib import Path
import ast,hashlib,json,platform
import numpy as np
from scipy.interpolate import PchipInterpolator
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
OUT=ROOT/'work/04_results_and_datasets/system_realism_inputs_20261017_v1'
SOURCE=ROOT/'work/04_results_and_datasets/system_realism_stage01_20261017_v1/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py'
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=='0cf0358f518f9e9fa6e8d8b82dd5a6b9c4e3b8027eb5119f566b29ff6a4cbf61'
ns={'np':np};tree=ast.parse(SOURCE.read_text(encoding='utf-8-sig'))
selected=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='rt']
exec(compile(ast.fix_missing_locations(ast.Module(body=selected,type_ignores=[])),str(SOURCE),'exec'),ns)
rt=ns['rt']
names=['oxide_proxy_SiO2','PMMA_Hong2023','carbon_proxy_taC','TiO2_Siefke2016','Cu_Johnson1972']
tables={name:np.loadtxt(OUT/(name+'.csv'),delimiter=',',skiprows=1) for name in names}
def lookup(name,w,method='linear',guard='forbid'):
    a=tables[name];w=np.asarray(w);outside=(w<a[0,0])|(w>a[-1,0])
    if outside.any() and guard=='forbid':raise ValueError('Out of measured domain: '+name)
    if method=='pchip':n=PchipInterpolator(a[:,0],a[:,1],extrapolate=False)(np.clip(w,a[0,0],a[-1,0]));k=PchipInterpolator(a[:,0],a[:,2],extrapolate=False)(np.clip(w,a[0,0],a[-1,0]))
    else:n=np.interp(w,a[:,0],a[:,1]);k=np.interp(w,a[:,0],a[:,2])
    if outside.any() and guard=='linear':
        for col,v in [(1,n),(2,k)]:
            low=w<a[0,0];high=w>a[-1,0]
            v[low]=a[0,col]+(w[low]-a[0,0])*(a[1,col]-a[0,col])/(a[1,0]-a[0,0])
            v[high]=a[-1,col]+(w[high]-a[-1,0])*(a[-1,col]-a[-2,col])/(a[-1,0]-a[-2,0])
    return n+1j*k
def indices(w,method='linear',guard='forbid'):
    return np.asarray([np.ones_like(w)]+[lookup(n,w,method,guard) for n in names])
def main():
    result_path=OUT/'material_reference_audit.json'
    if result_path.exists():raise RuntimeError('Preserve previous audit')
    w=np.linspace(200,600,20001);n=indices(w)
    assert np.isfinite(n).all() and (n.real>0).all() and (n.imag>=0).all()
    angle=np.sin(np.deg2rad(.1));d=[30.,10.,40.,40.]
    outputs={};checks={}
    for pol in ['p','s']:
        _,_,R,T=rt(w,n,d,angle,pol)
        assert np.isfinite(R).all() and np.isfinite(T).all()
        checks[pol]=dict(R_min=float(R.min()),R_max=float(R.max()),T_min=float(T.min()),max_R_plus_T=float((R+T).max()),passive=bool((R>=-1e-12).all() and (T>=-1e-12).all() and (R+T<=1+1e-10).all()))
        assert checks[pol]['passive']
        outputs['R_'+pol]=R;outputs['T_'+pol]=T
        alternative=rt(w,indices(w,'pchip'),d,angle,pol)[2]
        checks[pol]['linear_vs_pchip_R_max_abs']=float(abs(R-alternative).max())
    # Independent lossless thin-film closed-form control at normal incidence.
    n0,n1,n2=1.,1.45,1.;thick=100.;r01=(n0-n1)/(n0+n1);r12=(n1-n2)/(n1+n2)
    phase=np.exp(4j*np.pi*n1*thick/w);expected=(r01+r12*phase)/(1+r01*r12*phase)
    tested=rt(w,np.asarray([w*0+n0,w*0+n1,w*0+n2]),[thick],0.,'s')
    analytic_error=float(abs(tested[0]-expected).max());energy_error=float(abs(tested[2]+tested[3]-1).max())
    assert analytic_error<1e-12 and energy_error<1e-12
    # Explicit guard sensitivity, NOT validation of missing measured UV data.
    guard_w=np.linspace(199.,200.,1001)
    guard_constant=rt(guard_w,indices(guard_w,guard='constant'),d,angle,'p')[2]
    guard_linear=rt(guard_w,indices(guard_w,guard='linear'),d,angle,'p')[2]
    near=guard_w>=199.964
    np.savez_compressed(OUT/'material_reference_audit.npz',wavelength_nm=w,indices=n,**outputs,guard_wavelength_nm=guard_w,guard_R_constant=guard_constant,guard_R_linear=guard_linear)
    result=dict(kind='CPU reference/data diagnostic only',environment=dict(python=platform.python_version(),numpy=np.__version__),
      layer_identity=['air','oxide_proxy_SiO2','PR_proxy_PMMA','carbon_proxy_taC','ALD_TiO2_literature','Cu_literature'],thickness_nm=d,
      raw_tables_sha256={name:hashlib.sha256((OUT/(name+'.csv')).read_bytes()).hexdigest() for name in names},
      source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),passivity=checks,analytic_thin_film_error=analytic_error,lossless_energy_error=energy_error,
      blue_guard=dict(interval_nm=[199,200],policy='constant versus first-two-points linear, explicitly hypothetical',
        R_max_abs_difference=float(abs(guard_constant-guard_linear).max()),nearest_0p036nm_R_max_abs_difference=float(abs(guard_constant[near]-guard_linear[near]).max()),
        qualified=False,limit='No measured PMMA below 200 nm. Not an ILS/full spatial qualification.'),
      stage1_release=False,remaining='GPU/new-material spatial and spectral convergence, full instrument/guard sensitivity and source/interface qualification remain.')
    result_path.write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
