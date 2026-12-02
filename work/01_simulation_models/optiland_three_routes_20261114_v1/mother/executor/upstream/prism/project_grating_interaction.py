"""Project-local reflective grating direction kernel for Optiland 0.6.x.

Optiland still owns surface intersection, local/global coordinate transforms,
aperture clipping, propagation and surface recording. This subclass replaces
only the installed DiffractiveInteractionModel direction solve, whose reflective
m=0 control failed the ordinary-mirror benchmark in this environment.
"""
from __future__ import annotations

import numpy as np
from optiland.interactions.diffractive_model import DiffractiveInteractionModel


class ProjectReflectiveGratingInteraction(DiffractiveInteractionModel):
    """Vector-conservation interaction for an ideal reflective plane grating.

    Sign convention: Optiland's PlaneGrating.grating_vector points opposite to
    the physical periodicity vector for groove angle 90 deg. Therefore the
    project model applies ``-m * wavelength / period * grating_vector``.
    Wavelength and period are both in micrometers. The physical outgoing normal
    root is selected opposite to the incoming half-space.
    """
    model_id = "STACK_simu_project_reflective_grating_v1"

    def interact_real_rays(self, rays):
        nx, ny, nz = self.geometry.surface_normal(rays)
        gx, gy, gz = self.geometry.grating_vector(rays)
        n = np.stack([np.asarray(nx, dtype=float), np.asarray(ny, dtype=float), np.asarray(nz, dtype=float)], axis=-1)
        g = np.stack([np.asarray(gx, dtype=float), np.asarray(gy, dtype=float), np.asarray(gz, dtype=float)], axis=-1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        g = g - np.sum(g*n, axis=-1, keepdims=True)*n
        g /= np.linalg.norm(g, axis=-1, keepdims=True)
        s = np.stack([np.asarray(rays.L,dtype=float), np.asarray(rays.M,dtype=float), np.asarray(rays.N,dtype=float)],axis=-1)
        s /= np.linalg.norm(s,axis=-1,keepdims=True)
        inc_n = np.sum(s*n,axis=-1)
        n1 = np.asarray(self.material_pre.n(rays.w),dtype=float)
        n2 = np.asarray(self.material_pre.n(rays.w),dtype=float)  # reflective order remains in the incident medium
        period_um = float(np.asarray(self.geometry.grating_period,dtype=float))
        order = float(np.asarray(self.geometry.grating_order,dtype=float))
        wavelength_um = np.asarray(rays.w,dtype=float)
        tangent = (n1/n2)[...,None]*(s-inc_n[...,None]*n) - (order*wavelength_um/period_um)[...,None]*g
        q = 1.0-np.sum(tangent*tangent,axis=-1)
        if np.any(q < -1e-12):
            bad=np.where(q < -1e-12)[0][:8].tolist()
            raise ValueError(f"Non-propagating reflective order at ray indices {bad}; q_min={float(np.min(q))}")
        root=np.sqrt(np.maximum(q,0.0))
        out=tangent + (-np.sign(inc_n)*root)[...,None]*n
        if not np.all(np.isfinite(out)):
            raise ValueError("Non-finite direction in project reflective grating interaction")
        rays.L=out[:,0]; rays.M=out[:,1]; rays.N=out[:,2]
        return self._apply_coating_and_bsdf(rays,nx,ny,nz)

    def interact_paraxial_rays(self, rays):
        raise NotImplementedError("This project extension is validated for RealRays only")

    def to_dict(self):
        data=super().to_dict()
        data.update({"model_id":self.model_id,"direction_law":"n_out*k_t = n_in*k_in,t - m*lambda/d*g; reflected normal root","period_unit":"um","wavelength_unit":"um"})
        return data
