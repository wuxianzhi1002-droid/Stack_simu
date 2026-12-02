"""Forward physics/first-loss audit of native conical candidate, no new tracing."""
import sys,json,csv,hashlib,importlib.util
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name;IN=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v20'
P=C.with_name('multifiber_echelle_zemax_20261101_v17')/'diagnose_native_geometry.py';sp=importlib.util.spec_from_file_location('physical_helpers_v17',P);h=importlib.util.module_from_spec(sp);sp.loader.exec_module(h)
def writecsv(p,a):
 if a:
  with p.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(a[0]));w.writeheader();w.writerows(a)
def main():
 r=json.loads((IN/'native_p1_seed_report.json').read_text(encoding='utf-8'));tab=json.loads((IN/'surface_table.json').read_text(encoding='utf-8'));T={q['name']:q for q in tab};names=list(T);inds={q['name']:q['surface'] for q in r['poses']};bodies=[(q['prism'],ConvexHull(np.array(q['vertices_mm_physical_frame'])).equations) for q in r['geometry']['prism_bodies']]
 rows=[];losses=[];detrows=[];goodworking=0;totalworking=0
 for case in r['cases']:
  w=case['wavelength_um'];m=case['order'];ni=h.index(r['geometry']['material'],w)
  for j in range(5):
   ps=[np.array([0.,[-1.6,-.8,0,.8,1.6][j],0])]+[np.array(case['rays'][name][j][3:6]) for name in names];raw=np.array([case['rays'][name][j][:3] for name in names]);first=len(ps);cause='';work=case['working_order']
   for k,name in enumerate(names):
    if raw[k,1]!=0 and k+1<first:first=k+1;cause=f'native_error_{int(raw[k,1])}_at_{name}'
    if raw[k,2]!=0 and inds[name]==int(raw[k,2]) and k+1<first:first=k+1;cause=f'native_aperture_{name}'
   for k in range(min(len(ps)-1,first)):
    frm='SOURCE' if k==0 else names[k-1];to=names[k];a,b=ps[k:k+2]
    for name,q in T.items():
     if name in [frm,to] or name.startswith('P'):continue
     if h.intersects(q,a,b) and k+1<first:first=k+1;cause=f'finite_surface_{name}_on_{frm}->{to}'
    for num,eq in bodies:
     if frm==f'P{num}_entry' and to==f'P{num}_exit':continue
     if h.volume_hit(eq,a,b) and k+1<first:first=k+1;cause=f'finite_prism{num}_body_on_{frm}->{to}'
   for k,name in enumerate(names[:-1],1):
    if k+1>=first:break
    q=T[name];p=ps[k];din=h.unit(p-ps[k-1]);observed=h.unit(ps[k+1]-p);R=np.array(q['R']);local=R.T@(p-np.array(q['P']));normal=R[:,2]
    if q['material']=='MIRROR' and name!='Echelle_79lpm':normal=R@h.unit(np.array([-local[0]/q['radius'],-local[1]/q['radius'],1.]));expected=din-2*(din@normal)*normal
    elif name=='Echelle_79lpm':
     dl=R.T@din;t=dl[:2].copy();t[1]+=m*w*.079;expected=R@np.array([*t,-np.sign(dl[2])*np.sqrt(max(0,1-t@t))])
    elif name.endswith('_entry'):expected=h.refract(din,normal,1,ni)
    elif name.endswith('_exit'):expected=h.refract(din,normal,ni,1)
    else:expected=din
    forward=float((ps[k+1]-p)@expected);err=h.angle(expected,observed)
    rows.append({'wavelength_nm':w*1000,'order':m,'j':j+1,'working_order':work,'surface':name,'law_error_rad':err,'forward_mm':forward,'physical_OPL_mm':float(np.linalg.norm(ps[k+1]-p))*(ni if name.endswith('_entry') else 1)})
    if forward<=0 or err>1e-7:first=k+1;cause=f'nonforward_or_law_{name}';break
   R=np.array(T[names[-1]]['R']);P=np.array(T[names[-1]]['P']);xy=R.T@(ps[-1]-P)
   detrows.append({'wavelength_nm':w*1000,'order':m,'j':j+1,'working_order':work,'physical_reached_detector':first==len(ps),'x_mm':float(xy[0]),'y_mm':float(xy[1]),'first_loss':cause or 'none'})
   if first<len(ps):losses.append({'wavelength_nm':w*1000,'order':m,'j':j+1,'working_order':work,'first_loss_surface_index':first,'cause':cause})
   if work:totalworking+=1;goodworking+=int(first==len(ps))
 OUT.mkdir(parents=True,exist_ok=True);writecsv(OUT/'first_loss.csv',losses);writecsv(OUT/'physical_laws.csv',rows);writecsv(OUT/'detector_coordinates.csv',detrows)
 writecsv(OUT/'surface_table.csv',[{'name':q['name'],'type':q['type'],'radius_mm':q['radius'],'conic':q['conic'],'material':q['material'],'origin_source_mm':json.dumps(q['P']),'rotation_source':json.dumps(q['R']),'finite_aperture':json.dumps(q['aperture'])} for q in tab])
 summary={'task_id':r['task_id'],'report_id':r['report_id'],'input_version':'v20','entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'input_sha256':hashlib.sha256((IN/'native_p1_seed_report.json').read_bytes()).hexdigest(),'actual_geometry_fixed':r['all_geometry_hashes_equal'],'law_comparisons_before_first_loss':len(rows),'max_law_error_before_first_loss_rad':max(q['law_error_rad'] for q in rows),'min_forward_before_first_loss_mm':min(q['forward_mm'] for q in rows),'working_chiefs_reached_detector':goodworking,'working_chiefs_total':totalworking,'working_first_loss_causes':sorted(set(q['cause'] for q in losses if q['working_order'])),'all_first_loss_causes':sorted(set(q['cause'] for q in losses)),'limits':'Representative centers only; lost nonworking rays stop at first obstruction and do not imply failed useful coverage.'}
 (OUT/'physical_audit.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary))
if __name__=='__main__':main()
