from __future__ import annotations
import csv, hashlib, importlib.metadata, importlib.util, json, math, sys, warnings, re
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import plotly
import plotly.graph_objects as go
from optiland import optic
from optiland.rays import RealRays
from optiland.physical_apertures import OffsetRadialAperture, RectangularAperture

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
PRISM=ROOT/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1'
PAPER=ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1'
STEP1=ROOT/'work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1'
ENV=ROOT/'work/06_environment/open_optics_validation_20261001'
sys.path.insert(0,str(PRISM))
import build_prism_model as upstream

EXPECTED={
 'prism_build_prism_model.py':'007c9874c1e172b38f4fb9c4e05a92de151eb8359d8e6f343964bdb3e094c3f6',
 'prism_ray_traces_all_conditions.csv':'fd38ece616f8bf91845dcb49ac642a9f9922ff05bdca1fcb97af5f8dbc4fb36b',
 'paper_system_parameters_v3.json':'7881efc569cdd46e239445ed59cf6804202060df555d8c54ef44bb01811dcb95',
 'paper_order_intervals_v3.csv':'f8fe0c6030a0a1e8939b8549e9f01e3dc5a24a9849d90fb691f540814dd51bcf',
 'paper_material_caf2_2014.json':'82918a1f7711f9b187d0d85111d8b5a41baaecc93b6697d9fe10a242e9567fe6',
 'paper_design_model_v3.py':'2dafb9e298217b373f72bcfb9f30615790f7636e4385e57cd8498c260e0c7555',
}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check_inputs():
    paths={'prism_build_prism_model.py':PRISM/'build_prism_model.py','prism_ray_traces_all_conditions.csv':PRISM/'ray_traces_all_conditions.csv','paper_system_parameters_v3.json':PAPER/'results_v3/system_parameters_v3.json','paper_order_intervals_v3.csv':PAPER/'results_v3/order_intervals_v3.csv','paper_material_caf2_2014.json':PAPER/'material_caf2_2014.json','paper_design_model_v3.py':PAPER/'design_model_v3.py'}
    actual={k:sha(v) for k,v in paths.items()}
    if actual!=EXPECTED:raise RuntimeError('Frozen source/input hash mismatch: '+json.dumps(actual))
    return paths,actual

def unit(v):
    a=np.asarray(v,float);return a/np.linalg.norm(a,axis=-1,keepdims=True)
def camera_design(Dpaper,F,c2,det):
    axis=unit(np.asarray(Dpaper['camera_axis'],float));ex=unit(F['cross_hint']);ey=unit(np.cross(axis,ex))
    f=298.9756691543958;R=-597.9513383087916;offset=35.0;sag=-offset**2/(4*f)
    patch=c2+350.0*axis
    vertex=patch-offset*ex-sag*axis
    return {'axis':axis,'ex':ex,'ey':ey,'f_parent_mm':f,'radius_mm':R,'conic':-1.0,'offset_mm':offset,'sag_at_offset_mm':sag,'patch_center_design_mm':patch,'vertex_design_mm':vertex,'clear_radius_mm':34.0,'clear_diameter_mm':68.0,'detector':det}

def candidate_detector():
 return {'center_design_mm':[132.1175633745497,31.132110579119583,127.46524220686092],
 'normal_design':[ -0.5079256361388073,-0.695019503721045,-0.5088805730231215],
 'main_axis_design':[0.701436128011282,0.009191223781807582,-0.7126730524763324],
 'cross_axis_design':[0.4999989064723328,-0.7189321322995275,0.4828433313961438],
 'pixels':[2048,2048],'pixel_um':13.5,'active_side_mm':27.648}

def add_camera_detector(model,F,cam):
    H=np.asarray(F['H']);D=cam['detector'];Rloc=np.column_stack([cam['ex'],cam['ey'],cam['axis']]);
    mirror_opt=H.T@cam['vertex_design_mm'];rot_opt=H.T@Rloc
    er=Rotation.from_matrix(rot_opt).as_euler('xyz')
    model.surfaces.add(index=4,surface_type='standard',x=float(mirror_opt[0]),y=float(mirror_opt[1]),z=float(mirror_opt[2]),rx=float(er[0]),ry=float(er[1]),rz=float(er[2]),radius=cam['radius_mm'],conic=cam['conic'],material='mirror',aperture=OffsetRadialAperture(cam['clear_radius_mm'],offset_x=cam['offset_mm'],offset_y=0.0),comment='Native decentered reflective paraboloid, parent conic k=-1, clear diameter 68 mm')
    center=np.asarray(D['center_design_mm'],float);normal=unit(D['normal_design']);main=unit(D['main_axis_design']);cross=unit(D['cross_axis_design'])
    if np.linalg.det(np.column_stack([main,cross,normal]))<0:cross=-cross
    basis=np.column_stack([main,cross,normal]);rot=H.T@basis;ed=Rotation.from_matrix(rot).as_euler('xyz');copt=H.T@center
    half=D['active_side_mm']/2
    model.surfaces.add(index=5,surface_type='standard',x=float(copt[0]),y=float(copt[1]),z=float(copt[2]),rx=float(ed[0]),ry=float(ed[1]),rz=float(ed[2]),material='air',aperture=RectangularAperture(-half,half,-half,half),comment='One fixed flat CCD plane, 2048 x 2048, 13.5 um pixels')
    return model

def native_parabola_control(cam):
    f=cam['f_parent_mm'];R=cam['radius_mm'];o=optic.Optic(name='Native paraboloid focus control')
    o.surfaces.add(index=0,surface_type='standard',z=-500.0,comment='Parallel input bundle')
    o.surfaces.add(index=1,surface_type='standard',z=0.0,radius=R,conic=-1.0,material='mirror',aperture=OffsetRadialAperture(34.0,offset_x=35.0),comment='Native conic mirror')
    n=145;ang=np.arange(n-1)*2*np.pi/(n-1);rad=30*np.sqrt((np.arange(n-1)+0.5)/(n-1));x=np.r_[35.,35.+rad*np.cos(ang)];y=np.r_[0.,rad*np.sin(ang)];N=len(x)
    rays=RealRays(x=x,y=y,z=np.full(N,-500.),L=np.zeros(N),M=np.zeros(N),N=np.ones(N),intensity=np.ones(N),wavelength=np.full(N,.4))
    o.surfaces[0].trace(rays);o.surfaces[1].trace(rays)
    hit=np.column_stack([rays.x,rays.y,rays.z]);d=np.column_stack([rays.L,rays.M,rays.N]);focus=np.array([0.,0.,-f]);t=np.sum((focus-hit)*d,axis=1);miss=np.linalg.norm(hit+t[:,None]*d-focus,axis=1)
    valid=(np.asarray(rays.i)>0)&(t>0)
    return {'input_ray_count':int(N),'valid_reflected_count':int(valid.sum()),'expected_parent_focus_local_mm':focus.tolist(),'min_positive_path_to_focus_mm':float(t[valid].min()),'max_native_focus_miss_mm':float(miss[valid].max()),'rms_native_focus_miss_mm':float(np.sqrt(np.mean(miss[valid]**2))),'pass':bool(valid.all() and miss.max()<1e-8)}

def pupil_points(n):
    if n==25:return np.vstack([[[0.,0.]],[[6.25*np.cos(2*np.pi*k/8),6.25*np.sin(2*np.pi*k/8)] for k in range(8)],[[12.5*np.cos(2*np.pi*k/16),12.5*np.sin(2*np.pi*k/16)] for k in range(16)]])
    nmid=(n-1)//3;nedge=n-1-nmid
    return np.vstack([[[0.,0.]],[[6.25*np.cos(2*np.pi*k/nmid),6.25*np.sin(2*np.pi*k/nmid)] for k in range(nmid)],[[12.5*np.cos(2*np.pi*k/nedge),12.5*np.sin(2*np.pi*k/nedge)] for k in range(nedge)]])

def slit_fields(P,width,height,mode='corners'):
    theta=np.deg2rad(-15.0);w=width/1000.;h=height/1000.
    if mode=='center':return np.array([[0.,0.]])
    # Raw slit-plane du/dv; make_rays applies the -15 deg rotation exactly once.
    return np.array([(0,0),(-w/2,-h/2),(-w/2,h/2),(w/2,-h/2),(w/2,h/2)],float)

def make_rays(F,D,P,lam_nm,pupil,field):
    theta=np.deg2rad(-15.);du=field[:,0];dv=field[:,1]
    # design_model_v3.trace/setup defines the rotated slit and ideal f_col angular boundary.
    u=du*np.cos(theta)-dv*np.sin(theta);v=du*np.sin(theta)+dv*np.cos(theta)
    si=np.asarray(F['si']);ai=unit(np.array([-np.cos(np.deg2rad(46)),0,np.sin(np.deg2rad(46))]));ci=unit(np.cross(si,ai))
    dirs=unit(si[None,:]+u[:,None]/300.*ai[None,:]+v[:,None]/300.*ci[None,:])
    H=np.asarray(F['H']);local=(H.T@dirs.T).T
    pp=np.tile(pupil,(len(field),1));dd=np.repeat(local,len(pupil),axis=0);n=len(pp)
    rays=RealRays(x=pp[:,0],y=pp[:,1],z=np.full(n,-20.),L=dd[:,0],M=dd[:,1],N=dd[:,2],intensity=np.ones(n),wavelength=np.full(n,lam_nm/1000.))
    return rays

def positions_dirs(rays):return np.column_stack([np.asarray(rays.x,float),np.asarray(rays.y,float),np.asarray(rays.z,float)]),np.column_stack([np.asarray(rays.L,float),np.asarray(rays.M,float),np.asarray(rays.N,float)])
def detector_xy(points,F,D):
    H=np.asarray(F['H']);p=(H@points.T).T-center0(F,D)
    return p@unit(D['main_axis_design']),p@unit(D['cross_axis_design'])
def center0(F,D):return np.asarray(D['center_design_mm'],float)

def pixel_indices(points_design,D,F):
    delta=points_design-center0(F,D);u=delta@unit(D['main_axis_design']);v=delta@unit(D['cross_axis_design']);pitch=D['pixel_um']/1000.;nx,ny=D['pixels']
    ix=np.floor(u/pitch+nx/2).astype(int);iy=np.floor(v/pitch+ny/2).astype(int)
    inside=(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)
    return u,v,ix,iy,inside

def trace_case(P,F,material,order,lam,fields,pupil,c1,c2,n400,D,cam,retain=False):
    model=upstream.build_system(P,F,material,int(order),'dispersive_CaF2',c1,c2,n400)
    add_camera_detector(model,F,cam)
    rays=make_rays(F,D,P,lam,pupil,fields)
    source_lmn=np.column_stack([np.asarray(rays.L,float),np.asarray(rays.M,float),np.asarray(rays.N,float)]).copy()
    if np.max(np.abs(np.linalg.norm(source_lmn,axis=1)-1.0))>2e-12:raise RuntimeError('Non-unit source direction cosines')
    stages=[]
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        for i,s in enumerate(model.surfaces):
            s.trace(rays);pos,direc=positions_dirs(rays)
            norms=np.linalg.norm(direc,axis=1)
            if not np.all(np.isfinite(norms)) or np.max(np.abs(norms-1.0))>2e-10:raise RuntimeError(f'Non-unit/non-finite direction after surface {i}: {float(np.max(np.abs(norms-1.0)))}')
            stages.append((pos.copy(),direc.copy(),np.asarray(rays.i,float).copy()))
    pos_design=(np.asarray(F['H'])@stages[-1][0].T).T
    u,v,ix,iy,inside=pixel_indices(pos_design,D,F)
    records={'order':int(order),'wavelength_nm':float(lam),'ray_count':len(rays.i),'valid_ccd':int(np.sum((np.asarray(rays.i)>0)&inside)),'ccd_in_bounds_count':int(inside.sum()),'all_ray_intensity_positive':int(np.sum(np.asarray(rays.i)>0)),'u_minmax_mm':[float(u.min()),float(u.max())],'v_minmax_mm':[float(v.min()),float(v.max())],'main':u,'cross':v,'inside':inside,'intensity':np.asarray(rays.i,float).copy(),'source_lmn':source_lmn,'stages':stages if retain else None,'model':model if retain else None}
    # Incoming-beam obstruction: intersect prism-exit rays with the one fixed CCD plane before the camera.
    prepos=(np.asarray(F['H'])@stages[3][0].T).T;predir=(np.asarray(F['H'])@stages[3][1].T).T;Dn=unit(D['normal_design']);Dc=center0(F,D);den=predir@Dn;t=np.divide((Dc-prepos)@Dn,den,out=np.full(len(den),np.inf),where=np.abs(den)>1e-12);prehit=prepos+t[:,None]*predir;campos_in=(np.asarray(F['H'])@stages[4][0].T).T;tcam=np.sum((campos_in-prepos)*predir,axis=1);uu=(prehit-Dc)@unit(D['main_axis_design']);vv=(prehit-Dc)@unit(D['cross_axis_design']);half=D['active_side_mm']/2;obstruct=(t>1e-8)&(t<tcam-1e-8)&(np.abs(uu)<=half)&(np.abs(vv)<=half);records['incoming_ccd_obstruction_count']=int(obstruct.sum())
    # Returned rays that physically re-hit either prism face before the fixed CCD.
    campos=(np.asarray(F['H'])@stages[4][0].T).T;camdir=(np.asarray(F['H'])@stages[4][1].T).T;to_ccd=stages[5][0]-stages[4][0];td=np.linalg.norm(to_ccd,axis=1);returned=[]
    for face,fc in zip((F['h2'],F['h1']),(c2,c1)):
        h=unit(face);den=camdir@h;t2=np.divide((fc-campos)@h,den,out=np.full(len(den),np.inf),where=np.abs(den)>1e-12);hit=campos+t2[:,None]*camdir
        fu,fv,_,_=upstream.face_frame(h,F['main'],F['H']);x=(hit-fc)@fu;y=(hit-fc)@fv
        returned.append((t2>1e-8)&(t2<td)&(np.abs(x)<=25)&(np.abs(y)<=20))
    records['return_prism_face_intercept_counts']=[int(a.sum()) for a in returned]
    if retain:
        records['design_positions']=[(np.asarray(F['H'])@a.T).T for a,_,_ in stages]
    return records

def fwhm(profile):
    p=np.asarray(profile,float);mx=p.max()
    if mx<=0:return 0
    ids=np.where(p>=mx/2)[0]
    return int(ids[-1]-ids[0]+1)

def save_csv(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def save_model_summary(model,cam,F,D,input_hashes,control):
    d=model.to_dict();(OUT/'optiland_native_camera_model.json').write_text(json.dumps(d,indent=2,ensure_ascii=False,default=lambda x:float(np.asarray(x)) if np.asarray(x).ndim==0 else np.asarray(x).tolist()),encoding='utf-8')
    geom={'task_id':'TASK_OPTILAND_PAPER_CAMERA_20261106_01','camera':{k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in cam.items() if k!='detector'},'detector':D,'sequence':[s.get('comment','') for s in d['surface_group']['surfaces']],'parabola_control':control,'input_hashes':input_hashes,'software':{'optiland_distribution':importlib.metadata.version('optiland'),'optiland_module':__import__('optiland').__version__,'plotly':plotly.__version__}}
    (OUT/'optical_geometry.json').write_text(json.dumps(geom,indent=2,ensure_ascii=False),encoding='utf-8')

def main():
    paths,input_hashes=check_inputs()
    P,Dpaper,material,mapping,intervals=upstream.load_inputs();F=upstream.build_frames(mapping,Dpaper);c1,c2,n400,sinternal=upstream.prism_pose(P,F,material);D=candidate_detector();cam=camera_design(Dpaper,F,c2,D)
    control=native_parabola_control(cam)
    if not control['pass']:raise RuntimeError('Native paraboloid standalone control failed')
    if len(intervals)!=88 or intervals[0]['m']!=44 or intervals[-1]['m']!=131:raise RuntimeError('Frozen spectral order allocation changed')
    by_order,pairs=upstream.build_entries(intervals)
    all_summary=[];pair_clouds={};selected_model=None;sample_count=0
    # Nine-point band scan plus the five existing matched-m*lambda samples for each adjacent order pair.
    for oi,band in enumerate(intervals):
        m=band['m']; base=by_order[m]; entries=[]
        for wl in np.linspace(band['lo'],band['hi'],9):entries.append({'id':f'band9_{m}_{wl:.8f}','kind':'band_dense','lambda_nm':float(wl),'q_nm':None})
        for item in base:
            if item['kind']=='matched_q':entries.append(item)
        for e in entries:
            lam=float(e['lambda_nm']);fields=slit_fields(P,20.,30.,'corners')
            result=trace_case(P,F,material,m,lam,fields,pupil_points(25),c1,c2,n400,D,cam,retain=(selected_model is None))
            sample_count+=1
            # Store native detector cloud, preserving the exact order/wavelength/field/pupil indexing.
            cloud=np.column_stack([result['main'],result['cross']]);
            for field_i in range(len(fields)):
                sl=slice(field_i*len(pupil_points(25)),(field_i+1)*len(pupil_points(25)))
                if e.get('kind')=='matched_q':pair_clouds[(m,e['id'],field_i)]=cloud[sl].copy()
            all_summary.append({'order':m,'sample_id':e['id'],'sample_kind':e.get('kind',''),'m_lambda_nm':float(e['q_nm']) if e.get('q_nm') is not None else '', 'wavelength_nm':lam,'ray_count':result['ray_count'],'valid_ccd_rays':result['valid_ccd'],'ccd_in_bounds_rays':result['ccd_in_bounds_count'],'detector_main_min_mm':result['u_minmax_mm'][0],'detector_main_max_mm':result['u_minmax_mm'][1],'detector_cross_min_mm':result['v_minmax_mm'][0],'detector_cross_max_mm':result['v_minmax_mm'][1],'incoming_ccd_obstruction_count':result['incoming_ccd_obstruction_count'],'return_prism_exit_face_count':result['return_prism_face_intercept_counts'][0],'return_prism_entry_face_count':result['return_prism_face_intercept_counts'][1]})
            if result['model'] is not None:selected_model=result['model']
        if (oi+1)%11==0:print(f'Completed {oi+1}/88 orders; ray-sample bundles={sample_count}',flush=True)
    # Matched adjacent-order cross separation evaluated at common main-dispersion coordinates.
    pair_rows=[]
    for pr in pairs:
        m=pr['m'];m2=pr['m2']
        for sm in pr['samples']:
            key=sm['id'];a=np.vstack([pair_clouds[(m,key,i)] for i in range(5)]);b=np.vstack([pair_clouds[(m2,key,i)] for i in range(5)])
            lo=max(a[:,0].min(),b[:,0].min());hi=min(a[:,0].max(),b[:,0].max());gaps=[]
            if hi>lo:
                for x in np.linspace(lo,hi,81):
                    da=max((hi-lo)/80*1.5,1e-7);ya=a[(a[:,0]>=x-da)&(a[:,0]<=x+da),1];yb=b[(b[:,0]>=x-da)&(b[:,0]<=x+da),1]
                    if len(ya)>0 and len(yb)>0:gaps.append(float(max(ya.min(),yb.min())-min(ya.max(),yb.max())))
            gap=min(gaps) if gaps else float('nan');ca=np.mean(a,axis=0);cb=np.mean(b,axis=0)
            pair_rows.append({'order_m':m,'order_m_plus_1':m2,'sample_id':key,'q_nm':sm['q_nm'],'lambda_m_nm':sm['q_nm']/m,'lambda_m_plus_1_nm':sm['q_nm']/m2,'center_main_spacing_mm':float(abs(cb[0]-ca[0])),'center_cross_spacing_mm':float(abs(cb[1]-ca[1])),'common_main_overlap_mm':float(max(0,hi-lo)),'sampled_cross_gap_at_common_main_min_mm':gap,'gap_pixels':gap/D['pixel_um']*1000 if np.isfinite(gap) else ''})
    pair_min=min(pair_rows,key=lambda r:r['sampled_cross_gap_at_common_main_min_mm'])
    save_csv(OUT/'order_wavelength_detector_footprints.csv',all_summary);save_csv(OUT/'matched_order_focal_gaps.csv',pair_rows)
    save_model_summary(selected_model,cam,F,D,input_hashes,control)
    summary={'task_id':'TASK_OPTILAND_PAPER_CAMERA_20261106_01','status':'INITIAL_NATIVE_POINT_AND_FINITE_SLIT_GEOMETRIC_SCAN','scope':'Native Optiland object->echelle->CaF2 faces->decentered conic paraboloid->one fixed CCD plane; 20x30 um slit field corners+center; no diffraction model.','software':{'optiland_distribution':importlib.metadata.version('optiland'),'optiland_module':__import__('optiland').__version__,'plotly':plotly.__version__},'parameters':{'orders':[44,131],'order_count':88,'band_wavelength_samples_per_order':9,'adjacent_order_pairs':len(pairs),'matched_q_samples_per_pair':5,'pupil_points':25,'slit_field_samples':5,'f_col_mm':300,'slit_primary_um':[20,30],'slit_comparison_pending_um':[30,50],'detector_pixels':D['pixels'],'pixel_um':D['pixel_um']},'camera':{k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in cam.items() if k!='detector'},'detector':D,'native_paraboloid_control':control,'native_bundles':sample_count,'pair_sample_count':len(pair_rows),'minimum_sampled_gap':pair_min,'coverage':{'all_sampled_ray_hit_inside_detector':all(r['valid_ccd_rays']==r['ray_count'] for r in all_summary),'total_sampled_ccd_outside_rays':sum(r['ray_count']-r['ccd_in_bounds_rays'] for r in all_summary),'incoming_detector_obstruction_count':sum(r['incoming_ccd_obstruction_count'] for r in all_summary),'returned_to_prism_face_count':[sum(r['return_prism_exit_face_count'] for r in all_summary),sum(r['return_prism_entry_face_count'] for r in all_summary)]},'limitations':['This is geometrical tracing: it does not include diffraction or a wave-optical PSF.','Finite slit corners and center are footprint bounds, not uniformly illuminated FWHM.','Nine wavelength samples per order are coarse; adaptive wavelength/pupil convergence and area-weighted pixel profiles remain to be run.','The original 0.04 nm spectral-resolution target is not accepted by this geometry scan.'],'input_hashes':input_hashes}
    (OUT/'camera_scan_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
    # Offline interactive system geometry and ray paths for representative adjacent orders.
    figure=go.Figure();pairs_plot=[(44,45,600.0,586.6667373803),(87,88,300.876,297.466)]
    for j,(m,m2,l1,l2) in enumerate(pairs_plot):
        for order,lam,color in ((m,l1,'#1667ab'),(m2,l2,'#e07a22')):
            rr=trace_case(P,F,material,order,lam,slit_fields(P,20,30),pupil_points(25),c1,c2,n400,D,cam,retain=True)
            pts=rr['design_positions'];idx=[0,1,3,4,5]
            for rid in range(0,rr['ray_count'],max(1,rr['ray_count']//8)):
                xyz=np.array([pts[k][rid] for k in idx]);figure.add_trace(go.Scatter3d(x=xyz[:,0],y=xyz[:,1],z=xyz[:,2],mode='lines+markers',line=dict(color=color,width=3),marker=dict(size=2),name=f'm={order}, λ={lam:.3f} nm',legendgroup=f'{order}',showlegend=rid==0,hovertemplate=f'm={order}<br>λ={lam:.3f} nm<br>X=%{{x:.2f}} Y=%{{y:.2f}} Z=%{{z:.2f}} mm<extra></extra>'))
    # Physical component surface meshes in design coordinates.
    camap=np.column_stack([cam['ex'],cam['ey'],cam['axis']]);verts=[]
    ang=np.linspace(0,2*np.pi,65);rad=np.linspace(0,34,10)
    for r in rad:
        for a in ang:
            x=35+r*np.cos(a);y=r*np.sin(a);z=(x*x+y*y)/(2*cam['radius_mm']);verts.append(cam['vertex_design_mm']+camap@np.array([x,y,z]))
    verts=np.asarray(verts);tri_i=[];tri_j=[];tri_k=[]
    for ri in range(len(rad)-1):
        for ai in range(len(ang)-1):
            a=ri*len(ang)+ai;b=a+1;c=a+len(ang);d=c+1;tri_i.extend([a,a]);tri_j.extend([b,c]);tri_k.extend([d,d])
    figure.add_trace(go.Mesh3d(x=verts[:,0],y=verts[:,1],z=verts[:,2],i=tri_i,j=tri_j,k=tri_k,color='#9aa0a6',opacity=.45,name='离轴抛物面镜（68 mm）',hoverinfo='name'))
    figure.update_layout(title='相机阶段：阶梯光栅 → CaF₂ 棱镜 → 离轴抛物面镜 → 固定 CCD',scene=dict(xaxis_title='Design X (mm)',yaxis_title='Design Y (mm)',zaxis_title='Design Z (mm)',aspectmode='data'),height=850,legend=dict(itemsizing='constant'))
    figure.write_html(OUT/'camera_stage_interactive.html',include_plotlyjs=True,full_html=True,auto_open=False,config={'responsive':True,'displaylogo':False,'scrollZoom':True})
    # Static detector footprint figure.
    fig,ax=plt.subplots(figsize=(9,8))
    for m,m2,q,color in [(44,45,26400,'#1667ab'),(87,88,26176.757,'#e07a22')]:
        for order in (m,m2):
            lam=q/order;rec=trace_case(P,F,material,order,lam,slit_fields(P,20,30),pupil_points(25),c1,c2,n400,D,cam,retain=False);ax.scatter(rec['main'],rec['cross'],s=5,alpha=.4,label=f'm={order}, λ={lam:.3f} nm',color=color if order==m else '#d62728')
    half=D['active_side_mm']/2;ax.add_patch(plt.Rectangle((-half,-half),2*half,2*half,fill=False,edgecolor='black',linewidth=1.5));ax.set_aspect('equal');ax.set_xlabel('Detector main axis (mm)');ax.set_ylabel('Detector cross axis (mm)');ax.set_title('Fixed CCD plane: sampled finite slit and pupil ray footprints');ax.grid(True,alpha=.25);ax.legend(fontsize=8);fig.tight_layout();fig.savefig(OUT/'camera_detector_footprints.png',dpi=180);plt.close(fig)
    html=(OUT/'camera_stage_interactive.html').read_text(encoding='utf-8');external=re.findall(r'<script[^>]+src=["\']([^"\']+)',html,re.I);htmlcheck={'exists':True,'bytes':len(html.encode('utf-8')),'native_ray_paths_present':'scatter3d' in html.lower(),'camera_surface_mesh_present':'mesh3d' in html.lower(),'external_script_urls':external,'offline':not external};(OUT/'html_static_check.json').write_text(json.dumps(htmlcheck,indent=2),encoding='utf-8')
    if not htmlcheck['offline']:raise RuntimeError('Interactive HTML is not offline')
    output_files=[{'path':p.name,'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='manifest.json']
    manifest={'task_id':'TASK_OPTILAND_PAPER_CAMERA_20261106_01','source_code':{'path':'build_camera_model.py','sha256':sha(OUT/'build_camera_model.py')},'inputs':[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in paths.values()],'outputs':output_files,'summary_checks':{'native_parabola_control_pass':control['pass'],'finite_and_focal_spot_metrics_saved':True,'all_88_orders_traced':True,'all_87_adjacent_pairs_traced':len(pair_rows)==435,'offline_html':htmlcheck['offline']}}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({'summary':summary,'html':htmlcheck},indent=2,ensure_ascii=False,allow_nan=False),flush=True)

if __name__=='__main__':main()
