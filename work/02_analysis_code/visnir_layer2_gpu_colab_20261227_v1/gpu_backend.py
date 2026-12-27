import sys
sys.dont_write_bytecode = True

from inputs import DATA, STAGE, load_contract, np
from compat import response_class, stage


def spatial_matrix(contract):
    mapping = contract["roi_to_core_map"]
    matrix = contract["spatial_10x5x5"][:, mapping][:, :, mapping]
    row_sum = matrix.sum(axis=-1)
    if not (np.isfinite(matrix).all() and (matrix >= 0).all() and (row_sum <= 1).all()):
        raise ValueError("The spatial matrix must be a passive emitter-to-receiver power matrix")
    if not ((np.diagonal(matrix, axis1=1, axis2=2) < 1).any() and
            np.count_nonzero(matrix) > 5 * len(matrix)):
        raise ValueError("Spatial calibration must include loss and cross-core coefficients")
    return matrix


def spatial_power(matrix, power):
    """Map emitter powers to detector powers at each wavelength, with full diagonal loss."""
    collected = np.einsum("kij,ik...->jk...", matrix, power)
    lost = np.einsum("ki,ik...->k...", 1 - matrix.sum(axis=-1), power)
    np.testing.assert_allclose(collected.sum(axis=0) + lost, power.sum(axis=0), rtol=2e-15, atol=1e-20)
    return collected


class Backend:
    def __init__(self, backend, route, cal, *, real=True):
        self.name = backend
        if backend == "numpy":
            from scipy.special import j1
            self.xp = np
        elif backend == "cupy":
            import cupy
            from cupyx.scipy.special import j1
            self.xp = cupy
            cupy.cuda.Device().use()
        else:
            raise ValueError(backend)
        self.j1 = j1
        self.route = route
        self.contract = load_contract()
        self.ref = response_class()(route, cal, self.contract, real=real)
        self.cal = np.array(cal, dtype=np.float64, copy=True)
        self.centers = self.ref.centers
        self.waves = self.ref.w
        self.nominal_cpu = self.ref.nominal
        self.nominal = self.upload(self.nominal_cpu)
        self.lam, self.q, self.r0, self.tt = (self.xp.asarray(a) for a in (
            self.ref.lam, self.ref.model.q, self.ref.model.r0, self.ref.model.tt))
        self.centers_nm = self.xp.asarray(self.ref.model.centers)
        self.ref_phase = self.xp.asarray(4 * np.pi / self.ref.lam)
        n = self.ref.model.n[1:]
        c = np.sqrt(1 - (self.ref.model.transverse / n)**2 + 0j)
        c = np.where((n*c).imag < -1e-14, -c, c)
        self.admittance = self.xp.asarray(n/c)
        self.layer_phase = self.xp.asarray(2*np.pi*n[1:-1]*c[1:-1]/self.ref.lam)
        self.spatial = spatial_matrix(self.contract) if route == "4b" and real else None
        self.matrix = self.xp.asarray(self.spatial) if self.spatial is not None else None
        self.cross_cal = self.xp.asarray(self.cal)
        self.lsf = self.xp.asarray(self.contract["lsf_density_5x10x401"]) if route == "4b" else None
        self.h = self.ref.harmonics
        self.last_chunks = []
        self.max_logical_batch = 0
        self.call_count = 0

    def to_cpu(self, value):
        return self.xp.asnumpy(value) if self.name == "cupy" else np.asarray(value)

    def synchronize(self):
        if self.name == "cupy":
            self.xp.cuda.get_current_stream().synchronize()

    def upload(self, terms):
        return [(j, sl, self.xp.asarray(re), self.xp.asarray(im), self.xp.asarray(transfer))
                for j, sl, re, im, transfer in terms]

    def optical_operator(self, mode="off", **perturbation):
        if mode == "off":
            return self.upload(self.ref.operator(**perturbation)) if perturbation else self.nominal
        if mode == "legacy_additive":
            return self.upload(self.ref.operator(mix="spatial", **perturbation))
        if mode != "calibrated" or self.matrix is None or perturbation:
            raise ValueError((mode, self.route, perturbation))
        result = []
        for j, sl, re, im, _ in self.nominal:
            response = self.xp.asarray(self.ref.blocks[j][2])
            # Cross-calibration is emitter referenced before the spatial matrix.
            transfer = self.matrix[j] * (self.cross_cal[:, j] / response)[:, None] / self.cross_cal[:, j][None, :]
            result.append((j, sl, re, im, transfer))
        return result

    def _cavity(self, p):
        xp = self.xp
        adm = self.admittance
        a = xp.ones((len(p), len(self.lam)), dtype=xp.complex128)
        b = xp.zeros_like(a)
        cc, d = b.copy(), a.copy()
        for j in range(1, 5):
            delta = self.layer_phase[j-1] * p[:, j+2, None]
            co, si = xp.cos(delta), -1j*xp.sin(delta)
            a, b, cc, d = (a*co+b*si*adm[j], a*si/adm[j]+b*co,
                           cc*co+d*si*adm[j], cc*si/adm[j]+d*co)
        lhs = adm[0]*a+adm[0]*adm[-1]*b
        rhs = cc+adm[-1]*d
        reflection = (lhs-rhs)/(lhs+rhs)
        slope = xp.tan(xp.deg2rad(p[:, 1:3]))
        local = 1000*p[:, :1] + slope @ self.centers_nm.T
        rad = self.ref.model.radius_nm * xp.linalg.norm(slope, axis=1)
        phase = xp.exp(1j * local[:, :, None] * self.q)
        phase_j = phase.copy()
        optical = xp.broadcast_to(self.r0, phase.shape).copy()
        for j in range(1, 13):
            z = j * self.q * rad[:, None]
            safe = xp.abs(z) > 1e-14
            avg = xp.where(safe, 2*self.j1(z)/xp.where(safe, z, 1), 1)
            path = self.tt * reflection * (-self.r0 * reflection)**(j-1)
            optical += (path*avg)[:, None, :] * phase_j
            phase_j *= phase
        return optical

    def _forward(self, p, terms):
        xp = self.xp
        z = self._cavity(p)
        reference = xp.exp(-1j * 1000*p[:, 7, None] * self.ref_phase)
        fields = xp.empty((len(p), 5, self.h+1, len(self.lam)), dtype=xp.complex128)
        fields[:, :, 0] = reference[:, None, :]
        for j in range(1, self.h+1):
            fields[:, :, j] = fields[:, :, j-1] * z
        out = xp.zeros((len(p), 5, len(self.waves)), dtype=xp.complex128)
        for j, sl, re, im, transfer in terms:
            f = fields[:, :, :, sl]
            signal = xp.einsum("brhq,rhq->br", f.real, re) + xp.einsum("brhq,rhq->br", f.imag, im)
            out[:, :, j] += signal @ transfer
        return out

    def predict(self, parameters, terms=None, *, single_batch=False):
        xp = self.xp
        p = xp.asarray(parameters, dtype=xp.float64)
        if p.ndim != 2 or p.shape[1] != 8 or not len(p):
            raise ValueError("Expected a nonempty (candidate, 8) array")
        terms = self.nominal if terms is None else terms
        self.call_count += 1
        self.max_logical_batch = max(self.max_logical_batch, len(p))
        # Estimate working set including einsum temporaries, TMM and field recurrence.
        per_candidate = 16 * len(self.lam) * (5*(self.h+1)*3 + 48)
        if self.name == "cupy":
            free, _ = xp.cuda.runtime.memGetInfo()
            free += xp.get_default_memory_pool().free_bytes()
            working_bytes = int(free * .55)
        else:
            working_bytes = 384 * 1024**2
        count = min(len(p), max(1, working_bytes // per_candidate))
        if single_batch and count < len(p):
            if self.name == "cupy":
                raise MemoryError("Insufficient GPU memory for one B17 Jacobian")
            count = len(p)
        chunks = []
        values = []
        offset = 0
        while offset < len(p):
            chunk = p[offset:offset+count]
            if self.name == "cupy":
                try:
                    output = self._forward(chunk, terms)
                except xp.cuda.memory.OutOfMemoryError:
                    if single_batch or count == 1:
                        raise
                    count = max(1, count//2)
                    xp.get_default_memory_pool().free_all_blocks()
                    continue
            else:
                output = self._forward(chunk, terms)
            values.append(output)
            chunks.append(len(chunk))
            offset += len(chunk)
        self.last_chunks = chunks
        return values[0] if len(values) == 1 else xp.concatenate(values, axis=0)
