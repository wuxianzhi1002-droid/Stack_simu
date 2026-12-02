from pathlib import Path
import json,sys,importlib.util,numpy as np,warnings,hashlib
ROOT=Path.cwd();OUT=ROOT/'work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/executor';REV=ROOT/'work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/review'
spec=importlib.util.spec_from_file_location('screen',OUT/'run_camera_focus_screen_v5.py');screen=importlib.util.module_from_spec(spec);sys.modules[spec.name]=screen;spec.loader.exec_module(screen)
P,Dp,mat,F,intervals,cfg,faces=screen.build_inputs();cfg2=json.loads((OUT/'actual_config_oap_tilt_m1_v2.json').read_text(encoding='utf8'));cam=cfg2['camera'];D=cfg2['detector'];events=[]
for m,wl,fi,ci,pi,fn in [(44,589.4175603932495,1,51,83,'core_check_p0p8_m044.npz'),(45,576.6061829924035,5,65,91,'core_check_p0p8_m045.npz')]:
 z=np.load(REV/fn);field=z['source_scaled_unique_duv_mm'][fi-1,ci][None,:];pupil=z['pupil_unique_xy_mm'][pi][None,:];model=screen.build_model(P,F,mat,m,faces,cam,Dp);screen.add_detector(model,F,D);r=screen.cm.make_rays(F,Dp,P,float(wl),pupil,field);r.w[:]=wl/1000;st=[]
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning)
  for surf in model.surfaces:
   surf.trace(r);p,d=screen.cm.positions_dirs(r);st.append(((np.asarray(F['H'])@p.T).T, (np.asarray(F['H'])@d.T).T, float(r.i[0])))
 pd=st[-1][0][0];delta=pd-np.asarray(D['center_design_mm']);u=delta@screen.unit(D['main_axis_design']);v=delta@screen.unit(D['cross_axis_design']);ix=int(np.floor(u/(D['pixel_um']/1000)+D['pixels'][0]/2));iy=int(np.floor(v/(D['pixel_um']/1000)+D['pixels'][1]/2));ev={'order':m,'lambda_nm':wl,'fiber_id':fi,'core_index':ci,'pupil_index':pi,'source_field_duv_mm':field[0].tolist(),'pupil_xy_mm':pupil[0].tolist(),'final_weight':st[-1][2],'ccd_uv_mm':[float(u),float(v)],'pixel':[ix,iy],'inside':bool(0<=ix<D['pixels'][0] and 0<=iy<D['pixels'][1]),'native_alive_by_surface':[bool(x[2]>0) for x in st]};events.append(ev)
out={'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','exact_parent_collision_witness_replay_on_new_OAP_pose':True,'source_and_pupil_points_reused_exactly_from_parent_raw':True,'candidate':'f450mm, offset50mm, distance350mm, OAP ex tilt -1deg, centered physical CCD','witnesses':events,'same_pixel':events[0]['pixel']==events[1]['pixel'],'inputs_sha256':{fn:hashlib.sha256((REV/fn).read_bytes()).hexdigest() for fn in ['core_check_p0p8_m044.npz','core_check_p0p8_m045.npz']}}
(OUT/'checkpoints'/'oap_tilt_m1_exact_collision_witness_replay_v1.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8');print(json.dumps(out,indent=2))
