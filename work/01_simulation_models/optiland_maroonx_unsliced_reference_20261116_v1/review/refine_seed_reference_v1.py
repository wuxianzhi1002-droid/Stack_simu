from pathlib import Path
import json,importlib.util,time,sys,hashlib
T=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('pupil',T/'review/audit_seed_pupil_jacobian_v1.py');U=importlib.util.module_from_spec(spec);spec.loader.exec_module(U)
R=U.R;R.cross=U.S.cross
idx=int(sys.argv[1]);prefix=sys.argv[2]
span=json.loads((T/'review/seed_full_span_v1.json').read_text(encoding='utf-8'))
row=next(r for r in span['survivors'] if r['seed_index']==idx)
levels=[(17,32,.5),(33,32,.5),(65,32,.5),(65,16,.5),(65,64,.5),(65,64,.25),(65,64,.125)] if '--convergence' in sys.argv else [(33,32,.5)]
start=time.time();output=[]
for armno,arm in enumerate(row['arms']):
 vals=[]
 for nodes,boundary,xstep in levels:
  result=R.cross_section_screen(arm['parameters'],arm['cross_model'],arm['band_nm'],nodes=nodes,boundary=boundary,xstep_pixels=xstep)
  vals.append(result)
  print(json.dumps({'seed':idx,'arm':armno,'nodes':nodes,'boundary':boundary,'xstep':xstep,'gaps':result.get('minimum_common_x_edge_gap_pixels'),'invalid':result['invalid']},ensure_ascii=False),flush=True)
 output.append({'arm_index':armno,'parameters':arm['parameters'],'cross_model':arm['cross_model'],'band_nm':arm['band_nm'],'reference_pixels_axes':arm['smallest_reference_pixels_axes'],'levels':vals})
 result={'task_id':'TASK_OPTILAND_MAROONX_UNSLICED_20261116_01','seed_index':idx,'arms':output,'scope':'Independent finite reference geometry with full source boundary and wavelength/column refinement; no native reflective train, source power integration or true camera prescription','elapsed_s':time.time()-start,'native_trace':False,'instrument_qualified':False,'source_seed_sha256':hashlib.sha256((T/'review/seed_full_span_v1.json').read_bytes()).hexdigest()}
 (T/'review'/prefix).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('saved',prefix,flush=True)
