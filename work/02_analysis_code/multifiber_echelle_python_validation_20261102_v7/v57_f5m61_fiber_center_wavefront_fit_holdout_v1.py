from pathlib import Path
import importlib.util,json,hashlib,time
import numpy as np
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';sp=importlib.util.spec_from_file_location('w',CODE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w)
TAB=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(TAB.read_text(encoding='utf-8'));src=[x for x in tab['nodes'] if int(x['fiber'])==5];org=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in src]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in src]),0.])
LAM=365.5;ORDER=61;NA=w.CFG['na'];center=w.chief_detector(org,LAM/1000,ORDER);det=w.SURF['Fixed_8192_detector'];q0=det['P']+np.r_[center['xy'],0.]@det['R'].T
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_fiber_center_wavefront_fit_holdout_v1';out.mkdir(parents=True,exist_ok=True)
def terms_for(deg):return [(i,t-i) for t in range(deg+1) for i in range(t,-1,-1)]
def design(u,v,terms):return np.column_stack([u**i*v**j for i,j in terms])
def stats(a):
 a=np.asarray(a);return {'rms':float(np.sqrt(np.mean(a*a))),'p50_abs':float(np.quantile(np.abs(a),.5)),'p95_abs':float(np.quantile(np.abs(a),.95)),'max_abs':float(np.max(np.abs(a)))}
start=time.time();levels=[]
for nr,nphi in [(64,128),(128,256),(256,512)]:
 p=w.pupil_data(org,LAM,ORDER,nr,nphi);dire,wt=w.angle_rule(nr,nphi,NA);uv=dire[:,:2]/NA;loc=np.asarray(p['local'])[:,:2];P=np.asarray(p['points']);W=np.asarray(p['opls'])+np.linalg.norm(q0[None,:]-P,axis=1);W-=np.average(W,weights=p['weights']);keep=np.arange(len(uv))%5!=0;hold=~keep;entry={'grid':[nr,nphi],'rays':len(uv),'accepted':int(len(P)),'ray_failures':p['fail'],'source_center_mm':org.tolist(),'models':[]}
 for deg in [6,8,10]:
  terms=terms_for(deg);A=design(uv[:,0],uv[:,1],terms);cx=np.linalg.lstsq(A[keep],loc[keep],rcond=None)[0];cw=np.linalg.lstsq(A[keep],W[keep],rcond=None)[0];xy=A[hold]@cx;opd=A[hold]@cw-W[hold]
  entry['models'].append({'degree':deg,'nterms':len(terms),'map_holdout_um':stats((xy-loc[hold])*1000),'opd_holdout_nm':stats(opd*1e6),'phase_holdout_rad_p95':float(np.quantile(np.abs(opd)*1e6/LAM*2*np.pi,.95))})
 levels.append(entry);cp={'identity':'v57 physical F5 fiber-center ray-map and OPD polynomial fit audit; train 80%, heldout 20%, diagnostic only','source_center_definition':'median(source_table field_x-offset_x, field_y-offset_y) across F5 nodes','source_table_sha256':hashlib.sha256(TAB.read_bytes()).hexdigest().upper(),'wavefront_code_sha256':hashlib.sha256((CODE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper(),'wavelength_nm':LAM,'order':ORDER,'na':NA,'chief_detector_xy_mm':center['xy'].tolist(),'levels':levels,'elapsed_s':time.time()-start,'limits':['holdout tests interpolation at same wavelength only','does not validate amplitude/Jacobian, diffraction integral, complete fiber, pixel integration, or fixed extraction']};(out/'checkpoint.json').write_text(json.dumps(cp,indent=2)+'\n',encoding='utf-8');print(json.dumps({'grid':[nr,nphi],'models':entry['models'],'elapsed_s':round(cp['elapsed_s'],1)}),flush=True)
cp['elapsed_s']=time.time()-start;(out/'result.json').write_text(json.dumps(cp,indent=2)+'\n',encoding='utf-8');print('RESULT_SHA256',hashlib.sha256((out/'result.json').read_bytes()).hexdigest().upper(),flush=True)
