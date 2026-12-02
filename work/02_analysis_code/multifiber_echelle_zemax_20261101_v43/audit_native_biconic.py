"""Independent Biconic laws/first-obstruction and native fixed-order dispersion."""
from pathlib import Path
from datetime import datetime, timezone
import sys,json,csv,importlib.util,traceback
import numpy as np
from scipy.spatial import ConvexHull
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name
def module(version,file,name):
 p=C.with_name('multifiber_echelle_zemax_20261101_'+version)/file;sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
replay=module('v41','replay_native_biconic.py','replay41');nc=replay.nc;dump=replay.dump
bic=module('v38','biconic_native_gate.py','bic38')
h=module('v17','diagnose_native_geometry.py','physics17')
IN=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v41'
def norm(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def inside(q,p):
 a=q['aperture'];xy=p[:,:2]-[a.get('dx',0),a.get('dy',0)]
 return np.sum(xy*xy,axis=1)<=a['radius']**2 if a['type']=='circle' else np.all(np.abs(xy)<=a['half'],axis=1)
def curv(q):
 cy=1/q['YRadius'] if q['YRadius'] else 0;ky=q['YConic'];cx=1/q['XRadius'] if q['type']=='Biconic' else cy;kx=q['XConic'] if q['type']=='Biconic' else ky
 return cx,cy,kx,ky
def intersection(q,a,d):
 R=np.array(q['R']);P=np.array(q['P']);o=(a-P)@R;v=d@R
 if q['YRadius'] is None:
  t=-o[:,2]/v[:,2];p=o+t[:,None]*v;valid=np.isfinite(t)
 else:p,_,t,valid=bic.intersect(o,v,*curv(q))
 return t,valid&inside(q,p)
def body_intersect(eq,a,d,length):
 lo=np.zeros(len(a));hi=length.copy();valid=np.ones(len(a),bool)
 for f in eq:
  z=a@f[:3]+f[3];v=d@f[:3];parallel=np.abs(v)<1e-12;valid&=~(parallel&(z>1e-6));t=-z/np.where(parallel,1,v);hi=np.where(v>1e-12,np.minimum(hi,t),hi);lo=np.where(v< -1e-12,np.maximum(lo,t),lo)
 return valid&(np.minimum(hi,length-1e-5)>np.maximum(lo,1e-5)+1e-5)
def audit(tab,bodies,orig,raw,w,m,material):
 names=[q['name'] for q in tab];N=len(orig);p=[orig]+[raw[q['name']][:,3:6] for q in tab];first=np.full(N,len(tab)+1);causes=np.full(N,'none',dtype='U100');law=[]
 for k,q in enumerate(tab,1):
  arr=raw[q['name']];bad=(arr[:,0]!=1)|(arr[:,1]!=0)|((arr[:,2]!=0)&(arr[:,2]<=q['surface']));sel=bad&(k<first);first[sel]=k;causes[sel]='native_error_or_vignette_'+q['name']
 for k in range(len(tab)):
  a,z=p[k:k+2];length=np.linalg.norm(z-a,axis=1);d=norm(z-a);alive=k+1<first
  for iq,q in enumerate(tab):
   if iq in [k-1,k] or q['name'].startswith('P'):continue
   t,valid=intersection(q,a,d);hit=alive&valid&(t>1e-5)&(t<length-1e-5);first[hit]=k+1;causes[hit]='finite_surface_'+q['name'];alive&=~hit
  for num,eq in bodies:
   if k>0 and names[k-1]==f'P{num}_entry' and names[k]==f'P{num}_exit':continue
   hit=alive&body_intersect(eq,a,d,length);first[hit]=k+1;causes[hit]=f'prism{num}_body';alive&=~hit
 for k,q in enumerate(tab[:-1],1):
  din=norm(p[k]-p[k-1]);observed=norm(p[k+1]-p[k]);R=np.array(q['R']);local=(p[k]-q['P'])@R;normal=np.tile(R[:,2],(N,1));name=q['name']
  if q['material']=='MIRROR' and name!='Echelle_79lpm':
   _,gx,gy,_=bic.sag_gradient(local[:,0],local[:,1],*curv(q));normal=norm(np.column_stack((-gx,-gy,np.ones(N))))@R.T;expected=din-2*np.sum(din*normal,axis=1)[:,None]*normal
  elif name=='Echelle_79lpm':
   dl=din@R;t=dl[:,:2].copy();t[:,1]+=m*w*.079;expected=np.column_stack((t,-np.sign(dl[:,2])*np.sqrt(np.maximum(0,1-np.sum(t*t,axis=1)))))@R.T
  elif name.startswith('P'):
   ni=h.index(material,w);n1,n2=(1,ni) if name.endswith('entry') else (ni,1);n=normal.copy();n[np.sum(din*n,axis=1)>0]*=-1;co=-np.sum(din*n,axis=1);eta=n1/n2;expected=eta*din+(eta*co-np.sqrt(np.maximum(0,1-eta*eta*(1-co*co))))[:,None]*n
  else:expected=din
  angle=np.arctan2(np.linalg.norm(np.cross(expected,observed),axis=1),np.sum(expected*observed,axis=1));forward=np.sum((p[k+1]-p[k])*expected,axis=1);sel=k+1<first
  if sel.any():law.append({'surface':name,'comparisons':int(sel.sum()),'max_angle_rad':float(angle[sel].max()),'min_forward_mm':float(forward[sel].min())})
  bad=sel&((angle>1e-7)|(forward<=0));first[bad]=k+1;causes[bad]='law_or_nonforward_'+name
 return first,causes,law
def writecsv(path,rows):
 if rows:
  with path.open('w',encoding='utf-8',newline='') as f:wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
def main():
 if OUT.exists():raise FileExistsError('preserve existing v43 output directory')
 old=json.loads((IN/'native_biconic_replay.json').read_text(encoding='utf-8'));tab=json.loads((IN/'surface_table.json').read_text(encoding='utf-8'));cfg=json.loads((replay.C/'config_p1.json').read_text(encoding='utf-8'))
 if old['task_id']!=nc.TASK or old['report_id']!=nc.REPORT or nc.sha(old['model_path'])!='5cddb38e16768939a880338e0e88a8808af56be41ca6e750e826f19f56221ac7':raise ValueError('task/model identity')
 material=old.get('geometry',{}).get('material')
 if not isinstance(material,dict) or material.get('name')!='SUPRASIL_1_2A':raise ValueError('missing frozen catalog material dictionary')
 if nc.sha(Path(material['catalog_path']))!=material['catalog_sha256']:raise ValueError('catalog SHA mismatch; do not use changed material data')
 if not (material['valid_wavelength_um'][0]<=.2<=material['valid_wavelength_um'][1]):raise ValueError('200 nm outside recorded material range')
 r={'task_id':nc.TASK,'report_id':nc.REPORT,'phase':'P1/P2 physics and local dispersion gate','entry_sha256':nc.sha(Path(__file__)),'input_report_sha256':nc.sha(IN/'native_biconic_replay.json'),'input_surface_table_sha256':nc.sha(IN/'surface_table.json'),'input_continuation_sha256':nc.sha(IN/'continuation.json'),'input_config_sha256':nc.sha(replay.C/'config_p1.json'),'material_name':material['name'],'material_catalog_sha256':material['catalog_sha256'],'started_utc':datetime.now(timezone.utc).isoformat(),'errors':[],'audits':[],'dispersion':[]};app=None
 try:
  if nc.processes():raise RuntimeError('existing native application')
  OUT.mkdir(parents=True,exist_ok=True);Z,app=nc.connect();r['owned_processes']=nc.processes();s=app.PrimarySystem;s.LoadFile(old['model_path'],False);named=old['named_surfaces'];g=s.LDE.GetSurfaceAt(named['Echelle_79lpm']);det=tab[-1];Rd=np.array(det['R']);Pd=np.array(det['P']);bodies=[(q['prism'],ConvexHull(q['vertices_mm_physical_frame']).equations) for q in old['geometry']['prism_bodies']]
  for nm in [200,400,600]:
   w=nm/1000;m=round(old['work_order_factor']/(w*.079));g.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=m;s.SystemData.Wavelengths.GetWavelength(1).Wavelength=w;s.UpdateStatus();orig,di,meta=replay.full_source(cfg,37);raw={q['name']:nc.batch(Z,s,orig,di,q['surface']) for q in tab};first,cause,law=audit(tab,bodies,orig,raw,w,m,material);np.savez_compressed(OUT/f'native_physical_bundle_{nm}nm.npz',source=orig,direction=di,meta=meta,first_loss_index=first,first_loss_cause=cause,**raw)
   for j in range(1,6):
    sel=meta[:,0]==j;reached=sel&(first==len(tab)+1);u,cnt=np.unique(cause[sel],return_counts=True);r['audits'].append({'wavelength_nm':nm,'order':m,'j':j,'core_nodes':37,'pupil_nodes':61,'rays':int(sel.sum()),'reached':int(reached.sum()),'power_fraction':float(meta[reached,1].sum()),'first_loss_counts':dict(zip(u.tolist(),cnt.tolist()))})
   r.setdefault('law_summaries',[]).append({'wavelength_nm':nm,'laws':law})
   source=np.array([[0.,y,0.] for y in cfg['fiber_y_mm']]);dire=np.tile([0.,0.,1.],(5,1));samples={}
   for delta in [-.01,-.005,0,.005,.01]:
    s.SystemData.Wavelengths.GetWavelength(1).Wavelength=(nm+delta)/1000;s.UpdateStatus();ar=nc.batch(Z,s,source,dire,named['Fixed_8192_detector']);samples[delta]=(ar[:,3:6]-Pd)@Rd
   for j in range(5):
    d1=(samples[.01][j,:2]-samples[-.01][j,:2])/.02;d2=(samples[.005][j,:2]-samples[-.005][j,:2])/.01;tan=d2/np.linalg.norm(d2);r['dispersion'].append({'wavelength_nm':nm,'order':m,'j':j+1,'center_xy_mm':samples[0][j,:2].tolist(),'derivative_mm_per_nm':d2.tolist(),'norm_mm_per_nm':float(np.linalg.norm(d2)),'tangent':tan.tolist(),'relative_step_difference':float(np.linalg.norm(d1-d2)/np.linalg.norm(d2)),'nm_per_9um_along_tangent':float(.009/np.linalg.norm(d2))})
   dump(OUT/'checkpoint.json',r);print(f'physics_and_dispersion_nm={nm}',flush=True)
  writecsv(OUT/'first_loss_power.csv',[{**q,'first_loss_counts':json.dumps(q['first_loss_counts'])} for q in r['audits']]);writecsv(OUT/'local_dispersion.csv',[{**q,'center_xy_mm':json.dumps(q['center_xy_mm']),'derivative_mm_per_nm':json.dumps(q['derivative_mm_per_nm']),'tangent':json.dumps(q['tangent'])} for q in r['dispersion']]);r['limits']='37 complete-core area nodes x61 angular nodes; three representative wavelengths only. No PSF/FWHM or fullband qualification.'
  dump(OUT/'continuation.json',{'task_id':nc.TASK,'report_id':nc.REPORT,'phase':'P2','status':'physics audit and fixed-order local dispersion executed','next':'complete-core native Huygens plus 9um pixel area integration; repair candidate as evidence requires','input_model':old['model_path']})
 except Exception:r['errors'].append(traceback.format_exc())
 finally:
  if app is not None:app.CloseApplication();r['owned_application_closed']=True
  r['finished_utc']=datetime.now(timezone.utc).isoformat();dump(OUT/'biconic_physics_and_dispersion.json',r)
 print(json.dumps({'errors':r['errors'],'audits':r['audits'],'dispersion':r['dispersion']},ensure_ascii=False));return int(bool(r['errors']))
if __name__=='__main__':raise SystemExit(main())
