from pathlib import Path
import numpy as np,json,importlib.util,hashlib
T=Path(__file__).resolve().parents[1]
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
R=load('camera',T/'review/B4a_reference_camera_geometry_v1.py');B=load('bodies',T/'review/B3_global_body_controls_v1.py');G=json.loads((T/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'));SCREEN=json.loads((T/'review/B4a_independent_camera_screen_v1.json').read_text(encoding='utf-8'));CAT=json.loads((T/'review/B3b_final_case_q_catalog_v1.json').read_text(encoding='utf-8'))['rows']
functions=[('primary',lambda x,y:B.B.shell_hit(x,y,np.zeros(3),np.eye(3),B.f,[B.off,0],300,30)),('echelle',lambda x,y:B.B.slab_hit(x,y,B.G,B.GB,250,100,30)),('fold',lambda x,y:B.B.slab_hit(x,y,B.C,B.FB,180,10,30)),('relay',lambda x,y:B.B.shell_hit(x,y,B.RV,B.RB,B.f,[B.off,0],300,30))]+[(name+'_glass',lambda x,y,eq=g['eq']:B.poly_hit(x,y,eq)) for name,g in B.GL.items()]
rows=[];missing=[]
for c in CAT:
 if c['q']!=-1:continue
 arm=next(a for a in G['arms'] if a['name']==c['arm']);screen=next(a for a in SCREEN['arms'] if a['arm']==c['arm']);f=G['f_mm'];fr=R.camera_frame(arm,f,screen['fixed_CCD_roll_deg'],screen['fixed_image_translation_to_center_mm']);raw=T/c['raw'];cid=c['case_id']
 with np.load(raw) as d:
  m=int(d['echelle_order'][0]);path=T/'executor/b4a/raw'/f"B4a_main_{c['arm']}_{cid}_m{m:03d}_v2.npz"
  if not path.is_file():missing.append(str(path.relative_to(T)));continue
  p=d['positions'][:,-1];dr=d['directions'][:,-1];active=d['valid'][:,-1].astype(bool);e=R.map_rays(p,dr,active,fr,screen['lens_clear_diameter_with_5pct_mm']/2,arm['nominal_detector_pixels'],G['pixel_um']/1000)
  with np.load(path) as a:
   tests={};tests['source_binding']=bool(np.array_equal(a['ray_id'],d['ray_id']) and np.array_equal(a['source_weight'],d['source_weight']));tests['finite_lens_mask']=bool(np.array_equal(a['lens_inside_fixed_aperture'],e['lens_valid']));tests['CCD_mask']=bool(np.array_equal(a['ccd_inside'],e['ccd_inside']));res={}
   for actual,exp in [('lens_hit_global','lens_hit_global_mm'),('ccd_point_global','ccd_global_mm'),('ccd_uv_mm','ccd_uv_mm'),('camera_out_direction','ideal_post_lens_direction')]:res[actual]=float(np.max(np.abs(a[actual][active]-e[exp][active])))
   tests['coordinates']=all(v<1e-8 for v in res.values());tests['no_revival']=bool(not a['ccd_inside'][~active].any());findings=[]
   for j,(x,y) in enumerate([(p,e['lens_hit_global_mm']),(e['lens_hit_global_mm'],e['ccd_global_mm'])]):
    for name,fn in functions:
     hit=fn(x[active],y[active])
     if hit.any():findings.append(dict(segment=j,body=name,records=int(hit.sum())))
   tests['declared_body_clear']=not findings;fid=d['fiber_id'];w=d['source_weight'];rows.append(dict(arm=c['arm'],case_id=cid,raw=str(path.relative_to(T)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),tests=tests,max_residuals=res,body_findings=findings,per_fiber_CCD_weight=[float(w[(fid==k)&a['ccd_inside']].sum()) for k in range(1,6)],controls_CCD=int((d['is_geometry_control']&a['ccd_inside']).sum())))
out=dict(task_id=G['task_id'],cases=rows,missing=missing,passed=bool(len(rows)==39 and not missing and all(all(r['tests'].values()) for r in rows)),scope='Corrected v2 world ray mapping, fixed finite lens/CCD and downstream declared-body audit. F2 and conservative spectral gap gates separate. No physical lens/PSF or continuous full-band proof.')
(T/'review/B4a_main_world_geometry_audit_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(cases=len(rows),missing=len(missing),passed=out['passed'],bad=[r for r in rows if not all(r['tests'].values())]),ensure_ascii=False))
