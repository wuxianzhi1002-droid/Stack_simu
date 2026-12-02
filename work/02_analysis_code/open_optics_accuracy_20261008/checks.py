"""Independent quadrature, proportional-field and wide-pupil checks."""
from run import cached, cavity, OUT, save, THRESHOLD
from receiver import disk, gram, value
import numpy as np
import hashlib

rows=[]
for w in [200.,251.55311764705883,400.,600.]:
    _,a=cached(w)
    _,b=cached(w,radial=128,azimuthal=512)
    rows.append(dict(wavelength_nm=w,difference_R=abs(b-a),passed=abs(b-a)<THRESHOLD))
    save('wide_pupil_quadrature.json',dict(rows=rows,criterion=THRESHOLD))

c=cavity(400.,n=128,profile='supergaussian8')
r=.31+.17j
g=gram(c,np.array([r*c.incident]),.0003,32,128)
proportional=float(abs(value(c,g)-abs(r)**2))
x,y,weight=disk(.0003,16,64)
area=float(abs(np.sum(weight)-np.pi*.0003**2)/(np.pi*.0003**2))
protected={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [
    OUT.parents[1]/'02_analysis_code/open_optics_tilt_relay_20261002/spatial.py',
    OUT.parent/'open_optics_tilt_relay_20261002_run01/smooth_paired_spectra.npz']}
save('independent_checks.json',dict(proportional_field_abs_R_error=proportional,
     disk_area_relative_error=area,passed=max(proportional,area)<1e-10,protected_sha256=protected))
assert max(proportional,area)<1e-10
print('INDEPENDENT CHECKS',proportional,area,flush=True)

roi_rows=[]
for w in [200.,251.55311764705883,400.,600.]:
    _,a=cached(w)
    _,b=cached(w,roi_radial=24,roi_azimuthal=96)
    roi_rows.append(dict(wavelength_nm=w,difference_R=abs(a-b),passed=abs(a-b)<THRESHOLD))
    save('wide_roi_extra.json',dict(rows=roi_rows,criterion=THRESHOLD))
