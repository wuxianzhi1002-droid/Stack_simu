"""Original seven-parameter TMM callbacks, adapted to known commercial calibration.

Only the known substrate, chief-ray invariant and reference-channel weighting
are adapted. Candidate-dependent transfer/ROI/FD formulas are frozen methods.
This is deliberately NOT a finite-source/full-spatial inverse.
"""
import ast,json,time
from pathlib import Path
from types import SimpleNamespace
import numpy as np

ROOT=Path(__file__).resolve().parent.parent
NAMES=['L_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm']
LO=np.array([95.,-.05,-.05,20.,1.,30.,30.]);HI=np.array([105.,.05,.05,40.,20.,50.,50.])
SCALE=np.array([.1,.001,.001,10.,10.,10.,10.])
FD=np.array([1e-6,1e-7,1e-7,1e-4,1e-4,1e-4,1e-4])

def definitions(file,names,namespace):
    tree=ast.parse((ROOT/'frozen'/file).read_text(encoding='utf-8-sig'))
    nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),file,'exec'),namespace)

ns={'np':np,'SCALE':SCALE,'FD':FD}
definitions('seven_backend.py',{'UnknownFilm'},ns)
FrozenUnknownFilm=ns['UnknownFilm']

class UnknownFilm(FrozenUnknownFilm):
    def __init__(self,config=None,backend='cuda',chunk=2):
        if backend=='cuda':
            import cupy as xp
            from cupyx.scipy.ndimage import gaussian_filter1d
            from cupyx.scipy.special import j1
            assert xp.cuda.runtime.getDeviceCount()==1
        elif backend=='numpy-diagnostic':
            xp=np
            from scipy.ndimage import gaussian_filter1d
            from scipy.special import j1
        else:raise ValueError('No implicit CPU fallback')
        self.xp=xp;self.chunk=chunk;self.forward_candidates=0;self.key=None;self.cached=None
        self.energy_seconds=0.;self.local_seconds=0.
        known=json.loads((ROOT/'data/known.json').read_text(encoding='utf-8')) if config is None else dict(config)
        assert not set(known)&{'gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm','case','truth','film_nm'}
        meta=json.loads((ROOT/'data/instrument.json').read_text(encoding='utf-8'))
        with np.load(ROOT/'data/instrument.npz',allow_pickle=False) as d:
            axis=d['axis_nm'].copy();w=xp.asarray(d['internal_nm']);weight=xp.asarray(d['electron_weight'])
            left=xp.asarray(d['left']);alpha=xp.asarray(d['alpha'])
            synthetic=xp.asarray(d['synthetic']);expected=xp.asarray(d['synthetic_expected'])
        with np.load(ROOT/'data/reference_calibration.npz',allow_pickle=False) as d:reference=xp.asarray(d['reference_raw'])
        assert reference.shape==(5,len(w)) and bool(xp.all(reference>0))
        def apply(raw):
            filtered=gaussian_filter1d(raw*weight,sigma=meta['sigma_nm']/meta['internal_step_nm'],axis=-1,mode='nearest',truncate=meta['truncate_sigma'])
            return filtered[...,left]+alpha*(filtered[...,left+1]-filtered[...,left])
        detector_closure=float(xp.max(abs(meta['exposure_ratio']*apply(synthetic)/apply(xp.ones_like(synthetic))-expected)))
        assert detector_closure<1e-9
        detected_reference=apply(reference)
        def response(raw):
            if raw.dtype!=xp.float64 or not bool(xp.all(xp.isfinite(raw))) or bool(xp.any(raw<0)):raise ValueError('Invalid candidate raw power')
            result=meta['exposure_ratio']*apply(raw*reference)/detected_reference
            if not bool(xp.all(xp.isfinite(result))):raise ValueError('Nonfinite detector output')
            return result
        adapter_ns={}
        definitions('array_namespace.py',{'ArrayNamespace'},adapter_ns)
        material_ns={'np':adapter_ns['ArrayNamespace'](xp)}
        definitions('interfaces.py',{'silica_n','indices','rt'},material_ns)
        geometry_ns={};definitions('commercial_model.py',{'center_carrier'},geometry_ns)
        carrier=geometry_ns['center_carrier'](w,known['planes'],xp)
        transverse=xp.sqrt(xp.sum(carrier*carrier,axis=1))
        self.n=material_ns['indices'](w)
        u=(w/1000.)**2
        self.n[0]=xp.sqrt(1+sum(b*u/(u-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
        c=xp.sqrt(1-(transverse/self.n)**2+0j);c=xp.where((self.n*c).imag<-1e-14,-c,c)
        q=self.n/c;self.qfilm=q[1:];self.kzfilm=(2*xp.pi*self.n*c/w)[1:]
        self.r0=(q[0]-q[1])/(q[0]+q[1]);self.rb=-self.r0;self.tt=4*q[0]*q[1]/(q[0]+q[1])**2
        host=xp.asnumpy if backend=='cuda' else np.asarray
        self.b=SimpleNamespace(xp=xp,gpu=backend=='cuda',p=known,w=w,axis=axis,host=host,
            centers=xp.asarray(known['centers_nm']),q=4*xp.pi*xp.sqrt(1-transverse**2)/w,response=response,
            observed=None,detector_closure=detector_closure,reference=reference,weight=weight,left=left,alpha=alpha)
        def set_observations(value):
            value=np.asarray(value,dtype=np.float64)
            assert value.shape==(5,20001) and np.isfinite(value).all()
            self.b.observed=xp.asarray(value)
        self.b.set_observations=set_observations
        def forbidden(*a,**k):raise RuntimeError('No full-spatial candidate evaluation in this approximate inverse')
        self.b.node=forbidden;self.b.predict_device=forbidden
        self.transverse=transverse;self.scalar_rt=material_ns['rt']
    def scalar_prediction(self,u):
        xp=self.xp
        rw=self.scalar_rt(self.b.w,self.n[1:],u[3:],self.transverse)[0]
        paths=[self.r0];term=self.tt*rw
        for k in range(12):paths.append(term);term=term*self.rb*rw
        from scipy.special import j1
        assert not self.b.gpu
        slope=np.tan(np.deg2rad(u[1:3]));local=u[0]*1000+self.b.centers@slope
        radius=self.b.p['roi_um']*500*np.linalg.norm(slope)
        raw=np.broadcast_to(sum(abs(t)**2 for t in paths),(5,len(self.b.w))).copy()
        for m in range(1,13):
            corr=sum(paths[k+m]*paths[k].conj() for k in range(13-m));z=m*self.b.q*radius
            mask=abs(z)>1e-14;disk=np.where(mask,2*j1(z)/np.where(mask,z,1.),1.)
            raw+=2*np.real(corr[None]*disk[None]*np.exp(1j*m*self.b.q[None]*local[:,None]))
        return self.b.response(raw)
