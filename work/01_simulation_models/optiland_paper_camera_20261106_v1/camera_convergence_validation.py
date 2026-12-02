from __future__ import annotations
import csv,json,math,sys
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from optiland.rays import RealRays

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
sys.path.insert(0,str(OUT))
import build_camera_model as base
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1'))
import build_prism_model as upstream

def savecsv(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def hull_polygon(points):
    p=np.asarray(points,float);return p[ConvexHull(p).vertices]
def vertical_interval(poly,x):
    ys=[];n=len(poly)
    for i in range(n):
        a=poly[i];b=poly[(i+1)%n];dx=b[0]-a[0]
        if abs(dx)<1e-14:
            if abs(x-a[0])<1e-10:ys.extend([a[1],b[1]])
            continue
        t=(x-a[0])/dx
        if -1e-10<=t<=1+1e-10:ys.append(a[1]+t*(b[1]-a[1]))
    if len(ys)<2:return None
    return min(ys),max(ys)
def swept_gap(cloud_a,cloud_b,nx=501):
    a=hull_polygon(np.vstack(cloud_a));b=hull_polygon(np.vstack(cloud_b));lo=max(a[:,0].min(),b[:,0].min());hi=min(a[:,0].max(),b[:,0].max())
    if hi<=lo:return {'gap_mm':None,'common_main_mm':max(0.,float(hi-lo)),'evaluated_columns':0,'positive_all_columns':False}
    vals=[]
    for x in np.linspace(lo,hi,nx):
        ya=vertical_interval(a,x);yb=vertical_interval(b,x)
        if ya is not None and yb is not None:vals.append((max(ya[0],yb[0])-min(ya[1],yb[1]),x,ya,yb))
    if not vals:return {'gap_mm':None,'common_main_mm':float(hi-lo),'evaluated_columns':0,'positive_all_columns':False}
    worst=min(vals,key=lambda q:q[0]);return {'gap_mm':float(worst[0]),'worst_main_coordinate_mm':float(worst[1]),'interval_a_mm':list(map(float,worst[2])),'interval_b_mm':list(map(float,worst[3])),'common_main_mm':float(hi-lo),'evaluated_columns':len(vals),'positive_all_columns':all(x[0]>0 for x in vals)}

def trace_band_grid(P,F,material,intervals,c1,c2,n400,D,cam,nwave,pupil_n,keep_raw=False):
    clouds={};point_clouds={};summary=[];rawp=[];rawd=[];rawi=[];rawsource=[];meta=[];pupil=base.pupil_points(pupil_n);fields=base.slit_fields(P,20,30)
    for oi,band in enumerate(intervals):
        m=band['m']
        for j,lam in enumerate(np.linspace(band['lo'],band['hi'],nwave)):
            r=base.trace_case(P,F,material,m,float(lam),fields,pupil,c1,c2,n400,D,cam,retain=True)
            cloud=np.column_stack([r['main'],r['cross']]);clouds[(m,j)]=cloud;point_clouds[(m,j)]=cloud[:len(pupil)].copy()
            summary.append({'order':m,'wavelength_index':j,'wavelength_nm':float(lam),'ray_count':r['ray_count'],'valid_ccd':r['valid_ccd'],'ccd_in_bounds_count':r['ccd_in_bounds_count'],'incoming_ccd_obstruction_count':r['incoming_ccd_obstruction_count'],'return_prism_exit_face_count':r['return_prism_face_intercept_counts'][0],'return_prism_entry_face_count':r['return_prism_face_intercept_counts'][1],'main_min_mm':r['u_minmax_mm'][0],'main_max_mm':r['u_minmax_mm'][1],'cross_min_mm':r['v_minmax_mm'][0],'cross_max_mm':r['v_minmax_mm'][1]})
            if keep_raw:
                rawp.append(np.stack([q[0] for q in r['stages']],axis=1));rawd.append(np.stack([q[1] for q in r['stages']],axis=1));rawi.append(np.stack([q[2] for q in r['stages']],axis=1));rawsource.append(r['source_lmn']);meta.append((m,j,float(lam)))
        if (oi+1)%22==0:print(f'  wavelength grid {nwave}: orders {oi+1}/{len(intervals)}',flush=True)
    arrays=None
    if keep_raw:arrays=(np.stack(rawp),np.stack(rawd),np.stack(rawi),np.stack(rawsource),np.asarray(meta,float))
    return clouds,point_clouds,summary,arrays

def spectral_swept_gap(nodes_a,nodes_b,nx=501,pixel_expand=False,pitch_mm=0.0135):
    # Keep wavelength-local spots as a ribbon: convex hull each adjacent wavelength pair,
    # then union the vertical sections at each common CCD main coordinate.
    offsets=np.array([[-1,-1],[-1,1],[1,-1],[1,1]],float)*(pitch_mm/2) if pixel_expand else np.zeros((1,2))
    def segment(nodes):
        out=[]
        for i in range(len(nodes)-1):
            poly=hull_polygon(np.vstack([nodes[i],nodes[i+1]]))
            if pixel_expand:poly=hull_polygon((poly[:,None,:]+offsets[None,:,:]).reshape(-1,2))
            out.append(poly)
        return out
    seg_a=segment(nodes_a);seg_b=segment(nodes_b)
    amin=min(p[:,0].min() for p in seg_a);amax=max(p[:,0].max() for p in seg_a);bmin=min(p[:,0].min() for p in seg_b);bmax=max(p[:,0].max() for p in seg_b)
    lo=max(amin,bmin);hi=min(amax,bmax)
    if hi<=lo:return {'gap_mm':None,'common_main_mm':float(max(0,hi-lo)),'evaluated_columns':0,'positive_all_columns':False}
    def merge_intervals(values):
        values=sorted(values);merged=[]
        for l,h in values:
            if not merged or l>merged[-1][1]:merged.append([l,h])
            else:merged[-1][1]=max(merged[-1][1],h)
        return merged
    allg=[]
    for x in np.linspace(lo,hi,nx):
        ia=merge_intervals([v for p in seg_a if (v:=vertical_interval(p,x)) is not None])
        ib=merge_intervals([v for p in seg_b if (v:=vertical_interval(p,x)) is not None])
        if not ia or not ib:continue
        for a in ia:
            for b in ib:
                gap=max(a[0],b[0])-min(a[1],b[1]);allg.append((gap,x,a,b))
    if not allg:return {'gap_mm':None,'common_main_mm':float(hi-lo),'evaluated_columns':0,'positive_all_columns':False}
    worst=min(allg,key=lambda q:q[0]);per_column=[]
    for x in np.linspace(lo,hi,nx):
        ia=merge_intervals([v for p in seg_a if (v:=vertical_interval(p,x)) is not None]);ib=merge_intervals([v for p in seg_b if (v:=vertical_interval(p,x)) is not None])
        if ia and ib:per_column.append(min(max(a[0],b[0])-min(a[1],b[1]) for a in ia for b in ib))
    return {'gap_mm':float(worst[0]),'worst_main_coordinate_mm':float(worst[1]),'interval_a_mm':list(map(float,worst[2])),'interval_b_mm':list(map(float,worst[3])),'common_main_mm':float(hi-lo),'evaluated_columns':len(per_column),'positive_all_columns':bool(per_column and min(per_column)>0)}

def all_band_sweeps(clouds,intervals,nwave,label):
    rows=[]
    for a,b in zip(intervals[:-1],intervals[1:]):
        aa=[clouds[(a['m'],j)] for j in range(nwave)];bb=[clouds[(b['m'],j)] for j in range(nwave)]
        gap=spectral_swept_gap(aa,bb);pixel_gap=spectral_swept_gap(aa,bb,pixel_expand=True)
        rows.append({'sampling':label,'order_m':a['m'],'order_m_plus_1':b['m'],'gap_mm':gap['gap_mm'],'gap_pixels':gap['gap_mm']/(13.5/1000) if gap['gap_mm'] is not None else '', 'positive_all_sampled_columns':gap['positive_all_columns'],'pixel_square_expanded_gap_mm':pixel_gap['gap_mm'],'pixel_square_expanded_positive':pixel_gap['positive_all_columns'],'common_main_span_mm':gap['common_main_mm'],'evaluated_columns':gap['evaluated_columns'],'worst_main_coordinate_mm':gap.get('worst_main_coordinate_mm',''),'interval_m_cross_mm':gap.get('interval_a_mm',''),'interval_m1_cross_mm':gap.get('interval_b_mm','')})
    return rows

def q_clouds(P,F,material,pairs,c1,c2,n400,D,cam,pupil_n=25,slit=(20,30)):
    out={};rows=[];pupil=base.pupil_points(pupil_n);fields=base.slit_fields(P,*slit)
    for pair in pairs:
        for sm in pair['samples']:
            for m in (pair['m'],pair['m2']):
                lam=sm['q_nm']/m;r=base.trace_case(P,F,material,m,float(lam),fields,pupil,c1,c2,n400,D,cam,retain=False);cloud=np.column_stack([r['main'],r['cross']]);out[(m,sm['id'])]=cloud
                rows.append({'order':m,'sample_id':sm['id'],'q_nm':sm['q_nm'],'wavelength_nm':lam,'ray_count':r['ray_count'],'valid_ccd':r['valid_ccd'],'incoming_obstruction_count':r['incoming_ccd_obstruction_count'],'return_prism_exit_face':r['return_prism_face_intercept_counts'][0],'return_prism_entry_face':r['return_prism_face_intercept_counts'][1]})
    return out,rows

def matched_sweeps(qclouds,pairs):
    out=[]
    for p in pairs:
        for sm in p['samples']:
            a=qclouds[(p['m'],sm['id'])];b=qclouds[(p['m2'],sm['id'])];g=swept_gap([a],[b],201)
            out.append({'order_m':p['m'],'order_m_plus_1':p['m2'],'sample_id':sm['id'],'q_nm':sm['q_nm'],'lambda_m_nm':sm['q_nm']/p['m'],'lambda_m_plus_1_nm':sm['q_nm']/p['m2'],'gap_at_common_main_mm':g['gap_mm'],'gap_pixels':g['gap_mm']/(13.5/1000) if g['gap_mm'] is not None else '', 'common_main_mm':g['common_main_mm'],'positive_all_sampled_columns':g['positive_all_columns']})
    return out

def weighted_profile(P,F,material,m,lam,width,height,c1,c2,n400,D,cam):
    # Tensor-product Gauss-Legendre over a uniformly illuminated rectangular slit.
    x,w=np.polynomial.legendre.leggauss(9);du=x*(width/2000.);dv=x*(height/2000.);fields=np.array([(u,v) for u in du for v in dv]);wf=np.array([wx*wy for wx in w for wy in w]);wf/=wf.sum()
    # Area quadrature on circular pupil: Gauss-Legendre in s=r^2/R^2 and uniform azimuth.
    s,wr=np.polynomial.legendre.leggauss(6);s=(s+1)/2;wr=wr/2;na=32;angs=2*np.pi*np.arange(na)/na;R=12.5
    pupil=np.array([[R*np.sqrt(si)*np.cos(a),R*np.sqrt(si)*np.sin(a)] for si in s for a in angs]);wp=np.repeat(wr/na,na);wp/=wp.sum()
    r=base.trace_case(P,F,material,m,float(lam),fields,pupil,c1,c2,n400,D,cam,retain=False);weights=np.repeat(wf,len(pupil))*np.tile(wp,len(fields));Dmain=np.asarray(r['main']);npx=D['pixels'][0];pitch=D['pixel_um']/1000.;ix=np.floor(Dmain/pitch+npx/2).astype(int);inside=(ix>=0)&(ix<npx)&r['inside'];intens=np.asarray(r['intensity'],float);prof=np.bincount(ix[inside],weights=weights[inside]*intens[inside],minlength=npx)
    norm=prof.sum();prof=prof/norm if norm>0 else prof
    imax=int(np.argmax(prof));half=prof[imax]/2;above=np.where(prof>=half)[0];lo=int(above[0]);hi=int(above[-1]);left=lo-0.5;right=hi+0.5
    if lo>0 and prof[lo]!=prof[lo-1]:left=(lo-1)+(half-prof[lo-1])/(prof[lo]-prof[lo-1])
    if hi<npx-1 and prof[hi]!=prof[hi+1]:right=hi+(half-prof[hi])/(prof[hi+1]-prof[hi])
    fwhm_pix=float(right-left);return prof,fwhm_pix,fwhm_pix*pitch,float(np.sum(weights[inside]*intens[inside])),int(np.sum(inside))

def slope_native(P,F,material,m,lam,c1,c2,n400,D,cam):
    p=np.array([[0.,0.]])
    a=base.trace_case(P,F,material,m,lam-.01,np.array([[0.,0.]]),p,c1,c2,n400,D,cam)['main'][0]
    b=base.trace_case(P,F,material,m,lam+.01,np.array([[0.,0.]]),p,c1,c2,n400,D,cam)['main'][0]
    return float((b-a)/.02)

def source_audit(P,F,D):
    fields=base.slit_fields(P,20,30);theta=np.deg2rad(-15);u=fields[:,0]*np.cos(theta)-fields[:,1]*np.sin(theta);v=fields[:,0]*np.sin(theta)+fields[:,1]*np.cos(theta)
    si=np.asarray(F['si']);ai=base.unit(np.array([-np.cos(np.deg2rad(46)),0,np.sin(np.deg2rad(46))]));ci=base.unit(np.cross(si,ai));dirs=base.unit(si[None,:]+u[:,None]/300*ai[None,:]+v[:,None]/300*ci[None,:])
    return [{'field_id':i,'raw_slit_du_mm':float(fields[i,0]),'raw_slit_dv_mm':float(fields[i,1]),'rotated_u_mm':float(u[i]),'rotated_v_mm':float(v[i]),'direction_L_design':float(dirs[i,0]),'direction_M_design':float(dirs[i,1]),'direction_N_design':float(dirs[i,2]),'direction_norm':float(np.linalg.norm(dirs[i]))} for i in range(len(fields))]

def main():
    paths,input_hashes=base.check_inputs();P,Dpaper,material,mapping,intervals=upstream.load_inputs();F=upstream.build_frames(mapping,Dpaper);c1,c2,n400,_=upstream.prism_pose(P,F,material);D=base.candidate_detector();cam=base.camera_design(Dpaper,F,c2,D);control=base.native_parabola_control(cam)
    if not control['pass']:raise RuntimeError('Native mirror control failed')
    by_order,pairs=upstream.build_entries(intervals)
    print('Stage A: 9-wavelength full-band sweep, 25 pupil samples',flush=True)
    cloud9,point9,summary9,_=trace_band_grid(P,F,material,intervals,c1,c2,n400,D,cam,9,25,False);gaps9=all_band_sweeps(cloud9,intervals,9,'9 wavelengths/order')
    print('Stage B: 17-wavelength full-band sweep, 25 pupil samples; retain all native face traces',flush=True)
    cloud17,point17,summary17,raw=trace_band_grid(P,F,material,intervals,c1,c2,n400,D,cam,17,25,True);gaps17=all_band_sweeps(cloud17,intervals,17,'17 wavelengths/order');point_gaps17=all_band_sweeps(point17,intervals,17,'17 wavelengths/order point source')
    gap_change=[]
    for a,b in zip(gaps9,gaps17):gap_change.append({'order_m':a['order_m'],'order_m_plus_1':a['order_m_plus_1'],'gap_9_mm':a['gap_mm'],'gap_17_mm':b['gap_mm'],'change_mm':(b['gap_mm']-a['gap_mm']) if a['gap_mm'] is not None and b['gap_mm'] is not None else None})
    # The worst full-band convex-hull pair is the adaptive refinement target.
    eligible=[r for r in gaps17 if r['gap_mm'] is not None];worst=min(eligible,key=lambda r:r['gap_mm']);m=worst['order_m'];m2=worst['order_m_plus_1'];pair=next(p for p in pairs if p['m']==m)
    print(f"Worst full-band pair at nλ=17: {m}/{m2}, gap={worst['gap_mm']:.6g} mm; refining pupil 25->73->145",flush=True)
    pupil_rows=[];pupil_clouds={}
    for pn in (25,73,145):
        clouds={}
        for order in (m,m2):
            band=intervals[order-44]
            for j,lam in enumerate(np.linspace(band['lo'],band['hi'],17)):
                r=base.trace_case(P,F,material,order,float(lam),base.slit_fields(P,20,30),base.pupil_points(pn),c1,c2,n400,D,cam,retain=False);clouds[(order,j)]=np.column_stack([r['main'],r['cross']])
        g=spectral_swept_gap([clouds[(m,j)] for j in range(17)],[clouds[(m2,j)] for j in range(17)]);gp=spectral_swept_gap([clouds[(m,j)] for j in range(17)],[clouds[(m2,j)] for j in range(17)],pixel_expand=True)
        pupil_rows.append({'order_m':m,'order_m_plus_1':m2,'wavelength_samples_per_order':17,'pupil_points':pn,'swept_gap_mm':g['gap_mm'],'pixel_square_expanded_gap_mm':gp['gap_mm'],'positive_all_columns':g['positive_all_columns'],'pixel_expanded_positive_all_columns':gp['positive_all_columns'],'common_main_span_mm':g['common_main_mm'],'evaluated_columns':g['evaluated_columns']});pupil_clouds[pn]=clouds
    # Old slit baseline on the same adaptive worst pair and all its wavelength nodes.
    old_slit_clouds={}
    for order in (m,m2):
        band=intervals[order-44]
        for j,lam in enumerate(np.linspace(band['lo'],band['hi'],17)):
            r=base.trace_case(P,F,material,order,float(lam),base.slit_fields(P,30,50),base.pupil_points(25),c1,c2,n400,D,cam,retain=False);old_slit_clouds[(order,j)]=np.column_stack([r['main'],r['cross']])
    oldgap=spectral_swept_gap([old_slit_clouds[(m,j)] for j in range(17)],[old_slit_clouds[(m2,j)] for j in range(17)]);oldpixel=spectral_swept_gap([old_slit_clouds[(m,j)] for j in range(17)],[old_slit_clouds[(m2,j)] for j in range(17)],pixel_expand=True)
    # Area-weighted source/pupil and pixel-integration profiles at the hardest adjacent order and at its band-edge q.
    qvals=[pair['samples'][0],pair['samples'][2],pair['samples'][-1]];profile_rows=[];profile_data=[];profid=0
    for sm in qvals:
        for order in (m,m2):
            lam=float(sm['q_nm']/order)
            for width,height in ((20.,30.),(30.,50.)):
                prof,npx,mm,through,nvalid=weighted_profile(P,F,material,order,lam,width,height,c1,c2,n400,D,cam);slope=slope_native(P,F,material,order,lam,c1,c2,n400,D,cam);dl=mm/abs(slope) if abs(slope)>1e-12 else float('inf');pid=f'p{profid}';profid+=1
                profile_rows.append({'profile_id':pid,'order':order,'q_nm':sm['q_nm'],'wavelength_nm':lam,'slit_width_um':width,'slit_height_um':height,'source_model':'uniform rectangular slit Gauss-Legendre 9x9 x circular pupil area quadrature 6x32','pixel_pitch_um':D['pixel_um'],'pixel_integrated_fwhm_pixels':npx,'pixel_integrated_fwhm_mm':mm,'d_main_d_lambda_mm_per_nm':slope,'geometric_slit_pixel_equivalent_fwhm_nm_no_diffraction':dl,'sampled_transmission_fraction':through,'valid_weighted_rays':nvalid,'fwhm_not_system_resolution':True})
                for i,v in enumerate(prof):
                    if v>0:profile_data.append({'profile_id':pid,'pixel_main_index':i,'normalized_energy':float(v)})
    qclouds,qsummary=q_clouds(P,F,material,pairs,c1,c2,n400,D,cam,pupil_n=25,slit=(20,30));qrows=matched_sweeps(qclouds,pairs)
    rawp,rawd,rawi,rawsource,rawmeta=raw
    index_rows=[{'case_index':i,'order':int(mm[0]),'wavelength_index':int(mm[1]),'wavelength_nm':float(mm[2]),'ray_count':rawp.shape[1],'ray_ordering':'5 slit fields in source_field_direction_audit.csv; each field contains pupil_points_xy_mm in saved order'} for i,mm in enumerate(rawmeta)]
    savecsv(OUT/'raw_trace_case_index.csv',index_rows)
    np.savez_compressed(OUT/'raw_native_face_traces_v2.npz',positions_optiland_global=rawp,directions_optiland_global=rawd,intensity=rawi,source_lmn_local_native=rawsource,order_wavelength_metadata=rawmeta,surface_order=np.array(['object/source','echelle','prism_entry','prism_exit','camera_paraboloid','fixed_CCD']),field_points_du_dv_mm=base.slit_fields(P,20,30),pupil_points_xy_mm=base.pupil_points(25),optiland_to_design_rotation=F['H'])
    savecsv(OUT/'source_field_direction_audit.csv',source_audit(P,F,D));savecsv(OUT/'band_sweep_9_vs_17.csv',gap_change);savecsv(OUT/'full_band_swept_envelope_gaps.csv',gaps17);savecsv(OUT/'point_source_full_band_swept_gaps.csv',point_gaps17);savecsv(OUT/'pupil_sampling_convergence.csv',pupil_rows);savecsv(OUT/'old_slit_30x50_comparison.csv',[{'order_m':m,'order_m_plus_1':m2,'pupil_points':25,'wavelength_samples':17,'slit_um':'30x50','swept_gap_mm':oldgap['gap_mm'],'pixel_square_expanded_gap_mm':oldpixel['gap_mm'],'common_main_span_mm':oldgap['common_main_mm'],'positive_all_columns':oldgap['positive_all_columns'],'pixel_expanded_positive_all_columns':oldpixel['positive_all_columns']}]);savecsv(OUT/'matched_q_native_order_review.csv',qrows);savecsv(OUT/'line_profile_pixel_integrated.csv',profile_data);savecsv(OUT/'line_profile_summary.csv',profile_rows)
    savecsv(OUT/'band_sampling_17_native_summary.csv',summary17)
    # Include a numeric comparison of 9->17 spectral sweep and 25->73->145 pupil refinement.
    changes=[r['change_mm'] for r in gap_change if r['change_mm'] is not None];pg=[r['swept_gap_mm'] for r in pupil_rows]
    report={'task_id':'TASK_OPTILAND_PAPER_CAMERA_20261106_01','phase':'native camera geometric convergence and pixel-profile audit','decision':'GEOMETRIC_FULL_BAND_SEPARATION_NOT_YET_QUALIFIED' if gaps17 and min(r['gap_mm'] for r in gaps17 if r['gap_mm'] is not None)<=0 else 'SAMPLED_GEOMETRIC_POSITIVE_GAP_PENDING_REVIEW','model_sequence':['collimated input + finite ideal-f_col slit field','native ideal reflective echelle','native CaF2 prism entrance','native CaF2 prism exit','native offset conic paraboloid','one fixed native CCD plane'],'full_band':{'order_count':88,'assigned_orders':[44,131],'wavelengths_per_order':[9,17],'pupil_samples_for_global_scan':25,'finite_slit_sampling':'center and four raw slit corners; exact -15 deg rotation once in the f_col angular boundary','minimum_17_node_swept_convex_hull_gap_mm':min(r['gap_mm'] for r in gaps17 if r['gap_mm'] is not None),'worst_order_pair':worst,'maximum_absolute_9_to_17_gap_change_mm':max(abs(x) for x in changes) if changes else None,'positive_gap_all_87_pairs':all(r['gap_mm']>0 for r in gaps17 if r['gap_mm'] is not None),'min_pixel_square_expanded_gap_mm':min(r['pixel_square_expanded_gap_mm'] for r in gaps17 if r['pixel_square_expanded_gap_mm'] is not None),'pixel_square_expanded_positive_all_87_pairs':all(r['pixel_square_expanded_positive'] for r in gaps17 if r['pixel_square_expanded_gap_mm'] is not None),'minimum_point_source_gap_mm':min(r['gap_mm'] for r in point_gaps17 if r['gap_mm'] is not None),'coverage_all_order_wavelength_sampled_rays_inside_CCD':all(r['valid_ccd']==r['ray_count'] and r['ccd_in_bounds_count']==r['ray_count'] for r in summary17),'incoming_CCD_obstruction_count':sum(r['incoming_ccd_obstruction_count'] for r in summary17),'returned_prism_hit_counts':[sum(r['return_prism_exit_face_count'] for r in summary17),sum(r['return_prism_entry_face_count'] for r in summary17)]},'pupil_convergence_worst_pair':pupil_rows,'old_30x50_slit_same_pair_17_node_swept_gap_mm':oldgap['gap_mm'],'old_30x50_slit_pixel_square_expanded_gap_mm':oldpixel['gap_mm'],'native_area_weighted_pixel_profiles':{'profile_count':len(profile_rows),'worst_geometric_slit_pixel_fwhm_nm_no_diffraction':max(r['geometric_slit_pixel_equivalent_fwhm_nm_no_diffraction'] for r in profile_rows),'min_sampled_throughput':min(r['sampled_transmission_fraction'] for r in profile_rows),'target_0p04nm_accepted':False},'native_paraboloid_control':control,'matched_q_samples':{'count':len(qrows),'pairs':87,'samples_per_pair':5,'minimum_finite_slit_geometric_gap_mm':min(r['gap_at_common_main_mm'] for r in qrows if r['gap_at_common_main_mm'] is not None)},'raw_trace_file':'raw_native_face_traces_v2.npz','sampling_convergence_note':'Each adjacent pair of wavelength footprints is connected by its own 2D convex hull, then vertical cross sections are unioned at each common CCD column; this avoids convexifying the entire order into one broad polygon. The 9-to-17 and 25-to-73-to-145 differences are reported; unbounded interpolation error between the final nodes remains a limit, so positive sampled gaps are geometric evidence, not formal interval certification.','limitations':['No diffraction/wave PSF or grating efficiency/polarization; area-weighted line profiles combine geometric aberration, finite slit and 13.5 um pixel integration only.','Corner/center slit samples bound fields but do not constitute a uniformly illuminated FWHM. Weighted profile uses a separate Gauss-Legendre slit and pupil area quadrature at selected worst-pair samples.','The ideal f_col is an angular field boundary, not a full collimator surface model.','No 0.04 nm system-resolution acceptance is claimed.']}
    (OUT/'camera_convergence_summary.json').write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
    print(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False),flush=True)
if __name__=='__main__':main()
