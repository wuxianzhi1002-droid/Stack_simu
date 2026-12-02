"""Resident raw linear detector adapter, no reference division inside apply()."""


class RawDetector:
    def __init__(self, backend):
        self.b = backend
        self.xp = backend.xp

    def apply(self, power):
        b, xp = self.b, self.xp
        power = xp.asarray(power)
        if power.dtype != xp.float64 or power.shape[-1] != len(b.internal):
            raise ValueError('Raw detector requires float64 on the exact dense internal axis')
        if not bool(xp.all(xp.isfinite(power))) or bool(xp.any(power < 0)):
            raise ValueError('Invalid raw input power')
        filtered = b.filter(power*b.weight, sigma=b.model.ils_sigma_nm/b.model.internal_step_nm,
                            axis=-1, mode='nearest', truncate=b.model.ils_truncate_sigma)
        result = filtered[..., b.left]+b.alpha*(filtered[..., b.left+1]-filtered[..., b.left])
        if not bool(xp.all(xp.isfinite(result))):
            raise ValueError('Nonfinite raw detector output')
        return result

    def ratio(self, sample, reference):
        if sample.shape != reference.shape:
            raise ValueError('Raw sample/reference axes must agree exactly')
        s, r = self.apply(sample), self.apply(reference)
        if bool(self.xp.any(r <= 0)):
            raise ValueError('Nonpositive total detector reference')
        return self.b.model.exposure_ratio*s/r
