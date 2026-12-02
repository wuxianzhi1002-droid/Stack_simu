"""Resident double-precision spatial + five-ROI + strict ILS backend.

NumPy mode is an explicit adapter diagnostic, never a GPU fallback. Spatial
nodes execute sequentially to bound VRAM; path/component transforms are batched.
"""
import importlib.util
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'multi_roi_gpu_20261010'))
from source_bridge import ROOT, ANALYSIS, build_equations, availability


def cpu_web():
    directory = ANALYSIS/'optical_spectrum_web_multi_roi_20261009'
    sys.path.insert(0, str(directory))
    spec = importlib.util.spec_from_file_location('gpu_frozen_web_adapter', directory/'simulator.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class NotAKnotSpline:
    """Second-derivative system equivalent to SciPy CubicSpline default.

    Coordinates and coefficients remain on device. CPU mode permits direct
    independent comparison with scipy.interpolate.CubicSpline.
    """
    def __init__(self, xp, x, values):
        self.xp, self.x = xp, xp.asarray(x, dtype=xp.float64)
        n = len(x)
        if n < 4: raise ValueError('At least four knots required')
        h = xp.diff(self.x)
        if bool(xp.any(h <= 0)): raise ValueError('Knots must increase')
        y = xp.asarray(values, dtype=xp.complex128)
        shape = y.shape[1:]; yf = y.reshape(n, -1)
        matrix = xp.zeros((n, n), dtype=xp.complex128)
        i = xp.arange(1, n-1)
        matrix[i, i-1] = h[:-1]; matrix[i, i] = 2*(h[:-1]+h[1:]); matrix[i, i+1] = h[1:]
        matrix[0, 0] = -h[1]; matrix[0, 1] = h[0]+h[1]; matrix[0, 2] = -h[0]
        matrix[-1, -3] = -h[-1]; matrix[-1, -2] = h[-2]+h[-1]; matrix[-1, -1] = -h[-2]
        delta = xp.diff(yf, axis=0)/h[:, None]
        rhs = xp.zeros_like(yf); rhs[1:-1] = 6*xp.diff(delta, axis=0)
        m = xp.linalg.solve(matrix, rhs)
        self.a = ((m[1:]-m[:-1])/(6*h[:, None])).reshape((n-1,)+shape)
        self.b = (m[:-1]/2).reshape((n-1,)+shape)
        self.c = (delta-h[:, None]*(2*m[:-1]+m[1:])/6).reshape((n-1,)+shape)
        self.d = y[:-1]

    def __call__(self, w):
        xp = self.xp; w = xp.asarray(w, dtype=xp.float64)
        i = xp.clip(xp.searchsorted(self.x, w, side='right')-1, 0, len(self.x)-2)
        z = (w-self.x[i]).reshape((-1,)+(1,)*(self.d.ndim-1))
        return ((self.a[i]*z+self.b[i])*z+self.c[i])*z+self.d[i]


class StableSpatialBackend:
    def __init__(self, config=None, backend='cuda', device_id=0):
        if backend not in ('cuda', 'numpy-diagnostic'): raise ValueError('Unknown backend')
        self.gpu = backend == 'cuda'
        if self.gpu:
            status = availability()
            if not status['available']: raise RuntimeError('GPU unavailable; no CPU fallback: '+status['reason'])
            import cupy as xp
            import cufinufft as nufft
            from cupyx.scipy.ndimage import gaussian_filter1d
            xp.cuda.Device(device_id).use()
        else:
            import numpy as xp
            import finufft as nufft
            from scipy.ndimage import gaussian_filter1d
        self.xp, self.filter = xp, gaussian_filter1d
        self.eq = build_equations(xp, nufft, self.gpu)
        self.web = cpu_web()
        self.p = self.web.validate({**self.web.DEFAULT, 'check_level': 'spectral', **(config or {}), 'mode': 'spatial'})
        self.axis, self.model, self.cpu_response = self.web.instrument(self.p)
        self.internal = self.model.internal_nm
        nyquist = self.internal.min()*1e-9/(2*self.p['window_mm']*1e-3/self.p['grid'])
        if np.sin(np.deg2rad(self.p['theta_deg']))+self.p['na'] >= nyquist:
            raise ValueError('Spatial grid does not cover receive angular spectrum')
        self.w = xp.asarray(self.internal, dtype=xp.float64)
        self.knots_host = np.unique(np.r_[np.arange(np.floor(self.internal.min()), self.internal.max(),
                                      self.p['node_step_nm']), np.ceil(self.internal.max())])
        self.knots = xp.asarray(self.knots_host, dtype=xp.float64)
        self.weight = xp.asarray(self.model.electron_weight, dtype=xp.float64)
        self.reference = xp.asarray(self.model.reference_sampled, dtype=xp.float64)
        left = np.clip(np.searchsorted(self.internal, self.axis, side='left'), 1, len(self.internal)-1)-1
        self.left = xp.asarray(left, dtype=xp.int64)
        self.alpha = xp.asarray((self.axis-self.internal[left])/(self.internal[left+1]-self.internal[left]))
        self.factors_dense = self.normalization_factors(self.w)
        self.factors_nodes = self.normalization_factors(self.knots)
        self.observed = None
        self.cache_key, self.cache_prediction = None, None
        self.checkpoint_directory = None
        a = self.eq.cavity_terms(self.w, self.eq.parameters(self.p)[1:], gap_angle_deg=self.p['theta_deg'])
        r0, rb, td, tu, rw, _ = a
        paths = xp.empty((len(self.w), 13), dtype=xp.complex128); paths[:, 0] = r0
        paths[:, 1:] = (td*tu*rw)[:, None]*(rb*rw)[:, None]**xp.arange(12)
        self.correlations = xp.stack([xp.sum(paths[:, m:]*paths[:, :13-m].conj(), axis=1) for m in range(13)])
        self.q = 4*xp.pi*xp.cos(xp.deg2rad(self.p['theta_deg']))/self.w
        self.centers = xp.asarray([[r['x_um']*1000, r['y_um']*1000] for r in self.web.roi_layout(self.p)])

    def synchronize(self):
        if self.gpu: self.xp.cuda.get_current_stream().synchronize()

    def host(self, value): return self.xp.asnumpy(value) if self.gpu else np.asarray(value)

    def elementary_scales(self,w):
        xp=self.xp
        r0,rb,td,tu,rw,_=self.eq.cavity_terms(w,self.eq.parameters(self.p)[1:],gap_angle_deg=self.p['theta_deg'])
        # Nonzero elementary scaling, never division by cumulative path factors.
        # A tiny modulus floor changes the normalization only, NOT physics:
        # EXACT same scales are multiplied back into each path coefficient.
        def safe(z):
            modulus=xp.abs(z)
            phase=z/xp.where(modulus>0,modulus,1.)
            phase=xp.where(modulus>0,phase,1.+0j)
            return phase*xp.sqrt(modulus**2+1e-16)
        return dict(r0=safe(r0),rb=safe(rb),td=safe(td),tu=safe(tu),rw=safe(rw))

    def normalization_factors(self,w):
        xp=self.xp;s=self.elementary_scales(w)
        a=xp.empty((len(w),13),dtype=xp.complex128);a[:,0]=s['r0']
        a[:,1:]=(s['td']*s['tu']*s['rw'])[:,None]*(s['rb']*s['rw'])[:,None]**xp.arange(12)
        return a[:,:,None]*a[:,None,:].conj()

    def paths_for_node(self,c,normalized=True):
        if not normalized:return c.paths(returns=12)
        s=self.elementary_scales(self.xp.asarray([c.w]))
        c.J=c.J/s['rw'][0]
        for name in ('r0','rb','td','tu'):
            for pol in ('p','s'):c.boundary[name][pol]=c.boundary[name][pol]/s[name][0]
        return c.paths(returns=12)

    def configuration(self, u):
        u = np.asarray(u, dtype=np.float64)
        if u.shape != (3,) or not np.all(np.isfinite(u)): raise ValueError('Expected finite [L_um, beta_x_deg, beta_y_deg]')
        if not (95 <= u[0] <= 105 and np.all(abs(u[1:]) <= .005)): raise ValueError('Parameters outside frozen bounds')
        return {**self.p, 'gap_um': float(u[0]), 'beta_x_deg': float(u[1]), 'beta_y_deg': float(u[2])}

    def node(self, wavelength_nm, u, normalized=True):
        p = self.configuration(u); eq = self.eq; xp = self.xp
        c = eq.Cavity(float(wavelength_nm), n=p['grid'], side_m=p['window_mm']*1e-3,
            beta_deg=(p['beta_x_deg'], p['beta_y_deg']), theta_deg=(p['theta_deg'], 0.),
            parameters_nm=eq.parameters(p), beam_diameter_m=p['beam_mm']*1e-3, beam_profile=p['profile'])
        paths = self.paths_for_node(c,normalized)
        centers = [(r['x_um']*1e-6, r['y_um']*1e-6) for r in self.web.roi_layout(p)]
        grams = eq.gram_many(c, paths, p['na'], p['pupil_radial'], p['pupil_azimuthal'],
            p['roi_radial'], p['roi_azimuthal'], roi_diameter_m=p['roi_um']*1e-6,
            roi_centers_m=centers, focus_depth_m=p['focus_um']*1e-6)
        if not bool(xp.all(xp.isfinite(grams))): raise FloatingPointError('Nonfinite spatial Gram')
        return grams

    def response(self, raw):
        """Last axis internal wavelength; arbitrary leading candidate/ROI axes."""
        xp = self.xp
        if raw.shape[-1] != len(self.internal): raise ValueError('Strict internal wavelength shape mismatch')
        filtered = self.filter(raw*self.weight, sigma=self.model.ils_sigma_nm/self.model.internal_step_nm,
                               axis=-1, mode='nearest', truncate=self.model.ils_truncate_sigma)
        sampled = filtered[..., self.left]+self.alpha*(filtered[..., self.left+1]-filtered[..., self.left])
        result = self.model.exposure_ratio*sampled/self.reference
        if not bool(xp.all(xp.isfinite(result))): raise FloatingPointError('Nonfinite strict output')
        return result

    def predict_device(self, u, progress=lambda *args: None):
        key = np.ascontiguousarray(u, dtype=np.float64).tobytes()
        if key == self.cache_key: return self.cache_prediction
        p = self.configuration(u); xp = self.xp
        grams = []
        for i, wave in enumerate(self.knots_host):
            checkpoint = None
            if self.checkpoint_directory is not None:
                import hashlib, json
                digest = hashlib.sha256(json.dumps(p,sort_keys=True).encode()).hexdigest()
                directory = Path(self.checkpoint_directory)/digest
                directory.mkdir(parents=True,exist_ok=True)
                checkpoint = directory/f'node_{i:04d}.npz'
            if checkpoint is not None and checkpoint.exists():
                with np.load(checkpoint,allow_pickle=False) as a:
                    if not np.array_equal(a['parameters'],u) or float(a['wavelength_nm'])!=float(wave):
                        raise ValueError('GPU checkpoint exact-input mismatch')
                    g = xp.asarray(a['gram'],dtype=xp.complex128)
            else:
                g = self.node(wave,u)
                if checkpoint is not None:
                    # Only the small 5x13x13 Gram crosses to CPU for durable IO.
                    temporary=checkpoint.with_suffix('.npz.tmp')
                    with temporary.open('wb') as file:
                        np.savez_compressed(file,parameters=u,wavelength_nm=wave,gram=self.host(g))
                    temporary.replace(checkpoint)
            grams.append(g)
            progress(i+1, len(self.knots_host), float(wave))
        geometry = xp.stack(grams)
        spline = NotAKnotSpline(xp, self.knots, geometry)
        self.geometry_spline=spline
        raw = xp.empty((len(self.w), len(self.web.roi_layout(p))), dtype=xp.float64)
        for first in range(0, len(self.w), 2048):
            w = self.w[first:first+2048]
            g = spline(w)*self.factors_dense[first:first+2048, None]
            raw[first:first+len(w)] = self.eq.reconstruct_current(g, w, p)
        prediction = self.response(raw.T)
        self.cache_key, self.cache_prediction = key, prediction
        return prediction

    def raw_at(self,w,u):
        p=self.configuration(u);w=self.xp.asarray(w,dtype=self.xp.float64)
        return self.eq.reconstruct_current(self.geometry_spline(w)*self.normalization_factors(w)[:,None],w,p)

    def set_observations(self, observations):
        a = np.asarray(observations, dtype=np.float64)
        shape = (len(self.web.roi_layout(self.p)), len(self.axis))
        if a.shape != shape or not np.all(np.isfinite(a)): raise ValueError('Observation shape/finite contract failed')
        self.observed = self.xp.asarray(a)

    def residual_device(self, u):
        if self.observed is None: raise RuntimeError('Observations not loaded')
        return (self.predict_device(u)-self.observed).ravel()

    def proxy_device(self, u):
        """Frozen analytic disk proxy, GPU response; not the certified forward."""
        xp = self.xp
        if self.gpu:
            from cupyx.scipy.special import j1
        else:
            from scipy.special import j1
        u = xp.asarray(u, dtype=xp.float64)
        slope = xp.tan(xp.deg2rad(u[1:]))
        local = u[0]*1000+self.centers@slope
        radius = self.p['roi_um']*500*xp.linalg.norm(slope)
        raw = xp.repeat(self.correlations[0].real[:, None], len(local), axis=1)
        for m in range(1, 13):
            z = m*self.q*radius
            mask = abs(z)>1e-14
            disk = xp.where(mask, 2*j1(z)/xp.where(mask,z,1.), 1.)
            raw += 2*xp.real((self.correlations[m]*disk)[:, None]*xp.exp(1j*m*self.q[:, None]*local[None]))
        return self.response(raw.T)

    def proxy_batch_device(self, candidates):
        """Candidate-major Bx3 -> BxROIxspectrum, same analytic proxy equations."""
        xp=self.xp
        candidates=np.asarray(candidates,dtype=np.float64)
        if candidates.ndim!=2 or candidates.shape[1]!=3: raise ValueError('Expected (B,3)')
        for u in candidates: self.configuration(u)
        if self.gpu:
            from cupyx.scipy.special import j1
        else:
            from scipy.special import j1
        u=xp.asarray(candidates); slope=xp.tan(xp.deg2rad(u[:,1:]))
        local=u[:,0,None]*1000+slope@self.centers.T
        radial=self.p['roi_um']*500*xp.linalg.norm(slope,axis=1)
        raw=xp.broadcast_to(self.correlations[0].real,(len(candidates),len(self.centers),len(self.w))).copy()
        for m in range(1,13):
            z=m*self.q[None]*radial[:,None]; mask=abs(z)>1e-14
            disk=xp.where(mask,2*j1(z)/xp.where(mask,z,1.),1.)
            raw+=2*xp.real(self.correlations[m][None,None]*disk[:,None]
                          *xp.exp(1j*m*self.q[None,None]*local[:,:,None]))
        return self.response(raw)

    def centered_jacobian(self, u, step):
        """Optional exact-spatial B=7 central difference; not default proxy iteration.

        Explicit steps are required; points outside bounds fail instead of
        silently switching finite-difference convention. GPU row batch is
        sequential/memory-safe in this first backend.
        """
        u, step = np.asarray(u, dtype=float), np.asarray(step, dtype=float)
        if step.shape != (3,) or np.any(step <= 0): raise ValueError('Three positive physical steps required')
        batch = np.tile(u, (7, 1))
        for j in range(3): batch[j+1, j] += step[j]; batch[j+4, j] -= step[j]
        for row in batch: self.configuration(row)
        predictions = self.xp.stack([self.predict_device(row).ravel() for row in batch])
        derivative = (predictions[1:4]-predictions[4:7])/(2*self.xp.asarray(step)[:, None])
        return predictions[0], derivative.T

    def population_energy(self, solver_population):
        """SciPy vectorized DE input (3,S), strict spatial energy; memory-safe chunks B=1.

        Not the analytic proxy. Only S scalar costs cross back to the CPU.
        CPU orchestration is intentionally retained; coordinate-varying plans
        cannot share a single NUFFT plan across unrelated candidates.
        """
        candidates = np.asarray(solver_population, dtype=np.float64)
        if candidates.ndim != 2 or candidates.shape[0] != 3: raise ValueError('Expected (3,S)')
        costs = self.xp.empty(candidates.shape[1], dtype=self.xp.float64)
        for i, u in enumerate(candidates.T): costs[i] = self.xp.mean(self.residual_device(u)**2)
        return self.host(costs)

    def resident_pointers(self):
        if not self.gpu: return {}
        return {name: getattr(self, name).data.ptr for name in
                ('w', 'knots', 'weight', 'reference', 'left', 'alpha', 'factors_dense', 'factors_nodes')}
