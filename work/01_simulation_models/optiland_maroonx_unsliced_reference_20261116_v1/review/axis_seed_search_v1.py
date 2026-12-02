from pathlib import Path
import importlib.util,math,json,itertools,time,hashlib
import numpy as np
T=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('ref',T/'review/angular_reference_kernel_v2.py');R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)

def cross(d,L,model):
 n=R.index(L);a=math.radians(model['apex']);i=math.radians(model['incidence'])
 N1=np.array([0,-math.sin(i),math.cos(i)]);N2=np.array([0,math.sin(a-i),math.cos(a-i)])
 inside=R.refract(d,N1,1/n);phase=None
 if model['g']:
  phase=(model['q']*L*1e-6*model['g'])[...,None]*np.array([0,-math.cos(a-i),math.sin(a-i)])
 return R.refract(inside,N2,n,phase)

def axis_check(P,model,band,N=24):
 a=math.radians(P['blaze']);K=2e6*math.sin(a)/P['density']
 ms=np.array([m for m,_,_ in R.science(P,band) if band[0]<=K/m<=band[1]])
 if len(ms)<2:return None
 ph=np.linspace(0,2*math.pi,N,endpoint=False)
 x=.1*np.cos(ph)[None,:]*P['relay_M'];y=((np.arange(1,6)[:,None]-3)*P['pitch']+.1*np.sin(ph)[None,:])*P['relay_M']
 tx=np.broadcast_to(np.tan(x/P['fcol']),y.shape);ty=np.tan(y/P['fcol'])
 d0=np.array([-math.sin(a),0,-math.cos(a)]);bx=np.array([-math.cos(a),0,math.sin(a)]);by=np.array([0,1,0])
 din=R.unit(d0+tx[...,None]*bx+ty[...,None]*by)
 wavelengths=(math.sin(a)*np.sqrt(1-din[...,1]**2)-din[...,0])[None,:,:]/(ms[:,None,None]*P['density']*1e-6)
 sy=din[...,1]*P['compression'];rad=1-sy*sy
 if np.any(rad<=0):return None
 incoming=np.stack([np.zeros_like(sy),sy,np.sqrt(rad)],axis=-1)
 with np.errstate(invalid='ignore',divide='ignore'):
  out=cross(incoming,wavelengths,model)
  axis=cross(np.array([[0.,0.,1.]]),np.array([sum(band)/2]),model)[0]
  if not np.isfinite(axis).all() or not np.isfinite(out).all():return None
  vy=np.cross(axis,np.array([1.,0.,0.]));den=out@axis
  if np.any(den<=0):return None
  yy=P['fcam']*(out@vy)/den
 lo=yy.min(-1).reshape(-1);hi=yy.max(-1).reshape(-1)
 order=np.argsort(lo);runhi=hi[order[0]];runid=int(order[0]);gap=math.inf;wit=None
 for j in order[1:]:
  val=float(lo[j]-runhi)
  if val<gap:gap=val;wit=[runid,int(j)]
  if hi[j]>runhi:runhi=hi[j];runid=int(j)
 pairs=[[int(ms[j//5]),int(j%5+1)] for j in wit]
 return {'minimum_axis_gap_pixels':gap/(P['pixel']/1000),'axis_span_y_mm':float(max(hi)-min(lo)),'witness':pairs,'full_center_order_count':len(ms),'source_boundary_samples':N,'band_nm':list(band),'model':model,'scope':'x=0 necessary geometry test only; not full CCD clearance or native optics'}

if __name__=='__main__':
 models=[{'kind':'prism','apex':A,'incidence':i,'g':0,'q':0} for A in [30,45,60,70] for i in [20,40,60,75]]
 models += [{'kind':'surface_grism','apex':A,'incidence':i,'g':g,'q':q} for A,i in [(30,15),(60,30)] for g in [200,400,600,1000,1600,2000] for q in [-1,1]]
 partitions={1:[[200,600]],2:[[200,300,600],[200,350,600],[200,400,600]],3:[[200,250,400,600],[200,300,450,600],[200,250,350,600],[200,300,400,600]]}
 seeds=[];cases=0;start=time.time();progress=T/'review/axis_seed_search_progress_v1.json'
 for b,g,scale in itertools.product([46,63.4,76],[31.6,54.49,79,120,200],[1,1.5,2,3,4,6,8]):
  P=R.parameters(blaze=b,density=g,entrance_F=12,compression=1,camera_F=2,pitch=.45,pixel=15)
  for k in ['fcol','D','fcam','grating_projected_length']:P[k]*=scale
  P['focal_scale']=scale
  for n,schemes in partitions.items():
   for bounds in schemes:
    arms=[];valid=True
    for j in range(n):
     band=(max(200,bounds[j]-(2 if j else 0)),min(600,bounds[j+1]+(2 if j<n-1 else 0)))
     # Science grating/relay propagation and rough principal-direction detector width filter.
     bet=[]
     for m,l,h in R.science(P,band):
      for L in [l,h]:
       sb=m*L*g*1e-6-math.sin(math.radians(b))
       if abs(sb)>=1:valid=False;break
       bet.append(math.tan(math.asin(sb)-math.radians(b)))
      if not valid:break
     if not valid or not bet or P['fcam']*(max(bet)-min(bet))>122.88:valid=False;break
     choices=[]
     for model in models:
      cases+=1;r=axis_check(P,model,band)
      if r and r['minimum_axis_gap_pixels']>=2 and r['axis_span_y_mm']<=122.88:choices.append(r)
     if not choices:valid=False;break
     choices.sort(key=lambda z:(z['minimum_axis_gap_pixels']<10,z['axis_span_y_mm']))
     arms.append(choices[0])
    if valid:
     seeds.append({'parameters':dict(P),'arms':arms,'arm_count':n,'band_bounds_nm':bounds,'classification':'common-axis seed only; full finite-source map and native path still required'})
  progress.write_text(json.dumps({'evaluated_primary_configs':(b,g,scale),'cross_model_calls':cases,'axis_seeds':len(seeds),'elapsed_s':time.time()-start}),encoding='utf-8')
 result={'task_id':'TASK_OPTILAND_MAROONX_UNSLICED_20261116_01','scope':'Independent local refinement necessary seed search only; NO reference candidate PASS','models':models,'focal_scales':[1,1.5,2,3,4,6,8],'cross_model_calls':cases,'runtime_s':time.time()-start,'seeds':sorted(seeds,key=lambda s:(s['arm_count'],any(a['minimum_axis_gap_pixels']<10 for a in s['arms']),s['parameters']['grating_projected_length'])),'native_trace':False,'instrument_qualified':False}
 (T/'review/axis_seed_search_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'calls':cases,'seeds':len(seeds),'runtime_s':result['runtime_s'],'top':result['seeds'][:3]},ensure_ascii=False))
