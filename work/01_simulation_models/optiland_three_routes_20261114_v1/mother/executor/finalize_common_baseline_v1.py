from __future__ import annotations
import csv,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;TASK='TASK_OPTILAND_THREE_ROUTES_20261114_01';ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(HERE));import build_entrance_native_isolated_v1 as N
import baseline_refinement_native_v2 as R
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import plotly.graph_objects as go

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
def write_csv(p,rows):
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for x in rows for k in x)));w.writeheader();w.writerows(rows)
def jdefault(x):
 if isinstance(x,np.ndarray):return x.tolist()
 if isinstance(x,(np.integer,np.floating)):return x.item()
 return str(x)
def model_files(ctx):
 (HERE/'models').mkdir(exist_ok=True)
 ent=N.create_oap(ctx)
 ep=HERE/'models'/'native_entrance_oap_f75_D25_off25_v1.json';ep.write_text(json.dumps(ent.to_dict(),ensure_ascii=False,indent=2,default=jdefault)+'\n',encoding='utf-8')
 dm=N.screen.build_model(ctx['P'],ctx['F'],ctx['mat'],65,ctx['faces'],ctx['camera'],ctx['detector']);N.screen.add_detector(dm,ctx['F'],ctx['detector'])
 dp=HERE/'models'/'native_fixed_downstream_m65_400_v1.json';dp.write_text(json.dumps(dm.to_dict(),ensure_ascii=False,indent=2,default=jdefault)+'\n',encoding='utf-8')
 active={'task_id':TASK,'actual_entrance':{'type':'native finite OAP','f_parent_mm':75.0,'clear_diameter_mm':25.0,'off_axis_mm':25.0,'source_to_grating_reference_mm':100.0,'source_transform_deg':-15.0,'transform_applied_once':True,'fiber_centers_du_mm':[-1.6,-.8,0,.8,1.6],'core_diameter_um':200,'cladding_outer_diameter_um':400,'NA':.22,'M':1.0},'unchanged_downstream':{'grating':{'line_density_per_mm':54.49,'blaze_deg':46.0,'gamma_deg':7.5,'orders':[44,131]},'prism':{'material':'Corning CaF2 Code9575 (2014) Sellmeier relative to N2, 20C','apex_deg':60.0,'faces_mm':[50,40],'entry_center_design_mm':ctx['faces'][0][1].tolist(),'exit_center_design_mm':ctx['faces'][1][1].tolist(),'pose_normals_design':[x[0].tolist() for x in ctx['faces']]},'camera_OAP':ctx['camera'],'fixed_CCD':ctx['detector']},'legacy_metadata_excluded':['ideal collimator f=300 mm','legacy prism 55 deg / paper-camera 300mm values in upstream load_inputs are not active geometry; physical entrance OAP, frozen CaF2 face poses and fixed camera/CCD are explicitly used'],'native_model_files':[ep.name,dp.name]}
 ap=HERE/'models'/'active_baseline_config_v1.json';ap.write_text(json.dumps(active,ensure_ascii=False,indent=2,default=jdefault)+'\n',encoding='utf-8')
 return [ep,dp,ap]
def params(ctx):
 c=ctx['candidate'];spect=c['unchanged_downstream']['spectral_system'];cam=c['unchanged_downstream']['camera'];det=c['unchanged_downstream']['detector'];rows=[]
 def add(group,k,v,u,src):rows.append({'group':group,'parameter':k,'value':json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v,'unit':u,'source':src})
 add('Source','fiber_count',5,'count','candidate_entrance75_v1.json');add('Source','core_diameter',200,'um','candidate_entrance75_v1.json');add('Source','outer_diameter',400,'um','candidate_entrance75_v1.json');add('Source','NA',.22,'1','candidate_entrance75_v1.json');add('Source','fiber_centers_du',[-1.6,-.8,0,.8,1.6],'mm','candidate_entrance75_v1.json');add('Source','transform',-15,'deg, once','candidate_entrance75_v1.json');add('Source','isotropic_M',1.0,'1','candidate_entrance75_v1.json')
 add('Entrance OAP','parent_focal_length',75,'mm','candidate_entrance75_v1.json');add('Entrance OAP','clear_diameter',25,'mm','candidate_entrance75_v1.json');add('Entrance OAP','off_axis',25,'mm','candidate_entrance75_v1.json');add('Entrance OAP','source_to_grating_reference',100,'mm','candidate_entrance75_v1.json')
 add('Echelle','line_density',spect['line_density_per_mm'],'lines/mm','baseline_M1_fixed_v1.json');add('Echelle','blaze',spect['blaze_deg'],'deg','baseline_M1_fixed_v1.json');add('Echelle','gamma',spect['gamma_deg'],'deg','baseline_M1_fixed_v1.json');add('Echelle','orders',spect['orders'],'order','baseline_M1_fixed_v1.json');add('Echelle','assigned_band',spect['band_nm'],'nm','baseline_M1_fixed_v1.json')
 add('CaF2 prism','apex_angle',60,'deg','baseline_M1_fixed_v1.json');add('CaF2 prism','clear_faces',[50,40],'mm','baseline_M1_fixed_v1.json');add('CaF2 prism','face_centers',[x[1].tolist() for x in ctx['faces']],'mm design XYZ','baseline_M1_fixed_v1.json');add('CaF2 prism','reference_internal_path',45,'mm (glass optical path; not body thickness)','baseline_M1_fixed_v1.json')
 add('Camera OAP','parent_focal_length',cam['f_parent_mm'],'mm','baseline_M1_fixed_v1.json');add('Camera OAP','clear_diameter',cam['clear_diameter_mm'],'mm','baseline_M1_fixed_v1.json');add('Camera OAP','offset',cam['offset_mm'],'mm','baseline_M1_fixed_v1.json');add('Camera OAP','vertex',cam['vertex_design_mm'],'mm design XYZ','baseline_M1_fixed_v1.json')
 add('CCD','pixels',det['pixels'],'px','baseline_M1_fixed_v1.json');add('CCD','pixel_pitch',det['pixel_um'],'um','baseline_M1_fixed_v1.json');add('CCD','active_extent',det['physical_extent_u_v_mm'],'mm (u,v)','baseline_M1_fixed_v1.json');add('Sampling','core_points_per_fiber',32,'equal-area interior nodes','mother executor');add('Sampling','pupil_points_per_core',48,'equal-area interior nodes','mother executor');add('Sampling','wavelength_nodes_per_order',17,'FSR low/mid/half-open-high included','mother executor')
 write_csv(HERE/'parameters_common_baseline_v1.csv',rows)
 return rows
def figures(ctx):
 figdir=HERE/'figures';figdir.mkdir(exist_ok=True);rawdir=HERE/'raw';intervals=ctx['intervals'];nx=384;ny=768;D=ctx['detector'];u_lim=D['physical_extent_u_v_mm'][0]/2;v_lim=D['physical_extent_u_v_mm'][1]/2;maps=np.zeros((5,nx,ny),float)
 for band in intervals:
  m=int(band['m']);waves=np.linspace(float(band['lo']),float(band['hi']),17);waves[-1]=np.nextafter(float(band['hi']),float(band['lo']));dw=np.empty(17);dw[0]=(waves[1]-waves[0])/2;dw[-1]=(waves[-1]-waves[-2])/2;dw[1:-1]=(waves[2:]-waves[:-2])/2
  for li in range(17):
   f=rawdir/f'baseline_m{m:03d}_wl{li:02d}_v1.npz'
   with np.load(f,allow_pickle=False) as a:
    fid=a['fiber_id'];uv=a['ccd_uv_mm'];w=a['weight_by_surface'][:,-1];inside=a['ccd_inside']&(w>0)
    for fi in range(1,6):
     sel=(fid==fi)&inside
     if np.any(sel):
      h,_,_=np.histogram2d(uv[sel,0],uv[sel,1],bins=(nx,ny),range=((-u_lim,u_lim),(-v_lim,v_lim)),weights=w[sel]*dw[li]);maps[fi-1]+=h
 fig,axs=plt.subplots(1,5,figsize=(19,7),sharex=True,sharey=True,constrained_layout=True);vmax=max(float(np.max(np.log10(maps[maps>0]))) if np.any(maps>0) else 0 for _ in [0]);im=None
 for i,ax in enumerate(axs):
  z=np.ma.masked_where(maps[i]<=0,np.log10(np.maximum(maps[i],1e-300)));im=ax.imshow(z.T,origin='lower',extent=[-u_lim,u_lim,-v_lim,v_lim],aspect='auto',cmap='magma',vmin=vmax-6,vmax=vmax,interpolation='nearest');ax.add_patch(Rectangle((-u_lim,-v_lim),2*u_lim,2*v_lim,fill=False,color='cyan',lw=.7));ax.set_title(f'Fiber {i+1}');ax.set_xlabel('CCD-local u (mm)');ax.grid(alpha=.12)
 axs[0].set_ylabel('CCD-local v (mm)');cb=fig.colorbar(im,ax=axs,shrink=.78);cb.set_label('log10(weight × wavelength step)');fig.suptitle('Fixed native CCD: five-fiber full-band sparse ray accumulation\n17 wavelength nodes/order; 32×48 source quadrature; no PSF/pixel-area integration')
 fp=figdir/'fixed_CCD_five_fiber_fullband_sparse_v1.png';fig.savefig(fp,dpi=160);plt.close(fig)
 # Interactive 3D hardware outlines and actual traced ray examples at m65, 400 nm.
 C=go.Figure();colors=['#2878B5','#E07A25','#2A9D63','#CC79A7','#E69F00'];
 def line(name,pts,color,width=3,dash='solid'):
  q=np.asarray(pts,float);C.add_trace(go.Scatter3d(x=q[:,0],y=q[:,1],z=q[:,2],mode='lines',name=name,line=dict(color=color,width=width,dash=dash)))
 # entrance OAP circular edge
 ang=np.linspace(0,2*np.pi,181);x=25+12.5*np.cos(ang);y=12.5*np.sin(ang);q=np.column_stack([x,y,(x*x+y*y)/(4*ctx['f'])]);line('Entrance OAP D25/off25',ctx['vertex_design']+(ctx['B']@q.T).T,'#333333',5)
 # Echelle rectangle on its actual plane
 fn=N.unit(ctx['F']['N']);eu=N.unit(ctx['F']['T']-np.dot(ctx['F']['T'],fn)*fn);ev=N.unit(np.cross(fn,eu));corn=np.array([[-25,-20],[25,-20],[25,20],[-25,20],[-25,-20]]);line('Echelle clear 50×40',corn[:,0,None]*eu+corn[:,1,None]*ev,'#7B2CBF',5)
 # two frozen prism faces
 for idx,(hn,cc,entry) in enumerate(ctx['faces'],1):
  hn=N.unit(hn);fu=N.unit(ctx['F']['main']-np.dot(ctx['F']['main'],hn)*hn);fv=N.unit(np.cross(hn,fu));cr=np.array([[-25,-20],[25,-20],[25,20],[-25,20],[-25,-20]]);line(f'CaF2 face {idx} 50×40',cc+cr[:,0,None]*fu+cr[:,1,None]*fv,'#00A6A6' if idx==1 else '#4DB6AC',5)
 # camera OAP projected clear aperture circle, true paraboloid sag along camera axis
 cam=ctx['camera'];cx=50+34*np.cos(ang);cy=34*np.sin(ang);sag=(cx*cx+cy*cy)/(2*cam['radius_mm']);surf=np.asarray(cam['vertex_design_mm'])+cx[:,None]*np.asarray(cam['ex'])+cy[:,None]*np.asarray(cam['ey'])+sag[:,None]*np.asarray(cam['axis']);line('Camera OAP Ø68/off50 edge',surf,'#D55E00',5)
 # fixed CCD rectangle
 det=ctx['detector'];dc=np.asarray(det['center_design_mm']);du=N.unit(det['main_axis_design']);dv=N.unit(det['cross_axis_design']);hu=det['physical_extent_u_v_mm'][0]/2;hv=det['physical_extent_u_v_mm'][1]/2;cr=np.array([[-hu,-hv],[hu,-hv],[hu,hv],[-hu,hv],[-hu,-hv]]);line('Fixed CCD 24.192×48.384',dc+cr[:,0,None]*du+cr[:,1,None]*dv,'#111111',5)
 # ray lines with source/mirror and the native downstream segment; choose rays alive as far as possible.
 pilot=rawdir/'pilot_middle_m65_400_v1.npz'
 with np.load(pilot,allow_pickle=False) as a:
  fid=a['fiber_id'];w=a['weight_by_surface'];pos=a['position_design_mm'];src=a['source_position_design_mm'];mh=a['mirror_hit_design_mm'];
  for fi in range(1,6):
   ids=np.where((fid==fi)&(w[:,-1]>0))[0]
   if not len(ids):ids=np.where(fid==fi)[0];idx=int(ids[len(ids)//2])
   else:idx=int(ids[len(ids)//2])
   pts=np.vstack([src[idx],mh[idx],pos[idx]])
   good=np.all(np.isfinite(pts),axis=1);line(f'Fiber {fi} ray, m65/400nm',pts[good],colors[fi-1],2)
   for j,nm in enumerate(['Entrance OAP','Echelle','Prism entry','Prism exit','Camera OAP','CCD']):
    pnt=pos[idx,j]
    if np.all(np.isfinite(pnt)):C.add_trace(go.Scatter3d(x=[pnt[0]],y=[pnt[1]],z=[pnt[2]],mode='markers',marker=dict(size=3,color=colors[fi-1]),showlegend=False,hovertemplate=f'F{fi} {nm}<extra></extra>'))
 C.update_layout(title='Native Optiland fixed baseline: f75 entrance OAP → echelle → one CaF2 prism → f450 OAP → fixed CCD (m65, 400 nm sample rays)',scene=dict(xaxis_title='X design (mm)',yaxis_title='Y design (mm)',zaxis_title='Z design (mm)',aspectmode='data'),legend=dict(font=dict(size=10)))
 hp=figdir/'native_fixed_baseline_3D_interactive_v1.html';C.write_html(hp,include_plotlyjs=True,full_html=True)
 return fp,hp,maps

def main():
 ctx=N.make_context();params(ctx);models=model_files(ctx);figp,htmlp,maps=figures(ctx)
 # Band-integrated full-source geometric weight per fiber and surface; wavelength quadrature is trapezoidal within contiguous half-open order intervals.
 rows=list(csv.DictReader((HERE/'results_per_surface_power_17wl_v1.csv').open(encoding='utf-8-sig')));by={}
 for row in rows:by.setdefault((int(row['order']),int(row['fiber_id']),row['surface']),[]).append((int(row['lambda_index']),float(row['lambda_nm']),float(row['surface_weight_full_source'])))
 integ={}
 for m,f,surf in by:
  q=sorted(by[(m,f,surf)]);integ[(m,f,surf)]=float(np.trapz([x[2] for x in q],[x[1] for x in q]))
 labels=['entrance_OAP','echelle','prism_entry','prism_exit','camera_OAP','fixed_CCD'];power=[]
 for f in range(1,6):
  for s in labels:power.append({'fiber_id':f,'surface':s,'band_integrated_weight_nm':sum(integ[(int(x['order']),f,s)] for x in rows if False) if False else sum(v for (m,ff,ss),v in integ.items() if ff==f and ss==s),'fraction_of_full_NA_400nm_input':sum(v for (m,ff,ss),v in integ.items() if ff==f and ss==s)/400.0})
 write_csv(HERE/'results'/'band_integrated_full_source_power_v1.csv',power)
 cc=[x for x in rows if x['surface']=='fixed_CCD'];condition=[]
 for f in range(1,6):
  z=[x for x in cc if int(x['fiber_id'])==f];miss=[x for x in z if float(x['surface_weight_full_source'])<=0]
  condition.append({'fiber_id':f,'order_wavelength_conditions':len(z),'zero_CCD_weight_conditions':len(miss),'zero_fraction':len(miss)/len(z),'band_integrated_CCD_fraction_full_NA':sum(v for (m,ff,s),v in integ.items() if ff==f and s=='fixed_CCD')/400.0,'min_nonzero_CCD_weight_condition':min((float(x['surface_weight_full_source']) for x in z if float(x['surface_weight_full_source'])>0),default=0.0)})
 write_csv(HERE/'results'/'ccd_coverage_by_fiber_v1.csv',condition)
 review=json.loads((ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1/review/full_native_population_audit_v1.json').read_text(encoding='utf-8'));witness=json.loads((ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1/review/pixel_overlap_witness_details_v2.json').read_text(encoding='utf-8'))
 ref=json.loads((HERE/'results_refinement_v1.json').read_text(encoding='utf-8'));refrows=list(csv.DictReader((HERE/'results_refinement_per_surface_v1.csv').open(encoding='utf-8-sig')));deltas=[]
 conds=sorted(set(x['condition_id'] for x in refrows))
 for cond in conds:
  a=[x for x in refrows if x['condition_id']==cond and x['level']=='32x4096' and x['surface']=='fixed_CCD'];b=[x for x in refrows if x['condition_id']==cond and x['level']=='96x96' and x['surface']=='fixed_CCD']
  for x,y in zip(sorted(a,key=lambda z:z['fiber_id']),sorted(b,key=lambda z:z['fiber_id'])):deltas.append({'condition_id':cond,'fiber_id':int(x['fiber_id']),'32x4096_full_source_CCD':float(x['full_NA_source_fraction']),'96x96_full_source_CCD':float(y['full_NA_source_fraction']),'absolute_grid_spread':abs(float(x['full_NA_source_fraction'])-float(y['full_NA_source_fraction']))})
 write_csv(HERE/'results'/'selected_refinement_grid_spread_v1.csv',deltas)
 maxspread=max(x['absolute_grid_spread'] for x in deltas)
 table=[
 {'gate':'A1','status':'FAIL','evidence':f"Independent full-population audit found positive-weight different-order rays in the same detector pixel; witness separation {witness[1]['positive_ray_points_distance_mm']*1000:.3f} µm (<27 µm pixel-gap criterion). Finite sampled collision only; exact continuous minimum not established."},
 {'gate':'A2','status':'FAIL','evidence':f"Same-order different-fiber positive-weight rays share one detector pixel; witness separation {witness[0]['positive_ray_points_distance_mm']*1000:.3f} µm (<27 µm). Full continuous envelope clearance and PSF crosstalk not calculated."},
 {'gate':'A3','status':'FAIL','evidence':f"Assigned FSR intervals span 200–600 nm, but {review['zero_CCD_fiber_wavelength_conditions_out_of_7480']}/7480 fiber×wavelength samples have zero CCD weight; full-band received coverage is not achieved."},
 {'gate':'A4','status':'FAIL / NOT VALIDATED','evidence':'No wavefront/PSF, finite detector-area integration, or extraction-based line-spread function; Δλ≤0.04 nm cannot be certified from geometric rays.'},
 {'gate':'A5','status':'FAIL / NOT VALIDATED','evidence':'Clear apertures are mostly below 150 mm, but physical body dimensions, mounts and full envelope are not frozen or measured; clear aperture is not a physical-size proof.'},
 {'gate':'A6','status':'FAIL / NOT VALIDATED','evidence':'Geometric f75 OAP entrance acceptance is 53.432–53.765% across fibers in the frozen 32×48 quadrature (>40% entrance target), but CaF2 transmission, surface/coating loss, grating order efficiency and CCD QE are not included; system efficiency is unknown.'},
 {'gate':'A7','status':'FAIL / NOT VALIDATED','evidence':'No manufacturing qualification/source review; risks include UV CaF2 surface/coating, high-angle echelle groove/blaze performance, off-axis OAP figure/alignment, prism pose and detector registration.'}]
 write_csv(HERE/'results'/'baseline_A1_A7_v1.csv',table)
 summary={'task_id':TASK,'baseline':'new f75/D25/off25 entrance native OAP + fixed original downstream','fullband_native_histories':11489280,'orders':88,'wavelength_nodes_per_order':17,'rays_per_wavelength':7680,'main_raw_files':1496,'per_surface_rows':44880,'edge_guard_histories':2027520,'edge_guard_conditions':264,'local_refinement_histories':(7680+163840+655360+46080)*len(conds),'selected_refinement_conditions':conds,'max_absolute_32x4096_vs_96x96_CCD_grid_spread':maxspread,'full_population_review':review,'same_pixel_witnesses':witness,'band_integrated_power_fraction':power,'fiber_coverage_summary':condition,'A1_A7':table,'figure_files':[figp.name,htmlp.name],'model_files':[p.name for p in models],'scope_note':'Finite geometric baseline. No continuous field proof, no PSF/resolution/efficiency proof; edge guards are zero statistical weight and do not contribute to power.'}
 out=HERE/'results'/'common_baseline_metrics_v1.json';out.write_text(json.dumps(summary,ensure_ascii=False,indent=2,default=jdefault)+'\n',encoding='utf-8')
 print(json.dumps({'status':'ANALYSIS_COMPLETE','band_integrated':condition,'max_32x4096_vs_96x96_grid_spread':maxspread,'overlap_pixel_counts':{'different_orders':review['observed_pixels_with_different_orders'],'same_order_multifiber_sum_over_orders':review['same_order_multifiber_pixel_sum_over_orders']},'figure_files':[str(figp),str(htmlp)],'A1_A7':table},ensure_ascii=False,indent=2,default=jdefault))
if __name__=='__main__':main()
