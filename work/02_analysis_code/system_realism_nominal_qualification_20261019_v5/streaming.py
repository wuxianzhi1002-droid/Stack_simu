"""Memory-bounded storage of exactly the frozen paths and continuous Gram sums.

No precision, quadrature, aperture, return count or NUFFT tolerance is reduced.
"""


def install(b):
    xp = b.xp
    original_gram = b.eq.gram_many
    disk = original_gram.__globals__['disk']
    transform = original_gram.__globals__['finufft']

    def path_iterator(c, returns):
        fi = xp.fft.fft2(c.incident)
        down = c.boundary_apply(fi, 'td')
        first = xp.fft.ifft2(c.boundary_apply(fi, 'r0'))
        del fi
        yield first
        del first
        for j in range(returns):
            up = xp.fft.fft2(c.wafer(down))
            down = c.boundary_apply(up, 'rb')
            outgoing = xp.fft.ifft2(c.boundary_apply(up, 'tu'))
            del up
            yield outgoing
            del outgoing

    class LazyPaths:
        def __init__(self, cavity, returns):
            self.cavity, self.returns = cavity, returns
        def __len__(self):
            return self.returns + 1
        def __iter__(self):
            return path_iterator(self.cavity, self.returns)

    def paths(c, returns=12):
        return LazyPaths(c, returns)

    def gram(c, fields, na, pupil_radial=128, pupil_azimuthal=512,
             roi_radial=12, roi_azimuthal=48, roi_diameter_m=200e-6,
             roi_centers_m=((0., 0.),), focus_depth_m=0.):
        centers = xp.asarray(roi_centers_m, dtype=xp.float64)
        if centers.ndim != 2 or centers.shape[1] != 2 or not len(centers):
            raise ValueError('Expected ROI centers')
        number = len(fields) + 1
        ax, ay = c.kcentral
        phase = xp.exp(-1j * (ax * c.x + ay * c.y))
        qx, qy, qw = disk(c.k * na, pupil_radial, pupil_azimuthal)
        scale = c.side
        source_x = xp.ascontiguousarray(c.x.ravel() / scale)
        source_y = xp.ascontiguousarray(c.y.ravel() / scale)
        sx, sy = xp.ascontiguousarray(qx * scale), xp.ascontiguousarray(qy * scale)
        kx, ky = qx + ax, qy + ay
        kz_squared = (c.k * c.nr) ** 2 - kx ** 2 - ky ** 2
        air_kz_squared = c.k ** 2 - kx ** 2 - ky ** 2
        if bool(xp.min(kz_squared) <= 0) or bool(xp.min(air_kz_squared) <= 0):
            raise ValueError('Receiver requires propagating components')
        kz = xp.sqrt(kz_squared)
        defocus = xp.exp(-1j * (xp.sqrt(air_kz_squared) - c.k) * focus_depth_m)
        x, y, weight = disk(roi_diameter_m / 2, roi_radial, roi_azimuthal)
        points = len(x)
        x = xp.ascontiguousarray((x[None, :] + centers[:, 0, None]).ravel() / scale)
        y = xp.ascontiguousarray((y[None, :] + centers[:, 1, None]).ravel() / scale)
        e = xp.empty((number, 2, len(centers), points), dtype=xp.complex128)
        u = xp.empty_like(e)
        from itertools import chain
        for j, field in enumerate(chain(iter(fields), (c.incident,))):
            coeff = xp.ascontiguousarray((field * phase[None]).reshape(2, -1))
            spectra = transform.nufft2d3(source_x, source_y, coeff, sx, sy,
                                         isign=-1, eps=1e-12, nthreads=2).reshape(2, -1) * c.dx ** 2
            del coeff, field
            spectra *= defocus
            ez = (kx * spectra[0] + ky * spectra[1]) / kz
            dual = xp.stack(((kz * spectra[0] + kx * ez) / c.k,
                             (kz * spectra[1] + ky * ez) / c.k))
            coefficients = xp.concatenate((spectra, dual), axis=0)
            coefficients *= qw[None] / (2 * xp.pi) ** 2
            image = transform.nufft2d3(sx, sy, xp.ascontiguousarray(coefficients), x, y,
                                      isign=1, eps=1e-12, nthreads=2).reshape(4, len(centers), points)
            e[j], u[j] = image[:2], image[2:]
            del spectra, ez, dual, coefficients, image
            b.synchronize()
        cross = xp.einsum('icrq,jcrq,q->rij', e, u.conj(), weight)
        flux = (cross + cross.conj().transpose(0, 2, 1)) / 2
        ref = flux[:, -1, -1].real
        if not bool(xp.all(xp.isfinite(ref))) or bool(xp.any(ref <= 0)):
            raise ValueError('Nonpositive incident ROI flux')
        return flux[:, :-1, :-1] / ref[:, None, None]

    # Small, non-production semantic control against the frozen storage-heavy implementation.
    c = b.eq.Cavity(400., n=128, side_m=1.6e-3, beta_deg=(.0013, -.0009),
                    theta_deg=(.1, 0.), parameters_nm=b.eq.parameters(b.p),
                    beam_diameter_m=1e-3, beam_profile='hard')
    old_paths = c.paths(returns=12)
    new_paths = xp.stack(list(paths(c, returns=12)))
    path_error = float(xp.max(xp.abs(old_paths - new_paths))) / max(1., float(xp.max(xp.abs(old_paths))))
    options = dict(na=.0125, pupil_radial=16, pupil_azimuthal=64,
                   roi_radial=6, roi_azimuthal=24, roi_centers_m=[(0., 0.), (.00025, 0.)])
    reference = original_gram(c, old_paths, **options)
    tested = gram(c, paths(c, returns=12), **options)
    gram_error = float(xp.max(xp.abs(reference - tested))) / max(1., float(xp.max(xp.abs(reference))))
    b.streaming_closure = dict(paths_relative=path_error, gram_relative=gram_error)
    assert max(b.streaming_closure.values()) <= 1e-9, b.streaming_closure
    del c, old_paths, new_paths, reference, tested
    xp.get_default_memory_pool().free_all_blocks()
    b.eq.Cavity.paths = paths
    b.eq.gram_many = gram
