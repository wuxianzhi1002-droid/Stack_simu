"""Shared float64/complex128 engineering source evaluation, NumPy or CuPy.

The finite-source diffraction approximation is a documented local
shift-invariant transfer, not a claim that every off-axis mode is exact POP.
Carrier and Jones inputs come from the exact nominal chief-ray construction.
"""
import copy,types
def c79_class(formal,xp):
    original=formal.__init__;old=original.__globals__['indices']
    def corning(w):
        u=(xp.asarray(w,dtype=xp.float64)/1000.)**2
        return xp.sqrt(1+sum(b*u/(u-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
    def indices(w):
        a=old(w).copy();a[0]=corning(w);return a
    constructor=types.FunctionType(original.__code__,{**original.__globals__,'indices':indices},original.__name__,original.__defaults__,original.__closure__)
    constructor.__kwdefaults__=original.__kwdefaults__
    return type('CorningEngineeringCavity',(formal,),{'__init__':constructor})

def base_cavity(eq,xp,w,carrier,config):
    p=config['spatial'];u=config['case'];C=c79_class(eq.Cavity,xp)
    return C(w,n=p['grid'],side_m=p['window_mm']*1e-3,beta_deg=(u['beta_x_deg'],u['beta_y_deg']),
             theta_deg=xp.arcsin(xp.asarray(carrier))*180/xp.pi,
             parameters_nm=xp.asarray([u['gap_um']*1000,*u['film_nm']],dtype=xp.float64),beam_profile='hard',beam_diameter_m=.001)

def mode_cavity(base,xp,carrier,field):
    """Sequentially share immutable geometry/plan, but use THIS mode's carrier.

    Verified against a freshly constructed cavity. No previous inverse result
    or other source mode's recovered parameters are used.
    """
    c=copy.copy(base);c.theta=xp.arcsin(xp.asarray(carrier,dtype=xp.float64));c.kcentral=c.k*xp.sin(c.theta)
    c.phi=2*c.L*xp.sqrt(c.k*c.k-xp.sum(c.kcentral*c.kcentral))
    c.wafer_phase=xp.exp(1j*((c.kz-c.ko[2])*c.L-c.phi));c.incident=field
    return c

def source_field(xp,base,envelope_fft,point,pol):
    f=2*xp.pi*xp.fft.fftfreq(base.n,base.dx);fx,fy=xp.meshgrid(f,f)
    shift=point['shift_m'];translated=xp.fft.ifft2(envelope_fft*xp.exp(-1j*(fx*shift[0]+fy*shift[1]))[None,None])
    mix=xp.asarray(point['mix_real'],dtype=xp.float64)+1j*xp.asarray(point['mix_imag'],dtype=xp.float64)
    field=xp.sum(translated*mix[:,pol,None,None,None],axis=0)
    carrier=point['carrier'];field*=xp.exp(1j*base.k*(carrier[0]*base.x+carrier[1]*base.y))[None]
    return xp.ascontiguousarray(field,dtype=xp.complex128)

def evaluate(eq,xp,transform,envelope,metadata,config,order,raw_receiver,FixedReceiver,raw_power,synchronize=lambda:None,progress=lambda x:None):
    w=metadata['wavelength_nm'];base=base_cavity(eq,xp,w,metadata['carrier'],config);p=config['spatial']
    fft=xp.fft.fft2(xp.asarray(envelope,dtype=xp.complex128));G=xp.zeros((5,13,13),dtype=xp.complex128)
    reference=xp.zeros(5,dtype=xp.float64);sample=xp.zeros(5,dtype=xp.float64)
    receiver=FixedReceiver((float(__import__('math').sin(__import__('math').radians(config['web']['receive_axis_theta_deg']))),0.),p['na'])
    options=dict(pupil_radial=p['pupil_radial'],pupil_azimuthal=p['pupil_azimuthal'],roi_radial=p['roi_radial'],roi_azimuthal=p['roi_azimuthal'],
                 roi_diameter_m=p['roi_diameter_m'],roi_centers_m=p['roi_centers_m'],focus_depth_m=p['focus_depth_m'])
    source=metadata['source_tables'][str(order)]
    for i,point in enumerate(source):
        for pol,pw in enumerate(config['source']['polarization_probabilities']):
            e=source_field(xp,base,fft,point,pol);c=mode_cavity(base,xp,point['carrier'],e)
            response=raw_receiver(xp,transform,eq.disk,c,c.paths(returns=12),receiver,synchronize=synchronize,**options)
            v=xp.exp(1j*xp.arange(13)*c.phi).astype(xp.complex128);power=raw_power(xp,response,v)
            if not bool(xp.all(xp.isfinite(power))) or bool(xp.any(power<0)):raise ValueError('Invalid mode raw power')
            weight=float(point['weight']*pw);reference+=weight*response.reference_flux;sample+=weight*power
            rephase=xp.exp(1j*xp.arange(13)*(c.phi-base.phi));G+=weight*response.path_gram*rephase[None,:,None]*rephase.conj()[None,None,:]
            del c,e,response,v,power
            progress({'mode':2*i+pol+1,'modes':2*len(source)})
    v=xp.exp(1j*xp.arange(13)*base.phi);restored=xp.einsum('i,rij,j->r',v,G,v.conj()).real
    closure=float(xp.max(xp.abs(restored-sample)/reference))
    if closure>1e-10:raise ValueError('Incoherent raw Gram sum/rephase closure failed')
    synchronize()
    return dict(gram=G,reference=reference,sample=sample,ratio=sample/reference,phi=base.phi,closure=closure)

def center_carrier(w,planes,xp):
    w=xp.asarray(w,dtype=xp.float64);u=(w/1000.)**2
    n=xp.sqrt(1+sum(b*u/(u-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
    d=xp.zeros((len(w),3),dtype=xp.float64);d[:,1]=-1.
    for number,n1,n2 in ((8,1.,n),(10,n,1.),(13,1.,n)):
        normal=xp.asarray(planes[str(number)]['R'],dtype=xp.float64)[:,2]
        ci=xp.sum(d*normal,axis=1);normal=normal*xp.sign(ci[0]);ci=xp.sum(d*normal,axis=1)
        ratio=n1/n2;tangent=(d-ci[:,None]*normal)*xp.asarray(ratio)[...,None]
        d=tangent+xp.sqrt(1-xp.sum(tangent*tangent,axis=1))[:,None]*normal
    R=xp.asarray(planes['15']['R'],dtype=xp.float64)
    return n[:,None]*(d@R)[:,:2]
