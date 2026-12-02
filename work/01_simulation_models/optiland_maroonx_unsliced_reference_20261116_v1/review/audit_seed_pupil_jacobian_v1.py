from pathlib import Path
import importlib.util,math,json,time
import numpy as np
T=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('seeds',T/'review/axis_seed_search_v1.py');S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S);R=S.R

def directions(d,L,m,P,model):
 a=math.radians(P['blaze']);q=d[...,:2].copy();q[...,0]+=m*L*P['density']*1e-6
 rad=1-np.sum(q*q,axis=-1);out=np.column_stack([q,np.sqrt(np.maximum(rad,0))]);out[rad<=0]=np.nan
 axis=np.array([math.sin(a),0,math.cos(a)]);ux=np.array([math.cos(a),0,-math.sin(a)]);uy=np.array([0,1,0])
 t=np.column_stack([out@ux,out@uy])*P['compression'];rad2=1-np.sum(t*t,axis=-1)
 local=np.column_stack([t,np.sqrt(np.maximum(rad2,0))]);local[rad2<=0]=np.nan
 return S.cross(local,L,model)

def pupil(P,model,band,nodes=5):
 a=math.radians(P['blaze']);d0=np.array([-math.sin(a),0,-math.cos(a)]);bx=np.array([-math.cos(a),0,math.sin(a)]);by=np.array([0,1,0])
 fields=[]
 for f in range(1,6):
  for x,y in [(0,0),(.1,0),(-.1,0),(0,.1),(0,-.1)]:fields.append([x,(f-3)*P['pitch']+y])
 fields=np.asarray(fields)*P['relay_M'];tx=np.tan(fields[:,0]/P['fcol']);ty=np.tan(fields[:,1]/P['fcol'])
 din=R.unit(d0+tx[:,None]*bx+ty[:,None]*by);px=din@bx;py=din@by
 LS=[];MS=[]
 for m,l,h in R.science(P,band):
  LS.extend(np.linspace(l,h,nodes));MS.extend([m]*nodes)
 L=np.repeat(LS,len(fields));m=np.repeat(MS,len(fields));p1=np.tile(px,len(LS));p2=np.tile(py,len(LS))
 camera_axis=S.cross(np.array([[0.,0.,1.]]),np.array([sum(band)/2]),model)[0]
 if not np.isfinite(camera_axis).all():return {'valid':False,'reason':'camera reference evanescent'}
 U=np.array([1.,0.,0.]);V=np.cross(camera_axis,U)
 def project(u,v):
  d=u[:,None]*bx+v[:,None]*by+np.sqrt(1-u*u-v*v)[:,None]*d0
  o=directions(d,L,m,P,model)
  return np.column_stack([o@U,o@V])
 eps=1e-7
 J=np.stack([(project(p1+eps,p2)-project(p1-eps,p2))/(2*eps),(project(p1,p2+eps)-project(p1,p2-eps))/(2*eps)],axis=-1)
 good=np.isfinite(J).all(axis=(1,2))
 if not good.all():return {'valid':False,'invalid_samples':int((~good).sum()),'total_samples':len(J)}
 sv=np.linalg.svd(J,compute_uv=False);smin=sv[:,-1];i=int(np.argmin(smin));ratio=float(smin[i]/P['compression'])
 needed=2/ratio;choices=[f for f in [2,2.8,4,5.6,8] if f>=needed*(1+1e-4)]
 return {'valid':True,'input_to_camera_angular_sigma_min':float(smin[i]),'min_pupil_F_ratio_to_nominal':ratio,'nominal_F_min_for_effective_F2':needed,'selected_nominal_F':choices[0] if choices else None,'minimum_effective_F_after_selection':None if not choices else choices[0]*ratio,'witness_lambda_nm':float(L[i]),'witness_order':int(m[i]),'witness_source_field_index':i%len(fields),'samples':len(J),'finite_difference_step':eps,'scope':'Ideal angular-Jacobian pupil inverse-transpose planning check; native finite aperture pupil tracing remains required'}

if __name__=='__main__':
 seeds=json.loads((T/'review/axis_seed_search_v1.json').read_text(encoding='utf-8'))['seeds'];rows=[];start=time.time()
 for i,s in enumerate(seeds):
  checks=[];good=True
  for arm in s['arms']:
   r=pupil(s['parameters'],arm['model'],arm['band_nm']);f=r.get('selected_nominal_F');r['axis_span_after_F_correction_mm']=None if not f else arm['axis_span_y_mm']*f/s['parameters']['camera_F'];r['axis_span_fits_8k15']=bool(f and r['axis_span_after_F_correction_mm']<=122.88)
   good &= r.get('valid',False) and r['axis_span_fits_8k15'];checks.append(r)
  rows.append({'seed_index':i,'arm_count':s['arm_count'],'pupil_checks':checks,'all_pupil_and_axis_budget_checks':bool(good)})
 (T/'review/seed_pupil_jacobian_audit_v1.json').write_text(json.dumps({'task_id':'TASK_OPTILAND_MAROONX_UNSLICED_20261116_01','runtime_s':time.time()-start,'rows':rows,'native_trace':False,'instrument_qualified':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 good=[r for r in rows if r['all_pupil_and_axis_budget_checks']]
 print(json.dumps({'seeds':len(seeds),'necessary_survivors':len(good),'survivor_arm_counts':{n:sum(r['arm_count']==n for r in good) for n in [1,2,3]},'runtime':time.time()-start,'first':good[:2]},ensure_ascii=False))
