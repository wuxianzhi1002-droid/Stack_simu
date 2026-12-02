"""Resolve sequential mirror sign convention from retained native ray/OPL arrays.

After one MIRROR the signed-index ray direction is opposite physical energy
travel. Test specular reflection and signed travel in the same global frame.
This is a diagnosis, not a model correction or a new optical calculation.
"""
from pathlib import Path
import hashlib,json,re
import numpy as np
from export_native import ROOT,OUT,SOURCE,sha

if __name__=='__main__':
    directory=OUT/'reflection_diagnostic_02';report={'cases':[],
       'definition':'physical direction = (-1)^preceding_MIRROR_count * normalized signed-index API direction',
       'code_sha256':sha(__file__),'no_models_modified':True,
       'reference':'https://optics.ansys.com/hc/en-us/articles/42661754065171-How-to-model-a-beam-splitter-in-Sequential-Mode'}
    for label,model in [('actual_input',SOURCE),('coverage_view',OUT/'native_export_03/oap_coverage.zmx')]:
        text=model.read_text(encoding='utf-16');blocks=re.split(r'(?m)^SURF ',text)[1:]
        count=0;parity={};thickness={}
        for block in blocks:
            i=int(block.splitlines()[0])
            if re.search(r'(?m)^  GLAS MIRROR\b',block):count+=1
            parity[i]=(-1)**count
            m=re.search(r'(?m)^  DISZ (\S+)',block);thickness[i]=float(m.group(1)) if m else 0.
        assert parity[2]==1 and parity[3]==-1
        with np.load(directory/(label+'.npz')) as data:
            incoming=data['s2_direction'];outgoing=parity[3]*data['s3_direction']
            normal=data['s3_normal'];normal=normal/np.linalg.norm(normal,axis=1)[:,None]
            expected=incoming-2*(incoming*normal).sum(axis=1)[:,None]*normal
            error=np.linalg.norm(expected-outgoing,axis=1)
            distance=((data['s5_point']-data['s3_point'])*outgoing).sum(axis=1)
            opl=data['s5_raw'][:,13]-data['s3_raw'][:,13]
            same_side=(incoming*normal).sum(axis=1)*(outgoing*normal).sum(axis=1)
            assert error.max()<1e-10 and same_side.max()<0
            assert distance.max()<0 and opl.max()<0
            assert np.max(abs(distance-opl))<1e-9
            row={'label':label,'model':str(model),'model_sha256':sha(model),'native_ray_file_sha256':sha(directory/(label+'.npz')),
                 'ray_count':len(error),'mirror_surface':3,'mirror_next_thickness_mm':thickness[3],
                 'chief_incoming_global':incoming[0].tolist(),'chief_physical_reflected_global':outgoing[0].tolist(),
                 'chief_next_surface_position_global_mm':data['s5_point'][0].tolist(),
                 'reflection_law_max_vector_error':float(error.max()),'reflection_law_pass':True,
                 'signed_physical_3_to_5_mm':{'min':float(distance.min()),'max':float(distance.max()),'chief':float(distance[0])},
                 'optical_path_delta_3_to_5_mm':{'min':float(opl.min()),'max':float(opl.max()),'chief':float(opl[0])},
                 'forward_real_propagation_pass':False,'virtual_backward_segment_confirmed':True}
            report['cases'].append(row)
    report['diagnosis']='MIRROR reflection itself is present, but downstream +thickness after one mirror selects virtual backward propagation. Previous layout shows reflected-ray extensions, not real onward collimated travel.'
    report['previous_array_or_CPU_GPU_closure_not_physical_geometry_validation']=True
    with (directory/'physical_propagation_audit.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2,allow_nan=False)
    print(json.dumps(report,indent=2),flush=True)
