from pathlib import Path
import importlib.util,json,hashlib,time,math
import numpy as np
ROOT=Path.cwd();CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7';RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7';OUT=RES/'v57_f5m61_phase_ray_consistency_v1';OUT.mkdir(parents=True,exist_ok=True)
sp=importlib.util.spec_from_file_location('pilot',CODE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(sp);sp.loader.exec_module(w)
TAB=RES.parents[0]/'multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(TAB.read_text(encoding='utf-8'));nodes=[x for x in tab['nodes'] if int(x['fiber'])==5];org=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in nodes]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in nodes]),0.])
LAM=365.5;ORDER=61;nr,nphi=64,128;dirs,_=w.angle_rule(nr,nphi,w.CFG['na']);uv=dirs[:,:2]/w.CFG['na'];cam=w.SURF['Camera_OAP'];det=w.SURF['Fixed_8192_detector'];camR=np.asarray(cam['R']);detR=np.asarray(det['R']);detP=np.asarray(det['P']);qxy=np.asarray(w.chief_detector(org,LAM/1000.,ORDER)['xy']);q0=detP+np.r_[qxy,0.]@detR.T
local=[];points=[];opls=[];dout=[];fails={};start=time.time()
for d in dirs:
 q=w.trace_path(org,d,LAM/1000.,ORDER)
 if q['status']!='ok':fails[q['status']]=fails.get(q['status'],0)+1;continue
 local.append(q['hits'][-1]['local'][:2]);points.append(q['hits'][-1]['p']);opls.append(q['opl_mm']);dout.append(q['direction'])
local=np.asarray(local);P=np.asarray(points);O=np.asarray(opls);D=np.asarray(dout);uv=uv[:len(O)] # no failures in prior route; preserve strict check below
if len(O)!=len(dirs):raise RuntimeError(f'unexpected failed rays {fails}; order-preserving uv reconstruction needed')
r0=np.linalg.norm(q0[None,:]-P,axis=1);W=O+r0;W-=np.mean(W);
def terms_for(deg):return [(i,t-i) for t in range(deg+1) for i in range(t,-1,-1)]
def design(u,v,terms):return np.column_stack([u**i*v**j for i,j in terms])
def deriv(u,v,c,terms,axis):
 out=np.zeros(len(u))
 for cc,(i,j) in zip(c,terms):
  if axis==0 and i:out+=cc*i*u**(i-1)*v**j
  if axis==1 and j:out+=cc*j*u**i*v**(j-1)
 return out
terms=terms_for(8);A=design(uv[:,0],uv[:,1],terms);keep=np.arange(len(W))%5!=0;hold=~keep
cW=np.linalg.lstsq(A[keep],W[keep],rcond=None)[0];cxy=np.linalg.lstsq(A[keep],local[keep],rcond=None)[0]
# local-coordinate mapping Jacobian and OPD gradients at holdout ray samples
predlocal=A[hold]@cxy;xyerr=(predlocal-local[hold])*1000
u=uv[hold,0];v=uv[hold,1];dWdu=deriv(u,v,cW,terms,0);dWdv=deriv(u,v,cW,terms,1)
dxdu=deriv(u,v,cxy[:,0],terms,0);dxdv=deriv(u,v,cxy[:,0],terms,1);dydu=deriv(u,v,cxy[:,1],terms,0);dydv=deriv(u,v,cxy[:,1],terms,1)
# Surface tangent vectors and derivative of r0 over normalized direction coordinates.
X=predlocal[:,0];Y=predlocal[:,1];cx,cy,kx,ky=w.g.curvatures(cam);sv,gx,gy=np.array([w.g.sag_gradient(x,y,cx,cy,kx,ky)[0:3] for x,y in zip(X,Y)]).T
Tx=(camR@np.column_stack((np.ones(len(X)),np.zeros(len(X)),gx)).T).T;Ty=(camR@np.column_stack((np.zeros(len(X)),np.ones(len(X)),gy)).T).T
Pfit=cam['P']+(camR@np.column_stack((X,Y,sv)).T).T;rv=q0[None,:]-Pfit;rr=np.linalg.norm(rv,axis=1);
dPdu=(camR@np.column_stack((dxdu,dydu,gx*dxdu+gy*dydu)).T).T;dPdv=(camR@np.column_stack((dxdv,dydv,gx*dxdv+gy*dydv)).T).T
drdu=-np.einsum('ij,ij->i',rv/rr[:,None],dPdu);drdv=-np.einsum('ij,ij->i',rv/rr[:,None],dPdv)
dOdu=dWdu-drdu;dOdv=dWdv-drdv
# Convert gradient in normalized u,v to physical local x,y via inverse-transpose Jacobian.
grad=np.empty((len(u),2));raytan=np.empty_like(grad);fitidx=np.flatnonzero(hold)
for j,idx in enumerate(fitidx):
 J=np.array([[dxdu[j],dxdv[j]],[dydu[j],dydv[j]]]);grad[j]=np.linalg.solve(J.T,np.array([dOdu[j],dOdv[j]]));raytan[j]=[np.dot(D[idx],Tx[j]),np.dot(D[idx],Ty[j])]
plus=np.linalg.norm(grad-raytan,axis=1);minus=np.linalg.norm(grad+raytan,axis=1)
# Reconstruct sensor intersections and dispersion coordinate for holdout ray comparisons.
dh=np.array([-0.9992241303737127,-0.0393844801780821]);center=[]
for idx in fitidx:
 q=w.trace_path(org,dirs[idx],LAM/1000.,ORDER);p=np.asarray(q['hits'][-1]['p']);d=np.asarray(q['direction']);t=np.dot(detP-p,detR[:,2])/np.dot(d,detR[:,2]);xy=detR.T@(p+t*d-detP);center.append(float((xy[:2]-qxy)@dh*1000))
summary={'identity':'same v57 F5 365.5nm m61 ray input; test OPD phase-gradient/sign against geometric outgoing direction','source_table_sha256':hashlib.sha256(TAB.read_bytes()).hexdigest().upper(),'task_zmx_sha256':hashlib.sha256(w.MODEL.read_bytes()).hexdigest().upper(),'helper_sha256':hashlib.sha256((CODE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper(),'nr_nphi':[nr,nphi],'rays':len(O),'failures':fails,'fit_degree':8,'holdout':'ray indices mod 5 == 0','OPDfield':'W=OPL_mm + distance_to_chief_mm; subtract fitted distance_to_chief to recover OPL; all lengths mm, gradients dimensionless','map_holdout_p95_um':float(np.quantile(np.linalg.norm(xyerr,axis=1),.95)),'map_holdout_max_um':float(np.max(np.linalg.norm(xyerr,axis=1))),'raydispersion_sensor_um_quantiles':{str(q):float(np.quantile(center,q)) for q in [0,.05,.5,.95,1]},'gradient_vs_outgoing_tangent_residual_plus_quantiles':{str(q):float(np.quantile(plus,q)) for q in [.5,.95,.99,1]},'gradient_vs_outgoing_tangent_residual_minus_quantiles':{str(q):float(np.quantile(minus,q)) for q in [.5,.95,.99,1]},'grad_component_median':np.median(grad,axis=0).tolist(),'ray_tangent_component_median':np.median(raytan,axis=0).tolist(),'elapsed_s':time.time()-start}
p=OUT/'phase_ray_consistency.json';p.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8');print(json.dumps(summary,indent=2));print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper())
