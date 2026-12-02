from pathlib import Path
import numpy as np,json,csv,sys
p=Path(__file__).resolve().parent;degree=3;terms=[(i,j) for i in range(4) for j in range(4-i)];maps={};allrows=[];summary=[];orders=[int(x) for x in sys.argv[1:]] or list(range(44,132))
for m in orders:
 choices=([p/'order_044_native_merged_v1.npz'] if m==44 else [])+[p/f'order_{m:03d}_native_v4p3.npz',p/f'order_{m:03d}_native_v2p3.npz'];target=next((x for x in choices if x.exists()),None);assert target is not None,(m,choices);z=np.load(target);w=z['wavelength_nm'];xy=z['calibration_coords_mm'].reshape(17,5,96,2);valid=z['calibration_valid'].reshape(17,5,96);weights=z['calibration_pupil_weights'].reshape(5,96);heights=z['calibration_height_um'].reshape(5,96)[:,0];assert valid.all() and np.allclose(weights.sum(axis=1),1)
 centroid=np.sum(xy*weights[None,:,:,None],axis=2);train=np.arange(0,17,2);held=np.arange(1,17,2);trainxy=centroid[train].reshape(-1,2);trainlam=np.repeat(w[train],5);origin=trainxy.mean(0);scale=np.ptp(trainxy,axis=0)/2;lc=(trainlam.min()+trainlam.max())/2;ls=(trainlam.max()-trainlam.min())/2
 def design(q):
  x=(np.asarray(q)-origin)/scale;return np.column_stack([x[:,0]**i*x[:,1]**j for i,j in terms])
 coef=np.linalg.lstsq(design(trainxy),(trainlam-lc)/ls,rcond=None)[0];maps[m]={'origin':origin.tolist(),'scale':scale.tolist(),'lambda_center':float(lc),'lambda_scale':float(ls),'terms':terms,'coef':coef.tolist(),'lo':float(trainlam.min()),'hi':float(trainlam.max())};errors=[];pix=[]
 for k in range(17):
  for j in range(5):
   xy0=centroid[k,j];scaled=(xy0-origin)/scale;pred=float(design(xy0[None,:])[0]@coef*ls+lc);err=pred-w[k];grad=np.zeros(2)
   for c,(a,b) in zip(coef,terms):
    if a:grad[0]+=c*a*scaled[0]**(a-1)*scaled[1]**b/scale[0]*ls
    if b:grad[1]+=c*b*scaled[0]**a*scaled[1]**(b-1)/scale[1]*ls
   pixel_error=float(err/(.0135*np.linalg.norm(grad))) if np.linalg.norm(grad)>0 else float('nan');allrows.append({'order_m':m,'node_index':k,'fit_node':int(k%2==0),'wavelength_nm':float(w[k]),'slit_height_um':float(heights[j]),'u_mm':float(xy0[0]),'v_mm':float(xy0[1]),'lambda_pred_nm':pred,'lambda_error_nm':float(err),'equivalent_normal_pixel_error':pixel_error})
   if k%2:errors.append(err);pix.append(pixel_error)
 summary.append({'order_m':m,'fit_points':45,'heldout_points':40,'heldout_lambda_max_abs_nm':float(np.max(np.abs(errors))),'heldout_lambda_rms_nm':float(np.sqrt(np.mean(np.square(errors)))),'heldout_max_abs_normal_pixel':float(np.max(np.abs(pix)))})
(p/'wavelength_solution.json').write_text(json.dumps(maps,indent=2),encoding='utf8');(p/'stage2_wavelength_fit_summary_v3.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
with (p/'stage2_calibration_centroids_v3.csv').open('w',encoding='utf8',newline='') as h:
 wr=csv.DictWriter(h,fieldnames=allrows[0].keys());wr.writeheader();wr.writerows(allrows)
print(json.dumps(summary,indent=2))
