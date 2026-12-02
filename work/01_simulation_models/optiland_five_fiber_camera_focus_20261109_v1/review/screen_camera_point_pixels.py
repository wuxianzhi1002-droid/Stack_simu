from pathlib import Path
import json,itertools,numpy as np
R=Path(__file__).resolve().parent;layout=json.loads((R/'camera_family_rect_path_screen_v3.json').read_text());rows=[]
for tag in ['control','f450_off50_d350','f450_off55_d350']:
 D=next(q['physical_plane'] for q in layout['rows'] if q['candidate']==tag);z=np.load(R/f'family_{tag}_point_raw.npz');P=z['native_surface_position_design_mm'];L=z['native_surface_direction_design'];a=z['native_surface_alive'];c=np.array(D['center_design_mm']);n=np.array(D['normal_design']);u=np.array(D['main_axis_design']);v=np.array(D['cross_axis_design']);t=((c-P[:,-1])@n)/(L[:,-1]@n);hit=P[:,-1]+t[:,None]*L[:,-1];uv=np.column_stack([(hit-c)@u,(hit-c)@v]);nx,ny=D['pixels'];ix=np.floor(uv[:,0]/.0135+nx/2).astype(int);iy=np.floor(uv[:,1]/.0135+ny/2).astype(int);valid=a[:,-1]&(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)&(t>0);pix=ix.astype(np.int64)+nx*iy;group=(z['fiber_id']-1)*88+(z['order']-44);keys=np.unique(pix[valid]*440+group[valid]);pp=keys//440;gg=keys%440;starts=np.r_[0,np.flatnonzero(np.diff(pp))+1];ends=np.r_[starts[1:],len(pp)];pairs={};witness=None
 for s,e in zip(starts,ends):
  if e-s<2:continue
  for ga,gb in itertools.combinations(gg[s:e],2):pairs[(int(ga),int(gb))]=pairs.get((int(ga),int(gb)),0)+1
  if witness is None:
   ids=[]
   for g in gg[s:s+2]:
    ri=int(np.flatnonzero(valid&(pix==pp[s])&(group==g))[0]);ids.append({'ray_id':ri,'order':int(z['order'][ri]),'lambda_nm':float(z['wavelength_nm'][ri]),'fiber_id':int(z['fiber_id'][ri]),'pupil_id':int(z['pupil_id'][ri]),'source_image_duv_mm':z['source_point_image_fields_mm'][int(z['fiber_id'][ri])-1].tolist(),'ccd_uv_mm':uv[ri].tolist()})
   witness={'ix':int(pp[s]%nx),'iy':int(pp[s]//nx),'rays':ids}
 rows.append({'candidate':tag,'rays':len(P),'at_rectangular_plane_fraction':float(valid.mean()),'sampled_point_group_collision_pairs':len(pairs),'witness':witness,'pairs':[{'fiber_a':ga//88+1,'order_a':ga%88+44,'fiber_b':gb//88+1,'order_b':gb%88+44,'shared_pixels':cnt} for (ga,gb),cnt in pairs.items()]})
out={'task_id':'TASK_OPTILAND_FIVE_FIBER_CAMERA_FOCUS_20261109_02B','scope':'Point-source native optics followed by analytical rectangular plane hit/pixel bins; no new physical CCD trace. Three wavelengths per order are sparse, no collision absence pass or full-core inference; any collision is a candidate witness requiring direct native CCD test.','rows':rows};(R/'camera_point_pixel_screen.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps({'rows':[{k:v for k,v in q.items() if k!='pairs'} for q in rows]},indent=2))
