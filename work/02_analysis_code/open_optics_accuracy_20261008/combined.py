"""Jointly refined reference at four wavelengths; sampled, not uniform bound."""
from run import cached,save,THRESHOLD
rows=[]
for w in [200.,251.55311764705883,400.,600.]:
    _,coarse=cached(w)
    _,fine=cached(w,n=1024,radial=128,azimuthal=512,roi_radial=24,roi_azimuthal=96)
    rows.append(dict(wavelength_nm=w,R_baseline=coarse,R_joint_refined=fine,
                     difference_R=abs(fine-coarse),passed=abs(fine-coarse)<THRESHOLD))
    save('joint_refinement.json',dict(rows=rows,criterion=THRESHOLD,
         scope='N512->1024, pupil64/256->128/512, ROI12/48->24/96 together at four wavelengths.'))
print('JOINT REFINEMENT',rows,flush=True)
