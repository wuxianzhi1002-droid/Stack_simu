import json,sys,math,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT));import run_stage1 as s
P,Dp,mat,mapping,intervals=s.cm.upstream.load_inputs();F=s.cm.upstream.build_frames(mapping,Dp);c1,c2,n400,_=s.cm.upstream.prism_pose(P,F,mat);D=s.cm.candidate_detector();cam=s.cm.camera_design(Dp,F,c2,D)
# Worst directly intersecting sampled pair from the coarse full-band screen.
wl_a=580.1614901745317;wl_b=567.5806377802955;orders=(45,46)
def trace_one(m,wl,nr,na,pnr,pna,boundary_n=None,keep=False):
 core=s.nodes(nr,na,.1) if boundary_n is None else np.column_stack([.1*np.cos(np.arange(boundary_n)*2*np.pi/boundary_n),.1*np.sin(np.arange(boundary_n)*2*np.pi/boundary_n)])
 pupil=s.nodes(pnr,pna,12.5);z=s.trace(P,F,mat,m,np.array([wl]),core[None,:,:],pupil,c1,c2,n400,D,cam)
 xy=np.column_stack([z['u'],z['v']]);h=s.hull(xy);pix=set(map(tuple,np.column_stack([z['ix'],z['iy']])[z['inside']].tolist()))
 return z,h,pix,core,pupil

def dilate(p):return {(x+dx,y+dy) for x,y in p for dx in (-1,0,1) for dy in (-1,0,1)}
rows=[];selected={}
for level,nr,na,pnr,pna in [('4x24',4,24,4,24),('core6x48',6,48,4,24),('pupil6x48',4,24,6,48),('8x64_combined',8,64,8,64)]:
 pair=[]
 for m,wl in zip(orders,(wl_a,wl_b)):
  z,h,pix,core,pupil=trace_one(m,wl,nr,na,pnr,pna,keep=(level=='8x64_combined'));pair.append((z,h,pix,core,pupil))
 a,b=pair;gap=s.gap(a[1],b[1]);common=len(a[2]&b[2]);protected=len(dilate(a[2])&dilate(b[2]));widths=[float(np.ptp(q[0]['u'])) for q in pair]+[float(np.ptp(q[0]['v'])) for q in pair]
 rows.append({'level':level,'order_a':orders[0],'lambda_a_nm':wl_a,'order_b':orders[1],'lambda_b_nm':wl_b,'ray_count_per_beam':int(len(a[0]['u'])),'u_width_a_mm':float(np.ptp(a[0]['u'])),'v_width_a_mm':float(np.ptp(a[0]['v'])),'u_width_b_mm':float(np.ptp(b[0]['u'])),'v_width_b_mm':float(np.ptp(b[0]['v'])),'convex_support_sat_gap_mm':gap,'same_detector_pixels':common,'one_pixel_dilated_overlap_pixels':protected,'alive_weight_a_by_surface':[float(x.mean()) for x in a[0]['alive'].T],'alive_weight_b_by_surface':[float(x.mean()) for x in b[0]['alive'].T]})
 if level=='8x64_combined':selected={45:a,46:b}
# Boundary points, azimuth 96 and 128, with the high pupil quadrature.
bound=[]
for bn in (96,128):
 for m,wl in zip(orders,(wl_a,wl_b)):
  z,h,pix,core,pupil=trace_one(m,wl,8,64,8,64,boundary_n=bn)
  bound.append({'boundary_azimuth_samples':bn,'order':m,'wavelength_nm':wl,'rays':len(z['u']),'u_min_mm':float(z['u'].min()),'u_max_mm':float(z['u'].max()),'v_min_mm':float(z['v'].min()),'v_max_mm':float(z['v'].max()),'alive_fraction_by_surface':[float(x.mean()) for x in z['alive'].T]})
# Save complete per-surface positions/directions only for decisive direct rays at the finest quadrature.
for m,(z,h,pix,core,pupil) in selected.items():
 positions=np.stack([q[0] for q in z['st']],axis=1);directions=np.stack([q[1] for q in z['st']],axis=1);H=F['H'];posdesign=np.einsum('ij,nkj->nki',H,positions);dirdesign=np.einsum('ij,nkj->nki',H,directions)
 np.savez_compressed(OUT/f'direct_worst_order_{m}.npz',order=np.int16(m),wavelength_nm=np.float64(wl_a if m==45 else wl_b),positions_optiland_mm=positions.astype('f4'),directions_optiland=directions.astype('f4'),positions_design_mm=posdesign.astype('f4'),directions_design=dirdesign.astype('f4'),alive=z['alive'],ray_weight=z['weights'].astype('f4'),core_xy_mm=np.tile(core,(len(pupil),1)).astype('f4'),pupil_xy_mm=np.tile(pupil,(len(core),1)).astype('f4'),source_lmn=z['src'].astype('f4'),ccd_u_mm=z['u'].astype('f4'),ccd_v_mm=z['v'].astype('f4'),ccd_ix=z['ix'].astype('i2'),ccd_iy=z['iy'].astype('i2'),ccd_inside=z['inside'])
# Refinement to 17 wavelengths per critical order at finest core/pupil quadrature.
rich={}
for m in orders:
 b=intervals[m-44];lams=np.linspace(b['lo'],b['hi'],17);core=s.nodes(8,64,.1);pupil=s.nodes(8,64,12.5);z=s.trace(P,F,mat,m,lams,np.tile(core[None,:,:],(17,1,1)),pupil,c1,c2,n400,D,cam);nrays=len(z['u'])//17
 np.savez_compressed(OUT/f'critical_order_{m}_17node_8x64.npz',order=np.int16(m),wavelengths_nm=lams.astype('f8'),u_mm=z['u'].astype('f4'),v_mm=z['v'].astype('f4'),ix=z['ix'].astype('i2'),iy=z['iy'].astype('i2'),inside=z['inside'],intensity=z['intensity'].astype('f4'),stage_alive=z['alive'],source_lmn=z['src'].astype('f4'))
 rich[m]={'wavelengths_nm':lams,'u':z['u'].reshape(17,nrays),'v':z['v'].reshape(17,nrays),'ix':z['ix'].reshape(17,nrays),'iy':z['iy'].reshape(17,nrays),'inside':z['inside'].reshape(17,nrays),'alive':z['alive'].reshape(17,nrays,-1)}
# Exact integer-pixel support comparison for all 17x17 cross-order pairs.
coll=[];npt=D['pixels'][0]
for i,wa in enumerate(rich[45]['wavelengths_nm']):
 ma=[]
 for j,wb in enumerate(rich[46]['wavelengths_nm']):
  aa=np.column_stack([rich[45]['ix'][i],rich[45]['iy'][i]])[rich[45]['inside'][i]];bb=np.column_stack([rich[46]['ix'][j],rich[46]['iy'][j]])[rich[46]['inside'][j]]
  sa=set(map(tuple,aa.tolist()));sb=set(map(tuple,bb.tolist()));ov=len(sa&sb)
  if ov:coll.append({'order_a':45,'lambda_a_nm':float(wa),'order_b':46,'lambda_b_nm':float(wb),'common_pixels':ov})
summary={'worst_pair':{'order_a':45,'lambda_a_nm':wl_a,'order_b':46,'lambda_b_nm':wl_b},'sampling_refinement':rows,'boundary_refinement':bound,'critical_order_wavelength_nodes':17,'critical_pair_17x17_pixel_collision_pairs':len(coll),'pixel_collision_examples':coll[:100],'interpretation':'Pixel intersections are counted from native traced ray hits; convex-hull SAT gaps are support diagnostics. This is geometric evidence only, no PSF or L3 crosstalk claim.'}
(OUT/'critical_overlap_refinement.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf8')
print(json.dumps(summary,indent=2,ensure_ascii=False),flush=True)
