"""Reproduce the added wide-pupil and worst-space-grid checks."""
from run import cached,save
rows=[]
for w in [200.,251.55311764705883]:
    _,a=cached(w,radial=128,azimuthal=512)
    _,b=cached(w,radial=256,azimuthal=1024)
    rows.append(dict(wavelength_nm=w,difference_R=abs(a-b)))
save('wide_pupil_extra.json',dict(rows=rows))
w=251.55311764705883
_,a=cached(w,n=1024,na=.002)
_,b=cached(w,n=2048,na=.002)
save('worst_grid2048.json',dict(wavelength_nm=w,NA=.002,
     N1024_to2048_abs_R=abs(b-a),passed=abs(b-a)<2e-5,R1024=a,R2048=b))
print('EXTRA CHECKS DONE',flush=True)
