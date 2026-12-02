from pathlib import Path
import math,json,hashlib
import numpy as np
from scipy.spatial import ConvexHull
T=Path(__file__).resolve().parents[1]
mat=json.loads((T/'executor/caf2_source_reference.json').read_text(encoding='utf-8-sig'))
def unit(v):return np.asarray(v)/np.linalg.norm(v,axis=-1,keepdims=True)
def index(L):
 w2=(np.asarray(L)/1000)**2
 return np.sqrt(1+sum(a*w2/(w2-b) for a,b in zip(mat['A'],mat['B_um2'])))
def refract(d,N,ratio,phase=None):
 N=np.asarray(N);cos=np.sum(d*N,axis=-1)
 tangent=ratio[...,None]*(d-cos[...,None]*N)
 if phase is not None:tangent=tangent+phase
 rad=1-np.sum(tangent*tangent,axis=-1)
 out=tangent+np.sqrt(np.maximum(rad,0))[...,None]*N
 out[(rad<0)|(cos<=0)]=np.nan
 return out

def cross(d,L,kind):
 # Entrance and exit normals point forward; grating vector follows negative exit tangent.
 L=np.asarray(L);n=index(L)
 A,i=(60.,30.) if kind=='prism' else (30.,15.)
 a=math.radians(A);i=math.radians(i)
 N1=np.array([0,-math.sin(i),math.cos(i)])
 N2=np.array([0,math.sin(a-i),math.cos(a-i)])
 inside=refract(d,N1,1/n)
 phase=None
 if kind!='prism':
  tangent=np.array([0,-math.cos(a-i),math.sin(a-i)])
  phase=(-1*L*1e-6*600)[...,None]*tangent
 return refract(inside,N2,n,phase)

def parameters(blaze=76.,density=79.,entrance_F=10.,compression=1.,camera_F=2.,pitch=.45,pixel=13.5):
 naacc=.22*math.sqrt(.4);naout=1/math.sqrt(1+4*entrance_F**2);M=naacc/naout
 a=math.radians(blaze);fcol=(math.sqrt(3)/2)*600*(.2*M)/(2*math.tan(a)*.04)
 D=fcol/entrance_F;fcam=camera_F*D/compression
 return dict(blaze=blaze,density=density,entrance_F=entrance_F,compression=compression,camera_F=camera_F,pitch=pitch,pixel=pixel,relay_M=M,fcol=fcol,D=D,fcam=fcam,grating_projected_length=D/math.cos(a))

def source_directions(L,m,fiber_id,phi,P):
 a=math.radians(P['blaze']);phi=np.asarray(phi)
 x=.1*np.cos(phi)*P['relay_M']
 y=((fiber_id-3)*P['pitch']+.1*np.sin(phi))*P['relay_M']
 d0=np.array([-math.sin(a),0,-math.cos(a)])
 bx=np.array([-math.cos(a),0,math.sin(a)])
 by=np.array([0,1,0])
 incoming=unit(d0+np.tan(x/P['fcol'])[...,None]*bx+np.tan(y/P['fcol'])[...,None]*by)
 t=incoming[...,:2].copy();t[...,0]+=m*L*P['density']*1e-6
 rad=1-np.sum(t*t,axis=-1)
 out=np.column_stack([t,np.sqrt(np.maximum(rad,0))]);out[rad<0]=np.nan
 # Angular sine magnification of ideal pupil compression, in common blaze-axis frame.
 axis=np.array([math.sin(a),0,math.cos(a)]);ux=np.array([math.cos(a),0,-math.sin(a)])
 trans=np.column_stack([out@ux,out@by])*P['compression']
 r=1-np.sum(trans*trans,axis=-1)
 local=np.column_stack([trans,np.sqrt(np.maximum(r,0))]);local[r<0]=np.nan
 return local

def science(P,band=(200.,600.)):
 K=2e6*math.sin(math.radians(P['blaze']))/P['density'];out=[]
 for m in range(max(1,math.ceil(K/band[1]-.5)),math.floor(K/band[0]+.5)+1):
  lo=max(band[0],K/(m+.5));hi=min(band[1],K/(m-.5))
  if hi>lo:out.append((m,lo,hi))
 return out

def mapped_group(P,kind,m,lo,hi,fiber_id,lambda_ref=400.,nodes=17,boundary=32):
 ls=np.linspace(lo,hi,nodes);phi=np.linspace(0,2*math.pi,boundary,endpoint=False)
 axis=cross(np.array([[0.,0.,1.]]),np.array([lambda_ref]),kind)[0]
 ux=unit(np.array([1.,0.,0.])-axis[0]*axis);vy=np.cross(axis,ux)
 records=[]
 for L in ls:
  d=source_directions(L,m,fiber_id,phi,P)
  o=cross(d,np.full(len(d),L),kind)
  z=o@axis
  xy=P['fcam']*np.column_stack([o@ux,o@vy])/z[:,None]
  xy[z<=0]=np.nan
  records.append(xy)
 return np.array(records),ls

def point_edge_distance(A,B):
 start=B;edge=np.roll(B,-1,axis=0)-B
 v=A[:,None,:]-start[None,:,:]
 t=np.clip(np.sum(v*edge[None,:,:],axis=-1)/np.sum(edge*edge,axis=-1)[None,:],0,1)
 return float(np.min(np.linalg.norm(v-t[...,None]*edge[None,:,:],axis=-1)))
def hull_gap(A,B):
 # Convex-hull gap is a conservative finite-node diagnostic, not proof of overlap when zero.
 for polygon in [A,B]:
  e=np.roll(polygon,-1,axis=0)-polygon
  axes=np.column_stack([-e[:,1],e[:,0]])
  for v in axes:
   a=A@v;b=B@v
   if max(a)<min(b) or max(b)<min(a):
    return min(point_edge_distance(A,B),point_edge_distance(B,A))
 return 0.

def evaluate(P,kind,band=(200.,600.),nodes=17,boundary=32):
 groups=[];invalid=0;total=0
 ref=(band[0]+band[1])/2
 for m,lo,hi in science(P,band):
  for f in range(1,6):
   xyz,ls=mapped_group(P,kind,m,lo,hi,f,ref,nodes,boundary)
   good=np.isfinite(xyz).all(axis=-1);invalid+=int((~good).sum());total+=good.size
   if good.all():
    points=xyz.reshape(-1,2);h=points[ConvexHull(points).vertices]
    groups.append({'m':m,'fiber':f,'hull':h,'bbox':[points.min(axis=0),points.max(axis=0)]})
 if not groups:return {'invalid':invalid,'total':total,'groups':0}
 allpts=np.concatenate([g['hull'] for g in groups]);mins=allpts.min(axis=0);maxs=allpts.max(axis=0)
 gaps={'same_order':math.inf,'adjacent_order':math.inf,'other_cross_order':math.inf};witness={}
 # Evaluate all pairs whose bbox could lie within the 10-pixel design target; no nearest-centre shortcut.
 margin=P['pixel']/1000*10
 for i,A in enumerate(groups):
  for B in groups[i+1:]:
   low=np.maximum(A['bbox'][0],B['bbox'][0]);high=np.minimum(A['bbox'][1],B['bbox'][1])
   boxdist=float(np.linalg.norm(np.maximum(low-high,0)))
   if boxdist>margin:continue
   kindpair='same_order' if A['m']==B['m'] else ('adjacent_order' if abs(A['m']-B['m'])==1 else 'other_cross_order')
   d=hull_gap(A['hull'],B['hull'])/(P['pixel']/1000)
   if d<gaps[kindpair]:gaps[kindpair]=d;witness[kindpair]=[[A['m'],A['fiber']],[B['m'],B['fiber']]]
 return {'invalid':invalid,'total':total,'groups':len(groups),'order_count':len(science(P,band)),'span_mm':(maxs-mins).tolist(),'global_sensor_center_offset_mm':((maxs+mins)/2).tolist(),'minimum_hull_gap_pixels_within_10px_search':{k:(v if math.isfinite(v) else '>=10 by box bound') for k,v in gaps.items()},'hull_witness':witness,'caveat':'Convex hull covers finite sampled source-boundary traces. Zero gap means conservative hull overlap, not a rigorous image-overlap proof. No source quadrature or native reflective train.'}

def cross_section_screen(P,kind,band=(200.,600.),nodes=33,boundary=32,xstep_pixels=.5):
 groups=[];invalid=0;nonmonotonic=0;total=0
 for m,lo,hi in science(P,band):
  for f in range(1,6):
   xy,ls=mapped_group(P,kind,m,lo,hi,f,(band[0]+band[1])/2,nodes,boundary)
   good=np.isfinite(xy).all(axis=-1);invalid+=int((~good).sum());total+=good.size
   if good.all():groups.append({'m':m,'fiber':f,'xy':xy})
 if not groups:return {'invalid':invalid,'total':total,'groups':0}
 pts=np.concatenate([g['xy'].reshape(-1,2) for g in groups]);mn=pts.min(0);mx=pts.max(0)
 pixel=P['pixel']/1000
 xs=np.linspace(mn[0],mx[0],max(3,math.ceil((mx[0]-mn[0])/(pixel*xstep_pixels))+1))
 for g in groups:
  low=np.full(len(xs),np.inf);high=np.full(len(xs),-np.inf)
  for j in range(boundary):
   curve=g['xy'][:,j,:];dx=np.diff(curve[:,0])
   if (dx<0).all():curve=curve[::-1]
   elif not (dx>0).all():nonmonotonic+=1;continue
   inside=(xs>=curve[0,0])&(xs<=curve[-1,0])
   v=np.interp(xs[inside],curve[:,0],curve[:,1]);low[inside]=np.minimum(low[inside],v);high[inside]=np.maximum(high[inside],v)
  g['low']=low;g['high']=high;g['valid']=np.isfinite(low)&np.isfinite(high)
  g['bbox']=[g['xy'].reshape(-1,2).min(0),g['xy'].reshape(-1,2).max(0)]
 minima={'same_order':math.inf,'adjacent_order':math.inf,'other_cross_order':math.inf};witness={};pairs=0
 margin=10*pixel
 for k,A in enumerate(groups):
  for B in groups[k+1:]:
   # If vertical whole-group boxes already have >10px gap, they cannot lower target minima.
   if max(A['bbox'][0][1]-B['bbox'][1][1],B['bbox'][0][1]-A['bbox'][1][1])>margin:continue
   common=A['valid']&B['valid']
   if not common.any():continue
   gaps=np.maximum(A['low'][common]-B['high'][common],B['low'][common]-A['high'][common])/pixel
   j=int(np.argmin(gaps));d=float(gaps[j]);kindpair='same_order' if A['m']==B['m'] else ('adjacent_order' if abs(A['m']-B['m'])==1 else 'other_cross_order')
   pairs+=1
   if d<minima[kindpair]:
    minima[kindpair]=d;xx=xs[np.flatnonzero(common)[j]]
    witness[kindpair]={'groups':[[A['m'],A['fiber']],[B['m'],B['fiber']]],'x_mm':float(xx),'interval_A_mm':[float(A['low'][np.flatnonzero(common)[j]]),float(A['high'][np.flatnonzero(common)[j]])],'interval_B_mm':[float(B['low'][np.flatnonzero(common)[j]]),float(B['high'][np.flatnonzero(common)[j]])]}
 return {'invalid':invalid,'nonmonotonic_boundary_curves':nonmonotonic,'total':total,'groups':len(groups),'orders':len(science(P,band)),'span_mm':(mx-mn).tolist(),'common_x_samples':len(xs),'x_step_pixels_max':xstep_pixels,'wavelength_nodes':nodes,'source_boundary_samples':boundary,'evaluated_group_pairs':pairs,'minimum_common_x_edge_gap_pixels':{k:(v if math.isfinite(v) else '>=10 by vertical box bound or no shared sampled x') for k,v in minima.items()},'witness':witness,'caveat':'Finite-node, source-boundary curve interpolation only. No per-order translation, no global hull substitution, no native reflective train. Grid/source/λ convergence required before any reference clearance assertion.'}

if __name__=='__main__':
 P=parameters()
 results=[{'cross':k,'parameters':P,'result':cross_section_screen(P,k)} for k in ['prism','grism']]
 out={'task_id':'TASK_OPTILAND_MAROONX_UNSLICED_20261116_01','scope':'Independent common-x finite source-boundary reference geometry, not native optics or final qualification','cases':results}
 (T/'review/angular_reference_cross_sections_v2.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(out,ensure_ascii=False))
