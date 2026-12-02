from __future__ import annotations
import hashlib, importlib.metadata, json, math, sys, time, warnings
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
CAMERA=ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1'
sys.path.insert(0,str(CAMERA))
import build_camera_model as cm

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save_json(path,obj):
    Path(path).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8')
def disk_grid(nr=4,na=8,radius=1.0):
    return np.asarray([(radius*math.sqrt((ir+.5)/nr)*math.cos(2*math.pi*ia/na),
                        radius*math.sqrt((ir+.5)/nr)*math.sin(2*math.pi*ia/na))
                       for ir in range(nr) for ia in range(na)],float)
def unit(x):
    x=np.asarray(x,float); return x/np.linalg.norm(x,axis=-1,keepdims=True)
def solid_angle(na):
    # For uniform radiance, the projected measure is integral(cos(theta) dOmega)=pi*NA^2.
    return math.pi*na*na
def main():
    start=time.time()
    task_prompt=ROOT/'wiki/01_Projects/Optiland_Five_Fiber_High_Throughput_Review_20261109/prompts/STAGE3A_THROUGHPUT.md'
    active=ROOT/'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/active_config.json'
    old_review=ROOT/'wiki/01_Projects/Optiland_Five_Fiber_Camera_Focus_Review_20261109/FINAL_REVIEW.md'
    geom=CAMERA/'optical_geometry.json'; builder=CAMERA/'build_camera_model.py'
    cfg=json.loads(active.read_text(encoding='utf-8'))
    NAsrc=float(cfg['fiber']['NA']); core_um=float(cfg['fiber']['core_diameter_um']);nf=int(cfg['fiber']['count'])
    groove=float(cfg['echelle']['line_density_per_mm']); blaze=float(cfg['echelle']['blaze_deg'])
    P,Dp,mat,mapping,intervals=cm.upstream.load_inputs(); F=cm.upstream.build_frames(mapping,Dp)
    c1,c2,n400,_=cm.upstream.prism_pose(P,F,mat)
    theta_src=math.asin(NAsrc); omega_src=solid_angle(NAsrc)
    beam_rows=[]
    for fraction in (.60,.80,1.0):
        if fraction < 1:
            na_exact=NAsrc*math.sqrt(fraction)
            theta=math.asin(na_exact)
        else: theta=theta_src; na_exact=NAsrc
        row={'angular_fraction_uniform_radiance_eta':fraction,'theta_deg':math.degrees(theta),'NA_exact_sin':na_exact,
             'NA_paraxial_sqrt_fraction':NAsrc*math.sqrt(fraction),'projected_angular_measure_pi_NA2_sr':solid_angle(na_exact)}
        for f in (300.,1800.,2400.):
            dia=2*f*math.tan(theta)
            row[f'fcol_{int(f)}mm']={'sine_condition_diameter_mm':2*f*na_exact,'thin_lens_cone_diameter_mm':dia,'collimated_beam_diameter_mm':dia,'echelle_surface_footprint_at_46deg_7p5deg_mm':dia/(math.cos(math.radians(blaze))*math.cos(math.radians(float(cfg['echelle']['gamma_deg'])))),
                                     'prism_camera_clear_aperture_floor_mm':dia,
                                     'ideal_M_min_if_output_NA_le_1':na_exact}
        beam_rows.append(row)
    A_fiber=math.pi*(core_um/2000)**2
    G_source_one=A_fiber*omega_src
    core_fwhm_um=math.sqrt(3)/2*core_um
    d=1/groove
    bands=[{'order':131,'wavelength_nm':200.1},{'order':65,'wavelength_nm':400.0},{'order':44,'wavelength_nm':599.9}]
    widths=[]
    for b in bands:
        for f in (300.,1800.,2400.):
            alpha=math.radians(blaze)
            da_support=(d*math.cos(alpha)/b['order'])*(core_um/1000/f)*1e6
            da_fwhm=(d*math.cos(alpha)/b['order'])*(core_fwhm_um/1000/f)*1e6
            widths.append({'order':b['order'],'wavelength_nm':b['wavelength_nm'],'f_col_mm':f,
                           'full_core_support_nm_first_order':da_support,'uniform_circle_projection_FWHM_nm_first_order':da_fwhm,
                           'fwhm_only_meets_0p04':da_fwhm<=.04,'support_width_only_meets_0p04':da_support<=.04,
                           'assumptions':'fixed chief alpha=blaze, local grating equation derivative; fiber core uniformly filled; excludes diffraction, aberrations, finite detector, other line-spread terms'})
    core=disk_grid(4,8,core_um/2000)
    pupil_unit=disk_grid(4,8,1.)
    fibers=np.asarray([-1.6,-0.8,0.0,0.8,1.6],float)
    rot=math.radians(-15.)
    ai=unit(np.array([-math.cos(math.radians(46)),0,math.sin(math.radians(46))]))
    src_rows=[]; all_arrays={k:[] for k in ['source_id','order','wavelength_nm','f_col_mm','source_xy_mm','pupil_xy_mm','input_weight','pre_position_mm','pre_direction_lmn','post_position_mm','post_direction_lmn','alive_after_grating']}
    conditions=[(131,200.1),(65,400.0),(44,599.9)]
    total=0
    for fcol in (300.,1800.,2400.):
        rp=12.5
        pupil=pupil_unit*rp
        na_pupil=rp/math.sqrt(fcol*fcol+rp*rp)
        accepted_fraction=min((na_pupil/NAsrc)**2,1.0)
        for order,wl in conditions:
            iv=next((q for q in intervals if int(q['m'])==order and q['lo']<=wl<q['hi']),None)
            if iv is None: raise RuntimeError(f'No FSR assignment for m={order}, wavelength={wl}')
            model=cm.upstream.build_system(P,F,mat,int(order),'dispersive_CaF2',c1,c2,n400)
            fields=[]
            source_xy=[]; pupil_xy=[]; source_id=[]
            for fi,center in enumerate(fibers):
                for xy in core:
                    du=center+xy[0]; dv=xy[1]
                    fields.append([du*math.cos(rot)-dv*math.sin(rot),du*math.sin(rot)+dv*math.cos(rot)])
                    source_xy.append([du,dv]); source_id.append(fi)
            fields=np.asarray(fields); source_xy=np.asarray(source_xy); source_id=np.asarray(source_id,np.int16)
            dirs=unit(np.asarray(F['si'])[None,:]+fields[:,0,None]/fcol*ai[None,:]+fields[:,1,None]/fcol*np.cross(np.asarray(F['si']),ai)[None,:])
            local=(np.asarray(F['H']).T@dirs.T).T
            ncore=len(core); npup=len(pupil)
            pos=np.tile(np.column_stack([pupil,np.full(npup,-20.)]),(len(fields),1))
            raydir=np.repeat(local,npup,axis=0)
            from optiland.rays import RealRays
            rays=RealRays(x=pos[:,0],y=pos[:,1],z=pos[:,2],L=raydir[:,0],M=raydir[:,1],N=raydir[:,2],intensity=np.ones(len(pos)),wavelength=np.full(len(pos),wl/1000))
            w=accepted_fraction/(nf*ncore*npup); rays.i=np.full(len(pos),w); rays.w[:]=wl/1000
            before_pos=pos.copy(); before_dir=raydir.copy()
            with warnings.catch_warnings():
                warnings.simplefilter('ignore',RuntimeWarning)
                model.surfaces[1].trace(rays)
            post_pos=np.column_stack([rays.x,rays.y,rays.z]); post_dir=np.column_stack([rays.L,rays.M,rays.N]); alive=np.asarray(rays.i)>0
            n=len(pos); total+=n
            all_arrays['source_id'].append(np.repeat(source_id,npup)); all_arrays['order'].append(np.full(n,order,np.int16)); all_arrays['wavelength_nm'].append(np.full(n,wl)); all_arrays['f_col_mm'].append(np.full(n,fcol)); all_arrays['source_xy_mm'].append(np.repeat(source_xy,npup,axis=0)); all_arrays['pupil_xy_mm'].append(np.tile(pupil,(len(fields),1))); all_arrays['input_weight'].append(np.full(n,w)); all_arrays['pre_position_mm'].append(before_pos); all_arrays['pre_direction_lmn'].append(before_dir); all_arrays['post_position_mm'].append(post_pos); all_arrays['post_direction_lmn'].append(post_dir); all_arrays['alive_after_grating'].append(alive)
            src_rows.append({'f_col_mm':fcol,'order':order,'wavelength_nm':wl,'fsr_nm':[iv['lo'],iv['hi']],
                             'fiber_count':nf,'core_nodes_per_fiber':ncore,'pupil_nodes':npup,'native_rays':n,'alive_after_native_grating':int(alive.sum()),
                             'absolute_input_weight_sum':float(w*rays.i.size),'transmitted_weight_sum':float(np.asarray(rays.i).sum()),
                             'accepted_fraction_reference':accepted_fraction,'pupil_diameter_mm':2*rp,'chief_geometry':'explicit f_col mapping from each fiber core position; -15 degree raw slit frame transform applied exactly once','grating_surface_index':1})
    if total>=100000: raise RuntimeError(f'Ray budget exceeded: {total}')
    arrays={k:np.concatenate(v,axis=0) for k,v in all_arrays.items()}
    raw=OUT/'throughput_native_grating_rays_v2.npz'; np.savez_compressed(raw,**arrays)
    stage2b_prompt=ROOT/'wiki/01_Projects/Optiland_Five_Fiber_Camera_Focus_Review_20261109/prompts/STAGE2B_CAMERA_FOCUS.md'
    inputs={str(p.relative_to(ROOT)):sha(p) for p in (task_prompt,stage2b_prompt,active,old_review,geom,builder)}
    parent_tradeoff=ROOT/'work/01_simulation_models/optiland_five_fiber_high_throughput_20261109_v1/review/etendue_resolution_tradeoff_v1.json'
    parent_entry=ROOT/'work/01_simulation_models/optiland_five_fiber_high_throughput_20261109_v1/review/entrance_solid_angle_quadrature_v1.json'
    parent_native=ROOT/'work/01_simulation_models/optiland_five_fiber_high_throughput_20261109_v1/review/physical_collimator_grating_check_v1.json'
    parent_data={'etendue_resolution_tradeoff':json.loads(parent_tradeoff.read_text(encoding='utf-8')),'entrance_solid_angle_quadrature':json.loads(parent_entry.read_text(encoding='utf-8')),'physical_collimator_grating':json.loads(parent_native.read_text(encoding='utf-8'))}
    parent_refs={str(p.relative_to(ROOT)):sha(p) for p in (parent_tradeoff,parent_entry,parent_native)}
    report={'task_id':'TASK_OPTILAND_FIVE_FIBER_HIGH_THROUGHPUT_20261109_03A','status':'BOUNDED_ANALYTIC_AND_NATIVE_GRATING_ONLY; WHOLE_INSTRUMENT_ACCEPTANCE_AND_RESOLUTION_NOT_DEMONSTRATED','created_local':'2026-11-09','source_and_order_assumptions':{'fiber_count':nf,'core_diameter_um':core_um,'outer_diameter_um':cfg['fiber']['outer_diameter_um'],'NA':NAsrc,'uniform_radiance_projected_cosine_weight':True,'pitch_um':800,'fiber_centers_du_mm':fibers.tolist(),'minus15deg_transform_applied_once':True,'groove_density_per_mm':groove,'blaze_deg':blaze,'gamma_deg':cfg['echelle']['gamma_deg'],'orders':cfg['echelle']['orders'],'wavelength_nm':cfg['echelle']['wavelength_nm'],'legacy_geometry_context_only_not_high_throughput_candidate':{'prism':cfg['prism'],'camera':cfg['camera_detector']}},
            'etendue':{'core_area_per_fiber_mm2':A_fiber,'projected_solid_angle_measure_pi_NA2_sr':omega_src,'source_etendue_per_fiber_mm2_sr':A_fiber*omega_src,'five_fiber_source_etendue_mm2_sr':nf*A_fiber*omega_src,'60pct_accepted_five_fiber_etendue_mm2_sr':.60*nf*A_fiber*omega_src,'80pct_accepted_five_fiber_etendue_mm2_sr':.80*nf*A_fiber*omega_src,'method':'uniform-radiance etendue G=A*integral(cos(theta)dOmega)=A*pi*NA^2 in air; angular fraction eta=(NAacc/NAsource)^2'},
            'angular_acceptance_and_size':beam_rows,'M_0p1_air_max_angular_fraction':min((.1/NAsrc)**2,1.0),'source_size_spectral_floor':{'full_core_diameter_um':core_um,'projected_uniform_circle_FWHM_um':core_fwhm_um,'grating_period_mm':d,'estimates':widths},
            'native_grating_trial':{'total_native_rays':total,'conditions':src_rows,'ray_data_path':str(raw.relative_to(ROOT)),'ray_data_sha256':sha(raw),'sample_scheme':'5 fibers x 32 equal-area core points x 32 equal-area pupil points x 3 orders/wavelengths x 3 focal lengths = 46,080 native rays; fixed 25 mm pupil on all candidates','core_positions_directions_and_source_ids_saved':True,'input_weights_are_physical_25mm_pupil_acceptance_fraction_not_a_0p60_normalization':True,'native_scope':'native Optiland echelle interaction only; excludes prism, camera, finite grating clear aperture, Fresnel/blaze efficiency, diffraction PSF and detector'},
            'aperture_reasoning':{'notional_cross_disperser_and_camera_clear_aperture_at_least':'60 or 80 percent accepted collimated beam diameter, plus field walk, wavelength/order displacement and mechanical margin; at echelle multiply projected footprint approximately by 1/cos(46 deg)','notional_echelle_footprint':'collimated circular beam projected on grating surface at 46 deg gives D/cos(46 deg)','existing_fixed_prism_clear_face_mm':cfg['prism']['clear_face_mm'],'existing_fixed_camera_clear_diameter_mm':cfg['camera_detector']['clear_diameter_mm'],'interpretation':'current 50x40 mm prism and 68 mm camera pupil are far below 60 percent f_col=300 beam floor; scaling CCD active area alone does not increase etendue or remove pupil clipping; shortening f_col reduces angular acceptance unless aperture changes proportionally'},
            'independent_parent_evidence':{'sha256':parent_refs,'fcol_1800_M1_D750_exact_3D_projected_core_FWHM_nm':0.028925027237638436,'fcol_1800_full_core_span_nm':0.03339974452393562,'fcol_2400_M1_D1000_exact_3D_projected_core_FWHM_nm':0.021688591736853283,'fcol_2400_full_core_span_nm':0.025043828555232274,'entrance_surface_integral_acceptance_per_fiber_min_max':[0.8424653709488851,0.8426032147678187],'native_full_NA_entrance_sample_range_unconverged_pct':[83.33,88.89],'physical_collimator_grating_f2400_entrance_acceptance_per_fiber_pct':[84.2465,84.2603],'physical_collimator_grating_599p9nm_guard_directional_lambda_span_nm':0.036509},
            'limits':['No physical collimator/reimager prescription; the NA and beam equations are ideal bounds, not a built 60 percent relay.','Native grating interaction has no finite clear aperture model, so native ray survival is not aperture throughput.','Linewidth numbers are first-order source-size contributions only; they exclude diffraction, aberration, finite sampling and wavelength-dependent camera response.','No full-band five-fiber separation, no all-order physical grating efficiency, no PSF/FWHM qualification, and no PASS for simultaneous 200-600 nm and <=0.04 nm.','High-blaze grating and image-slicer options were identified but not simulated or substituted.'],
            'validation_level':'L1 script/output plus bounded L2 analytic cross-check; not L3 science feasibility','elapsed_seconds':time.time()-start,'input_hashes':inputs,'independent_parent_evidence_hashes':parent_refs,'software':{'python':sys.version.split()[0],'numpy':np.__version__,'optiland':importlib.metadata.version('optiland')}}
    save_json(OUT/'throughput_geometry_v2.json',report)
    print(json.dumps({'out':str(OUT),'native_rays':total,'etendue_mm2_sr':report['etendue'],'linewidth_estimates':widths,'beam_size_60':beam_rows[0],'conditions':src_rows,'input_hashes':inputs},indent=2,ensure_ascii=False))
if __name__=='__main__': main()
