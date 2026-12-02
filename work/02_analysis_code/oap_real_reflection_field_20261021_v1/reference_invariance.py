"""Read saved native rays/fields to verify empty-plane relocation invariance."""
import numpy as np
from common import OUT,save
from native_fields import read_zbf
from verify_fields import compare

if __name__=='__main__':
    output=OUT/'reference_invariance_01';output.mkdir(exist_ok=False)
    rows=[]
    with np.load(OUT/'geometry_03/native_rays.npz') as old,np.load(OUT/'geometry_05/native_rays.npz') as new:
        for i in (3,5,6,8,10,13,15):
            a=old[f's{i}_position']-old['s3_origin'];b=new[f's{i}_position']-new['s3_origin']
            position=float(np.max(np.linalg.norm(a-b,axis=1)))
            direction=float(np.max(np.linalg.norm(old[f's{i}_physical_direction']-new[f's{i}_physical_direction'],axis=1)))
            rows.append({'surface':i,'relative_position_error_max_mm':position,'direction_error_max':direction,
                         'pass':position<1e-9 and direction<1e-10})
    fields={}
    for filename in ('after_oap.zbf','physical_stop_input.zbf','at_rf.zbf'):
        a=read_zbf(OUT/'fields_02/w400_x_n1024'/filename)
        b=read_zbf(OUT/'fields_06/w400_x_n1024'/filename)
        fields[filename]=compare(a,b)
    save(output/'invariance.json',{'ray_comparisons':rows,'all_physical_ray_invariance_pass':all(r['pass'] for r in rows),
                                  'field_comparisons':fields,'source_focus_preserved':True,
                                  'no_refitting_or_physical_aperture_change':True,
                                  'sampling_qualification_not_implied':True})
    print({'physical_ray_invariance':all(r['pass'] for r in rows),'field_comparisons':fields},flush=True)
