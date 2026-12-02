"""Low-CPU scalar Huygens pilot from independently traced exit-pupil rays."""
from __future__ import annotations
import sys,json,math,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
CODE=Path(__file__).resolve().parent; ROOT=CODE.parents[2]
sys.path.insert(0,str(ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v6'))
import trace_source_to_detector as g
OUT=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
CFG={"na":0.00625}; REP41=g.load(g.V41); TAB={q['name']:q for q in g.load(ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/surface_table.json')}; MODEL=ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx'; _,RAW=g.parse_zmx(MODEL)
MATERIAL=REP41['geometry']['material']; BODIES={} # candidate-v57 prism hull vertices are not yet independently bound
DET_HALF=36.864; PIX=9.0; SUB=.25; NSUB=round(PIX/SUB); PATCH=15
SURF={}
for name in ["R1_relay_OAP","R2_relay_OAP","C_spectrometer_OAP","Echelle_79lpm","P1_entry","P1_exit","P2_entry","P2_exit","P3_entry","P3_exit","Camera_OAP","Fixed_8192_detector"]:
 s=RAW[name].copy();t=TAB[name];s['aperture']=t['aperture']
 if s['type']=='BICONICX':s.update(radius_y=t['YRadius'],conic_y=t['YConic'],radius_x=t['XRadius'],conic_x=t['XConic'])
 else:s.update(radius_y=t.get('YRadius',t.get('radius')),conic_y=t.get('YConic',t.get('conic',0)),radius_x=t.get('YRadius',t.get('radius')),conic_x=t.get('YConic',t.get('conic',0)))
 SURF[name]=s
NAMES=["R1_relay_OAP","R2_relay_OAP","C_spectrometer_OAP","Echelle_79lpm","P1_entry","P1_exit","P2_entry","P2_exit","P3_entry","P3_exit","Camera_OAP"]; MIRRORS={"R1_relay_OAP","R2_relay_OAP","C_spectrometer_OAP","Camera_OAP"}
def angle_rule(nr,nphi,na):
 # equal solid-angle cells in direction-cosine disk; each cell has equal input power
 k=np.arange(nr);r=np.sqrt((k+.5)/nr);phi=np.arange(nphi)*(2*np.pi/nphi)
 rr,pp=np.meshgrid(r,phi,indexing='ij');u=na*rr*np.cos(pp);v=na*rr*np.sin(pp);w=np.sqrt(1-u*u-v*v)
 return np.column_stack((u.ravel(),v.ravel(),w.ravel())),np.full(nr*nphi,1/(nr*nphi))
def trace_to_m3(origin,direction,lam_um,order):
 p=np.asarray(origin,float);d=g.unit(direction);opl=0.;hits=[];grating_y=None;prev=None
 for name in NAMES:
  s=SURF[name]
  try:hit,n,local,t=g.intersect(p,d,s)
  except Exception as e:return {'status':'no_intersection','at':name,'error':str(e)}
  if not g.clear_aperture(s['aperture'],local[:2]):return {'status':'aperture_clip','at':name,'local':local.tolist()}
  length=float(np.linalg.norm(hit-p))
  medium_n=g.material_index(MATERIAL,lam_um) if prev and prev.startswith('P') and prev.endswith('_entry') and name==prev.replace('_entry','_exit') else 1.0
  opl+=medium_n*length
  if name=='Echelle_79lpm':grating_y=float(local[1])
  if name in MIRRORS:d=g.mirror(d,n)
  elif name=='Echelle_79lpm':d=g.grating(d,s,order,lam_um,.079)
  elif name.endswith('_entry'):d=g.refract(d,n,1.0,g.material_index(MATERIAL,lam_um))
  elif name.endswith('_exit'):d=g.refract(d,n,g.material_index(MATERIAL,lam_um),1.0)
  hits.append({'surface':name,'p':hit,'n':n,'local':local,'direction_after':d.copy(),'segment_mm':length})
  p=hit;prev=name
  if name!='Camera_OAP':
   # Hard prism-body intersection is a physical geometric loss; mirrors/detector mounts are unknown.
   nxt=NAMES[NAMES.index(name)+1]
   if not (name.startswith('P') and name.endswith('_entry') and nxt==name.replace('_entry','_exit')):
    for pid,eq in BODIES.items():
     if g.body_collision(eq,p,d,1.0): # short probe only; full segment is checked next iteration below
      pass
 if grating_y is not None:opl+=order*(lam_um*1e-3)*79.0*grating_y
 h=hits[-1];return {'status':'ok','p':h['p'],'n':h['n'],'local':h['local'],'direction':h['direction_after'],'opl_mm':opl,'hits':hits,'grating_phase_opl_mm':0 if grating_y is None else order*lam_um*1e-3*79.0*grating_y}
def trace_path(origin,direction,lam_um,order):
 # same ordered trace with finite prism-body path checks
 p=np.asarray(origin,float);d=g.unit(direction);opl=0.;hits=[];grating_y=None;prev=None
 for idx,name in enumerate(NAMES):
  s=SURF[name]
  try:hit,n,local,t=g.intersect(p,d,s)
  except Exception as e:return {'status':'no_intersection','at':name,'error':str(e)}
  if not g.clear_aperture(s['aperture'],local[:2]):return {'status':'aperture_clip','at':name,'local':local.tolist()}
  length=float(np.linalg.norm(hit-p));
  if prev and prev.startswith('P') and prev.endswith('_entry') and name==prev.replace('_entry','_exit'):med=g.material_index(MATERIAL,lam_um)
  else:med=1.
  opl+=med*length
  if name=='Echelle_79lpm':grating_y=float(local[1])
  if name in MIRRORS:d=g.mirror(d,n)
  elif name=='Echelle_79lpm':d=g.grating(d,s,order,lam_um,.079)
  elif name.endswith('_entry'):d=g.refract(d,n,1.,g.material_index(MATERIAL,lam_um))
  elif name.endswith('_exit'):d=g.refract(d,n,g.material_index(MATERIAL,lam_um),1.)
  hits.append({'surface':name,'p':hit,'n':n,'local':local,'direction_after':d.copy(),'segment_mm':length})
  # segment from this surface to the next must not cross a prism body unless traversing that prism
  if idx+1<len(NAMES):
   nxt=NAMES[idx+1]
   if not (name.startswith('P') and name.endswith('_entry') and nxt==name.replace('_entry','_exit')):
    for pid,eq in BODIES.items():
     if g.body_collision(eq,hit,d,1000.0):
      # Determine actual segment length after next intersection; report later only if body lies before it.
      try:nh,_,_,nt=g.intersect(np.asarray(hit)+d*1e-5,d,SURF[nxt]);seg=float(np.linalg.norm(nh-hit))
      except Exception:seg=0.
      if seg>1e-5 and g.body_collision(eq,hit,d,seg):return {'status':'prism_body_intercept','at':f'{name}->{nxt}','prism':pid}
  p=hit;prev=name
 if grating_y is not None:opl+=order*(lam_um*1e-3)*79.*grating_y
 h=hits[-1];return {'status':'ok','p':h['p'],'n':h['n'],'local':h['local'],'direction':h['direction_after'],'opl_mm':opl,'hits':hits}
def detector_local(p):
 d=SURF['Fixed_8192_detector'];return d['R'].T@(np.asarray(p)-d['P'])
def chief_detector(origin,lam_um,order):
 q=trace_path(origin,[0,0,1],lam_um,order)
 if q['status']!='ok':return q
 d=SURF['Fixed_8192_detector'];v=q['direction'];t=np.dot(d['P']-q['p'],d['R'][:,2])/np.dot(v,d['R'][:,2]);return {'status':'ok','xy':(d['R'].T@(q['p']+t*v-d['P']))[:2]}
def pupil_data(origin,lam_nm,order,nr,nphi):
 lam_um=lam_nm/1000.;dire,wt=angle_rule(nr,nphi,CFG['na']);points=[];normals=[];directions=[];opls=[];locals_=[];weights=[];fail={}
 for d,w in zip(dire,wt):
  q=trace_path(origin,d,lam_um,order)
  if q['status']!='ok':fail[q['status']]=fail.get(q['status'],0)+1;continue
  points.append(q['p']);normals.append(q['n']);directions.append(q['direction']);opls.append(q['opl_mm']);locals_.append(q['local']);weights.append(w)
 points=np.asarray(points);normals=np.asarray(normals);opls=np.asarray(opls);locals_=np.asarray(locals_);weights=np.asarray(weights)
 if len(points)<20:raise RuntimeError(f'too few pupil rays: {len(points)}')
 tri=Delaunay(locals_[:,:2]);simp=tri.simplices;xy=locals_[:,:2]
 a=xy[simp[:,1]]-xy[simp[:,0]];b=xy[simp[:,2]]-xy[simp[:,0]];area2=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])/2
 s=SURF['Camera_OAP'];cx,cy,kx,ky=g.curvatures(s);slopes=np.array([g.sag_gradient(x,y,cx,cy,kx,ky)[1:3] for x,y in xy]);factor=np.sqrt(1+np.sum(slopes*slopes,axis=1));tri_area=area2*np.mean(factor[simp],axis=1)
 area=np.bincount(simp.ravel(),weights=np.repeat(tri_area/3,3),minlength=len(points));amp=np.sqrt(np.maximum(area*weights,0))
 return {'points':points,'normals':normals,'directions':np.asarray(directions),'opls':opls,'local':locals_,'weights':weights,'area':area,'amp':amp,'fail':fail,'accepted_fraction':float(weights.sum()),'triangles':len(simp)}
def rs_field(pupil,qpoints,lam_nm,chunk=128):
 lam_mm=lam_nm*1e-6;k=2*np.pi/lam_mm;P=pupil['points'];N=pupil['normals'];O=pupil['opls'];A=pupil['amp'];out=np.empty(len(qpoints),np.complex128)
 for st in range(0,len(qpoints),chunk):
  Q=qpoints[st:st+chunk];dv=Q[:,None,:]-P[None,:,:];r=np.linalg.norm(dv,axis=2);cos=np.abs(np.einsum('bij,ij->bi',dv/r[:,:,None],N));phase=k*(O[None,:]+r);out[st:st+len(Q)]=np.sum(A[None,:]*cos*np.exp(1j*phase)/(lam_mm*r),axis=1)
 return out
def fwhm(x,y):
 y=np.asarray(y,float);x=np.asarray(x,float);pk=int(np.argmax(y));h=y[pk]/2
 L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None);R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or R is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[R]+(h-y[R])*(x[R+1]-x[R])/(y[R+1]-y[R]);return float(xr-xl)
def solve(nr=16,nphi=32,fiber=3,node=21,source_xy_override=None,native_path_override=None,native_chief_override=None,save_raster=False):
 lam_nm=400.;order=56
 node_table=next(q for q in g.load(ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json')['nodes'] if q['fiber']==fiber and q['node']==node)
 origin=np.array([node_table['field_x_mm'],node_table['field_y_mm'],0.]) if source_xy_override is None else np.array([source_xy_override[0],source_xy_override[1],0.])
 native_chief=np.array(node_table['chief_detector_local_mm'][:2] if native_chief_override is None else native_chief_override)
 chief=chief_detector(origin,lam_nm/1000,order)
 if chief['status']!='ok':raise RuntimeError(chief)
 centers=[]
 for sign in [-1,1]:centers.append(chief_detector(origin,(lam_nm+sign*.005)/1000,order)['xy'])
 disp=(centers[1]-centers[0])/.01*1000.;dhat=disp/np.linalg.norm(disp)
 pupil=pupil_data(origin,lam_nm,order,nr,nphi)
 det=SURF['Fixed_8192_detector'];detmin=-DET_HALF*1000;center=chief['xy']*1000
 ixcenter=int(round((center[0]-detmin)/PIX-.5));iycenter=int(round((center[1]-detmin)/PIX-.5));ix=np.arange(ixcenter-PATCH//2,ixcenter+PATCH//2+1);iy=np.arange(iycenter-PATCH//2,iycenter+PATCH//2+1)
 xs=detmin+ix[:,None]*PIX+(np.arange(NSUB)[None,:]+.5)*SUB;ys=detmin+iy[:,None]*PIX+(np.arange(NSUB)[None,:]+.5)*SUB;xs=xs.ravel();ys=ys.ravel();xx,yy=np.meshgrid(xs,ys)
 local=np.column_stack((xx.ravel()/1000,yy.ravel()/1000,np.zeros(xx.size)));qpoints=det['P']+local@det['R'].T
 U=rs_field(pupil,qpoints,lam_nm);intensity=np.abs(U.reshape(len(ys),len(xs)))**2
 # Same unpixelated 0.5um projected PSF metric as the archived native intensity grid.
 raw_s=((xx-center[0])*dhat[0]+(yy-center[1])*dhat[1]);raw_bins=np.floor(raw_s/SUB).astype(int);raw_ids=np.arange(raw_bins.min(),raw_bins.max()+1);raw_prof=np.asarray([intensity[raw_bins==b].sum() for b in raw_ids]);raw_fw=fwhm(raw_ids*SUB,raw_prof);raw_fw_nm=None if raw_fw is None else raw_fw/np.linalg.norm(disp)
 pixel=intensity.reshape(PATCH,NSUB,PATCH,NSUB).sum(axis=(1,3))*SUB**2
 if save_raster:
  np.savez_compressed(OUT/f'python_psf_raster_v57_400nm_order56_f{fiber:02d}_n{node:02d}_{nr}x{nphi}_sub{SUB:g}um_patch{PATCH}.npz',intensity_yx=intensity.astype(np.float32),x_um=xs.astype(np.float64),y_um=ys.astype(np.float64),chief_local_mm=chief['xy'],dispersion_local_um_per_nm=disp,subpixel_um=SUB,source_xy_mm=origin)
 px=detmin+(ix+.5)*PIX;py=detmin+(iy+.5)*PIX;PX,PY=np.meshgrid(px,py);s=((PX-center[0])*dhat[0]+(PY-center[1])*dhat[1]);bins=np.floor((s+PIX/2)/PIX).astype(int);pb=np.arange(bins.min(),bins.max()+1);prof=np.asarray([pixel[bins==b].sum() for b in pb]);fw=fwhm(pb*PIX,prof);fw_nm=None if fw is None else fw/np.linalg.norm(disp)
 # native 0.5 um source-point PSF for the same source node, projected with the same axis
 native_path=native_path_override or ROOT/f"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/huygens_400nm_order56_f{fiber:02d}_n{node:02d}.npz"
 z=np.load(native_path);raw=z['intensity_yx'];xn=z['x_local_um'];yn=z['y_local_um'];Xn,Yn=np.meshgrid(xn,yn);sn=Xn*dhat[0]+Yn*dhat[1];bn=np.floor(sn/.5).astype(int);bnn=np.arange(bn.min(),bn.max()+1);pn=np.asarray([raw[bn==b].sum() for b in bnn]);native_fw=fwhm(bnn*.5,pn);native_profile_fw_nm=None if native_fw is None else native_fw/np.linalg.norm(disp)
 # Independently integrate native subpixel PSF into the same fixed 9um detector pixels as the Python result.
 absx=native_chief[0]*1000+Xn;absy=native_chief[1]*1000+Yn;pixx=np.floor((absx+DET_HALF*1000)/PIX).astype(int);pixy=np.floor((absy+DET_HALF*1000)/PIX).astype(int);native_pix=np.zeros((pixy.max()-pixy.min()+1,pixx.max()-pixx.min()+1));np.add.at(native_pix,(pixy.ravel()-pixy.min(),pixx.ravel()-pixx.min()),raw.ravel());npx= -DET_HALF*1000+(pixx.min()+np.arange(native_pix.shape[1])+.5)*PIX;npy=-DET_HALF*1000+(pixy.min()+np.arange(native_pix.shape[0])+.5)*PIX;NPX,NPY=np.meshgrid(npx,npy);nps=((NPX-center[0])*dhat[0]+(NPY-center[1])*dhat[1]);npb=np.floor((nps+PIX/2)/PIX).astype(int);npids=np.arange(npb.min(),npb.max()+1);nprof=np.asarray([native_pix[npb==b].sum() for b in npids]);native_pixel_fw=fwhm(npids*PIX,nprof);native_pixel_fw_nm=None if native_pixel_fw is None else native_pixel_fw/np.linalg.norm(disp)
 return {'wavelength_nm':lam_nm,'order':order,'fiber':fiber,'node':node,'source_xy_mm':origin.tolist(),'angular_grid':[nr,nphi],'angular_ray_count':nr*nphi,'accepted_ray_fraction':pupil['accepted_fraction'],'ray_failures':pupil['fail'],'pupil_nodes':len(pupil['points']),'pupil_triangles':pupil['triangles'],'pupil_area_min_max_mm2':[float(pupil['area'].min()),float(pupil['area'].max())],'pixel_patch_shape':[PATCH,PATCH],'pixel_grid_um':PIX,'subpixel_um':SUB,'subpixels_per_pixel':NSUB,'python_fwhm_um':fw,'python_fwhm_nm':fw_nm,'python_profile_bins':pb.tolist(),'python_profile_power':prof.tolist(),'python_unpixelated_psf_fwhm_um':raw_fw,'python_unpixelated_psf_fwhm_nm':raw_fw_nm,'native_single_node_fwhm_um':native_fw,'native_single_node_fwhm_nm_using_python_dispersion':native_profile_fw_nm,'native_pixel_integrated_fwhm_um':native_pixel_fw,'native_pixel_integrated_fwhm_nm':native_pixel_fw_nm,'ratio_python_to_native':None if fw_nm is None or native_profile_fw_nm==0 else fw_nm/native_profile_fw_nm,'native_centroid_local_mm':native_chief.tolist(),'prism_volume_collision_checked':False,'dispersion_um_per_nm':float(np.linalg.norm(disp)),'detector_chief_xy_mm':chief['xy'].tolist(),'integrated_patch_power_raw':float(pixel.sum()),'patch_edge_power_fraction':float((pixel[0,:].sum()+pixel[-1,:].sum()+pixel[1:-1,0].sum()+pixel[1:-1,-1].sum())/pixel.sum()),'pixel_patch_integrated_power_yx':pixel.tolist(),'formula':'scalar Rayleigh-Sommerfeld surface integral on v57 Camera_OAP exit surface; complex phase uses geometric nL plus ideal grating phase m*lambda*rho*y; ray-cell area from local Delaunay surface triangulation','limits':['Pilot only one source point at 400nm/m56; not full-core incoherent sum or fullband.','Assumes scalar, unit reflectivity, no polarization/coating; excludes unknown mirror substrates and detector package.','Sequential clear apertures are applied; final-candidate prism hull intersections, off-sequence mirrors and sensor solid are not modeled as opaque.','Angular/pupil quadrature and image/pixel grid are not yet converged; no final scientific claim.']}
if __name__=='__main__':
 r=solve();(OUT/'wavefront_pilot_400nm.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps(r,ensure_ascii=False))


