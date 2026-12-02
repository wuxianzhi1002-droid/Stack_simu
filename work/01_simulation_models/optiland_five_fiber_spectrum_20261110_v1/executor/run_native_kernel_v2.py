from __future__ import annotations
import argparse, hashlib, importlib.metadata, importlib.util, json, math, os, sys, time, warnings
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
CAMERA=ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'
sys.path.insert(0,str(CAMERA))
import build_camera_model as cm
PREV=ROOT/'work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/executor'
SCREEN_PATH=PREV/'run_camera_focus_screen_v5.py'
spec=importlib.util.spec_from_file_location('screen_v5',SCREEN_PATH); screen=importlib.util.module_from_spec(spec);sys.modules[spec.name]=screen;spec.loader.exec_module(screen)
BASELINE_PATH=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/dispatch/frozen_baseline_v1.json'
INPUTS_PATH=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/dispatch/frozen_inputs_v1.json'
PROMPT_PATH=ROOT/'wiki/01_Projects/Optiland_Five_Fiber_Spectrum_Review_20261110/prompts/STAGE4_FIVE_FIBER_SPECTRUM.md'

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write_json(p,o): Path(p).write_text(json.dumps(o,indent=2,ensure_ascii=False,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist() if isinstance(x,np.ndarray) else str(x)),encoding='utf-8')
def unit(a):
    a=np.asarray(a,float);return a/np.linalg.norm(a,axis=-1,keepdims=True)
def disk(nr,na,radius):
    return np.asarray([(radius*math.sqrt((ir+.5)/nr)*math.cos(2*math.pi*ia/na),radius*math.sqrt((ir+.5)/nr)*math.sin(2*math.pi*ia/na)) for ir in range(nr) for ia in range(na)],float)
def load_frozen():
    base=json.loads(BASELINE_PATH.read_text(encoding='utf-8')); inputs=json.loads(INPUTS_PATH.read_text(encoding='utf-8'))
    if sha(BASELINE_PATH)!=inputs['frozen_baseline']['sha256']: raise RuntimeError('frozen baseline hash mismatch')
    if sha(PROMPT_PATH).lower()!='12bd89f28421eb3356ec4bbd2daab63bc8bce1e2f0e1129b2f680c681d49d0b5': raise RuntimeError('stage prompt hash mismatch')
    for name,item in inputs['files'].items():
        p=ROOT/item['path']
        if sha(p)!=item['sha256']: raise RuntimeError(f'input hash mismatch: {name} {p}')
    acp=ROOT/inputs['files']['camera_detector']['path'];ac=json.loads(acp.read_text(encoding='utf-8'))
    if base['camera']!=ac['camera'] or base['detector']!=ac['detector'] or base['spectral_system']['prism_pose']!=ac['prism_faces']:
        raise RuntimeError('frozen baseline geometry does not equal bound camera v3')
    return base,inputs,ac

def model_inputs(base,ac):
    P,Dp,mat,F,intervals,oldcfg,oldfaces=screen.build_inputs()
    faces=[(np.asarray(x['normal_design'],float),np.asarray(x['center_design_mm'],float),bool(x['entry_to_caf2'])) for x in base['spectral_system']['prism_pose']]
    cam=base['camera'];D=base['detector']
    if len(intervals)!=88: raise RuntimeError(f'expected 88 order intervals, got {len(intervals)}')
    if abs(min(float(x['lo']) for x in intervals)-200)>1e-10 or abs(max(float(x['hi']) for x in intervals)-600)>1e-10: raise RuntimeError('order coverage does not match 200-600 nm')
    return P,Dp,mat,F,intervals,faces,cam,D

def trace_one(P,Dp,mat,F,intervals,faces,cam,D,order,wl,core,pupil,weight0):
    model=screen.build_model(P,F,mat,int(order),faces,cam,D);screen.add_detector(model,F,D)
    centers=np.asarray([-1.6,-.8,0,.8,1.6],float)*.1
    fields=[]
    for center in centers:
        for xy in core: fields.append([center+xy[0],xy[1]])
    fields=np.asarray(fields,float)
    r=cm.make_rays(F,Dp,P,float(wl),pupil,fields)
    r.w[:]=float(wl)/1000.;r.i[:]=weight0
    p0,d0=cm.positions_dirs(r);H=np.asarray(F['H']);srcp=(H@p0.T).T;srcd=unit((H@d0.T).T)
    positions=[];directions=[];weights=[]
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        for surf in model.surfaces:
            surf.trace(r)
            pp,dd=cm.positions_dirs(r)
            positions.append((H@pp.T).T.copy());directions.append(unit((H@dd.T).T));weights.append(np.asarray(r.i,float).copy())
    pos=np.stack(positions,axis=1);dire=np.stack(directions,axis=1);w=np.stack(weights,axis=1)
    finite=np.isfinite(pos).all() and np.isfinite(dire).all() and np.isfinite(w).all()
    if not finite: raise RuntimeError(f'nonfinite native trace m={order} wl={wl}')
    nx,ny=map(int,D['pixels']);pitch=float(D['pixel_um'])/1000.;centerD=np.asarray(D['center_design_mm'],float)
    delta=pos[:,-1]-centerD;u=delta@unit(D['main_axis_design']);v=delta@unit(D['cross_axis_design'])
    ix=np.floor(u/pitch+nx/2).astype(np.int32);iy=np.floor(v/pitch+ny/2).astype(np.int32);inside=(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)
    # Check accidental finite-CCD intersections on every pre-CCD segment.
    dn=unit(D['normal_design']);early=np.zeros(len(r.i),bool)
    for k in range(1,len(positions)-1):
        pA=pos[:,k-1];dA=dire[:,k-1];pB=pos[:,k];den=dA@dn
        t=np.divide((centerD-pA)@dn,den,out=np.full(len(den),np.inf),where=np.abs(den)>1e-12)
        ts=np.sum((pB-pA)*dA,axis=1);hit=pA+t[:,None]*dA
        du=(hit-centerD)@unit(D['main_axis_design']);dv=(hit-centerD)@unit(D['cross_axis_design'])
        early|=(w[:,k-1]>0)&(t>1e-8)&(ts>1e-8)&(t<ts-1e-8)&(np.abs(du)<=nx*pitch/2)&(np.abs(dv)<=ny*pitch/2)
    # Check OAP-to-CCD return intersections with the finite CaF2 faces.
    pA=pos[:,-2];dA=dire[:,-2];tccd=np.divide((centerD-pA)@dn,dA@dn,out=np.full(len(dA),np.inf),where=np.abs(dA@dn)>1e-12);ret=np.zeros(len(r.i),bool)
    for h,c,entry in faces:
        hh=unit(h);fu,fv,_,_=cm.upstream.face_frame(hh,F['main'],F['H']);tf=np.divide((c-pA)@hh,dA@hh,out=np.full(len(dA),np.inf),where=np.abs(dA@hh)>1e-12);hit=pA+tf[:,None]*dA
        ret|=(w[:,-2]>0)&(tf>1e-8)&(tf<tccd-1e-8)&(np.abs((hit-c)@fu)<=25)&(np.abs((hit-c)@fv)<=20)
    return {'source_position_design_mm':srcp,'source_direction_design':srcd,'positions_design_mm':pos,'directions_design':dire,'weight_by_surface':w,'ccd_uv_mm':np.column_stack([u,v]),'pixel_index':np.column_stack([ix,iy]),'ccd_inside':inside,'preccd_obstruction':early,'return_prism':ret}

def run_order(order,base,ac,modelctx,overwrite=False):
    P,Dp,mat,F,intervals,faces,cam,D=modelctx;out=OUT/'raw'/f'native_kernel_m{int(order):03d}_v2.npz';cp=OUT/'checkpoints'/f'native_kernel_m{int(order):03d}_checkpoint_v2.json'
    if out.exists() and cp.exists() and not overwrite:
        q=json.loads(cp.read_text(encoding='utf-8'))
        if q.get('status')=='COMPLETE' and q.get('raw_sha256')==sha(out): return q
    band=next(x for x in intervals if int(x['m'])==int(order));lo=float(band['lo']);hi=float(band['hi']);nodes=np.linspace(lo,hi,17);nodes[-1]=np.nextafter(hi,lo)
    core=disk(4,8,.01);pupil=disk(2,24,12.5);weight0=1.0/(len(core)*len(pupil))
    groups=np.repeat(np.arange(1,6,dtype=np.int8),len(core)*len(pupil));coreid=np.tile(np.repeat(np.arange(len(core),dtype=np.int16),len(pupil)),5);pupilid=np.tile(np.arange(len(pupil),dtype=np.int16),5*len(core))
    corexy=np.tile(np.repeat(core,len(pupil),axis=0),(5,1));pupilxy=np.tile(pupil,(5*len(core),1));records=[];t0=time.time()
    for li,wl in enumerate(nodes):
        z=trace_one(P,Dp,mat,F,intervals,faces,cam,D,order,float(wl),core,pupil,weight0)
        records.append(z)
        if li in (0,8,16):
            print(json.dumps({'event':'anchor_done','order':int(order),'node':li,'wavelength_nm':float(wl),'alive_ccd':int((z['weight_by_surface'][:,-1]>0).sum()),'inside':int(z['ccd_inside'].sum()),'seconds':time.time()-t0}),flush=True)
    arrays={'order':np.asarray(order,np.int16),'wavelength_nm':nodes.astype(np.float64),'ray_id':np.arange(len(groups),dtype=np.int32),'fiber_id':groups,'core_id':coreid,'pupil_id':pupilid,'core_uv_mapped_mm':corexy.astype(np.float32),'pupil_uv_mm':pupilxy.astype(np.float32),'input_weight_per_ray':np.full(len(groups),weight0,np.float32),
            'source_position_design_mm':records[0]['source_position_design_mm'].astype(np.float32),'source_direction_design':records[0]['source_direction_design'].astype(np.float32),
            'positions_design_mm':np.stack([x['positions_design_mm'] for x in records]).astype(np.float32),'directions_design':np.stack([x['directions_design'] for x in records]).astype(np.float32),'weight_by_surface':np.stack([x['weight_by_surface'] for x in records]).astype(np.float32),
            'ccd_uv_mm':np.stack([x['ccd_uv_mm'] for x in records]).astype(np.float32),'pixel_index':np.stack([x['pixel_index'] for x in records]),'ccd_inside':np.stack([x['ccd_inside'] for x in records]),'preccd_obstruction':np.stack([x['preccd_obstruction'] for x in records]),'return_prism':np.stack([x['return_prism'] for x in records])}
    np.savez_compressed(out,**arrays)
    sums=[]
    for fi in range(1,6):
        sel=groups==fi
        sums.append({'fiber_id':fi,'input_weight':float(arrays['input_weight_per_ray'][sel].sum()),'ccd_weight_by_anchor':[float(arrays['weight_by_surface'][j,sel,-1].sum()) for j in range(17)],'inside_alive_by_anchor':[float(np.sum(arrays['weight_by_surface'][j,sel,-1]*(arrays['ccd_inside'][j,sel]))) for j in range(17)]})
    q={'task_id':'TASK_OPTILAND_FIVE_FIBER_SPECTRUM_20261110_04','order':int(order),'status':'COMPLETE','wavelength_nodes':nodes.tolist(),'half_open_fsr_nm':[lo,hi],'rays_per_anchor':len(groups),'native_ray_histories':len(groups)*17,'fiber_core_points':len(core),'pupil_points':len(pupil),'surfaces':int(arrays['weight_by_surface'].shape[-1]),'early_ccd_intersections_total':int(arrays['preccd_obstruction'].sum()),'return_prism_intersections_total':int(arrays['return_prism'].sum()),'weights':sums,'elapsed_seconds':time.time()-t0,'raw_path':str(out.relative_to(ROOT)).replace('\\','/'),'raw_sha256':sha(out),'config_sha256':sha(BASELINE_PATH)}
    write_json(cp,q);print(json.dumps({'event':'order_checkpoint','order':int(order),'rays':q['native_ray_histories'],'early_ccd':q['early_ccd_intersections_total'],'prism_return':q['return_prism_intersections_total'],'seconds':q['elapsed_seconds'],'raw_sha256':q['raw_sha256']}),flush=True)
    return q

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--orders',nargs='*',type=int);parser.add_argument('--max-orders',type=int);parser.add_argument('--overwrite',action='store_true');args=parser.parse_args()
    base,inputs,ac=load_frozen();ctx=model_inputs(base,ac);intervals=ctx[4];orders=args.orders if args.orders else [int(x['m']) for x in intervals]
    if args.max_orders: orders=orders[:args.max_orders]
    out=[];print(json.dumps({'event':'run_start','task_id':base['task_id'],'orders':orders,'order_count':len(orders),'expected_native_histories':len(orders)*17*5*32*48,'thread_cap':4,'camera_f':base['camera']['f_parent_mm'],'ccd':base['detector']['pixels']}),flush=True)
    for i,m in enumerate(orders,1):
        out.append(run_order(m,base,ac,ctx,args.overwrite));print(json.dumps({'event':'progress','completed_orders':i,'total_orders':len(orders),'last_order':m}),flush=True)
    manifest={'task_id':base['task_id'],'stage':'native_geometry_kernel','status':'PARTIAL' if len(out)<88 else 'ALL_88_ORDERS_COMPLETE','completed_orders':[x['order'] for x in out],'native_ray_histories':sum(x['native_ray_histories'] for x in out),'frozen_baseline_sha256':sha(BASELINE_PATH),'prompt_sha256':sha(PROMPT_PATH),'completed_at':time.strftime('%Y-%m-%dT%H:%M:%S%z')}
    write_json(OUT/'checkpoints'/'native_kernel_manifest_v2.json',manifest)
    print(json.dumps({'event':'run_end',**manifest}),flush=True)
if __name__=='__main__':main()
