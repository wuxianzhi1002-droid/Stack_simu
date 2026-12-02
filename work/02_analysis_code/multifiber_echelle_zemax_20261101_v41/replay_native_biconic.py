"""Replay one fixed physically clear three-Biconic candidate in native Zemax."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,csv,math,hashlib,importlib.util,traceback,argparse
import numpy as np
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name;MODELS=ROOT/'work/01_simulation_models'/C.name
P=C.with_name('multifiber_echelle_zemax_20261101_v20')/'run_native_candidate.py';sp=importlib.util.spec_from_file_location('native_replay_helpers',P);base=importlib.util.module_from_spec(sp);sp.loader.exec_module(base);nc=base.nc;dump=base.dump
def identity(c,p):
 for k,v in [('task_id',nc.TASK),('report_id',nc.REPORT),('phase','P1'),('output_version',C.name)]:
  if c.get(k)!=v:raise ValueError(f'{k} mismatch')
 if p.resolve()!=(C/'config_p1.json').resolve():raise ValueError('config path mismatch')
 return {'task_id':nc.TASK,'report_id':nc.REPORT,'phase':'P1','output_version':C.name}
def hash_geometry(s,b):
 rows=[]
 for rec in b.records:
  q=s.LDE.GetSurfaceAt(rec['surface']);R,P=nc.frame(s,rec['surface']);v={'name':rec['name'],'surface':rec['surface'],'type':str(q.Type),'material':str(q.Material),'YRadius':float(q.Radius) if math.isfinite(float(q.Radius)) else None,'YConic':float(q.Conic),'R':R.round(12).tolist(),'P':P.round(9).tolist(),'aperture':rec['aperture']}
  if str(q.Type)=='Biconic':v.update({'XRadius':float(q.GetSurfaceCell(base.Z.Editors.LDE.SurfaceColumn.Par1).DoubleValue),'XConic':float(q.GetSurfaceCell(base.Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue)})
  rows.append(v)
 return hashlib.sha256(json.dumps(rows,sort_keys=True,allow_nan=False).encode()).hexdigest(),rows
def build(Z,s,old,tab,cam):
 base.Z=Z;b=base.base.Builder(Z,s,np.eye(3));s.SystemData.MaterialCatalogs.AddCatalog('HERAEUS');original=next(q for q in tab if q['name']=='Camera_OAP');Rc=np.array(original['R']);Pc=np.array(original['P'])
 qs=[q.copy() for q in tab if q['name'] not in ['Camera_OAP','Fixed_8192_detector']]
 for q0 in cam['camera_local_surface_poses']:
  q=q0.copy();q['P']=(Pc+Rc@np.array(q['P'])).tolist();q['R']=(Rc@np.array(q['R'])).tolist();qs.append(q)
 for q in qs:
  name=q['name'];ap=q['aperture'];typ=q.get('type','Standard');typ='DiffractionGrating' if name=='Echelle_79lpm' else typ
  radius=q.get('YRadius',q.get('radius')) or 0;K=q.get('YConic',q.get('conic',0));semi=max(abs(ap.get('dx',0)),abs(ap.get('dy',0)))+(ap['radius'] if ap['type']=='circle' else max(ap['half']))+20
  i=b.surface(name,q['P'],q['R'],typ=typ,mat=q['material'],radius=radius,conic=K,semi=semi,aper=ap);surf=s.LDE.GetSurfaceAt(i)
  if typ=='Biconic':sd=Z.Editors.LDE.ISurfaceBiconic(surf.SurfaceData);sd.XRadius=q['XRadius'];sd.XConic=q['XConic']
  if name=='Echelle_79lpm':surf.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par1).DoubleValue=.079;surf.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=56
 s.LDE.GetSurfaceAt(b.named['R1_relay_OAP']).IsStop=True;s.SystemData.Aperture.ApertureType=Z.SystemData.ZemaxApertureType.ObjectSpaceNA;s.SystemData.Aperture.ApertureValue=.00625;s.SystemData.Aperture.TelecentricObjectSpace=True;s.SystemData.RayAiming.RayAiming=Z.SystemData.RayAimingMethod.Off;s.SystemData.Fields.SetFieldType(Z.SystemData.FieldType.ObjectHeight);s.SystemData.Fields.GetField(1).X=0;s.SystemData.Fields.GetField(1).Y=0;s.SystemData.Fields.AddField(0,1.8,1);s.SystemData.Fields.Normalization=Z.SystemData.FieldNormalizationType.Radial;s.UpdateStatus()
 return b,qs
def full_source(c,n):
 src=nc.disk(n)*c['core_radius_mm'];uv=nc.disk(c['angular_nodes'])*c['na'];ang=np.column_stack((uv,np.sqrt(1-np.sum(uv*uv,axis=1))));orig=[];dirs=[];meta=[]
 for j,y in enumerate(c['fiber_y_mm'],1):
  for xy in src:orig.extend([[xy[0],xy[1]+y,0]]*len(ang));dirs.extend(ang);meta.extend([[j,1/(n*len(ang))]]*len(ang))
 return np.array(orig),np.array(dirs),np.array(meta)
def main():
 pp=argparse.ArgumentParser();pp.add_argument('--config',type=Path,default=C/'config_p1.json');pp.add_argument('--identity-check-only',action='store_true');a=pp.parse_args()
 try:c=json.loads(a.config.read_text(encoding='utf-8'));ident=identity(c,a.config)
 except Exception as e:print(json.dumps({'identity_pass':False,'error':str(e)}));return 2
 if a.identity_check_only:print(json.dumps({'identity_pass':True,**ident}));return 0
 if (OUT/'native_biconic_replay.json').exists():raise FileExistsError('preserve native replay')
 r={**ident,'started_utc':datetime.now(timezone.utc).isoformat(),'entry_sha256':nc.sha(Path(__file__)),'config_sha256':nc.sha(a.config),'errors':[],'cases':[],'finite_source_cases':[]};app=None
 try:
  if nc.processes():raise RuntimeError('existing native application')
  source=ROOT/'work/04_results_and_datasets'/c['upstream_version'];old=json.loads((source/'native_p1_seed_report.json').read_text(encoding='utf-8'));tab=json.loads((source/'surface_table.json').read_text(encoding='utf-8'));cp=ROOT/c['camera_result'];cam=json.loads(cp.read_text(encoding='utf-8'));r['camera_design_sha256']=nc.sha(cp)
  if old['task_id']!=nc.TASK or cam['task_id']!=nc.TASK or cam['report_id']!=nc.REPORT:raise ValueError('identity mismatch')
  if any(q[2] for q in cam['blocks']) or cam['valid_fraction']!=1:raise ValueError('camera geometric prefilter not clear')
  OUT.mkdir(parents=True,exist_ok=True);MODELS.mkdir(parents=True,exist_ok=True);Z,app=nc.connect();r['owned_processes']=nc.processes();s=app.PrimarySystem;b,qs=build(Z,s,old,tab,cam);gh,surfaces=hash_geometry(s,b);dump(OUT/'surface_table.json',surfaces);r['fixed_geometry_sha256']=gh;r['poses']=b.records;r['named_surfaces']=b.named;r['geometry']=old['geometry'];r['work_order_factor']=old['work_order_factor'];g=s.LDE.GetSurfaceAt(b.named['Echelle_79lpm']);det=next(q for q in surfaces if q['name']=='Fixed_8192_detector');Rd=np.array(det['R']);Pd=np.array(det['P'])
  path=MODELS/'native_clear_fixed_three_biconic_echelle.zmx';s.SaveAs(str(path));r['model_path']=str(path);r['model_sha256']=nc.sha(path)
  # Source is physically identical to the validated25-field telecentric pupil gate.
  r['source_settings']={'aperture_type':str(s.SystemData.Aperture.ApertureType),'aperture_value':float(s.SystemData.Aperture.ApertureValue),'telecentric_object':bool(s.SystemData.Aperture.TelecentricObjectSpace),'ray_aiming':str(s.SystemData.RayAiming.RayAiming),'field_type':str(s.SystemData.Fields.GetFieldType()),'stop':int(s.LDE.StopSurface),'object_surface':0,'image_surface':s.LDE.NumberOfSurfaces-1}
  for nm in c['representative_nm']:
   w=nm/1000;m=round(old['work_order_factor']/(w*.079));s.SystemData.Wavelengths.GetWavelength(1).Wavelength=w;g.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=m;s.UpdateStatus();orig=np.array([[0,y,0] for y in c['fiber_y_mm']]);di=np.tile([0.,0.,1.],(5,1));case={'wavelength_um':w,'order':m,'working_order':True,'rays':{},'geometry_sha256':hash_geometry(s,b)[0]}
   for name,index in b.named.items():case['rays'][name]=nc.batch(Z,s,orig,di,index).tolist()
   r['cases'].append(case)
   arrays={}
   for n in c['source_nodes']:
    orig,di,meta=full_source(c,n);im=nc.batch(Z,s,orig,di,b.named['Fixed_8192_detector']);xy=(im[:,3:6]-Pd)@Rd;good=(im[:,1]==0)&(im[:,2]==0)&(im[:,0]==1);arrays[f'n{n}']=np.column_stack((orig,di,meta,im,xy))
    for j in range(1,6):
     sel=meta[:,0]==j;acc=sel&good;r['finite_source_cases'].append({'wavelength_nm':nm,'order':m,'j':j,'core_nodes':n,'pupil_nodes':c['angular_nodes'],'geometric_power_fraction':float(np.sum(meta[acc,1])),'native_error_fraction':float(np.mean(im[sel,1]!=0)),'native_vignette_fraction':float(np.mean(im[sel,2]!=0)),'extent_xy_mm':np.ptp(xy[acc,:2],axis=0).tolist() if acc.any() else None,'centroid_xy_mm':np.average(xy[acc,:2],weights=meta[acc,1],axis=0).tolist() if acc.any() else None})
   np.savez_compressed(OUT/f'native_full_source_{nm}nm.npz',**arrays);dump(OUT/'native_biconic_checkpoint.json',r);print(f'native_three_biconic_source_nm={nm}',flush=True)
  r['all_configuration_geometry_hashes_equal']=all(q['geometry_sha256']==gh for q in r['cases']);s.LoadFile(str(path),False);reopen=hash_geometry(s,b)[0];r['reopen_geometry_sha256']=reopen;r['reopen_unchanged']=reopen==gh
  dump(OUT/'continuation.json',{**ident,'model_path':str(path),'model_sha256':r['model_sha256'],'fixed_geometry_sha256':gh,'status':'native3 Biconic representative full-source replay complete, no spectral qualification','next':'native/independent biconic law/first obstruction audit, local dispersion, representative complete-core Huygens/pixel LSF failure evidence'})
 except Exception:r['errors'].append(traceback.format_exc())
 finally:
  if app is not None:app.CloseApplication();r['owned_application_closed']=True
  r['finished_utc']=datetime.now(timezone.utc).isoformat();dump(OUT/'native_biconic_replay.json',r)
 print(json.dumps({k:r.get(k) for k in ['task_id','all_configuration_geometry_hashes_equal','reopen_unchanged','errors','finished_utc']},ensure_ascii=False));return 0 if not r['errors'] else 1
if __name__=='__main__':raise SystemExit(main())
