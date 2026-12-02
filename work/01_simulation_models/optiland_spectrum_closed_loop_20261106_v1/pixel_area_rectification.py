"""Flux-conserving CCD pixel redistribution under a calibrated wavelength map.

Each pixel is subdivided geometrically; each subcell is split into two
triangles. For an affine wavelength field on a triangle, tri_cdf gives the
exact area fraction below each wavelength edge. No point-sampled histogram
or sharpening is used.
"""
import numpy as np

def tri_cdf(edges, values):
    """CDF of a uniform-area triangle mapped by a linear scalar field."""
    a, b, c = np.sort(np.asarray(values, dtype=float))
    e = np.asarray(edges, dtype=float)
    out = np.zeros_like(e)
    out[e >= c] = 1.0
    if b > a and c > a:
        m = (e >= a) & (e < b)
        out[m] = (e[m] - a)**2 / ((b-a)*(c-a))
    if c > a and c > b:
        m = (e >= b) & (e < c)
        out[m] = 1.0 - (c-e[m])**2 / ((c-a)*(c-b))
    return out

def redistribute_pixel_area(pixel_centers, pixel_energy, inverse_map, edges,
                            pixel_pitch_mm=0.0135, subdivisions=4):
    """Redistribute integrated pixel energy to wavelength bins conservatively.

    inverse_map accepts an (N,2) array in mm and returns wavelength in nm.
    The within-pixel field is piecewise affine; subdivisions expose curvature.
    Returns (bin_energy, relative_energy_residual).
    """
    centers = np.asarray(pixel_centers, float)
    energy = np.asarray(pixel_energy, float)
    if centers.shape != (len(energy), 2) or subdivisions < 1:
        raise ValueError("centers must be (N,2), energy length N, subdivisions >=1")
    n = int(subdivisions)
    off = (np.arange(n+1)/n - 0.5)*pixel_pitch_mm
    grid = np.array([(x,y) for x in off for y in off])
    mapped = np.asarray(inverse_map((centers[:,None,:]+grid[None,:,:]).reshape(-1,2)))
    mapped = mapped.reshape(len(centers), n+1, n+1)
    edges = np.asarray(edges, float); prof = np.zeros(len(edges)-1)
    tris = ((0,1,2),(0,2,3))
    for k, power in enumerate(energy):
        for i in range(n):
            for j in range(n):
                q = (mapped[k,i,j], mapped[k,i+1,j], mapped[k,i+1,j+1], mapped[k,i,j+1])
                for ids in tris:
                    mass = power/(2*n*n)
                    prof += mass*np.diff(tri_cdf(edges, [q[t] for t in ids]))
    total = energy.sum()
    residual = (prof.sum()-total)/total if total else 0.0
    return prof, float(residual)
