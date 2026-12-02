"""Paraxial coherent receiver relay used only by TASK_RECEIVER_ROI_INTEGRATION_20261027_01.

The module maps a complex vector field through a finite coherent pupil and a nominal
4f reflective relay. It is not a Zemax model and does not include measured OAP coatings,
finite mechanical clearances, plate wedge geometry, or ghost paths. Array backend is explicit.
"""
import math

DEFAULTS = {"f2_m": 0.2032, "f3_m": 0.0508, "pupil_diameter_m": 0.00508,
            "image_side_na": 0.05, "fiber_diameter_m": 50e-6,
            "chief_direction_cosines_xy": (0.0017453283659741839, 0.0),
            "al_n_complex": (0.7, 7.0), "incidence_deg": 45.0}


def rotation(xp, angle_rad):
    c, s = xp.cos(angle_rad), xp.sin(angle_rad)
    return xp.stack((xp.stack((c, -s)), xp.stack((s, c)))).astype(xp.float64, copy=False)


def angular_frequency_grids(xp, npx, dx_m, wavelength_nm, chief_direction_cosines_xy):
    """Return demodulated relative q-grid and absolute kx/ky in cycles/m."""
    f = xp.fft.fftfreq(int(npx), d=float(dx_m))
    qx, qy = xp.meshgrid(f, f)
    wavelength_m = float(wavelength_nm) * 1e-9
    ux, uy = chief_direction_cosines_xy
    return qx, qy, qx + float(ux) / wavelength_m, qy + float(uy) / wavelength_m


def fresnel_amplitudes(xp, n1, n2, theta_i_rad):
    """Complex field amplitudes in local p,s axes for an isotropic interface."""
    ci = xp.cos(theta_i_rad)
    st = xp.sin(theta_i_rad)
    ct = xp.sqrt(1.0 - (n1 * st / n2) ** 2 + 0j)
    # Select the forward-decaying branch for absorbing media.
    ct = xp.where(ct.imag < 0, -ct, ct)
    rs = (n1 * ci - n2 * ct) / (n1 * ci + n2 * ct)
    rp = (n2 * ci - n1 * ct) / (n2 * ci + n1 * ct)
    ts = 2.0 * n1 * ci / (n1 * ci + n2 * ct)
    tp = 2.0 * n1 * ci / (n2 * ci + n1 * ct)
    return rs, rp, ts, tp


def al_two_mirror_jones(xp, wavelength_nm, settings=None):
    """Two co-planar 45-degree OAP reflection factors; fixed nominal Al n."""
    a = {**DEFAULTS, **(settings or {})}
    n_al = complex(*a["al_n_complex"])
    rs, rp, _, _ = fresnel_amplitudes(xp, 1.0, n_al, math.radians(a["incidence_deg"]))
    # Coordinates are (p-like x, s-like y); two reflections, no geometric frame roll.
    zero = xp.zeros_like(rp, dtype=xp.complex128)
    return xp.stack((xp.stack((rp * rp, zero)), xp.stack((zero, rs * rs)))).astype(xp.complex128, copy=False)


def silica_index_c79(xp, wavelength_nm):
    u = (xp.asarray(wavelength_nm, dtype=xp.float64) / 1000.0) ** 2
    return xp.sqrt(1.0 + sum(b * u / (u - c) for b, c in
        ((0.683740494, 0.004603528690), (0.420323613, 0.01339688560),
         (0.585027480, 64.49327320))))


def splitter_jones(xp, wavelength_nm, kind="B0", branch=0, settings=None):
    """Return a channel Jones matrix in a local branch basis and its power vector.

    B0 is a lossless equal-five-way control. B1 is a nominal cascade of four
    uncoated fused-silica interfaces. Rear-surface ghosts and wedge geometry are
    deliberately excluded; B1 is not a supplier-qualified splitter model.
    """
    if kind == "B0":
        mat = xp.eye(2, dtype=xp.complex128) / math.sqrt(5.0)
        return mat, xp.asarray([0.2, 0.2], dtype=xp.float64)
    if kind != "B1" or branch not in range(5):
        raise ValueError("Expected B0 or B1 with branch index 0..4")
    a = {**DEFAULTS, **(settings or {})}
    theta = math.radians(a["incidence_deg"])
    n = silica_index_c79(xp, wavelength_nm)
    rs, rp, ts12, tp12 = fresnel_amplitudes(xp, 1.0, n, theta)
    theta_t = xp.arcsin(xp.sin(theta) / n)
    _, _, ts21, tp21 = fresnel_amplitudes(xp, n, 1.0, theta_t)
    # Primary transmitted field through each bare plate: both interfaces included.
    # Rear-surface ghosts and plate propagation phase remain excluded.
    tplate_s, tplate_p = ts12 * ts21, tp12 * tp21
    if branch < 4:
        amp_s = rs * tplate_s ** branch
        amp_p = rp * tplate_p ** branch
    else:
        amp_s = tplate_s ** 4
        amp_p = tplate_p ** 4
    azimuth = math.radians((0.0, 45.0, 90.0, 135.0)[min(branch, 3)])
    rot = rotation(xp, azimuth)
    local = xp.diag(xp.stack((amp_p, amp_s)).astype(xp.complex128, copy=False))
    mat = rot @ local @ rot.T
    powers = xp.stack((xp.abs(amp_p) ** 2, xp.abs(amp_s) ** 2)).astype(xp.float64, copy=False)
    return mat, powers


def _spectral_flux(xp, ex_f, ey_f, fx, fy, wavelength_nm, convention="physical", n_phase=1.0):
    """Compute physical E×H flux or the frozen receiver dual-field convention.

    The latter is diagnostic-only for the P1 compatibility comparison; it is the
    exact legacy spectral Ez/dual construction from continuous_receiver.py.
    """
    k0 = 2.0 * xp.pi / (float(wavelength_nm) * 1e-9)
    kx, ky = 2.0 * xp.pi * fx, 2.0 * xp.pi * fy
    if convention == "physical":
        kz2 = (k0 * float(n_phase)) ** 2 - kx * kx - ky * ky
        kz = xp.sqrt(xp.maximum(kz2, 0.0))
        safe = xp.where(kz > 0, kz, 1.0)
        ez_f = -(kx * ex_f + ky * ey_f) / safe
        hx_f = (ky * ez_f - kz * ey_f) / k0
        hy_f = (kz * ex_f - kx * ez_f) / k0
        ex = xp.fft.ifft2(ex_f)
        ey = xp.fft.ifft2(ey_f)
        hx = xp.fft.ifft2(hx_f)
        hy = xp.fft.ifft2(hy_f)
        return xp.real(ex * xp.conj(hy) - ey * xp.conj(hx))
    if convention == "legacy_dual":
        kz2 = (k0 * float(n_phase)) ** 2 - kx * kx - ky * ky
        kz = xp.sqrt(xp.maximum(kz2, 0.0))
        safe = xp.where(kz > 0, kz, 1.0)
        ez_f = (kx * ex_f + ky * ey_f) / safe
        dual_x_f = (kz * ex_f + kx * ez_f) / k0
        dual_y_f = (kz * ey_f + ky * ez_f) / k0
        ex = xp.fft.ifft2(ex_f)
        ey = xp.fft.ifft2(ey_f)
        dual_x = xp.fft.ifft2(dual_x_f)
        dual_y = xp.fft.ifft2(dual_y_f)
        return xp.real(ex * xp.conj(dual_x) + ey * xp.conj(dual_y))
    raise ValueError(f"Unknown spectral flux convention: {convention}")


def receiver_power_polar(xp, transform, disk, cavity, field_xy, wavelength_nm,
                         roi_centers_object_m, *, settings=None, spatial=None,
                         channel_jones=None, pupil_diameter_m=None,
                         fiber_diameter_m=None, image_offset_xy_m=(0.0, 0.0),
                         defocus_image_m=0.0, n_phase=None):
    """Independent type-3 NUFFT receiver with continuous polar pupil/ROI quadrature."""
    a = {**DEFAULTS, **(settings or {})}
    p = dict(spatial or {})
    def cget(key): return getattr(cavity, key) if hasattr(cavity, key) else cavity[key]
    for key in ('x','y','side','dx','k','nr'):
        try: cget(key)
        except (AttributeError, KeyError): raise TypeError('cavity context missing '+key)
    if field_xy.dtype != xp.complex128 or field_xy.ndim != 3 or field_xy.shape[0] != 2:
        raise ValueError('Expected complex128 vector field shaped (2,N,N)')
    if not bool(xp.all(xp.isfinite(field_xy))):
        raise ValueError('Nonfinite receiver input field')
    centers = xp.asarray(roi_centers_object_m, dtype=xp.float64)
    if centers.ndim != 2 or centers.shape[1] != 2 or len(centers) == 0:
        raise ValueError('Expected nonempty ROI centers')
    f2, f3 = float(a['f2_m']), float(a['f3_m'])
    mag = -f3 / f2
    if abs(mag) <= 0 or not math.isfinite(mag):
        raise ValueError('Invalid 4f magnification')
    pupil_d = float(a['pupil_diameter_m'] if pupil_diameter_m is None else pupil_diameter_m)
    fiber_d = float(a.get('fiber_diameter_m', a.get('fiber_core_diameter_m', 50e-6)) if fiber_diameter_m is None else fiber_diameter_m)
    image_na = float(a['image_side_na'])
    na = min(pupil_d / (2.0 * f2), abs(mag) * image_na)
    radial = int(p.get('pupil_radial', 128)); azimuthal = int(p.get('pupil_azimuthal', 512))
    roi_radial = int(p.get('roi_radial', 24)); roi_azimuthal = int(p.get('roi_azimuthal', 96))
    if min(radial, azimuthal, roi_radial, roi_azimuthal) < 1 or na <= 0:
        raise ValueError('Invalid polar quadrature or pupil NA')
    k0 = 2.0 * xp.pi / (float(wavelength_nm) * 1e-9)
    if abs(float(cget('k')) - float(k0)) > 1e-10 * float(k0):
        raise ValueError('Cavity and requested wavelength disagree')
    nr = float(cget('nr') if n_phase is None else n_phase)
    dirs = a.get('chief_direction_cosines_xy', a.get('receiver_chief_direction_cosines_xy'))
    if dirs is None or len(dirs) != 2:
        raise ValueError('Receiver chief direction is missing')
    ax, ay = float(k0) * float(dirs[0]), float(k0) * float(dirs[1])
    qx0, qy0, qw0 = disk(float(cget('k')) * na, radial, azimuthal)
    qx, qy, qw = (xp.asarray(q, dtype=xp.float64) for q in (qx0, qy0, qw0))
    kx, ky = qx + ax, qy + ay
    kz2 = (float(cget('k')) * nr) ** 2 - kx * kx - ky * ky
    air2 = float(cget('k')) ** 2 - kx * kx - ky * ky
    if bool(xp.min(kz2) <= 0) or bool(xp.min(air2) <= 0):
        raise ValueError('Receiver quadrature includes nonpropagating components')
    kz = xp.sqrt(kz2)
    image_scale = f2 / f3
    kxi, kyi = qx * image_scale, qy * image_scale
    image_kz = xp.sqrt(xp.maximum(float(k0) ** 2 - kxi ** 2 - kyi ** 2, 0.0))
    defocus = xp.exp(-1j * (image_kz - float(k0)) * float(defocus_image_m))
    ux, uy = cget('x'), cget('y')
    phase = xp.exp(-1j * (ax * ux + ay * uy))
    scale = float(cget('side'))
    sx = xp.ascontiguousarray(qx * scale); sy = xp.ascontiguousarray(qy * scale)
    srcx = xp.ascontiguousarray(ux.ravel() / scale); srcy = xp.ascontiguousarray(uy.ravel() / scale)
    coeff = xp.ascontiguousarray((field_xy * phase[None]).reshape(2, -1))
    spec = transform.nufft2d3(srcx, srcy, coeff, sx, sy, isign=-1, eps=1e-12, nthreads=2).reshape(2, -1) * float(cget('dx')) ** 2
    del coeff
    spec *= defocus[None]
    if channel_jones is None:
        mats = xp.broadcast_to(xp.eye(2, dtype=xp.complex128), (len(centers), 2, 2))
    else:
        mats = xp.asarray(channel_jones, dtype=xp.complex128)
        if mats.shape == (2, 2): mats = xp.broadcast_to(mats, (len(centers), 2, 2))
        if mats.shape != (len(centers), 2, 2) or not bool(xp.all(xp.isfinite(mats))):
            raise ValueError('Expected one finite 2x2 Jones matrix per ROI')
    e_spec = xp.einsum('rab,bq->raq', mats, spec)
    ez = (kx[None] * e_spec[:, 0] + ky[None] * e_spec[:, 1]) / kz[None]
    dual = xp.stack(((kz[None] * e_spec[:, 0] + kx[None] * ez) / float(k0),
                     (kz[None] * e_spec[:, 1] + ky[None] * ez) / float(k0)), axis=1)
    coefficients = xp.concatenate((e_spec, dual), axis=1)
    coefficients *= qw[None, None] / (2.0 * xp.pi) ** 2
    x0, y0, wr0 = disk(fiber_d / (2.0 * abs(mag)), roi_radial, roi_azimuthal)
    xr, yr, wr = (xp.asarray(q, dtype=xp.float64) for q in (x0, y0, wr0))
    offsets = xp.asarray(image_offset_xy_m, dtype=xp.float64)
    if offsets.shape != (2,): raise ValueError('Expected two image-side offsets')
    mapped = centers + offsets[None] / mag
    tx = xp.ascontiguousarray((xr[None] + mapped[:, 0, None]).ravel() / scale)
    ty = xp.ascontiguousarray((yr[None] + mapped[:, 1, None]).ravel() / scale)
    points = len(xr)
    image = transform.nufft2d3(sx, sy, xp.ascontiguousarray(coefficients.reshape(-1, len(qx))), tx, ty,
                               isign=1, eps=1e-12, nthreads=2).reshape(len(centers), 4, len(centers), points)
    idx = xp.arange(len(centers))
    channel_image = image[idx, :, idx, :]
    ev, dualv = channel_image[:, :2], channel_image[:, 2:]
    flux = xp.real(xp.sum(ev * dualv.conj(), axis=1))
    power = xp.sum(flux * wr[None], axis=1).astype(xp.float64, copy=False)
    if not bool(xp.all(xp.isfinite(power))) or bool(xp.any(power < -1e-12)):
        raise ValueError('Polar receiver returned invalid ROI power')
    return xp.maximum(power, 0.0)


def receiver_power(xp, field_xy, wavelength_nm, dx_m, roi_centers_object_m,
                   *, pupil_diameter_m=None, fiber_diameter_m=None,
                   image_offset_xy_m=(0.0, 0.0), defocus_image_m=0.0,
                   channel_jones=None, settings=None, return_maps=False, flux_convention="physical", n_phase=1.0):
    """Propagate a coherent Ex/Ey field through pupil/relay and integrate fiber cores.

    `field_xy` must be the coherent sum of all sample paths for ONE source mode and
    polarization. Distinct modes/polarizations are summed as powers by the caller.
    Sampling maps x_img=m*x_object; image pixel-area and field-amplitude Jacobians
    cancel in the integrated power. Chief direction is removed before pupil filtering.
    """
    a = {**DEFAULTS, **(settings or {})}
    f2, f3 = float(a["f2_m"]), float(a["f3_m"])
    d_pupil = float(a["pupil_diameter_m"] if pupil_diameter_m is None else pupil_diameter_m)
    d_fiber = float(a["fiber_diameter_m"] if fiber_diameter_m is None else fiber_diameter_m)
    m = -f3 / f2
    if field_xy.dtype != xp.complex128 or field_xy.ndim != 3 or field_xy.shape[0] != 2 or field_xy.shape[1] != field_xy.shape[2]:
        raise ValueError("Expected complex128 vector field shaped (2,N,N)")
    if not bool(xp.all(xp.isfinite(field_xy))) or wavelength_nm <= 0 or dx_m <= 0:
        raise ValueError("Nonfinite field or invalid wavelength/sampling")
    npx = int(field_xy.shape[-1])
    x = (xp.arange(npx, dtype=xp.float64) - npx // 2) * float(dx_m)
    xx, yy = xp.meshgrid(x, x)
    ux, uy = a["chief_direction_cosines_xy"]
    k0 = 2.0 * xp.pi / (float(wavelength_nm) * 1e-9)
    carrier = xp.exp(-1j * k0 * (float(ux) * xx + float(uy) * yy))
    qx, qy, kx_abs, ky_abs = angular_frequency_grids(
        xp, npx, dx_m, wavelength_nm, (ux, uy))
    pupil_na = min(d_pupil / (2.0 * f2), abs(m) * float(a["image_side_na"]))
    cutoff = pupil_na / (float(wavelength_nm) * 1e-9)
    mask = (qx * qx + qy * qy) <= cutoff * cutoff
    demod = field_xy * carrier[None]
    source_f = xp.fft.fft2(demod, axes=(-2, -1))
    # FFT bins are already relative to the receiver axis after carrier demodulation.
    input_flux_map = _spectral_flux(xp, source_f[0], source_f[1], kx_abs, ky_abs, wavelength_nm, flux_convention, n_phase)
    p_in = xp.sum(input_flux_map).real * float(dx_m) ** 2
    if not bool(xp.isfinite(p_in)) or float(p_in) <= 0:
        raise ValueError("Input forward power is nonpositive/nonfinite")
    pupil_f = source_f * mask[None]
    # Image-side defocus is represented by the angular-spectrum phase after M3.
    image_scale = f2 / f3
    kx_img, ky_img = 2.0 * xp.pi * qx * image_scale, 2.0 * xp.pi * qy * image_scale
    kz_img = xp.sqrt(xp.maximum(k0 * k0 - kx_img * kx_img - ky_img * ky_img, 0.0))
    pupil_f *= xp.exp(-1j * (kz_img - k0) * float(defocus_image_m))[None]
    p_pupil_map = _spectral_flux(xp, pupil_f[0], pupil_f[1], kx_abs, ky_abs, wavelength_nm, flux_convention, n_phase)
    p_pupil = xp.sum(p_pupil_map).real * float(dx_m) ** 2
    if channel_jones is None:
        channel_jones = xp.broadcast_to(al_two_mirror_jones(xp, wavelength_nm, a), (5, 2, 2))
    else:
        channel_jones = xp.asarray(channel_jones, dtype=xp.complex128)
        if channel_jones.shape == (2, 2): channel_jones = xp.broadcast_to(channel_jones, (5, 2, 2))
    centers = xp.asarray(roi_centers_object_m, dtype=xp.float64)
    if centers.shape != (5, 2): raise ValueError("Expected five ordered ROI centers")
    xo, yo = m * xx, m * yy
    image_dx = abs(m) * float(dx_m)
    power = xp.empty(5, dtype=xp.float64)
    maps = []
    common_jones = bool(xp.all(channel_jones == channel_jones[0]))
    if common_jones:
        out_f = xp.einsum("ab,bxy->axy", channel_jones[0], pupil_f)
        common_flux = _spectral_flux(xp, out_f[0], out_f[1], kx_abs, ky_abs, wavelength_nm, flux_convention, n_phase)
    for j in range(5):
        if common_jones:
            flux = common_flux
        else:
            out_f = xp.einsum("ab,bxy->axy", channel_jones[j], pupil_f)
            flux = _spectral_flux(xp, out_f[0], out_f[1], kx_abs, ky_abs, wavelength_nm, flux_convention, n_phase)
        # Flux is per object-grid area after the 4f map; the two magnification
        # Jacobians (field 1/|m| and image area |m|^2) cancel in this integral.
        center_img = m * centers[j] + xp.asarray(image_offset_xy_m, dtype=xp.float64)
        roi = ((xo - center_img[0]) ** 2 + (yo - center_img[1]) ** 2) <= (d_fiber / 2.0) ** 2
        value = xp.sum(xp.where(roi, flux, 0.0)).real * float(dx_m) ** 2
        if not bool(xp.isfinite(value)) or float(value) < -1e-12 * float(p_in):
            raise ValueError("Fiber aperture has invalid Poynting flux")
        power[j] = max(float(value), 0.0)
        if return_maps: maps.append(flux)
    out = {"roi_power": power, "input_power": p_in, "pupil_power": p_pupil,
           "pupil_fraction": p_pupil / p_in, "image_dx_m": image_dx,
           "effective_pupil_na_object": pupil_na, "magnification": m}
    if return_maps: out["flux_maps"] = xp.stack(maps)
    return out



def channel_jones_are_common(xp, mats):
    """True only when all five channel Jones matrices are exactly equal."""
    return bool(xp.all(mats == mats[0:1]))


def receiver_path_gram_polar(xp, transform, disk, cavity, path_fields, wavelength_nm,
                              roi_centers_object_m, *, settings=None, spatial=None,
                              channel_jones=None, pupil_diameter_m=None,
                              fiber_diameter_m=None, image_offset_xy_m=(0.0, 0.0),
                              defocus_image_m=0.0, n_phase=None,
                              _force_general_transform=False):
    """Return a five-channel Hermitian path-flux Gram matrix for the polar receiver.

    The carrier-factored sample paths stay coherent inside a mode. The result G
    is assembled from the same pupil and fiber quadratures as receiver_power_polar;
    callers apply exp(i*j*phi) only after the spatial integral.
    """
    a = {**DEFAULTS, **(settings or {})}
    p = dict(spatial or {})
    def cget(key): return getattr(cavity, key) if hasattr(cavity, key) else cavity[key]
    for key in ('x','y','side','dx','k','nr'):
        try: cget(key)
        except (AttributeError, KeyError): raise TypeError('cavity context missing '+key)
    fields = xp.asarray(path_fields, dtype=xp.complex128)
    if fields.ndim != 4 or fields.shape[1] != 2 or fields.shape[0] != 13:
        raise ValueError('Expected 13 carrier-factored path fields shaped (13,2,N,N)')
    if not bool(xp.all(xp.isfinite(fields))): raise ValueError('Nonfinite path field')
    centers = xp.asarray(roi_centers_object_m, dtype=xp.float64)
    if centers.shape != (5,2): raise ValueError('Expected five ordered ROI centers')
    f2, f3 = float(a['f2_m']), float(a['f3_m']); mag = -f3/f2
    pupil_d = float(a['pupil_diameter_m'] if pupil_diameter_m is None else pupil_diameter_m)
    fiber_d = float(a.get('fiber_diameter_m',a.get('fiber_core_diameter_m',50e-6)) if fiber_diameter_m is None else fiber_diameter_m)
    na = min(pupil_d/(2*f2),abs(mag)*float(a['image_side_na']))
    radial, azimuthal = int(p.get('pupil_radial',128)), int(p.get('pupil_azimuthal',512))
    rr, ra = int(p.get('roi_radial',24)), int(p.get('roi_azimuthal',96))
    k0=2*xp.pi/(float(wavelength_nm)*1e-9); nr=float(cget('nr') if n_phase is None else n_phase)
    if abs(float(cget('k'))-float(k0)) > 1e-10*float(k0): raise ValueError('Cavity and requested wavelength disagree')
    dirs=a.get('chief_direction_cosines_xy',a.get('receiver_chief_direction_cosines_xy'))
    if dirs is None or len(dirs)!=2: raise ValueError('Receiver chief direction is missing')
    ax,ay=float(k0)*float(dirs[0]),float(k0)*float(dirs[1])
    qx0,qy0,qw0=disk(float(cget('k'))*na,radial,azimuthal)
    qx,qy,qw=(xp.asarray(q,dtype=xp.float64) for q in (qx0,qy0,qw0))
    kx,ky=qx+ax,qy+ay; kz2=(float(cget('k'))*nr)**2-kx*kx-ky*ky
    air2=float(cget('k'))**2-kx*kx-ky*ky
    if bool(xp.min(kz2)<=0) or bool(xp.min(air2)<=0): raise ValueError('Nonpropagating receiver pupil component')
    kz=xp.sqrt(kz2); image_scale=f2/f3
    kxi,kyi=qx*image_scale,qy*image_scale
    image_kz=xp.sqrt(xp.maximum(float(k0)**2-kxi*kxi-kyi*kyi,0.0))
    defocus=xp.exp(-1j*(image_kz-float(k0))*float(defocus_image_m))
    ux,uy=cget('x'),cget('y'); scale=float(cget('side'))
    phase=xp.exp(-1j*(ax*ux+ay*uy))
    srcx=xp.ascontiguousarray(ux.ravel()/scale); srcy=xp.ascontiguousarray(uy.ravel()/scale)
    coeff=xp.ascontiguousarray((fields*phase[None,None]).reshape(26,-1))
    spec=transform.nufft2d3(srcx,srcy,coeff,xp.ascontiguousarray(qx*scale),xp.ascontiguousarray(qy*scale),
                            isign=-1,eps=1e-12,nthreads=2).reshape(13,2,-1)*float(cget('dx'))**2
    spec*=defocus[None,None]
    if channel_jones is None:
        mats=xp.broadcast_to(xp.eye(2,dtype=xp.complex128),(5,2,2))
    else:
        mats=xp.asarray(channel_jones,dtype=xp.complex128)
        if mats.shape==(2,2): mats=xp.broadcast_to(mats,(5,2,2))
        if mats.shape!=(5,2,2) or not bool(xp.all(xp.isfinite(mats))): raise ValueError('Expected finite 5x2x2 Jones matrices')
    common_jones = channel_jones_are_common(xp, mats)
    if common_jones and not _force_general_transform:
        # One identical Jones transform serves all five ROIs. Every ROI still
        # retains its own quadrature targets; only redundant coefficient rows
        # are removed (260 -> 52).
        es=xp.einsum('ab,pbq->paq',mats[0],spec)
        ez=(kx[None]*es[:,0]+ky[None]*es[:,1])/kz[None]
        dual=xp.stack(((kz[None]*es[:,0]+kx[None]*ez)/float(k0),
                       (kz[None]*es[:,1]+ky[None]*ez)/float(k0)),axis=1)
        co=xp.concatenate((es,dual),axis=1)*qw[None,None,:]/(2*xp.pi)**2
    else:
        es=xp.einsum('rab,pbq->rpaq',mats,spec)
        ez=(kx[None,None]*es[:,:,0]+ky[None,None]*es[:,:,1])/kz[None,None]
        dual=xp.stack(((kz[None,None]*es[:,:,0]+kx[None,None]*ez)/float(k0),
                       (kz[None,None]*es[:,:,1]+ky[None,None]*ez)/float(k0)),axis=2)
        co=xp.concatenate((es,dual),axis=2)*qw[None,None,None,:]/(2*xp.pi)**2
    x0,y0,wr0=disk(fiber_d/(2*abs(mag)),rr,ra)
    xr,yr,wr=(xp.asarray(v,dtype=xp.float64) for v in (x0,y0,wr0))
    offsets=xp.asarray(image_offset_xy_m,dtype=xp.float64)
    if offsets.shape!=(2,): raise ValueError('Expected two image-side offsets')
    mapped=centers+offsets[None]/mag; points=len(xr)
    tx=xp.ascontiguousarray((xr[None]+mapped[:,0,None]).ravel()/scale)
    ty=xp.ascontiguousarray((yr[None]+mapped[:,1,None]).ravel()/scale)
    rows=(13*4 if common_jones and not _force_general_transform else 5*13*4)
    image=transform.nufft2d3(xp.ascontiguousarray(qx*scale),xp.ascontiguousarray(qy*scale),
          xp.ascontiguousarray(co.reshape(rows,-1)),tx,ty,isign=1,eps=1e-12,nthreads=2)
    if common_jones and not _force_general_transform:
        image=image.reshape(13,4,5,points)
        selected=xp.stack([image[:,:,j,:] for j in range(5)],axis=0)
    else:
        image=image.reshape(5,13,4,5,points)
        idx=xp.arange(5); selected=image[idx,:,:,idx,:]
    ev=selected[:,:,:2,:]; dv=selected[:,:,2:,:]
    cross=xp.einsum('ripq,rjpq,q->rij',ev,dv.conj(),wr)
    gram=(cross+cross.conj().transpose(0,2,1))*0.5
    if not bool(xp.all(xp.isfinite(gram))): raise ValueError('Nonfinite receiver path Gram')
    return gram.astype(xp.complex128,copy=False)
