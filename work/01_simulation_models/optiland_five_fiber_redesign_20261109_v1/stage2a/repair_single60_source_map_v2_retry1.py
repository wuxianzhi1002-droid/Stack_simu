from pathlib import Path
import sys,json,hashlib,math
import numpy as np
ROOT=Path.cwd(); OUT=ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/stage2a'; REVIEW=ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/review'; OLD=ROOT/'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1'
sys.path.insert(0,str(REVIEW));import audit_physical_prism_preflight_v1 as shared
sys.path.insert(0,str(OLD));import run_stage1 as base
sys.path.insert(0,str(OUT));import run_native_prism_screen as v1
cm=base.cm;up=cm.upstream;P,DP,MAT,MAPPING,IV=up.load_inputs();F=up.build_frames(MAPPING,DP);V3=np.load(OLD/'source_index_v3/order_045_source_index_v3.npz');CORE96=V3['core_xy_unique_duv_mm'].astype(float)
def unit(x):x=np.asarray(x,float);return x/np.linalg.norm(x,axis=-1,keepdims=True)
a=np.arange(16)*2*np.pi/16;edge=np.column_stack([.1*np.cos(a),.1*np.sin(a)]);core=np.vstack([CORE96,edge]);core_ids=np.arange(112,dtype=np.uint16);core_boundary=core_ids>=96
pup=np.asarray(base.nodes(2,12,12.5),float);ap=np.arange(16)*2*np.pi/16;pedge=np.column_stack([12.5*np.cos(ap),12.5*np.sin(ap)]);pupil=np.vstack([pup,pedge])
# Record the actual effective surfaces and 400nm camera pose for all screened geometries.
cfgp=OUT/'effective_config_v2.json';cfg=json.loads(cfgp.read_text(encoding='utf8'));models={}
for kind,apex in [('single60',None),('double25',25.),('double40',40.)]:
 faces,cam,D,Q,out,newref=v1.variant(kind,apex)
 models[kind]={'apexes_deg':[60] if kind=='single60' else [55.,apex],'normal_reference_nm':400.,'minimum_deviation_orientation':True,'faces':[{'normal_design':np.asarray(h).tolist(),'center_design_mm':np.asarray(c).tolist(),'entry_to_caf2':bool(en),'clear_aperture_mm':[50.,40.]} for h,c,en in faces],'reference_output_direction_design':np.asarray(out).tolist(),'final_exit_reference_point_design_mm':np.asarray(newref).tolist(),'camera_pose_rotation_matrix':np.asarray(Q).tolist(),'camera_detector':{'D':D,'OAP':{k:(np.asarray(val).tolist() if isinstance(val,np.ndarray) else val) for k,val in cam.items() if k!='detector'}}}
cfg['actual_native_geometry']=models;cfg['status']='single60 sparse native screen completed; v1 summary error preserved; v2 sidecar recovery complete; serial candidates pending'
cfg['sampling']={'orders':[44,45,46,66,90,131],'wavelength_nodes_per_order':9,'half_open_fsr_rule':'lo+(hi-lo)*j/9, j=0..8','core':{'v3_points':96,'boundary_guard_points':16,'core_total':112,'boundary_guard_weight':0},'pupil':{'2x12_equal_area':24,'edge_guard':16,'total':40,'edge_guard_weight':0},'rays_per_candidate':1209600,'full_band_claim':False}
cfgp.write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf8')
rep=[];orders=[44,45,46,66,90,131];centerdu=np.array([-1.6,-.8,0,.8,1.6]);npup=40;block=5*112*npup
for m in orders:
 raw=OUT/'raw'/f'single60_m{m:03d}_native.npz';z=np.load(raw);n=len(z['ray_id']);assert n==9*block
 ci=np.tile(np.repeat(core_ids,npup),45).astype(np.uint16);boundary=ci>=96;fib=np.asarray(z['fiber_id']);cent=np.asarray(z['fiber_center_du_physical_mm']);field=np.asarray(z['source_field_scaled_duv_mm']);recon=field/.1-np.column_stack([cent,np.zeros(n)]);expected=np.tile(np.repeat(core,npup,axis=0),(45,1));err=float(np.max(np.abs(recon-expected)));assert err<1e-12,(m,err)
 wl=np.asarray(z['ray_wavelength_nm'],float)/1000.;alive=np.asarray(z['stage_alive']);dire=np.asarray(z['stage_direction_design_lmn']);pos=np.asarray(z['stage_position_design_mm']);loss=np.zeros((n,2),np.uint8);facecounts=[]
 faces=models['single60']['faces']
 for k,face in enumerate(faces):
  si=2+k;h=np.asarray(face['normal_design']);c=np.asarray(face['center_design_mm']);before=alive[:,si-1];after=alive[:,si];d=unit(dire[:,si-1]);nmat=np.sqrt(1+sum(A*wl*wl/(wl*wl-B) for A,B in zip(MAT['A'],MAT['B_um2'])));n1=np.ones(n) if face['entry_to_caf2'] else nmat;n2=nmat if face['entry_to_caf2'] else np.ones(n);cos=d@h;t=(d-cos[:,None]*h)*(n1/n2)[:,None];rad=1-(t*t).sum(1);drop=before&~after;u,v,_,_=up.face_frame(h,F['main'],F['H']);delta=pos[:,si]-c;clip=(np.abs(delta@u)>25+1e-8)|(np.abs(delta@v)>20+1e-8);tir=before&(rad < -2e-12);loss[drop&clip,k]=1;loss[drop&~clip&tir,k]=2;loss[drop&(loss[:,k]==0),k]=3;facecounts.append({'surface_index':si,'drop':int(drop.sum()),'aperture_clip':int((drop&clip).sum()),'TIR_incoming_alive':int(tir.sum()),'other':int(np.sum(drop&(loss[:,k]==3)))})
 side=OUT/'raw'/f'single60_m{m:03d}_source_index_repair_v2.npz';assert not side.exists()
 np.savez_compressed(side,parent_raw_path=raw.relative_to(ROOT).as_posix(),parent_raw_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),ray_id=z['ray_id'],lambda_index=z['lambda_index'],wavelengths_nm=z['wavelengths_nm'],fiber_id=z['fiber_id'],array_fiber_id=z['fiber_id'],core_index_v2=ci,core_boundary_only=boundary,core_xy_unique_duv_mm=core,core_xy_by_ray_duv_mm=recon,pupil_index_v2=z['pupil_index'],pupil_xy_unique_mm=pupil,loss_reason_by_prism_face=loss,loss_reason_codes=np.array(['survived','aperture_clip','TIR','other']))
 rep.append({'order':m,'raw':raw.relative_to(ROOT).as_posix(),'raw_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'repair_sidecar':side.relative_to(ROOT).as_posix(),'repair_sidecar_sha256':hashlib.sha256(side.read_bytes()).hexdigest(),'core_reconstruction_max_abs_error_mm':err,'face_loss':facecounts})
result={'task_id':cfg['task_id'],'source_sidecar_status':'raw kept unchanged; malformed core_xy_source_mm ignored; repaired source map reconstructs scaled source fields plus physical fiber centers and matches v3 core samples','correct_ray_count':sum(9*block for _ in rep),'orders':rep}
out=OUT/'checkpoints'/'single60_source_repair_v2.json';out.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
print(json.dumps({'task_id':cfg['task_id'],'effective_config_sha256':hashlib.sha256(cfgp.read_bytes()).hexdigest(),'repaired_order_count':len(rep),'rays':result['correct_ray_count'],'max_core_error_mm':max(x['core_reconstruction_max_abs_error_mm'] for x in rep),'report':str(out)},indent=2))