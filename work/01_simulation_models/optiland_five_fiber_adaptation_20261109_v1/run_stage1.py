from __future__ import annotations
import csv,hashlib,importlib.metadata,json,math,sys,time,warnings
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
CAMERA=ROOT/'work/01_simulation_models/optiland_paper_camera_20261106_v1';sys.path.insert(0,str(CAMERA));import build_camera_model as cm
EXPECTED={'build_camera_model.py':'702b8afd2d361552d941c2b2fa225ab0afe7c29b49603ae0a0c6191b27e2e4eb','optical_geometry.json':'7cb34d35e72a6f6a8e6a85719851b80403bfe5e0bf30049ae4754455533e983b','generate_native_anchors.py':'39a218328b6ccd86f0b4846c02de6e081608cdafb1567017d619fca1ea1845d5','final_config.json':'029925686c0db181e67c08fa823bf6d3c3f249c52dbee510030909f2fec641b4'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def jsave(p,x):Path(p).write_text(json.dumps(x,indent=2,ensure_ascii=False,default=lambda v:v.item() if isinstance(v,np.generic) else v),encoding='utf8')
def csave(p,rows):
 with open(p,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def nodes(nr=4,na=24,radius=1):
 return np.array([(radius*math.sqrt((ir+.5)/nr)*math.cos(2*math.pi*ia/na),radius*math.sqrt((ir+.5)/nr)*math.sin(2*math.pi*ia/na)) for ir in range(nr) for ia in range(na)])
def trace(P,F,mat,m,lams,fields_by_wave,pupil,c1,c2,n400,D,cam):
 model=cm.upstream.build_system(P,F,mat,int(m),'dispersive_CaF2',c1,c2,n400);cm.add_camera_detector(model,F,cam)
 fields=fields_by_wave.reshape(-1,2);r=cm.make_rays(F,D,P,float(lams[0]),pupil,fields);npup=len(pupil);nf=len(fields_by_wave[0]);block=nf*npup;r.w=np.repeat(np.asarray(lams)/1000,block);n=len(r.i);weights=np.full(n,1/(nf*npup));r.i=weights.copy();src=np.column_stack([r.L.copy(),r.M.copy(),r.N.copy()]);st=[]
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',RuntimeWarning)
  for s in model.surfaces:
   s.trace(r);pos,d=cm.positions_dirs(r);norm=np.linalg.norm(d,axis=1)
   if np.any(~np.isfinite(norm)) or np.max(abs(norm-1))>2e-10:raise RuntimeError('invalid direction cosines')
   st.append((pos.copy(),d.copy(),np.asarray(r.i,float).copy()))
 pd=(np.asarray(F['H'])@st[-1][0].T).T;u,v,ix,iy,inside=cm.pixel_indices(pd,D,F);alive=np.vstack([z[2]>0 for z in st]).T
 return dict(model=model,u=u,v=v,ix=ix,iy=iy,inside=inside,intensity=st[-1][2].copy(),alive=alive,src=src,weights=weights,st=st)
def hull(x):
 try:return x[ConvexHull(x).vertices]
 except:return x
def gap(a,b):
 best=-1e9
 for q in (a,b):
  e=np.roll(q,-1,axis=0)-q;ax=np.column_stack([-e[:,1],e[:,0]]);nn=np.linalg.norm(ax,axis=1);ax=ax[nn>1e-12]/nn[nn>1e-12,None];pa=a@ax.T;pb=b@ax.T;g=np.maximum(pb.min(0)-pa.max(0),pa.min(0)-pb.max(0));best=max(best,float(g.max()))
 return best
def main():
 t=time.time();old=ROOT/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';paths={'build_camera_model.py':CAMERA/'build_camera_model.py','optical_geometry.json':CAMERA/'optical_geometry.json','generate_native_anchors.py':old/'generate_native_anchors.py','final_config.json':old/'final_config.json'};hashes={k:sha(v) for k,v in paths.items()}
 if hashes!=EXPECTED:raise RuntimeError('frozen hash mismatch '+str(hashes))
 P,Dp,mat,mapping,intervals=cm.upstream.load_inputs();F=cm.upstream.build_frames(mapping,Dp);c1,c2,n400,_=cm.upstream.prism_pose(P,F,mat);D=cm.candidate_detector();cam=cm.camera_design(Dp,F,c2,D);core=nodes(4,24,.1);pupil=nodes(4,24,12.5);bundles=[];rows=[]
 for oi,b in enumerate(intervals):
  m=int(b['m']);lams=np.linspace(b['lo'],b['hi'],9);z=trace(P,F,mat,m,lams,np.tile(core[None,:,:],(9,1,1)),pupil,c1,c2,n400,D,cam);nc=len(core)*len(pupil);uu=z['u'].reshape(9,len(core),len(pupil));vv=z['v'].reshape(9,len(core),len(pupil));inside=z['inside'].reshape(9,len(core),len(pupil));alive=z['alive'].reshape(9,len(core),len(pupil),-1);ints=z['intensity'].reshape(9,len(core),len(pupil))
  for li,wl in enumerate(lams):
   pts=np.column_stack([uu[li].ravel(),vv[li].ravel()]);hh=hull(pts);bb=[float(uu[li].min()),float(uu[li].max()),float(vv[li].min()),float(vv[li].max())];live=[float(z['weights'][li*nc:(li+1)*nc][alive[li,:,:,k].ravel()].sum()) for k in range(alive.shape[-1])];rows.append({'order':m,'wavelength_nm':wl,'fiber_samples':len(core),'pupil_samples':len(pupil),'rays':nc,'weighted_alive_by_surface':json.dumps(live),'weighted_ccd_in_bounds':float((inside[li]*alive[li,:,:,-1]).sum()/nc),'u_min_mm':bb[0],'u_max_mm':bb[1],'v_min_mm':bb[2],'v_max_mm':bb[3],'hull_vertices':len(hh)});bundles.append({'order':m,'wl':float(wl),'h':hh,'bb':bb})
  np.savez_compressed(OUT/'central_ray_hits'/f'order_{m:03d}.npz',order=np.int16(m),wavelengths_nm=lams.astype('f4'),u_mm=z['u'].astype('f4'),v_mm=z['v'].astype('f4'),ix=z['ix'].astype('i2'),iy=z['iy'].astype('i2'),inside=z['inside'],intensity=z['intensity'].astype('f4'),stage_alive=z['alive'],source_lmn=z['src'].astype('f4'),core_xy_mm=np.tile(core,(9*len(pupil),1)).astype('f4'),pupil_xy_mm=np.tile(pupil,(9*len(core),1)).astype('f4'))
  if (oi+1)%8==0:print(f'central order {oi+1}/88, bundles={len(bundles)}',flush=True)
 # All different-order monochromatic full-beam supports; local footprints, never whole-order hulls.
 cross=[];near=[];pitch=D['pixel_um']/1000
 for i,a in enumerate(bundles):
  x0,x1,y0,y1=a['bb']
  for b in bundles[i+1:]:
   if a['order']==b['order']:continue
   q0,q1,r0,r1=b['bb']
   if q0-x1>pitch or x0-q1>pitch or r0-y1>pitch or y0-r1>pitch:continue
   g=gap(a['h'],b['h']);it={'order_a':a['order'],'lambda_a_nm':a['wl'],'order_b':b['order'],'lambda_b_nm':b['wl'],'gap_mm':g,'gap_pixels':g/pitch}
   if g<=0:cross.append(it)
   elif g<=pitch:near.append(it)
 cross.sort(key=lambda x:x['gap_mm']);cs=OUT/'central_single_fiber_9node.csv';csave(cs,rows);jsave(OUT/'central_single_fiber_overlap_candidates.json',{'method':'SAT comparison of local monochromatic full-beam convex hulls for all different-order wavelength pairs; 1 CCD pixel guard. Candidate hull intersections need local raw-ray confirmation.','intersections':len(cross),'within_1_pixel':len(near),'closest':(cross+near)[:100],'intersections_all':cross[:1000]})
 fig,ax=plt.subplots(figsize=(12,9),dpi=160);cm0=plt.get_cmap('turbo')
 for q in bundles:
  p=np.vstack([q['h'],q['h'][0]]);ax.plot(p[:,0],p[:,1],color=cm0((q['order']-44)/87),lw=.35,alpha=.42)
 ax.set(xlabel='CCD main u (mm)',ylabel='CCD cross v (mm)',title='Central 200 um core: sampled monochromatic full-beam supports (m=44-131)');ax.set_xlim(-D['active_side_mm']/2,D['active_side_mm']/2);ax.set_ylim(-D['active_side_mm']/2,D['active_side_mm']/2);ax.set_aspect('equal');ax.grid(alpha=.2);fig.tight_layout();fig.savefig(OUT/'figures/central_single_fiber_fullband.png');plt.close(fig)
 rep={'task_id':'TASK_OPTILAND_FIVE_FIBER_ADAPTATION_20261109_01','stage':'central_single_fiber_scan','status':'ACTUAL_SAMPLED_HULL_INTERSECTIONS' if cross else ('PIXEL_GUARD_NEAR_MISSES' if near else 'NO_SAMPLED_CONFLICT'),'parameters':{'orders':[44,131],'order_count':88,'wavelength_nodes_per_order':9,'core_diameter_um':200,'core_nodes':'4 radial x 24 azimuth equal-area','pupil_nodes':'4 radial x 24 azimuth equal-area, radius 12.5 mm','old_20x30um_slit_crop_used':False,'slit_rotation_applied_once_deg':-15,'f_col_mm':300,'ccd':D},'trace':{'bundles':len(rows),'rays':sum(x['rays'] for x in rows),'surfaces':6,'optiland_distribution':importlib.metadata.version('optiland'),'optiland_module':__import__('optiland').__version__},'overlap':{'monochromatic_hull_intersections':len(cross),'within_one_pixel_guard':len(near),'closest':(cross+near)[:50]},'baseline_hashes':hashes,'elapsed_seconds':time.time()-t};jsave(OUT/'central_scan_summary.json',rep);print(json.dumps(rep,indent=2,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
