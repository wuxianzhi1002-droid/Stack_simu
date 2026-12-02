"""P1 full finite-source/pupil diagnostics and fixed-detector 1nm native format."""
from pathlib import Path
from types import SimpleNamespace
from datetime import datetime,timezone
import sys,json,math,csv,traceback,importlib.util,argparse
import numpy as np
CODE=Path(__file__).resolve().parent;ROOT=CODE.parents[2];OUT=ROOT/'work/04_results_and_datasets'/CODE.name
P=CODE.with_name('multifiber_echelle_zemax_20261101_v20')/'run_native_candidate.py';sp=importlib.util.spec_from_file_location('native_v20',P);base=importlib.util.module_from_spec(sp);sp.loader.exec_module(base);nc=base.nc;dump=base.dump;TASK=nc.TASK;REPORT=nc.REPORT
def identity(c,p):
 for k,v in [('task_id',TASK),('report_id',REPORT),('phase','P1'),('output_version',CODE.name)]:
  if c.get(k)!=v:raise ValueError(f'{k} mismatch')
 if p.resolve()!=(CODE/'config_p1.json').resolve():raise ValueError('config path mismatch')
 return {'task_id':TASK,'report_id':REPORT,'phase':'P1','output_version':CODE.name}
def directions(na,n,bound=False):
 if bound:
  a=np.arange(n)*2*np.pi/n;xy=na*np.column_stack((np.cos(a),np.sin(a)))
 else:xy=nc.disk(n)*na
 return np.column_stack((xy,np.sqrt(1-np.sum(xy*xy,axis=1))))
def aperture_source(c,nn,bound=False):
 if bound:
  a=np.arange(nn)*2*np.pi/nn;src=c['core_radius_mm']*np.column_stack((np.cos(a),np.sin(a)))
 else:src=nc.disk(nn)*c['core_radius_mm']
 return src
def ray_grid(c,nn,na_n):
 src=aperture_source(c,nn);ang=directions(c['na'],na_n);orig=[];dire=[];meta=[]
 for j,y in enumerate(c['fiber_y_mm'],1):
  for xy in src:
   orig.extend([[xy[0],xy[1]+y,0]]*len(ang));dire.extend(ang);meta.extend([[j,1/(nn*len(ang))]]*len(ang))
 return np.asarray(orig),np.asarray(dire),np.asarray(meta)
def format_rays(c):
 # Full source boundary and full NA boundary plus center, with jointly crossed cardinal samples.
 src=np.vstack(([0,0],aperture_source(c,4,True)));ang=np.vstack(([0,0,1],directions(c['na'],4,True)));orig=[];dire=[];meta=[]
 for j,y in enumerate(c['fiber_y_mm'],1):
  for xy in src:
   for d in ang:orig.append([xy[0],xy[1]+y,0]);dire.append(d);meta.append(j)
 return np.array(orig),np.array(dire),np.array(meta)
def csvwrite(path,rows):
 if rows:
  with path.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def expected_xy(w,m,table,material,inc):
 g=next(q for q in table if q['name']=='Echelle_79lpm');Rg=np.array(g['R']);dl=Rg.T@inc;tt=dl[:2].copy();tt[1]+=m*w*.079
 if tt@tt>=1:return None
 d=Rg@np.array([*tt,-np.sign(dl[2])*np.sqrt(1-tt@tt)]);n=nc.index(material,w)
 try:
  for q in table:
   if q['name'].startswith('P'):
    d=nc.refract(d,np.array(q['R'])[:,2],1 if q['name'].endswith('entry') else n,n if q['name'].endswith('entry') else 1)
 except ValueError:return None
 cam=next(q for q in table if q['name']=='Camera_OAP');R=np.array(cam['R']);den=d@R[:,2]
 if den<=0:return None
 return 350*np.array([d@R[:,0],d@R[:,1]])/den
def main():
 pp=argparse.ArgumentParser();pp.add_argument('--config',type=Path,default=CODE/'config_p1.json');pp.add_argument('--identity-check-only',action='store_true');a=pp.parse_args()
 try:c=json.loads(a.config.read_text(encoding='utf-8'));ident=identity(c,a.config)
 except Exception as e:print(json.dumps({'identity_pass':False,'error':str(e)}));return 2
 if a.identity_check_only:print(json.dumps({'identity_pass':True,**ident}));return 0
 if (OUT/'finite_format_report.json').exists():raise FileExistsError('preserve run')
 r={**ident,'started_utc':datetime.now(timezone.utc).isoformat(),'source_sha256':{p.name:nc.sha(p) for p in CODE.iterdir() if p.is_file()},'errors':[],'representative_cases':[],'format_progress_nm':None};app=None
 try:
  source=ROOT/'work/04_results_and_datasets'/c['input_version'];old=json.loads((source/'native_p1_seed_report.json').read_text(encoding='utf-8'));table=json.loads((source/'surface_table.json').read_text(encoding='utf-8'));model=Path(old['model_path'])
  if nc.sha(model)!=c['model_sha256'] or old['task_id']!=TASK or old['report_id']!=REPORT:raise ValueError('frozen input mismatch')
  if nc.processes():raise RuntimeError('existing native instance')
  OUT.mkdir(parents=True,exist_ok=True);Z,app=nc.connect();r['owned_processes']=nc.processes();s=app.PrimarySystem;s.LoadFile(str(model),False);b=SimpleNamespace(records=old['poses'])
  gh,_=base.base.geometry_hash(s,b)
  if gh!=c['geometry_sha256']:raise ValueError('save/reopen physical geometry changed')
  r['reopen_geometry_sha256']=gh;r['model_sha256']=nc.sha(model);named=old['named_surfaces'];g=s.LDE.GetSurfaceAt(named['Echelle_79lpm']);det=next(q for q in table if q['name']=='Fixed_8192_detector');Rd=np.array(det['R']);Pd=np.array(det['P']);factor=old['work_order_factor'];arrays={}
  for nm in c['representative_nm']:
   w=nm/1000;m=round(factor/(w*.079));s.SystemData.Wavelengths.GetWavelength(1).Wavelength=w;g.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=m;s.UpdateStatus()
   for nn in c['source_nodes']:
    orig,dire,meta=ray_grid(c,nn,c['angular_nodes']);im=nc.batch(Z,s,orig,dire,named['Fixed_8192_detector']);xy=(im[:,3:6]-Pd)@Rd
    arrays[f'w{nm}_n{nn}']=np.column_stack((orig,dire,meta,im,xy));good=(im[:,0]==1)&(im[:,1]==0)&(im[:,2]==0)
    for j in range(1,6):
     sel=meta[:,0]==j;acc=sel&good;row={'wavelength_nm':nm,'order':m,'j':j,'core_nodes':nn,'pupil_nodes':c['angular_nodes'],'rays':int(sel.sum()),'geometric_power_fraction':float(np.sum(meta[acc,1])),'native_error_fraction':float(np.mean(im[sel,1]!=0)),'native_vignette_fraction':float(np.mean(im[sel,2]!=0)),
     'centroid_xy_mm':np.average(xy[acc,:2],weights=meta[acc,1],axis=0).tolist() if acc.any() else None,'extent_xy_mm':np.ptp(xy[acc,:2],axis=0).tolist() if acc.any() else None}
     r['representative_cases'].append(row)
   dump(OUT/'finite_source_checkpoint.json',r);np.savez_compressed(OUT/f'finite_source_{nm}nm.npz',**{k:v for k,v in arrays.items() if k.startswith(f'w{nm}_')});arrays={};print(f'finite_source_native wavelength_nm={nm}',flush=True)
  # Trace broad order range at coarse wavelengths to audit the independent direction screen.
  p0=old['cases'][next(i for i,q in enumerate(old['cases']) if q['wavelength_um']==.4 and q['working_order'])]['rays'];inc=np.array(p0['Echelle_79lpm'][2][3:6])-np.array(p0['C_spectrometer_OAP'][2][3:6]);inc/=np.linalg.norm(inc)
  fmt_orig,fmt_dir,fmt_j=format_rays(c);format_rows=[];format_arrays={};excluded_audits=[];geometry_hashes=[]
  for nm in range(*[int(c['grid_nm'][0]),int(c['grid_nm'][1])+1,int(c['grid_nm'][2])]):
   w=nm/1000;s.SystemData.Wavelengths.GetWavelength(1).Wavelength=w
   dl=np.array(next(q for q in table if q['name']=='Echelle_79lpm')['R']).T@inc;max_t=np.sqrt(1-dl[0]**2);mlo=math.ceil((-max_t-dl[1])/(w*.079))-1;mhi=math.floor((max_t-dl[1])/(w*.079))+1
   for m in range(mlo,mhi+1):
    predicted=expected_xy(w,m,table,old['geometry']['material'],inc);selected=predicted is not None and np.max(np.abs(predicted))<=c['direction_filter_half_width_mm']
    audit=nm in c['representative_nm']
    if not selected and not audit:continue
    g.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=m;s.UpdateStatus()
    if not selected:
     qo=np.array([[0,y,0] for y in c['fiber_y_mm']]);qd=np.tile([0.,0.,1.],(5,1));im=nc.batch(Z,s,qo,qd,named['Fixed_8192_detector']);hit=bool(np.any((im[:,1]==0)&(im[:,2]==0)));excluded_audits.append({'wavelength_nm':nm,'order':m,'predicted_mm':predicted.tolist() if predicted is not None else None,'native_excluded_center_reached':hit})
     if hit:raise RuntimeError('direction filter missed reachable coarse native order; broaden independently')
     continue
    im=nc.batch(Z,s,fmt_orig,fmt_dir,named['Fixed_8192_detector']);xy=(im[:,3:6]-Pd)@Rd;good=(im[:,1]==0)&(im[:,2]==0)&(im[:,0]==1)
    format_arrays[f'w{nm}_m{m}']=np.column_stack((fmt_j,im,xy));geometry_hashes.append(base.base.geometry_hash(s,b)[0])
    for j in range(1,6):
     sel=fmt_j==j;acc=sel&good;chief=xy[np.flatnonzero(sel)[0],:2];format_rows.append({'wavelength_nm':nm,'order':m,'j':j,'source_pupil_samples':int(sel.sum()),'accepted_sample_fraction':float(good[sel].mean()),'chief_x_mm':float(chief[0]),'chief_y_mm':float(chief[1]),'xmin_mm':float(xy[acc,0].min()) if acc.any() else None,'xmax_mm':float(xy[acc,0].max()) if acc.any() else None,'ymin_mm':float(xy[acc,1].min()) if acc.any() else None,'ymax_mm':float(xy[acc,1].max()) if acc.any() else None,'all_samples_accepted':bool(np.all(good[sel]))})
   if nm%10==0 or nm==600:
    if format_arrays:np.savez_compressed(OUT/f'format_block_to_{nm}nm.npz',**format_arrays);format_arrays={}
    r['format_progress_nm']=nm;r['format_rows']=len(format_rows);dump(OUT/'finite_format_checkpoint.json',r);csvwrite(OUT/'coverage_and_collisions.csv',format_rows);dump(OUT/'excluded_order_audits.json',excluded_audits);print(f'native_format_grid_nm={nm} configurations={len(geometry_hashes)}',flush=True)
  r['all_configuration_geometry_hashes_equal']=all(q==c['geometry_sha256'] for q in geometry_hashes);r['configuration_count']=len(geometry_hashes);r['excluded_audit_count']=len(excluded_audits);r['direction_filter_limitation']='Conservative 150mm direction halfwidth, coarse excluded native audits; not a strict mathematical exclusion proof.'
  dump(OUT/'configuration_geometry_hashes.json',{'task_id':TASK,'report_id':REPORT,'expected':c['geometry_sha256'],'hashes':geometry_hashes,'all_equal':r['all_configuration_geometry_hashes_equal']});csvwrite(OUT/'power_ledger_geometric.csv',[{k:q[k] for k in ['wavelength_nm','order','j','core_nodes','pupil_nodes','geometric_power_fraction','native_error_fraction','native_vignette_fraction']} for q in r['representative_cases']])
  dump(OUT/'continuation.json',{**ident,'status':'P1 representative finite source and 1nm format native scans finished, physical bundle audit/postprocessing pending','model_path':str(model),'model_sha256':c['model_sha256'],'geometry_sha256':c['geometry_sha256'],'next':'dense boundary/trajectory collisions, finite-body source-pupil audit, native Huygens settings and camera optimization'})
 except Exception:r['errors'].append(traceback.format_exc())
 finally:
  if app is not None:app.CloseApplication();r['owned_application_closed']=True
  r['finished_utc']=datetime.now(timezone.utc).isoformat();dump(OUT/'finite_format_report.json',r)
 print(json.dumps({k:r.get(k) for k in ['task_id','all_configuration_geometry_hashes_equal','configuration_count','errors','finished_utc']},ensure_ascii=False));return 0 if not r['errors'] else 1
if __name__=='__main__':raise SystemExit(main())
