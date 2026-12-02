import json, hashlib, math, sys, time, warnings, importlib.util, argparse
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[4]; OUT=Path(__file__).resolve().parent
BASE=ROOT/'work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/dispatch'
OLD=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/run_native_kernel_v2.py'
spec=importlib.util.spec_from_file_location('oldkernel',OLD); K=importlib.util.module_from_spec(spec);sys.modules[spec.name]=K;spec.loader.exec_module(K)
SC=K.screen; CM=K.cm
for p in ['raw','checkpoints','logs','figures','models']: (OUT/p).mkdir(exist_ok=True)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def unit(a):
 a=np.asarray(a,float); n=np.linalg.norm(a,axis=-1,keepdims=True); return np.divide(a,n,out=np.full_like(a,np.nan),where=n>0)
def load():
 b=json.loads((BASE/'baseline_M1_fixed_v1.json').read_text()); fi=json.loads((BASE/'frozen_inputs_v1.json').read_text())
 for x in fi['inputs']:
  p=ROOT/x['path']; assert p.exists() and p.stat().st_size==x['bytes'] and sha(p)==x['sha256'],f'hash mismatch {p}'
 assert sha(BASE/'baseline_M1_fixed_v1.json')==fi['new_baseline']['sha256']
 P,Dp,mat,mapping,ints=CM.upstream.load_inputs(); F=CM.upstream.build_frames(mapping,Dp)
 sp=b['spectral_system']; faces=[(np.array(x['normal_design']),np.array(x['center_design_mm']),x['entry_to_caf2']) for x in sp['prism_pose']]
 return b,fi,(P,Dp,mat,F,ints,faces,b['camera'],b['detector'])
def core_points(nr=4,na=8,R=.1): return np.array([(R*math.sqrt((i+.5)/nr)*math.cos(2*math.pi*j/na),R*math.sqrt((i+.5)/nr)*math.sin(2*math.pi*j/na)) for i in range(nr) for j in range(na)])
def pupil_points(): return np.array([(12.5*math.sqrt((i+.5)/2)*math.cos(2*math.pi*j/24),12.5*math.sqrt((i+.5)/2)*math.sin(2*math.pi*j/24)) for i in range(2) for j in range(24)])
def make_model(ctx,m,virtual=False):
 P,Dp,mat,F,ints,faces,cam,D=ctx; model=SC.build_model(P,F,mat,m,faces,cam,Dp); SC.add_detector(model,F,D)
 if virtual:
  # Disable finite stops only; preserve all surface geometry, media and poses.
  for s in model.surfaces:
   if hasattr(s,'aperture'): s.aperture=None
 return model
def run_node(ctx,m,wl,virtual=False):
 P,Dp,mat,F,ints,faces,cam,D=ctx; core=core_points(); pup=pupil_points(); centers=np.array([-1.6,-.8,0,.8,1.6]); fields=np.array([[c+x,y] for c in centers for x,y in core]); r=CM.make_rays(F,Dp,P,float(wl),pup,fields); r.w[:]=float(wl)/1000.; r.i[:]=1./1536.
 H=np.asarray(F['H']); srcp,srcd=CM.positions_dirs(r); srcp=(H@srcp.T).T;srcd=unit((H@srcd.T).T); model=make_model(ctx,m,virtual); poss=[];dirs=[];weights=[]
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning)
  for si,surf in enumerate(model.surfaces):
   surf.trace(r); p,d=CM.positions_dirs(r); p=(H@p.T).T; d=unit((H@d.T).T); poss.append(p.copy());dirs.append(d.copy());weights.append(np.asarray(r.i,float).copy())
 pos=np.stack(poss,axis=1); dire=np.stack(dirs,axis=1); w=np.stack(weights,axis=1)
 # ray labels preserve the original source/cell/pupil populations
 fid=np.repeat(np.arange(1,6,dtype=np.int8),1536); ci=np.tile(np.repeat(np.arange(32,dtype=np.int16),48),5); pi=np.tile(np.arange(48,dtype=np.int16),160)
 delta=pos[:,-1]-np.array(D['center_design_mm']); u=delta@unit(D['main_axis_design']);v=delta@unit(D['cross_axis_design']); pitch=D['pixel_um']/1000.;nx,ny=D['pixels'];ix=np.floor(u/pitch+nx/2).astype(np.int32);iy=np.floor(v/pitch+ny/2).astype(np.int32);inside=(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)
 return dict(source_position=srcp,source_direction=srcd,position=pos,direction=dire,weight=w,fiber=fid,core_id=ci,pupil_id=pi,ccd_uv=np.column_stack((u,v)),pixel=np.column_stack((ix,iy)),ccd_inside=inside,virtual=virtual)
def order_bounds(ctx,m):
 x=next(x for x in ctx[4] if int(x['m'])==m); return float(x['lo']),float(x['hi'])
def run_order(ctx,m,virtual=False,only_node=None):
 lo,hi=order_bounds(ctx,m); wl=np.linspace(lo,hi,17);wl[-1]=np.nextafter(hi,lo)
 if only_node is not None: wl=wl[[only_node]]
 rs=[];t=time.time()
 for li,x in enumerate(wl):
  z=run_node(ctx,m,x,virtual);rs.append(z)
  print(json.dumps({'event':'node_done','order':m,'lambda_nm':float(x),'index_in_run':li,'surfaces':z['position'].shape[1],'alive_final':int((z['weight'][:,-1]>0).sum()),'inside_ccd_alive':int(np.sum((z['weight'][:,-1]>0)&z['ccd_inside'])),'seconds':time.time()-t}),flush=True)
 path=OUT/'raw'/('M1_m%03d_%s_v1.npz' % (m, 'virtual' if virtual else 'formal'))
 arrays={}
 for key in ['source_position','source_direction','position','direction','weight','fiber','core_id','pupil_id','ccd_uv','pixel','ccd_inside']:
  arrays[key]=np.stack([q[key] for q in rs]) if key not in ['fiber','core_id','pupil_id'] else rs[0][key]
 arrays['wavelength_nm']=wl.astype(np.float64);arrays['order']=np.array(m);arrays['ray_weight_input']=np.full(7680,1/1536,dtype=np.float64)
 np.savez_compressed(path,**arrays)
 return path,rs

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--order',type=int);ap.add_argument('--pilot-node',type=int);ap.add_argument('--virtual',action='store_true');ap.add_argument('--all',action='store_true');a=ap.parse_args()
 with threadpool_limits(limits=4):
  b,fi,ctx=load(); orders=[a.order] if a.order else [int(x['m']) for x in ctx[4]]
  for m in orders:
   p,rs=run_order(ctx,m,a.virtual,a.pilot_node)
   print(json.dumps({'event':'order_saved','order':m,'virtual':a.virtual,'path':str(p.relative_to(ROOT)),'sha256':sha(p),'nodes':len(rs),'ray_histories':len(rs)*7680,'seconds':sum(0 for _ in [])}),flush=True)
if __name__=='__main__':main()