"""Native replay of one fixed forward-layout candidate and conical grating."""
from pathlib import Path
import json,sys,math,importlib.util,traceback,argparse
from datetime import datetime,timezone
import numpy as np
CODE=Path(__file__).resolve().parent;ROOT=CODE.parents[2];OUT=ROOT/'work/04_results_and_datasets'/CODE.name;MODELS=ROOT/'work/01_simulation_models'/CODE.name
P=CODE.with_name('multifiber_echelle_zemax_20261101_v13')/'run_native_p1.py';sp=importlib.util.spec_from_file_location('fixed_builder_v13',P);base=importlib.util.module_from_spec(sp);sp.loader.exec_module(base)
nc=base.nc;dump=base.dump;TASK=nc.TASK;REPORT=nc.REPORT
def identity(c,p):
 for k,v in [('task_id',TASK),('report_id',REPORT),('phase','P1'),('output_version',CODE.name)]:
  if c.get(k)!=v:raise ValueError(f'{k} mismatch')
 if p.resolve()!=(CODE/'config_p1.json').resolve():raise ValueError('config path mismatch')
 return {'task_id':TASK,'report_id':REPORT,'phase':'P1','output_version':CODE.name}
def build(Z,s,design):
 b=base.Builder(Z,s,np.eye(3));s.SystemData.MaterialCatalogs.AddCatalog('HERAEUS')
 for q in design['fixed_upstream_surfaces']+design['layout']['poses']:
  name=q['name'];aper=q['aperture'];radius=q.get('radius') or 0;conic=q.get('conic',0)
  semi=max(abs(aper.get('dx',0)),abs(aper.get('dy',0)))+(aper['radius'] if aper['type']=='circle' else max(aper['half']))+20
  i=b.surface(name,q['P'],q['R'],typ='DiffractionGrating' if name=='Echelle_79lpm' else 'Standard',mat=q['material'],radius=radius,conic=conic,semi=semi,aper=aper)
  if name=='Echelle_79lpm':
   ss=s.LDE.GetSurfaceAt(i);ss.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par1).DoubleValue=.079;ss.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=56
 s.UpdateStatus();return b
def main():
 pa=argparse.ArgumentParser();pa.add_argument('--config',type=Path,default=CODE/'config_p1.json');pa.add_argument('--identity-check-only',action='store_true');a=pa.parse_args()
 try:c=json.loads(a.config.read_text(encoding='utf-8'));ident=identity(c,a.config)
 except Exception as e:print(json.dumps({'identity_pass':False,'error':str(e)}));return 2
 if a.identity_check_only:print(json.dumps({'identity_pass':True,**ident}));return 0
 if (OUT/'native_p1_seed_report.json').exists():raise FileExistsError('preserve run')
 r={**ident,'started_utc':datetime.now(timezone.utc).isoformat(),'source_sha256':{p.name:nc.sha(p) for p in CODE.iterdir() if p.is_file()},'errors':[],'cases':[]};app=None
 try:
  r['prelaunch_processes']=nc.processes()
  if r['prelaunch_processes']:raise RuntimeError('existing native application')
  designpath=ROOT/c['layout_result'];d=json.loads(designpath.read_text(encoding='utf-8'));r['layout_sha256']=nc.sha(designpath)
  if d['task_id']!=TASK or d['report_id']!=REPORT:raise ValueError('layout identity mismatch')
  if d['body_collision_count'] or d['nonforward_penalty'] or d['min_forward_mm']<=0:raise ValueError('layout prefilter failed; no native launch')
  OUT.mkdir(parents=True,exist_ok=True);MODELS.mkdir(parents=True,exist_ok=True);Z,app=nc.connect();r['owned_processes']=nc.processes();s=app.PrimarySystem;b=build(Z,s,d)
  gh,table=base.geometry_hash(s,b);dump(OUT/'surface_table.json',table);r['fixed_geometry_sha256']=gh;r['poses']=b.records;r['named_surfaces']=b.named
  mtrl=nc.material_block('HERAEUS','SUPRASIL_1_2A');r['geometry']={'source_local_to_physical_rotation':np.eye(3).tolist(),'material':mtrl,'prism_bodies':[{'prism':q['prism'],'vertices_mm_physical_frame':q['vertices'],'entry_chief_mm':q['entry'],'exit_chief_mm':q['exit'],'normals':q['normals'],'face_lengths_mm':q['L'],'edge_length_mm':q['edge'],'chief_inside_length_mm':q['inside_length']} for q in d['layout']['bodies']], 'conical':d['conical']}
  g=s.LDE.GetSurfaceAt(b.named['Echelle_79lpm']);factor=2*np.cos(np.deg2rad(c['conical_groove_deg']))*np.sin(np.deg2rad(63.435));r['work_order_factor']=float(factor)
  for w in c['wavelength_um']:
   s.SystemData.Wavelengths.GetWavelength(1).Wavelength=w;m0=int(round(factor/(w*.079)))
   for m in range(m0-1,m0+2):
    g.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=m;s.UpdateStatus();orig=np.array([[0,y,0] for y in c['fiber_center_y_mm']]);dire=np.tile([0.,0.,1.],(5,1));case={'wavelength_um':w,'order':m,'working_order':m==m0,'rays':{},'fixed_geometry_sha256':base.geometry_hash(s,b)[0]}
    for name in b.named:case['rays'][name]=nc.batch(Z,s,orig,dire,b.named[name]).tolist()
    r['cases'].append(case)
   dump(OUT/'native_p1_checkpoint.json',r)
  path=MODELS/'native_conical_echelle_fixed_finite_prisms.zmx';s.SaveAs(str(path));r['model_path']=str(path);r['model_sha256']=nc.sha(path);r['all_geometry_hashes_equal']=all(q['fixed_geometry_sha256']==gh for q in r['cases'])
  dump(OUT/'continuation.json',{**ident,'model_path':str(path),'model_sha256':r['model_sha256'],'fixed_geometry_sha256':gh,'status':'representative native replay complete, physical audit pending','next':'independent laws/first-obstruction audit then dense finite-source format'})
 except Exception:r['errors'].append(traceback.format_exc())
 finally:
  if app is not None:app.CloseApplication();r['owned_application_closed']=True
  r['finished_utc']=datetime.now(timezone.utc).isoformat();dump(OUT/'native_p1_seed_report.json',r)
 print(json.dumps({k:r.get(k) for k in ['task_id','all_geometry_hashes_equal','errors','finished_utc']},ensure_ascii=False));return 0 if not r['errors'] else 1
if __name__=='__main__':raise SystemExit(main())
