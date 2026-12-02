from pathlib import Path
import sys,json,importlib.util
import numpy as np
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));import audit_physical_prism_preflight_v1 as shared
sp=importlib.util.spec_from_file_location('executor_snapshot',R/'executor_first_native_producer_snapshot.py');ex=importlib.util.module_from_spec(sp);sp.loader.exec_module(ex)
j=json.loads((R/'executor_double25_raw_audit_v1.json').read_text());w=j['witness'];faces,cam,D,Q,out,newref=ex.variant('double25',25.0);pupil=ex.s.nodes(2,12,12.5);rows=[]
for q in w['rays']:
 model=shared.build(q['order'],ex.P,ex.F,ex.MAT,faces,cam);r=shared.cm.make_rays(ex.F,D,ex.P,q['lambda_nm'],pupil[[q['pupil_unique_index']]],np.array([q['source_image_duv_mm']]));alive=[]
 for surf in model.surfaces:surf.trace(r);alive.append(bool(r.i[0]>0))
 pos,d=shared.cm.positions_dirs(r);pd=(ex.F['H']@pos.T).T;u,v,ix,iy,inside=shared.cm.pixel_indices(pd,D,ex.F);actual=np.array([u[0],v[0]]);rows.append({**q,'new_native_ccd_uv_mm':actual.tolist(),'max_coordinate_error_from_executor_raw_mm':float(abs(actual-q['ccd_uv_mm']).max()),'new_native_pixel4096':[int(ix[0]),int(iy[0])],'new_native_stage_alive':alive})
x={'task_id':j['task_id'],'new_native_ray_count':2,'scope':'Fresh native reconstruction of actual executor surviving positive-weight inter-fiber same-pixel witness; no full-band or exact overlap-width convergence claimed','both_hit_expected_pixel':all(q['new_native_pixel4096']==[w['ix4096'],w['iy4096']] and all(q['new_native_stage_alive']) for q in rows),'rows':rows};(R/'executor_double25_fresh_collision.json').write_text(json.dumps(x,indent=2),encoding='utf8');print(json.dumps(x,indent=2))
