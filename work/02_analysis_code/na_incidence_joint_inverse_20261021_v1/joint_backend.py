"""Five unknowns: gap and four films; exact frozen TMM, GPU full-ILS evaluation."""
import numpy as np
from angular_model import AngularModel


class JointModel(AngularModel):
    def raw_parameters(self, parameters):
        xp = self.xp
        p = xp.asarray(parameters, dtype=xp.float64).reshape(-1, 5)
        out = xp.zeros((len(p), len(self.w)), dtype=xp.float64)
        n = self.n[:, None, :]
        # Candidate/angle chunks bound peak memory without changing any wavelength.
        for first in range(0, len(self.cosine), self.chunk):
            cg = self.cosine[first:first+self.chunk, None]
            invariant = xp.sqrt(xp.maximum(0., 1-cg*cg))
            c = xp.sqrt(1-(invariant/n)**2+0j)
            c = xp.where((n*c).imag < -1e-14, -c, c)
            for bi in range(0, len(p), 2):
                phase = xp.exp(4j*xp.pi*p[bi:bi+2, 0, None, None]*1000*cg[None]/self.w)
                thickness = [p[bi:bi+2, j, None, None] for j in range(1, 5)]
                for pol in ('s', 'p'):
                    q = n*c if pol == 's' else n/c
                    r0 = (q[0]-q[1])/(q[0]+q[1])
                    through = 4*q[0]*q[1]/(q[0]+q[1])**2
                    rw = self.eq['rt'](self.w, n[1:], thickness, invariant, pol)[0]
                    z = -r0[None]*rw*phase
                    amplitude = r0[None]+through[None]*rw*phase*(1-z**self.config['returns'])/(1-z)
                    out[bi:bi+2] += self.config['polarization_power_weights'][pol]*xp.sum(
                        abs(amplitude)**2*self.weights[first:first+self.chunk, None], axis=1)
        return out

    def predict_parameters(self, parameters):
        return self.instrument['exposure_ratio']*self.apply(self.raw_parameters(parameters))/self.reference
