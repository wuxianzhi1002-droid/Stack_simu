from __future__ import annotations
import argparse, csv, hashlib, importlib.util, json, math, sys, time
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
CAM=ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'
PRISM=ROOT/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1'
PAPER=ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1'
ANCHOR_DIR=OUT/'native_anchors'
ANCHOR_DIR.mkdir(exist_ok=True)
sys.path.insert(0,str(CAM)); import build_camera_model as base
sys.path.insert(0,str(PRISM)); import build_prism_model as upstream

TASK='TASK_OPTILAND_SPECTRUM_CLOSED_LOOP_20261106_01'
H_EXPECTED={
 'manifest.json':'b4f9262d0e29747eb63318edea48f25292dd9492ffaff418e176ef817427e9e7',
 'build_camera_model.py':'702b8afd2d361552d941c2b2fa225ab0afe7c29b49603ae0a0c6191b27e2e4eb',
 'optical_geometry.json':'7cb34d35e72a6f6a8e6a85719851b80403bfe5e0bf30049ae4754455533e983b',
 'raw_native_face_traces_v2.npz':'c3f931aa3ddb6718e578dea93e11ec270f574e1b66d93539c2f0cb0df92368fb',
 'line_profile_dense_44_588nm.npz':'aedfcc86f0cab945d225f5cfd5115b4147f3332daf5c6fd9d1ac43a30cf0284a',
}
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def writecsv(path, rows):
    if not rows: return
    with open(path,'w',encoding='utf-8-sig',newline='') as f:
        fields=list(dict.fromkeys(k for row in rows for k in row));w=csv.DictWriter(f,fieldnames=fields,extrasaction='raise');w.writeheader();w.writerows(rows)
def load_context():
    got={n:sha(CAM/n) for n in H_EXPECTED}
    if got!=H_EXPECTED: raise RuntimeError('Frozen camera hash mismatch: '+json.dumps(got))
    paths,source_hashes=base.check_inputs()
    P,dpaper,material,mapping,intervals=upstream.load_inputs()
    F=upstream.build_frames(mapping,dpaper)
    c1,c2,n400,_=upstream.prism_pose(P,F,material)
    D=base.candidate_detector(); cam=base.camera_design(dpaper,F,c2,D)
    return P,dpaper,material,mapping,intervals,F,c1,c2,n400,D,cam,source_hashes,got

def uniform_slit_pupil():
    sn,sw=np.polynomial.legendre.leggauss(7)
    du=np.array([(a,b) for a in sn*20./2000. for b in sn*30./2000.])
    ws=np.array([a*b for a in sw for b in sw],float);ws/=ws.sum()
    rn,rw=np.polynomial.legendre.leggauss(4);s=(rn+1.)/2.;rw=rw/2.
    ang=2*np.pi*np.arange(24)/24.;R=12.5
    pupil=np.array([[R*np.sqrt(si)*np.cos(t),R*np.sqrt(si)*np.sin(t)] for si in s for t in ang])
    wp=np.repeat(rw/24.,24);wp/=wp.sum()
    weights=np.repeat(ws,len(pupil))*np.tile(wp,len(du));weights/=weights.sum()
    return du,pupil,weights,ws,wp

def calibration_heights():
    return np.array([0.,-15.,-7.5,7.5,15.])
def calibration_rays(P,F,D,lam,fields,pupil):
    theta=np.deg2rad(-15.);du=np.zeros(len(fields));dv=np.asarray(fields,float)
    u=du*np.cos(theta)-dv*np.sin(theta);v=du*np.sin(theta)+dv*np.cos(theta)
    si=np.asarray(F['si']);ai=base.unit(np.array([-np.cos(np.deg2rad(46)),0,np.sin(np.deg2rad(46))]));ci=base.unit(np.cross(si,ai))
    dirs=base.unit(si[None,:]+u[:,None]/300.*ai[None,:]+v[:,None]/300.*ci[None,:])
    H=np.asarray(F['H']);local=(H.T@dirs.T).T
    pp=np.tile(pupil,(len(fields),1));dd=np.repeat(local,len(pupil),axis=0);n=len(pp)
    from optiland.rays import RealRays
    return RealRays(x=pp[:,0],y=pp[:,1],z=np.full(n,-20.),L=dd[:,0],M=dd[:,1],N=dd[:,2],intensity=np.ones(n),wavelength=np.full(n,lam/1000.))

def build_order_model(P,F,material,m,c1,c2,n400,D,cam):
    model=upstream.build_system(P,F,material,int(m),'dispersive_CaF2',c1,c2,n400)
    base.add_camera_detector(model,F,cam)
    return model

def native_trace(model,F,D,P,lam,fields,pupil,keep_stages=False,keep_rays=None):
    rays=base.make_rays(F,D,P,float(lam),pupil,fields)
    stages=[]
    with np.errstate(all='ignore'):
        for surf in model.surfaces:
            surf.trace(rays)
            norms=np.sqrt(np.asarray(rays.L)**2+np.asarray(rays.M)**2+np.asarray(rays.N)**2)
            if not np.all(np.isfinite(norms)) or np.max(np.abs(norms-1.))>2e-9:
                raise RuntimeError(f'bad ray directions at lambda={lam}: max norm err {np.nanmax(np.abs(norms-1.))}')
            if keep_stages:
                H=np.asarray(F['H'])
                pos=(H@np.column_stack([rays.x,rays.y,rays.z]).T).T
                direc=(H@np.column_stack([rays.L,rays.M,rays.N]).T).T
                stages.append((pos,direc,np.asarray(rays.i,float).copy()))
    H=np.asarray(F['H']);pos=(H@np.column_stack([rays.x,rays.y,rays.z]).T).T
    u,v,ix,iy,inside=base.pixel_indices(pos,D,F)
    intensity=np.asarray(rays.i,float).copy()
    valid=(intensity>0)&inside&np.isfinite(u)&np.isfinite(v)
    coords=np.column_stack([u,v])
    if keep_stages and keep_rays is not None:
        stages=[(p[keep_rays],d[keep_rays],i[keep_rays]) for p,d,i in stages]
    return {'coords_mm':coords,'intensity':intensity,'valid':valid,'stages':stages if keep_stages else None,'position_design':pos if keep_stages else None}

def interp(coords_w,coords_xy,query):
    return PchipInterpolator(np.asarray(coords_w,float),np.asarray(coords_xy,float),axis=0,extrapolate=False)(np.asarray(query,float))
def error_pixels(actual,pred,pitch):
    e=np.linalg.norm(np.asarray(actual)-np.asarray(pred),axis=-1)/pitch
    return float(np.nanmax(e)),float(np.nanpercentile(e,99)),float(np.nanmedian(e))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--max-orders',type=int,default=None);args=ap.parse_args()
    P,dpaper,material,mapping,all_intervals,F,c1,c2,n400,D,cam,source_hashes,camera_hashes=load_context()
    intervals=all_intervals[:args.max_orders] if args.max_orders else all_intervals
    slit,pupil,weights,slit_weights,pupil_weights=uniform_slit_pupil()
    if abs(weights.sum()-1.)>1e-13 or abs(slit_weights.sum()-1.)>1e-13 or abs(pupil_weights.sum()-1.)>1e-13: raise RuntimeError('Quadrature normalization failed')
    pitch=D['pixel_um']/1000.;nr=len(weights);held_rows=[];cal_rows=[];trace_excerpt={};holdout_arrays=[];anchor_summary=[]
    heights=calibration_heights();cal_fields=np.column_stack([np.zeros(len(heights)),heights/1000.])
    rn,rw=np.polynomial.legendre.leggauss(4);ss=(rn+1.)/2.;rww=rw/2.;ang=2*np.pi*np.arange(24)/24.;R=12.5
    cal_pupil=np.array([[R*np.sqrt(si)*np.cos(t),R*np.sqrt(si)*np.sin(t)] for si in ss for t in ang]);cal_pw=np.repeat(rww/24.,24);cal_pw/=cal_pw.sum()
    train_ix=np.arange(0,17,2);held_ix=np.arange(1,17,2)
    special_lams=[205.123,253.652,400.0,546.079,588.2417337702772,588.389,599.271,600.0]
    keep_fields=[0,6,42,48,24];keep_rays=np.concatenate([np.arange(fi*len(pupil),(fi+1)*len(pupil)) for fi in keep_fields])
    for oi,row in enumerate(intervals,1):
        m=int(row['m']);lo=float(row['lo']);hi=float(row['hi']);w17=np.linspace(lo,hi,17)
        model=build_order_model(P,F,material,m,c1,c2,n400,D,cam);cache=ANCHOR_DIR/f'order_{m:03d}_anchors.npz';t0=time.time()
        # Resume exact base nodes from this task's checkpoint; all written arrays stay wavelength-aligned.
        if cache.exists():
            z=np.load(cache);w_cached=np.asarray(z['wavelength_nm'],float);C=np.asarray(z['coords_mm'],np.float32);T=np.asarray(z['ray_transmission'],np.float32);V=np.asarray(z['valid'],bool)
            base_ids=[]
            for q in w17:
                hits=np.where(np.abs(w_cached-q)<1e-10)[0]
                if not len(hits): break
                base_ids.append(int(hits[0]))
            if len(base_ids)==17 and C.shape==(len(w_cached),nr,2) and T.shape[0]==len(w_cached) and V.shape[0]==len(w_cached):
                base_coords=C[base_ids];base_trans=T[base_ids];base_valid=V[base_ids]
                train_w=list(w_cached);train_xy=list(C);train_tr=list(T);train_va=list(V)
                print(f'order {m}: reusing {len(w_cached)} native checkpoint nodes',flush=True)
            else: cache.unlink();base_coords=base_trans=base_valid=None
        else: base_coords=base_trans=base_valid=None
        if base_coords is None:
            base_coords=[];base_trans=[];base_valid=[]
            for lam in w17:
                tr=native_trace(model,F,D,P,lam,slit,pupil);base_coords.append(tr['coords_mm'].astype(np.float32));base_trans.append(tr['intensity'].astype(np.float32));base_valid.append(tr['valid'])
            base_coords=np.asarray(base_coords,np.float32);base_trans=np.asarray(base_trans,np.float32);base_valid=np.asarray(base_valid,bool)
            train_w=list(w17);train_xy=list(base_coords);train_tr=list(base_trans);train_va=list(base_valid)
        # Independent calibration native traces: zero slit-width coordinate, five slit-height samples.
        cal_positions=[]
        for j,lam in enumerate(w17):
            cr=native_trace(model,F,D,P,lam,cal_fields,cal_pupil);cxy=cr['coords_mm'].reshape(5,len(cal_pupil),2);ci=cr['intensity'].reshape(5,len(cal_pupil));cv=cr['valid'].reshape(5,len(cal_pupil))
            for hidx,hh in enumerate(heights):
                ww=cal_pw*ci[hidx]*cv[hidx];den=ww.sum();cen=np.sum(cxy[hidx]*ww[:,None],axis=0)/den if den>0 else np.array([np.nan,np.nan])
                cal_positions.append(cen);cal_rows.append({'order_m':m,'anchor_index':j,'fit_node':int(j in train_ix),'held_out_node':int(j in held_ix),'wavelength_nm':float(lam),'slit_height_um':float(hh),'u_mm':float(cen[0]),'v_mm':float(cen[1]),'transmission':float(den),'native_valid_fraction':float(cv[hidx].mean())})
        cal_positions=np.asarray(cal_positions,float).reshape(17,5,2)
        # Nine even nodes train; odd node calibration centroids AND full 4704-ray kernels are held out.
        for j in held_ix:
            for hidx,hh in enumerate(heights):
                pred=interp(w17[train_ix],cal_positions[train_ix,hidx,:],w17[j]);e=float(np.linalg.norm(pred-cal_positions[j,hidx])/pitch)
                held_rows.append({'order_m':m,'kind':'centroid_9fit_holdout','wavelength_nm':float(w17[j]),'slit_height_um':float(hh),'pixel_position_error':e,'fit_nodes':9})
            pred_full=interp(w17[train_ix],base_coords[train_ix],w17[j]);emax,e99,emed=error_pixels(base_coords[j],pred_full,pitch)
            held_rows.append({'order_m':m,'kind':'fullray_9fit_holdout','wavelength_nm':float(w17[j]),'slit_height_um':0.0,'pixel_position_error':emax,'p99_pixel_error':e99,'fit_nodes':9})
        # Native full-ray off-grid check for the actual 17-node render interpolant.
        extra_lam=lo+0.371*(hi-lo);extra=native_trace(model,F,D,P,extra_lam,slit,pupil)
        pred17=interp(w17,base_coords,extra_lam);eextra,e99,emed=error_pixels(extra['coords_mm'],pred17,pitch)
        held_rows.append({'order_m':m,'kind':'fullray_extra_offgrid_17node','wavelength_nm':float(extra_lam),'slit_height_um':0.0,'pixel_position_error':eextra,'p99_pixel_error':e99,'fit_nodes':17})
        direct_tests={float(extra_lam):extra}
        # Additional required spectral regions are traced natively and compared ray-by-ray to the 17-node model.
        for lam in special_lams:
            if lo-1e-9<=lam<=hi+1e-9 and all(abs(lam-q)>1e-9 for q in direct_tests):
                tr=native_trace(model,F,D,P,lam,slit,pupil,keep_stages=True,keep_rays=keep_rays if lam in special_lams else None)
                direct_tests[float(lam)]=tr
            elif lo-1e-9<=lam<=hi+1e-9 and lam in direct_tests:
                # Ensure the special wavelength's full surface history is retained.
                tr=native_trace(model,F,D,P,lam,slit,pupil,keep_stages=True,keep_rays=keep_rays)
                direct_tests[float(lam)]=tr
        # Store interpolation comparisons and use every failing region to drive bounded local refinement.
        fail_points=[];refined_max=[]
        for q,tr in sorted(direct_tests.items()):
            pred=interp(w17,base_coords,q);emax,e99,emed=error_pixels(tr['coords_mm'],pred,pitch)
            held_rows.append({'order_m':m,'kind':'fullray_special_offgrid_17node' if q in special_lams else 'fullray_extra_offgrid_17node','wavelength_nm':q,'slit_height_um':0.0,'pixel_position_error':emax,'p99_pixel_error':e99,'fit_nodes':17})
            holdout_arrays.append((m,q,tr['coords_mm'].astype(np.float32),np.asarray(pred,np.float32),weights.astype(np.float32)))
            if emax>0.05: fail_points.append((q,tr))
            if tr['stages'] is not None:
                case=f'm{m}_l{q:.6f}';trace_excerpt[case]={'wavelength_nm':q,'order_m':m,'positions':np.asarray([s[0] for s in tr['stages']]),'directions':np.asarray([s[1] for s in tr['stages']]),'intensity':np.asarray(tr['stages'][-1][2])}
        # Add failing direct points, then refine only their neighboring intervals.
        regions=[]
        for q,tr in fail_points:
            if all(abs(q-v)>1e-10 for v in train_w):train_w.append(q);train_xy.append(tr['coords_mm'].astype(np.float32));train_tr.append(tr['intensity'].astype(np.float32));train_va.append(tr['valid'])
            tw=np.sort(np.asarray(train_w,float));k=int(np.searchsorted(tw,q));
            if k<len(tw) and abs(tw[k]-q)<1e-9:
                if k>0: regions.append((float(tw[k-1]),float(tw[k])))
                if k+1<len(tw): regions.append((float(tw[k]),float(tw[k+1])))
        for level in range(6):
            if not regions: break
            tw=np.asarray(train_w,float);ii=np.argsort(tw);tw=tw[ii];tx=np.asarray(train_xy,np.float32)[ii];new_regions=[];added=[]
            for aa,bb in sorted(set(regions)):
                mid=(aa+bb)/2.;tr=native_trace(model,F,D,P,mid,slit,pupil);pred=interp(tw,tx,mid);emax,e99,emed=error_pixels(tr['coords_mm'],pred,pitch);refined_max.append(emax)
                held_rows.append({'order_m':m,'kind':f'adaptive_fullray_direct_native_level_{level+1}','wavelength_nm':float(mid),'slit_height_um':0.0,'pixel_position_error':emax,'p99_pixel_error':e99,'fit_nodes':len(tw)})
                if emax>0.05:
                    added.append((mid,tr));new_regions.extend([(aa,mid),(mid,bb)])
            for q,tr in added:
                if all(abs(q-v)>1e-10 for v in train_w):train_w.append(q);train_xy.append(tr['coords_mm'].astype(np.float32));train_tr.append(tr['intensity'].astype(np.float32));train_va.append(tr['valid'])
            regions=new_regions
        ii=np.argsort(np.asarray(train_w,float));w_store=np.asarray(train_w,float)[ii];coords=np.asarray(train_xy,np.float32)[ii];trans=np.asarray(train_tr,np.float32)[ii];valid=np.asarray(train_va,bool)[ii]
        np.savez_compressed(cache,wavelength_nm=w_store,base_wavelength_nm=w17,coords_mm=coords,ray_transmission=trans,valid=valid,ray_weights=weights.astype(np.float32),slit_fields_mm=slit.astype(np.float32),pupil_xy_mm=pupil.astype(np.float32),quadrature_weights=weights.astype(np.float32))
        # Record that interpolation validation used all rays and preserve actual/predicted coordinates and ray weights.
        selected_special=[q for q,tr in direct_tests.items() if q in special_lams]
        initial_max=max(r['pixel_position_error'] for r in held_rows if r['order_m']==m and r['kind']=='fullray_extra_offgrid_17node')
        special_max=max([r['pixel_position_error'] for r in held_rows if r['order_m']==m and r['kind']=='fullray_special_offgrid_17node'] or [0.])
        final_max=max(refined_max+[error_pixels(direct_tests[q]['coords_mm'],interp(w_store,coords,q),pitch)[0] for q in direct_tests])
        anchor_summary.append({'order_m':m,'lambda_lo_nm':lo,'lambda_hi_nm':hi,'base_nodes':17,'stored_native_nodes':len(w_store),'rays_per_anchor':nr,'nine_node_fullray_holdout_max_px':max(r['pixel_position_error'] for r in held_rows if r['order_m']==m and r['kind']=='fullray_9fit_holdout'),'17node_extra_offgrid_fullray_max_px':initial_max,'special_offgrid_fullray_max_px':special_max,'refined_offgrid_validation_max_px':final_max,'final_interpolation_check_pass':final_max<=0.05,'adaptive_refinement_used':bool(len(w_store)>17),'elapsed_s':time.time()-t0})
        if oi%4==0 or oi==len(intervals):print(f'completed native anchor order {oi}/{len(intervals)} (m={m}), stored={len(w_store)}, 17-node fullray holdout={final_max:.4g} px',flush=True)
    writecsv(OUT/'calibration_centroids_raw.csv',cal_rows);writecsv(OUT/'interpolation_heldout.csv',held_rows);writecsv(OUT/'native_anchor_index.csv',anchor_summary)
    if holdout_arrays:
        meta=np.asarray([[m,q] for m,q,_,_,_ in holdout_arrays],float);act=np.stack([a for _,_,a,_,_ in holdout_arrays]);pred=np.stack([p for _,_,_,p,_ in holdout_arrays]);ww=np.stack([w for *_,w in holdout_arrays])
        np.savez_compressed(OUT/'interpolation_native_holdouts.npz',order_lambda=meta,actual_coords_mm=act,predicted_coords_mm=pred,ray_weights=ww,pixel_pitch_mm=np.asarray(pitch))
    if trace_excerpt:
        names=list(trace_excerpt);pos=np.stack([trace_excerpt[n]['positions'] for n in names]);dire=np.stack([trace_excerpt[n]['directions'] for n in names]);inten=np.stack([trace_excerpt[n]['intensity'] for n in names]);meta=np.array([[trace_excerpt[n]['order_m'],trace_excerpt[n]['wavelength_nm']] for n in names],float)
        np.savez_compressed(OUT/'native_trace_reconstruction_excerpt.npz',case_names=np.asarray(names),case_order_lambda=meta,positions_design_mm=pos,directions_design=dire,intensity=inten,selected_ray_indices=keep_rays,selected_slit_field_indices=np.asarray(keep_fields),pupil_xy_mm=pupil)
    full=(len(intervals)==len(all_intervals))
    summary={'task_id':TASK,'status':'NATIVE_GEOMETRIC_KERNEL_ANCHORS_COMPLETE' if full else 'NATIVE_GEOMETRIC_KERNEL_ANCHORS_PILOT','scope':'Frozen Optiland sequential optics; 7x7 uniformly illuminated rectangular slit and 4x24 circular-pupil area quadrature, ray-hit geometric pixel kernels; not a wave PSF.','software':{'optiland_distribution':'0.6.2','optiland_module':'0.6.1'},'orders_processed':len(intervals),'orders_total':len(all_intervals),'wavelength_anchor_cases':len(intervals)*17,'base_nodes_per_order':17,'calibration_fit_nodes_per_order':9,'rays_per_anchor':nr,'quadrature_sum':float(weights.sum()),'adaptive_anchor_orders':sum(bool(r['adaptive_refinement_used']) for r in anchor_summary),'heldout_rows':len(held_rows),'max_9node_fit_fullray_pixel_error':float(max(r['pixel_position_error'] for r in held_rows if r['kind']=='fullray_9fit_holdout')),'max_final_interpolation_validation_error_px':float(max(r['refined_offgrid_validation_max_px'] for r in anchor_summary)),'all_processed_order_interpolations_le_0p05px':all(r['final_interpolation_check_pass'] for r in anchor_summary),'all_anchor_files_present':all((ANCHOR_DIR/f"order_{int(r['m']):03d}_anchors.npz").exists() for r in intervals),'input_camera_hashes':camera_hashes,'upstream_hashes':source_hashes,'interpretation':'Native geometric ray footprints plus uniform slit/pupil area weights. No Huygens/FFT diffraction convolution in this phase.'}
    (OUT/'native_anchor_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(summary,indent=2,ensure_ascii=False),flush=True)
if __name__=='__main__': main()
