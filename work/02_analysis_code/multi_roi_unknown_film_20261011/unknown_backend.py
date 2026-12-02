"""Seven-parameter TMM inverse; fixed optical constants, unknown shared films.

Retains frozen response and 13-path uniform disk approximation. NOT the full
spatial forward. Candidate film thicknesses never come from nominal config.
"""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'multi_roi_gpu_20261010'))
from backend import SpatialBackend

NAMES = ['L_um', 'beta_x_deg', 'beta_y_deg', 'hsq_nm', 'pss_nm', 'soc_nm', 'tio2_nm']
LO = np.array([95., -.005, -.005, 20., 1., 30., 30.])
HI = np.array([105., .005, .005, 40., 20., 50., 50.])
SCALE = np.array([.1, .001, .001, 10., 10., 10., 10.])
FD = np.array([1e-6, 1e-7, 1e-7, 1e-4, 1e-4, 1e-4, 1e-4])


class UnknownFilm:
    def __init__(self, config=None, backend='cuda', chunk=2):
        self.b = SpatialBackend(config, backend=backend)
        self.xp = self.b.xp
        self.n = self.b.eq.indices(self.b.w)
        c = self.xp.sqrt(1-(self.xp.sin(self.xp.deg2rad(self.b.p['theta_deg']))/self.n)**2+0j)
        c = self.xp.where((self.n*c).imag < -1e-14, -c, c)
        self.qfilm = (self.n/c)[1:]
        self.kzfilm = (2*self.xp.pi*self.n*c/self.b.w)[1:]
        q = self.n/c
        self.r0 = (q[0]-q[1])/(q[0]+q[1])
        self.rb = -self.r0
        self.tt = 4*q[0]*q[1]/(q[0]+q[1])**2
        self.chunk = chunk
        self.forward_candidates = 0
        self.key = None
        self.cached = None
        # Guard against accidental exact-spatial calls in this inverse branch.
        def forbidden(*args, **kwargs):
            raise RuntimeError('Unknown-film TMM inverse may not call spatial propagation')
        self.b.node = forbidden
        self.b.predict_device = forbidden

    def predict(self, candidates):
        xp = self.xp
        u = xp.asarray(candidates, dtype=xp.float64)
        if u.ndim != 2 or u.shape[1] != 7:
            raise ValueError('Expected Bx7 physical parameter array')
        if not bool(xp.all(xp.isfinite(u))) or bool(xp.any(u[:, 3:] <= 0)):
            raise ValueError('Nonfinite parameters / nonpositive thickness')
        # Tiny finite-difference extensions beyond optimizer bounds are allowed
        # only here; optimizer bounds remain LO/HI and all films stay positive.
        a = xp.ones((len(u), len(self.b.w)), dtype=xp.complex128)
        b = xp.zeros_like(a); cc = xp.zeros_like(a); d = a.copy()
        for j in range(1, 5):
            delta = self.kzfilm[j][None]*u[:, j+2, None]
            co = xp.cos(delta); si = -1j*xp.sin(delta); q = self.qfilm[j]
            a, b, cc, d = (a*co+b*si*q, a*si/q+b*co,
                          cc*co+d*si*q, cc*si/q+d*co)
        qi, qs = self.qfilm[0], self.qfilm[-1]
        rw = (qi*a+qi*qs*b-cc-qs*d)/(qi*a+qi*qs*b+cc+qs*d)
        paths = [xp.broadcast_to(self.r0, rw.shape)]
        term = self.tt*rw
        for k in range(12):
            paths.append(term)
            term = term*self.rb*rw
        slope = xp.tan(xp.deg2rad(u[:, 1:3]))
        local = u[:, 0, None]*1000+slope@self.b.centers.T
        radius = self.b.p['roi_um']*500*xp.linalg.norm(slope, axis=1)
        if self.b.gpu:
            from cupyx.scipy.special import j1
        else:
            from scipy.special import j1
        base = sum(abs(t)**2 for t in paths)
        raw = xp.broadcast_to(base[:, None], (len(u), len(local[0]), len(self.b.w))).copy()
        for m in range(1, 13):
            corr = sum(paths[k+m]*paths[k].conj() for k in range(13-m))
            z = m*self.b.q[None]*radius[:, None]
            mask = abs(z) > 1e-14
            disk = xp.where(mask, 2*j1(z)/xp.where(mask, z, 1.), 1.)
            raw += 2*xp.real(corr[:, None]*disk[:, None]
                            *xp.exp(1j*m*self.b.q[None, None]*local[:, :, None]))
        self.forward_candidates += len(u)
        return self.b.response(raw)

    def energies(self, candidates):
        candidates = np.asarray(candidates, dtype=float)
        result = self.xp.empty(len(candidates))
        for first in range(0, len(candidates), self.chunk):
            pred = self.predict(candidates[first:first+self.chunk])
            result[first:first+len(pred)] = self.xp.mean((pred-self.b.observed[None])**2, axis=(1, 2))
        return self.b.host(result)

    def evaluate_local(self, x):
        key = np.ascontiguousarray(x, dtype=np.float64).tobytes()
        if key != self.key:
            u = np.asarray(x)*SCALE
            batch = np.tile(u, (15, 1))
            for j in range(7):
                batch[1+j, j] += FD[j]
                batch[8+j, j] -= FD[j]
            # Only center residual and device-assembled Jacobian cross to CPU.
            preds = self.xp.concatenate([self.predict(batch[i:i+self.chunk]).reshape(-1, self.b.observed.size)
                                        for i in range(0, 15, self.chunk)], axis=0)
            jac = ((preds[1:8]-preds[8:15])/(2*self.xp.asarray(FD/SCALE)[:, None])).T
            self.cached = (self.b.host(preds[0]-self.b.observed.ravel()), self.b.host(jac))
            self.key = key
        return self.cached
