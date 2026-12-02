from pathlib import Path
import importlib.util,json
E=Path(__file__).parent;s=importlib.util.spec_from_file_location('k',E/'angular_reference_kernel_v3.py');k=importlib.util.module_from_spec(s);s.loader.exec_module(k)
P=k.parameters(blaze=63.4,density=200,entrance_F=12,compression=1,camera_F=2,pitch=.45,pixel=15);P.update({'cross_apex':60,'cross_incidence':30,'cross_density':200,'cross_order':-1})
for kind in ['prism','grism']:
 q=k.pupil_jacobian(P,kind,400,0,0)
 print(json.dumps({'kind':kind,'result':q},ensure_ascii=False))
 assert q['valid'] and len(q['estimated_output_F_number_axes'])==2
 r=k.cross_section_screen(P,kind,(250.,350.),nodes=5,boundary=8,xstep_pixels=2.)
 print(json.dumps({'invalid':r['invalid'],'nonmonotonic':r['nonmonotonic_boundary_curves'],'span':r['span_mm']},ensure_ascii=False))