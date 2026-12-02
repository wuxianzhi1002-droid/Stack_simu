from pathlib import Path
import json, hashlib
import numpy as np
root=Path('work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7')
cpu_dir=root/'v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p401_s3'
gpu_dir=root/'v57_gpu_migration_v1/fullcore_p401_365p5nm_m61_nr32_np64_p401_s3_gpu'
cpu_cp=cpu_dir/'checkpoint.json';gpu_cp=gpu_dir/'checkpoint.json';cpu_res=cpu_dir/'result.json';gpu_res=gpu_dir/'result.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def fwhm(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);pk=int(np.argmax(y));h=float(y[pk]/2)
    L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
    if L is None or R is None:return {'fwhm_um':None,'peak_index':pk}
    xl=float(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]));xr=float(x[R]+(y[R]-h)*(x[R+1]-x[R])/(y[R+1]-y[R]))
    return {'fwhm_um':xr-xl,'left_um':xl,'right_um':xr,'peak_index':pk}
cpu=json.loads(cpu_cp.read_text(encoding='utf-8'));gpu=json.loads(gpu_cp.read_text(encoding='utf-8'));cs=json.loads(cpu_res.read_text(encoding='utf-8'));gs=json.loads(gpu_res.read_text(encoding='utf-8'))
cr={int(z['node']):z for z in cpu['node_results']};gr={int(z['node']):z for z in gpu['node_results']};cn=sorted(cr);gn=sorted(gr);assert cn==gn and len(cn)==37,(cn,gn)
node_rows=[]
for n in cn:
    a,b=cr[n],gr[n];assert a['pixel_map_shape']==b['pixel_map_shape']
    p0=np.asarray(a['pixel_map'],float);p1=np.asarray(b['pixel_map'],float);y0=np.asarray(a['profile'],float);y1=np.asarray(b['profile'],float)
    x0=np.asarray(cs['profile_x_um'],float);x1=np.asarray(gs['profile_x_um'],float);dp=np.abs(p0-p1);dy=np.abs(y0-y1);pk=max(float(np.max(np.abs(p0))),1e-300);yp=max(float(np.max(np.abs(y0))),1e-300);mask=np.abs(y0)>1e-8*yp
    f0=fwhm(x0,y0);f1=fwhm(x1,y1);fd=abs(f0['fwhm_um']-f1['fwhm_um']) if f0['fwhm_um'] is not None and f1['fwhm_um'] is not None else None
    node_rows.append({'node':n,'area_weight_cpu':float(a['area_weight']),'area_weight_gpu':float(b['area_weight']),'pixel_shape':list(p0.shape),'pixel_peak_relative_max':float(dp.max()/pk),'pixel_rmse_relative_peak':float(np.sqrt(np.mean(dp**2))/pk),'profile_relative_max_mask':float(np.max(dy[mask]/np.maximum(np.abs(y0[mask]),1e-300))),'profile_x_max_delta_um':float(np.max(np.abs(x0-x1))),'fwhm_cpu_um':f0['fwhm_um'],'fwhm_gpu_um':f1['fwhm_um'],'fwhm_delta_um':fd,'fwhm_delta_nm_at_dispersion':fd/5442.759 if fd is not None else None})
cp=np.asarray(cs['weighted_fullcore_pixel_map'],float);gp=np.asarray(gs['weighted_fullcore_pixel_map'],float);cy=np.asarray(cs['weighted_extracted_profile'],float);gy=np.asarray(gs['weighted_extracted_profile'],float);cx=np.asarray(cs['profile_x_um'],float);gx=np.asarray(gs['profile_x_um'],float)
dp=np.abs(cp-gp);dy=np.abs(cy-gy);pk=max(float(np.max(np.abs(cp))),1e-300);yp=max(float(np.max(np.abs(cy))),1e-300);mask=np.abs(cy)>1e-8*yp;f0=fwhm(cx,cy);f1=fwhm(gx,gy);fd=abs(f0['fwhm_um']-f1['fwhm_um'])
summary={'cpu_checkpoint_sha256':sha(cpu_cp),'gpu_checkpoint_sha256':sha(gpu_cp),'cpu_result_sha256':sha(cpu_res),'gpu_result_sha256':sha(gpu_res),'cpu_nodes':cn,'gpu_nodes':gn,'nodes_complete_and_matching':cn==gn and len(cn)==37,'node_max_pixel_peak_relative_error':max(x['pixel_peak_relative_max'] for x in node_rows),'node_max_profile_relative_error_mask':max(x['profile_relative_max_mask'] for x in node_rows),'node_max_fwhm_delta_um':max(x['fwhm_delta_um'] for x in node_rows if x['fwhm_delta_um'] is not None),'node_max_fwhm_delta_nm':max(x['fwhm_delta_nm_at_dispersion'] for x in node_rows if x['fwhm_delta_nm_at_dispersion'] is not None),'weighted_fullcore_pixel_peak_relative_error':float(dp.max()/pk),'weighted_fullcore_pixel_rmse_relative_peak':float(np.sqrt(np.mean(dp**2))/pk),'weighted_profile_relative_error_mask':float(np.max(dy[mask]/np.maximum(np.abs(cy[mask]),1e-300))),'weighted_profile_x_max_delta_um':float(np.max(np.abs(cx-gx))),'weighted_fwhm_cpu_um':f0['fwhm_um'],'weighted_fwhm_gpu_um':f1['fwhm_um'],'weighted_fwhm_delta_um':fd,'weighted_fwhm_delta_nm_at_dispersion':fd/5442.759,'node_rows':node_rows}
out=gpu_dir/'cpu_gpu_fullcore_comparison.json';out.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in summary.items() if k!='node_rows'},ensure_ascii=False,indent=2));print('comparison_path',out,'sha256',sha(out))
