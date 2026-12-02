from pathlib import Path
import sys,json,copy,hashlib,warnings
import numpy as np
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
OLD=ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1'
sys.path.insert(0,str(OLD/'review'));import audit_physical_prism_preflight_v1 as shared
cm=shared.cm;up=shared.up
# Build source/grating/prism/OAP only. This file makes no physical CCD acceptance claim.
def build(m,P,F,mat,faces,cam):
 # Reuse only source + grating from frozen builder; all prism faces are actual native surfaces.
 model=up.build_system(P,F,mat,m,'no_prism',np.zeros(3),np.zeros(3),1.)
 glass=up.CaF2Sellmeier(mat['A'],mat['B_um2'])
 for h,c,entry in faces:
  _,_,_,e=up.face_frame(h,F['main'],F['H']);p=F['H'].T@c
  model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(p[0]),y=float(p[1]),z=float(p[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),aperture=up.RectangularAperture(-25,25,-20,20),material=glass if entry else 'air')
 H=F['H'];p=H.T@cam['vertex_design_mm'];e=Rotation.from_matrix(H.T@np.column_stack([cam['ex'],cam['ey'],cam['axis']])).as_euler('xyz')
 model.surfaces.add(index=len(model.surfaces),surface_type='standard',x=float(p[0]),y=float(p[1]),z=float(p[2]),rx=float(e[0]),ry=float(e[1]),rz=float(e[2]),radius=cam['radius_mm'],conic=-1,material='mirror',aperture=cm.OffsetRadialAperture(cam['clear_radius_mm'],offset_x=cam['offset_mm'],offset_y=0))
 return model

def main():
 cfg=json.loads((OLD/'stage2a/effective_config_v2.json').read_text());act=cfg['actual_native_geometry']['single60'];basecam=act['camera_detector']['OAP'];baseD=act['camera_detector']['D'];faces=[(np.array(x['normal_design']),np.array(x['center_design_mm']),x['entry_to_caf2']) for x in act['faces']];P,Dp,mat,mapping,iv=up.load_inputs();F=up.build_frames(mapping,Dp);pupil=shared.s.nodes(2,12,12.5);fields=np.column_stack([np.arange(-2,3)*.8*.1,np.zeros(5)]);basefocus=np.array(basecam['vertex_design_mm'])-basecam['f_parent_mm']*np.array(basecam['axis']);focus_delta=np.array(baseD['center_design_mm'])-basefocus;results=[]
 for tag,f,off,dist in [('control',basecam['f_parent_mm'],35.,350.),('long450',450.,60.,180.),('long600',600.,90.,180.)]:
  cam=copy.deepcopy(basecam)
  for k in ['axis','ex','ey']:cam[k]=np.array(cam[k],float)
  cam.update(f_parent_mm=f,radius_mm=-2*f,offset_mm=off,sag_at_offset_mm=-off*off/(4*f));patch=faces[-1][1]+dist*cam['axis'];vertex=patch-off*cam['ex']+off*off/(4*f)*cam['axis'];cam['patch_center_design_mm']=patch;cam['vertex_design_mm']=vertex;D=copy.deepcopy(baseD);D['center_design_mm']=(vertex-f*cam['axis']+focus_delta).tolist();cam['detector']=D;positions=[];directions=[];allalive=[];orders=[];waves=[];fib=[];pids=[];sources=[];uvs=[]
  for q in iv:
   lams=q['lo']+(q['hi']-q['lo'])*np.array([.1,.5,.9]);model=build(q['m'],P,F,mat,faces,cam);r=cm.make_rays(F,D,P,lams[0],pupil,np.tile(fields,(3,1)));r.w=np.repeat(lams/1000,5*24);sources.append((F['H']@np.column_stack([r.L,r.M,r.N]).T).T);sp=[];sd=[];sa=[]
   with warnings.catch_warnings():
    warnings.simplefilter('ignore',RuntimeWarning)
    for surf in model.surfaces:
     surf.trace(r);p,d=cm.positions_dirs(r);sp.append((F['H']@p.T).T);sd.append((F['H']@d.T).T);sa.append(np.asarray(r.i)>0)
   pos=np.stack(sp,axis=1);dire=np.stack(sd,axis=1);alive=np.stack(sa,axis=1);c=np.array(D['center_design_mm']);n=np.array(D['normal_design']);u=np.array(D['main_axis_design']);v=np.array(D['cross_axis_design']);d=dire[:,-1];p=pos[:,-1];den=d@n;t=((c-p)@n)/den;hit=p+t[:,None]*d;uv=np.column_stack([(hit-c)@u,(hit-c)@v]);positions.append(pos);directions.append(dire);allalive.append(alive);uvs.append(uv);orders.extend([q['m']]*len(p));waves.extend(np.repeat(lams,120));fib.extend(np.tile(np.repeat(np.arange(1,6),24),3));pids.extend(np.tile(np.arange(24),15))
  pos=np.concatenate(positions);dire=np.concatenate(directions);alive=np.concatenate(allalive);uv=np.concatenate(uvs);beam=uv.reshape(-1,24,2);live=alive[:,-1].reshape(-1,24);complete=live.all(1);delta=beam-beam.mean(1,keepdims=True);rms=np.sqrt(np.mean(np.sum(delta*delta,axis=2),axis=1));width=np.ptp(beam,axis=1);cc={k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in cam.items()};path=OUT/f'family_{tag}_point_raw.npz';np.savez_compressed(path,ray_id=np.arange(len(pos)),order=np.array(orders),wavelength_nm=np.array(waves),fiber_id=np.array(fib),pupil_id=np.array(pids),pupil_unique_mm=pupil,source_point_image_fields_mm=fields,source_direction_design=np.concatenate(sources),native_surface_position_design_mm=pos,native_surface_direction_design=dire,native_surface_alive=alive,diagnostic_plane_uv_mm=uv);item={'candidate':tag,'f_mm':f,'offset_mm':off,'prism_to_patch_mm':dist,'native_rays':len(pos),'point_groups':len(beam),'complete_24pupil_groups':int(complete.sum()),'mean_alive_fraction':float(alive[:,-1].mean()),'point_RMS_mean_um_complete_groups':float(rms[complete].mean()*1000),'point_RMS_max_um_complete_groups':float(rms[complete].max()*1000),'max_uv_width_um_complete_groups':(width[complete].max(0)*1000).tolist(),'diagnostic_surviving_bbox_mm':[uv[alive[:,-1]].min(0).tolist(),uv[alive[:,-1]].max(0).tolist()],'config':cc,'raw':path.name,'raw_sha256':hashlib.sha256(path.read_bytes()).hexdigest()};results.append(item);print(json.dumps({k:v for k,v in item.items() if k not in ['config','raw_sha256']},indent=2),flush=True)
 out={'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','scope':'Independent three OAP examples, native source/grating/prism/OAP then diagnostic free-space plane only; no physical detector/obstruction or full-core/separation pass. No plane optimization. 88orders x3lambda x5fiber center points x24pupil. Complete-group spot metrics exclude clipped groups and are not used to claim better throughput.','results':results};(OUT/'native_camera_family_screen_v1.json').write_text(json.dumps(out,indent=2),encoding='utf8')
if __name__=='__main__':main()
