"""Evidence-generating P0/P1 tests and P2/P3 gated diagnostics. CPU only.

Run each stage separately. No edits to the formal TMM, source data or survey.
"""
import argparse, hashlib, importlib.metadata, json, sys, time, traceback
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares, minimize_scalar
from scipy.signal import find_peaks
from interfaces import FieldPort, exact_tf, propagate, indices, rt, cavity_terms, cavity_r

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
P = np.array([100000.,30.,10.,40.,40.])

def save(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=lambda x: x.tolist() if isinstance(x,np.ndarray) else float(x)),encoding='utf-8')

def relative(a,b): return float(np.linalg.norm(a-b)/max(np.linalg.norm(b),1e-300))

def p0(out):
    import tmm
    from prysm.propagation import angular_spectrum
    import hcipy as hp
    sys.path.insert(0,str(ROOT/'work/02_analysis_code'))
    import tmm_joint_inversion_v10 as formal
    w = np.array([200.,250.,400.,550.,600.])
    errors=[]; losses=[]; power=[]
    for pol in ['s','p']:
        for theta in [0.,.1,10.,35.]:
            for ni,di in [(np.array([[1.]*len(w),[1.5]*len(w)],complex),[]),
                          (np.array([[1.]*len(w),[1.1+2.5j]*len(w)],complex),[]),
                          (indices(w),P.tolist())]:
                invariant=ni[0].real*np.sin(np.deg2rad(theta))
                a,b,R,T=rt(w,ni,di,invariant,pol)
                for i,wi in enumerate(w):
                    ref=tmm.coh_tmm(pol,ni[:,i],[np.inf]+di+[np.inf],np.deg2rad(theta),wi)
                    cr=-ref['r'] if pol=='p' else ref['r']
                    ct=ref['t']*np.cos(ref['th_list'][-1])/np.cos(ref['th_list'][0]) if pol=='p' else ref['t']
                    errors.append([abs(a[i]-cr),abs(b[i]-ct),abs(R[i]-ref['R']),abs(T[i]-ref['T'])])
                    losses.append(1-R[i]-T[i])
                    if not di: power.append(R[i]+T[i])
    legacy_error=float(np.max(abs(rt(w,indices(w,5.8284),P,5.8284*np.sin(np.deg2rad(.1)))[2]
        -formal.tmm_reflectance(w/1000,np.array([100.,30.,10.,40.,40.,.1])))))
    w2=np.arange(399.,401.0001,.002)
    terms=cavity_terms(w2,P[1:]); r0,rb,td,tu,rw,ct=terms
    phase=np.exp(4j*np.pi*P[0]*ct/w2)
    exact=rt(w2,indices(w2),P,np.sin(np.deg2rad(.1)))[0]
    closed=cavity_r(w2,P)
    term=td*tu*rw*phase; running=r0.copy(); convergence=[]
    for j in range(1,33):
        running+=term; term*=rb*rw*phase
        if j in [1,2,4,8,16,32]: convergence.append({'returns':j,'max_complex_error':float(np.max(abs(running-exact)))})
    peaks=find_peaks(abs(closed)**2)[0]
    # Phase test deliberately avoids an integer-wavelength distance.
    n=64; dx=2e-6; wave=403e-9; length=100.123e-6
    field=np.ones((n,n),complex); port=FieldPort(wave,dx)
    got=propagate(propagate(field,port,length),port,length)
    expected=field*np.exp(4j*np.pi*length/wave)
    unadapted=angular_spectrum(angular_spectrum(field,wave*1e6,dx*1e3,length*1e3,Q=1),wave*1e6,dx*1e3,length*1e3,Q=1)
    # Independent HCIPy FourierFilter exact kernel, same periodic domain (q=1).
    grid=hp.make_pupil_grid(n,n*dx); x=np.asarray(grid.x).reshape(n,n); y=np.asarray(grid.y).reshape(n,n)
    beam=np.exp(-(x*x+y*y)/(18e-6)**2).astype(complex)
    k=2*np.pi/wave
    kernel=lambda fg: hp.Field(np.exp(1j*length*np.sqrt(k*k-fg.x**2-fg.y**2+0j)),fg)
    hc=np.asarray(hp.FourierFilter(grid,kernel,q=1).forward(hp.Field(beam.ravel(),grid))).reshape(n,n)
    pr=propagate(beam,port,length)
    # Native HCIPy includes padding/averaging; report this separately, not identical grid assertion.
    native=hp.AngularSpectrumPropagator(grid,length,num_oversampling=1)(hp.Wavefront(hp.Field(beam.ravel(),grid),wave))
    native_err=relative(np.asarray(native.electric_field).reshape(n,n),pr)
    negative_guards=0
    for bad in [FieldPort(-wave,dx),FieldPort(wave,dx,frame=((1,0,0),(0,1,0),(0,0,-1)))]:
        try:bad.validate()
        except ValueError:negative_guards+=1
    result={'independent_tmm_max_errors_r_t_R_T':np.max(errors,axis=0),
        'minimum_internal_absorptance':min(losses),'single_interface_R_plus_T_max_error':max(abs(np.array(power)-1)),
        'legacy_formal_reflectance_max_error':legacy_error,
        'parallel_closed_vs_matrix_max_complex_error':float(np.max(abs(closed-exact))),
        'return_convergence':convergence,'measured_peak_spacing_nm':np.diff(w2[peaks]),
        'geometric_FSR_nm':400**2/(2*P[0]*np.cos(np.deg2rad(.1))),
        'roundtrip_carrier_relative_error':relative(got,expected),
        'unadapted_prysm_roundtrip_relative_error':relative(unadapted,expected),
        'prysm_vs_hcipy_same_grid_complex_relative_error':relative(pr,hc),
        'hcipy_native_padded_vs_periodic_complex_relative_error':native_err,
        'negative_contract_tests_rejected':negative_guards,
        'old_ref_angle_point1_gives_gap_angle_deg':float(np.rad2deg(np.arcsin(5.8284*np.sin(np.deg2rad(.1))))),
        'pass_core':bool(np.max(errors)<1e-9 and legacy_error<1e-9 and relative(pr,hc)<1e-9 and relative(got,expected)<1e-9)}
    np.savez_compressed(out/'p0_spectra.npz',wavelength_nm=w2,matrix=exact,closed=closed,iterated=running)
    save(out/'p0.json',result); print(json.dumps(result,default=lambda x:np.asarray(x).tolist()),flush=True)

def dtmm_test(out):
    import dtmm, requests
    dtmm.conf.set_verbose(0)
    url='https://raw.githubusercontent.com/IJSComplexMatter/dtmm/master/examples/3D/reflection_isolayer.py'
    response=requests.get(url,timeout=40);response.raise_for_status()
    # Save the unmodified upstream artifact. Do not execute downloaded code.
    (out/'upstream_reflection_isolayer.py').write_bytes(response.content)
    shape=(96,96); waves=np.linspace(400,700,9); pixel=200.
    window=dtmm.aperture(shape,.2,1)
    def slab_data(sh):
        return (np.array([100.]),np.full((1,sh[0],sh[1],3),16.),np.zeros((1,sh[0],sh[1],3)))
    data=slab_data(shape)
    rows=[]; last=None
    for passes in [3,7,15]:
        fin=dtmm.illumination_data(shape,waves,window=window,beta=.4,pixelsize=pixel,focus=25.,n=1)
        incident=fin[0].copy()
        fout=dtmm.transfer_field(fin,data,beta=.4,phi=0.,reflection=2,diffraction=1,npass=passes,method='2x2',nin=1,nout=1)
        reflected=fin[0]-incident
        pin=dtmm.field.field2intensity(incident).sum()
        pr=-dtmm.field.field2intensity(reflected).sum()/pin
        pt=dtmm.field.field2intensity(fout[0]).sum()/pin
        jr=dtmm.field.field2jones(fout[0],dtmm.k0(waves,pixel),mode=-1)
        row={'passes':passes,'R':float(pr),'T_net':float(pt),'R_plus_T_net':float(pr+pt),
             'output_backward_jones_norm_over_input_field_norm':float(np.linalg.norm(jr)/np.linalg.norm(incident)),
             'reflected_field_change':None if last is None else relative(reflected,last)}
        rows.append(row);last=reflected.copy();print('DTMM',row,flush=True)
    np.savez_compressed(out/'dtmm_original_fields.npz',input=incident,reflection=reflected,output=fout[0],wavelength_nm=waves,pixelsize_nm=pixel)
    # Homogeneous finite-beam slab: exact angular s/p solution in tangential components.
    # Keep the documented original separate; this is a 400 nm matched-plane comparison.
    waves=np.array([400.]);shape=(64,64);pixel=200.
    window=dtmm.aperture(shape,.2,1)
    fin=dtmm.illumination_data(shape,waves,window=window,beta=.2,pixelsize=pixel,n=1,jones=(1,0))
    incident=fin[0].copy()
    fout=dtmm.transfer_field(fin,slab_data(shape),beta=.2,phi=0,reflection=1,diffraction=1,npass=25,method='2x2',nin=1,nout=1)
    refl=fin[0]-incident
    ex=np.squeeze(incident[...,0,:,:]);ey=np.squeeze(incident[...,2,:,:])
    fx=np.fft.fftfreq(shape[1],pixel)[None,:]*400
    fy=np.fft.fftfreq(shape[0],pixel)[:,None]*400
    bx=np.broadcast_to(fx,shape);by=np.broadcast_to(fy,shape)
    bt=np.hypot(bx,by);phi=np.arctan2(by,bx);co=np.cos(phi);si=np.sin(phi)
    # Out-of-band (evanescent/betamax-filtered) fields are not used as an accuracy claim.
    mask=bt<.8
    nmat=np.array([np.ones(bt.size),np.full(bt.size,4.),np.ones(bt.size)],complex)
    valid_transverse=np.where(mask,bt,0.).ravel()
    rp=rt(np.full(bt.size,400.),nmat,[20000.],valid_transverse,'p')[0].reshape(shape)
    rs=rt(np.full(bt.size,400.),nmat,[20000.],valid_transverse,'s')[0].reshape(shape)
    X=np.fft.fft2(ex);Y=np.fft.fft2(ey);pp=X*co+Y*si;ss=-X*si+Y*co
    expected_x=np.fft.ifft2(mask*(rp*pp*co-rs*ss*si))
    expected_y=np.fft.ifft2(mask*(rp*pp*si+rs*ss*co))
    actual=np.stack([np.squeeze(refl[...,0,:,:]),np.squeeze(refl[...,2,:,:])])
    expected=np.stack([expected_x,expected_y])
    err=relative(actual,expected)
    np.savez_compressed(out/'dtmm_matched_fields.npz',actual=actual,expected=expected,incident=incident)
    save(out/'dtmm.json',{'upstream_url':url,'upstream_sha256':hashlib.sha256(response.content).hexdigest(),
        'original_example_physics_release_API_adapter':rows,'source_thickness_nm':20000.,'documentation_thickness_nm':2000.,
        'unmodified_master_example_runs_on_pypi_0p6p1':False,
        'adapter':'list of homogeneous layers converted to (thickness,epsv[1,H,W,3],epsa[1,H,W,3]) for release 0.6.1',
        'matched_slab_reflected_E_relative_error':err,'matched_slab_pass_1e_minus5':err<1e-5,
        'project_cavity_with_wedge_validated':False})

def optiland_test(out):
    from optiland import optic
    system=optic.Optic()
    # Published off-axis parabola example; old release uses add_surface API.
    system.add_surface(index=0,thickness=np.inf)
    system.add_surface(index=1,thickness=-203.2,radius=-406.4,conic=-1,material='mirror',is_stop=True,dy=36.)
    system.add_surface(index=2)
    system.set_aperture(aperture_type='EPD',value=1.)
    system.set_field_type(field_type='angle');system.add_field(y=0)
    system.add_wavelength(value=.4,is_primary=True)
    rays=system.trace(0.,0.,.4,num_rays=31)
    # Reverse source-to-collimator follows optical reciprocity; field rays below test off-axis source scale.
    trace=system.surface_group
    available=[x for x in dir(trace) if x in ['x','y','z','L','M','N','opd','opl','intensity']]
    arrays={key:np.asarray(getattr(trace,key)) for key in available}
    arrays.update({f'final_{key}':np.asarray(getattr(rays,key)) for key in ['x','y','z','L','M','N']})
    np.savez_compressed(out/'optiland_oap.npz',**arrays)
    result={'final_x_span_mm':float(np.ptp(rays.x)),'final_y_span_mm':float(np.ptp(rays.y)),
        'final_ray_z_direction_minmax':[float(np.min(rays.N)),float(np.max(rays.N))],
        'source_sigma_angle_deg_from_100_180um_FWHM':np.rad2deg(np.array([.100,.180])/2.354820045/203.2),
        'same_model_is_complete_EQ99X_OAP':False,'trace_attributes':available,
        'geometry_focus_pass_1nm':bool(max(np.ptp(rays.x),np.ptp(rays.y))<1e-6)}
    save(out/'optiland.json',result);print(result,flush=True)

def field_cavity(wave_nm, N=256, beta_deg=0., theta_deg=.1, roi_center_um=0., roi_diameter_um=200., passes=16, return_field=False):
    """Low-NA scalar phase-screen exploratory model. NOT an exact tilted boundary.

    Wavefronts live on fixed RF-aligned planes; film r uses central angle.
    2 mm box, 1 mm hard aperture. No relay pupil aberration/window/RF top face.
    """
    side=.002;dx=side/N;x=(np.arange(N)-N//2)*dx;X,Y=np.meshgrid(x,x)
    inc=(X*X+Y*Y <= (.0005)**2)*np.exp(2j*np.pi/wave_nm/1e-9*np.sin(np.deg2rad(theta_deg))*X)
    port=FieldPort(wave_nm*1e-9,dx)
    r0,rb,td,tu,rw,ct=[a.item() for a in cavity_terms(np.array([wave_nm]),P[1:],gap_angle_deg=theta_deg)]
    screen=np.exp(4j*np.pi/(wave_nm*1e-9)*np.cos(np.deg2rad(theta_deg))*np.tan(np.deg2rad(beta_deg))*X)
    total=r0*inc;inside=td*inc
    for _ in range(passes):
        returned=propagate(propagate(inside,port,.0001)*rw*screen,port,.0001)
        total+=tu*returned;inside=rb*returned
    roi=(X-roi_center_um*1e-6)**2+Y*Y <= (roi_diameter_um*.5e-6)**2
    intensity=float(np.sum(abs(total[roi])**2)/np.sum(abs(inc[roi])**2))
    if return_field:return total,inc,roi,dx
    return intensity

def p1(out):
    import hcipy as hp
    records=[]
    waves=np.linspace(399.6,400.4,41)
    for N in [128,256,512]:
        for beta in [-.001,0.,.001]:
            values=np.array([field_cavity(w,N,beta) for w in waves])
            records.append((N,beta,values))
            print('P1 grid',N,beta,flush=True)
    convergence=[]
    for beta in [-.001,0.,.001]:
        a=next(v for n,b,v in records if n==256 and b==beta)
        b=next(v for n,bb,v in records if n==512 and bb==beta)
        convergence.append({'beta_deg':beta,'max_R_difference_256_512':float(np.max(abs(a-b)))})
    # A single wavelength grid is not enough to equate a numerical R error to height.
    spec=next(v for n,b,v in records if n==512 and b==0.)
    parallel=abs(cavity_r(waves,P))**2
    pos=[]
    for center in [-50.,0.,50.]:
        y=np.array([field_cavity(w,512,.001,roi_center_um=center) for w in waves])
        def objective(h):
            pp=P.copy();pp[0]=h
            return np.mean((abs(cavity_r(waves,pp))**2-y)**2)
        fit=minimize_scalar(objective,bounds=(99995,100005),method='bounded',options={'xatol':1e-7})
        actual=P[0]+np.tan(np.deg2rad(.001))*center*1000
        pos.append({'ROI_center_um':center,'center_gap_nm':actual,'single_gap_fit_nm':fit.x,'fit_minus_center_nm':fit.x-actual})
    # Independent angular source members (assumed Gaussian focal-plane radiance).
    from numpy.polynomial.hermite import hermgauss
    modes=[];old=None
    for order in [1,3,5,7]:
        nodes,weights=hermgauss(order);weights/=np.sqrt(np.pi)
        sx,sy=np.array([100e-6,180e-6])/2.354820045/.2032
        total=np.zeros(len(waves)); coherent=np.zeros(len(waves),complex)
        for i in range(order):
            for j in range(order):
                ax=np.deg2rad(.1)+np.sqrt(2)*sx*nodes[i]; ay=np.sqrt(2)*sy*nodes[j]
                rr=cavity_r(waves,P,gap_angle_deg=np.rad2deg(np.hypot(ax,ay)))
                weight=weights[i]*weights[j]
                total+=weight*abs(rr)**2;coherent+=weight*rr
        modes.append({'quadrature_order_per_axis':order,'mode_count':order*order,
            'max_R_change':None if old is None else float(np.max(abs(total-old))),
            'wrong_coherent_mean_field_max_R_difference':float(np.max(abs(abs(coherent)**2-total)))})
        old=total.copy()
    # Finite-beam beta=0 cross-check: exact angle-dependent film multiplier in Fourier domain.
    N=256;field,inc,roi,dx=field_cavity(400.,N,0,return_field=True)
    freq=np.fft.fftfreq(N,dx);FX,FY=np.meshgrid(freq,freq)
    transverse=400e-9*np.sqrt(FX*FX+FY*FY)
    nmat=indices(np.full(N*N,400.))
    rfull=rt(np.full(N*N,400.),nmat,P,transverse.ravel())[0].reshape(N,N)
    exact=np.fft.ifft2(np.fft.fft2(inc)*rfull)
    pixel_error=relative(field[roi],exact[roi])
    path_conv=[]
    for passes in [4,8,16,32]:
        val=field_cavity(400.,256,.001,passes=passes)
        path_conv.append({'returns':passes,'R':val})
    np.savez_compressed(out/'p1_spectra.npz',wavelength_nm=waves,grids=np.array([r[0] for r in records]),beta_deg=np.array([r[1] for r in records]),R=np.array([r[2] for r in records]),parallel_R=parallel)
    np.savez_compressed(out/'p1_fields.npz',scalar=field,angular_exact=exact,incident=inc,roi=roi,dx_m=dx)
    result={'grid_convergence':convergence,'scalar_vs_angle_dependent_parallel_field_ROI_relative_error':pixel_error,
        'finite_aperture_vs_plane_wave_max_R_difference':float(np.max(abs(spec-parallel))),
        'ROI_height_diagnostics':pos,'source_modes':modes,'path_convergence':path_conv,
        'wedge_200um_edge_to_edge_gap_nm':float(np.tan(np.deg2rad(.001))*200e3),
        'full_P1_released':False,'reason':'Phase-screen wedge has no independent exact tilted-interface validation; relay pupil and RF gamma not propagated.'}
    save(out/'p1.json',result);print(json.dumps(result),flush=True)

def p2(out):
    # Exact isolated-path visibility after the OLD Gaussian ILS; this is not a full ghost scene.
    wave=np.arange(399.5,400.50001,.002);sigma=.02/2.354820045
    cases=[]
    for opl_nm in [200000.,2*1.47*6.1e6,2*1.47*1e6]:
        term=np.exp(2j*np.pi*opl_nm/wave)
        conv=gaussian_filter1d(term.real,sigma/.002,mode='nearest',truncate=4)+1j*gaussian_filter1d(term.imag,sigma/.002,mode='nearest',truncate=4)
        # Fine-grid independent comparison is essential for thick-plate aliases.
        wf=np.arange(399.8,400.200001,.0001)
        tf=np.exp(2j*np.pi*opl_nm/wf)
        cf=gaussian_filter1d(tf.real,sigma/.0001,truncate=4)+1j*gaussian_filter1d(tf.imag,sigma/.0001,truncate=4)
        center=np.argmin(abs(wave-400));centerf=np.argmin(abs(wf-400))
        cases.append({'OPL_nm':opl_nm,'sample_step_nm':.002,'numerical_visibility_legacy_step':float(abs(conv[center])),
          'visibility_fine_step_0p0001nm':float(abs(cf[centerf])),
          'linear_phase_Gaussian_infinite_support_visibility':float(np.exp(-.5*(2*np.pi*opl_nm*sigma/400**2)**2))})
    # Unit/angle ambiguity is a closed-form monochromatic OPL error, not a full inversion estimate.
    oldgap=np.arcsin(5.8284*np.sin(np.deg2rad(.1)))
    gap=np.deg2rad(.1)
    mismatch=P[0]*(np.cos(gap)/np.cos(oldgap)-1)
    save(out/'p2.json',{'isolated_path_ILS_cases':cases,'mixing_old_and_new_point1_degree_definitions_OPL_equivalent_bias_nm':mismatch,
        'broadband_coherence_rule':'sum complex paths within each monochromatic coherent source member; intensity-sum independent members; only then spectral ILS',
        'P2_1_full_ghosts_released':False,'P2_2_CAD_spectrometer_released':False,'P2_3_full_forward_inverse_released':False,
        'reason':'No validated tilted-boundary/relay model; unknown coating complex data not replaced by invented prescriptions.'})

def p3(out):
    """A concrete structural non-uniqueness lower bound in a narrow-band subexperiment.

    NOT a substitute for the required 200-600 nm finite-beam P3.
    Full-bound searches with ILS, a specified synthetic noise scale, saved pairs.
    """
    from scipy.optimize import differential_evolution
    wave=np.arange(399.,401.00001,.002); select=np.arange(50,len(wave)-50,10)
    sigma=.003 # explicit synthetic independent R noise, NOT a real residual ensemble
    bounds=np.array([[95000,105000],[20,40],[1,20],[30,50],[30,50]],float)
    def predict(q): return gaussian_filter1d(abs(cavity_r(wave,q))**2,.02/2.354820045/.002,truncate=4)[select]
    truth=predict(P)
    def loss_unit(u):
        q=bounds[:,0]+u*(bounds[:,1]-bounds[:,0])
        return float(np.sum(((predict(q)-truth)/sigma)**2))
    rows=[];allq=[];allpred=[]
    # Global search does not prove exclusion; raw DE convergence messages retained.
    for seed in [3101,3102,3103]:
        fit=differential_evolution(loss_unit,[(0,1)]*5,popsize=12,maxiter=200,tol=1e-7,seed=seed,polish=True,workers=1)
        q=bounds[:,0]+fit.x*(bounds[:,1]-bounds[:,0]);s=predict(q)
        row={'seed':seed,'parameters_nm':q,'rho':np.sqrt(np.sum(((s-truth)/sigma)**2)),
            'gap_difference_nm':q[0]-P[0],'optimizer_success':bool(fit.success),'message':str(fit.message),'nfev':fit.nfev}
        rows.append(row);allq.append(q);allpred.append(s);print('P3 conditional',row,flush=True)
    save(out/'p3.json',{'scope':'399-401 nm PARALLEL PLANE-WAVE PHYSICAL SILICA limit ONLY',
        'synthetic_sigma_R':sigma,'rho_acceptance':2.,'statistical_meaning':'equal-prior two-Gaussian simple-hypothesis Bayes error Phi(-rho/2); not 95% confidence',
        'truth_nm':P,'searches':rows,'observed_Dh_lower_bound_nm':max([abs(r['gap_difference_nm']) for r in rows if r['rho']<=2]+[0.]),
        'full_200_600nm_P3_released':False,'coverage_test_done':False,
        'reason':'Conditional narrowband falsification check; global upper bound and full-system confidence coverage not established.'})
    np.savez_compressed(out/'p3_pairs.npz',wavelength_nm=wave[select],truth_parameters_nm=P,truth=truth,parameters_nm=allq,predictions=allpred,residuals=np.asarray(allpred)-truth,sigma_R=sigma)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['manifest','p0','dtmm','optiland','p1','p2','p3']);ap.add_argument('--out',required=True)
    args=ap.parse_args();out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    if args.stage=='manifest':
        inputs=[ROOT/'wiki/CURRENT_SIMULATION_TASK.md',ROOT/'wiki/04_Experiments/OpenSource_Optical_System_Survey_20260930.md',ROOT/'work/02_analysis_code/tmm_joint_inversion_v10.py']
        save(out/'manifest.json',{'created_local':time.strftime('%Y-%m-%d %H:%M:%S'),'python':sys.version,'executable':sys.executable,
            'packages':{n:importlib.metadata.version(n) for n in ['numpy','scipy','tmm','prysm','hcipy','dtmm','optiland','numba']},
            'input_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
            'script_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')},
            'gate_policy':'Do not promote a surrogate or conditional subexperiment to a full stage pass.'})
        return
    start=time.perf_counter()
    try:
        {'p0':p0,'dtmm':dtmm_test,'optiland':optiland_test,'p1':p1,'p2':p2,'p3':p3}[args.stage](out)
        save(out/(args.stage+'_execution.json'),{'success':True,'seconds':time.perf_counter()-start})
    except Exception:
        save(out/(args.stage+'_execution.json'),{'success':False,'seconds':time.perf_counter()-start,'traceback':traceback.format_exc()})
        raise

if __name__=='__main__':main()
