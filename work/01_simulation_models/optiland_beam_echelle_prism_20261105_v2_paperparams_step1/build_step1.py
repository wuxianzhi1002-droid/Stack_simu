from __future__ import annotations
import csv,json,hashlib,importlib.metadata,warnings
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.spatial.transform import Rotation
import optiland
from optiland import optic,backend as be
from optiland.rays import RealRays
from optiland.physical_apertures import RectangularAperture
from project_grating_interaction import ProjectReflectiveGratingInteraction
OUT=Path(__file__).resolve().parent;REPO=OUT.parents[2]
PAPER=REPO/"work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1"
PF=PAPER/"results_v3/system_parameters_v3.json";IF=PAPER/"results_v3/order_intervals_v3.csv"
EXPECTED={"results_v3/system_parameters_v3.json":"7881efc569cdd46e239445ed59cf6804202060df555d8c54ef44bb01811dcb95","results_v3/order_intervals_v3.csv":"f8fe0c6030a0a1e8939b8549e9f01e3dc5a24a9849d90fb691f540814dd51bcf","design_model_v3.py":"2dafb9e298217b373f72bcfb9f30615790f7636e4385e57cd8498c260e0c7555"}
SRCZ=-20.;D_VIS=30.;AP=(50.,40.);GROOVE=np.pi/2

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def inputs():
 hashes={}
 for rel,h in EXPECTED.items():
  if sha(PAPER/rel)!=h:raise RuntimeError(f"Frozen source hash mismatch: {rel}")
  hashes[rel]=h
 p=json.loads(PF.read_text(encoding="utf-8"))["parameters"]
 with IF.open(encoding="utf-8-sig",newline="") as f: rows=[{"order":int(r["order"]),"lambda_min_nm":float(r["lambda_min_nm"]),"lambda_center_nm":float(r["lambda_center_nm"]),"lambda_max_nm":float(r["lambda_max_nm"])} for r in csv.DictReader(f)]
 for r in rows:
  c=r["lambda_center_nm"];r["lambda_sample_center_nm"]=c if r["lambda_min_nm"]-1e-12<=c<=r["lambda_max_nm"]+1e-12 else (r["lambda_min_nm"]+r["lambda_max_nm"])/2;r["center_clipped_to_band_midpoint"]=bool(abs(c-r["lambda_sample_center_nm"])>1e-12)
 return p,rows,hashes
def frames(p):
 a=np.deg2rad(p["blaze_deg"]);g=np.deg2rad(p["gamma_deg"])
 si=np.array([-np.sin(a)*np.cos(g),np.sin(g),-np.cos(a)*np.cos(g)])
 N=np.array([0.,0.,1.]);T=np.array([1.,0.,0.]);G=np.array([0.,1.,0.]);ez=si.copy()
 ex=T-np.dot(T,ez)*ez;ex/=np.linalg.norm(ex);ey=np.cross(ez,ex);ey/=np.linalg.norm(ey)
 H=np.column_stack([ex,ey,ez]);No=H.T@N;To=H.T@T;Go=H.T@G
 R=np.column_stack([To,Go,No]);eu=Rotation.from_matrix(R).as_euler("xyz")
 if abs(np.linalg.det(H)-1)>1e-10 or abs(np.linalg.det(R)-1)>1e-10 or np.max(abs(Rotation.from_euler("xyz",eu).as_matrix()-R))>2e-12:raise RuntimeError("Frame construction check failed")
 return {"alpha":a,"gamma":g,"si":si,"N":N,"T":T,"G":G,"H":H,"R":R,"eu":eu}
def optic_model(p,F,order=87,custom=True):
 o=optic.Optic(name="Paper V3 Step1 collimated beam to echelle")
 o.surfaces.add(index=0,surface_type="standard",z=SRCZ,comment="25 mm collimated circular input pupil reference")
 o.surfaces.add(index=1,surface_type="grating",z=0.,rx=float(F["eu"][0]),ry=float(F["eu"][1]),rz=float(F["eu"][2]),grating_order=int(order),grating_period=1000./p["line_density_per_mm"],groove_orientation_angle=GROOVE,material="mirror",aperture=RectangularAperture(-25,25,-20,20),comment="Ideal reflective echelle PlaneGrating; clear aperture 50 x 40 mm")
 s=o.surfaces[1]
 if custom:s.interaction_model=ProjectReflectiveGratingInteraction(parent_surface=s,is_reflective=True,coating=None,bsdf=None)
 return o

def pupil(diam):
 r=diam/2;pts=[(0.,0.,"center")]
 for rr,n,name in [(r/2,8,"mid"),(r,16,"edge")]:
  pts.extend((rr*np.cos(2*np.pi*k/n),rr*np.sin(2*np.pi*k/n),f"{name}_{k:02d}") for k in range(n))
 return np.array([[x,y] for x,y,_ in pts]),[n for _,_,n in pts]
def analytic(si,m,lam_um,d_um,N,T):
 t=si-np.dot(si,N)*N+(m*lam_um/d_um)*T;q=1.-np.dot(t,t)
 if q < -2e-12:raise ValueError(f"Evanescent assigned order m={m}, lambda={lam_um*1000}, q={q}")
 return t+np.sqrt(max(q,0))*N
def savecsv(path,rows):
 with Path(path).open("w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def builtin_controls(p,F,m,lam):
 out=[];R=F["R"];n=np.array([0.,0.,1.]);sl=R.T@np.array([0.,0.,1.]);mir=sl-2*np.dot(sl,n)*n
 for mo in [0,m,-m]:
  o=optic_model(p,F,mo,custom=False);r=RealRays(x=np.array([0.]),y=np.array([0.]),z=np.array([SRCZ]),L=np.array([0.]),M=np.array([0.]),N=np.array([1.]),intensity=np.ones(1),wavelength=np.array([lam/1000.]))
  with warnings.catch_warnings():warnings.simplefilter("ignore",RuntimeWarning);o.surfaces[0].trace(r);o.surfaces[1].trace(r)
  v=np.array([r.L[0],r.M[0],r.N[0]],float);vl=R.T@v if np.all(np.isfinite(v)) else np.full(3,np.nan)
  ref=mir if mo==0 else (np.full(3,np.nan) if mo>0 else R.T@F["H"].T@analytic(F["si"],m,lam/1000,1000/p["line_density_per_mm"],F["N"],F["T"]))
  res=float(np.linalg.norm(vl-ref)) if np.all(np.isfinite(vl)) and np.all(np.isfinite(ref)) else None
  out.append({"built_in_geometry_order":mo,"wavelength_nm":lam,"incident_surface_local_LMN":sl.tolist(),"normal_local_LMN":n.tolist(),"grating_vector_local_LMN":[-1.,0.,0.],"native_output_local_LMN":vl.tolist(),"reference_local_LMN":ref.tolist(),"reference":"ordinary mirror m=0" if mo==0 else ("not expected positive design order" if mo>0 else f"analytic positive design order m={m}"),"direction_residual":res,"finite":bool(np.all(np.isfinite(vl)) )})
 return out

def custom_m0_control(p,F,lam):
 o=optic_model(p,F,0,True)
 r=RealRays(x=np.array([0.]),y=np.array([0.]),z=np.array([SRCZ]),L=np.array([0.]),M=np.array([0.]),N=np.array([1.]),intensity=np.ones(1),wavelength=np.array([lam/1000.]))
 o.surfaces[0].trace(r);o.surfaces[1].trace(r)
 actual=F["H"]@np.array([r.L[0],r.M[0],r.N[0]])
 expected=F["si"]-2*np.dot(F["si"],F["N"])*F["N"]
 return {"order_m":0,"wavelength_nm":lam,"input_local_LM_nonzero":bool(np.linalg.norm((F["R"].T@np.array([0.,0.,1.]))[:2])>0),"native_output_design_LMN":actual.tolist(),"ordinary_mirror_expected_design_LMN":expected.tolist(),"direction_residual":float(np.linalg.norm(actual-expected)),"finite":bool(np.all(np.isfinite(actual))),"unit_norm":float(np.linalg.norm(actual))}

def trace_orders(p,ints,F):
 d=1000./p["line_density_per_mm"];pup,labels=pupil(p["beam_diameter_mm"])
 o=optic_model(p,F,ints[len(ints)//2]["order"],True);surf=o.surfaces[1]
 Ractual=np.asarray(surf.geometry.cs.get_effective_transform()[1],float);frameerr=float(np.max(abs(Ractual-F["R"])))
 if frameerr>2e-11:raise RuntimeError(f"effective coordinate matrix error {frameerr}")
 rayrows=[];samples=[];centers=[];hits=[];outdirs=[]
 for ir in ints:
  m=ir["order"];lams=[ir["lambda_min_nm"],ir["lambda_sample_center_nm"],ir["lambda_max_nm"]];surf.geometry.grating_order=be.array(int(m));npup=len(pup)
  r=RealRays(x=np.tile(pup[:,0],3),y=np.tile(pup[:,1],3),z=np.full(3*npup,SRCZ),L=np.zeros(3*npup),M=np.zeros(3*npup),N=np.ones(3*npup),intensity=np.ones(3*npup),wavelength=np.repeat(np.array(lams)/1000,npup))
  with warnings.catch_warnings():warnings.simplefilter("ignore",RuntimeWarning);o.surfaces[0].trace(r);src=np.column_stack([r.x,r.y,r.z]);o.surfaces[1].trace(r)
  hit=np.column_stack([r.x,r.y,r.z]);dopt=np.column_stack([r.L,r.M,r.N]);inten=np.asarray(r.i,float)
  hitD=(F["H"]@hit.T).T;srcD=(F["H"]@src.T).T;dD=(F["H"]@dopt.T).T
  for li,lam in enumerate(lams):
   sl=slice(li*npup,(li+1)*npup);exp=analytic(F["si"],m,lam/1000,d,F["N"],F["T"]);dr=np.linalg.norm(dD[sl]-exp,axis=1)
   bn=np.rad2deg(np.arcsin(np.clip(dD[sl,0]/np.cos(F["gamma"]),-1,1)));beta_a=np.rad2deg(np.arcsin(np.clip(exp[0]/np.cos(F["gamma"]),-1,1)))
   eq=d*1000*np.cos(F["gamma"])*(np.sin(F["alpha"])+np.sin(np.deg2rad(bn)))-m*lam
   local=(Ractual.T@hit[sl].T).T;hits.extend(local.tolist())
   role=["low_edge","center","high_edge"][li]
   for j in range(npup):
    idx=li*npup+j
    rayrows.append({"order_m":m,"wavelength_nm":lam,"wavelength_role":role,"pupil_sample":labels[j],"source_x_design_mm":srcD[idx,0],"source_y_design_mm":srcD[idx,1],"source_z_design_mm":srcD[idx,2],"hit_x_design_mm":hitD[idx,0],"hit_y_design_mm":hitD[idx,1],"hit_z_design_mm":hitD[idx,2],"hit_x_local_mm":local[j,0],"hit_y_local_mm":local[j,1],"out_L_design":dD[idx,0],"out_M_design":dD[idx,1],"out_N_design":dD[idx,2],"intensity":inten[idx],"valid":bool(inten[idx]>0 and np.all(np.isfinite(dD[idx]))),"expected_L":exp[0],"expected_M":exp[1],"expected_N":exp[2],"direction_residual":dr[j],"beta_native_deg":bn[j],"beta_expected_deg":beta_a,"scalar_grating_eq_residual_nm":eq[j]})
   samples.append({"order_m":m,"wavelength_nm":lam,"role":role,"pupil_rays":npup,"rays_through_aperture":int(np.sum(inten[sl]>0)),"direction_residual_max":float(np.max(dr)),"beta_native_deg":float(np.mean(bn)),"beta_analytic_deg":float(beta_a),"scalar_eq_residual_abs_nm_max":float(np.max(np.abs(eq))),"hit_x_local_mm":[float(local[:,0].min()),float(local[:,0].max())],"hit_y_local_mm":[float(local[:,1].min()),float(local[:,1].max())]})
   outdirs.append({"m":m,"lambda_nm":lam,"role":role,"hit_design_mm":hitD[li*npup].tolist(),"direction_design":dD[li*npup].tolist()})
 return o,rayrows,samples,outdirs,np.asarray(hits),frameerr

def grids(p,ints,F):
 d=1000./p["line_density_per_mm"];wls=np.arange(200.,601.,1.);mmax=int(np.floor(d*1000*np.cos(F["gamma"])*(1+np.sin(F["alpha"]))/200.));lut={r["order"]:r for r in ints};rows=[]
 for m in range(1,mmax+1):
  band=lut.get(m)
  for lam in wls:
   sx=-np.sin(F["alpha"])*np.cos(F["gamma"])+m*lam/(d*1000);q=1-sx*sx-np.sin(F["gamma"])**2;prop=q>=-2e-14
   b=float(np.rad2deg(np.arcsin(np.clip(sx/np.cos(F["gamma"]),-1,1)))) if prop else ""
   rows.append({"wavelength_nm":lam,"order_m":m,"propagating":bool(prop),"selected_work_band":bool(band and band["lambda_min_nm"]-1e-10<=lam<=band["lambda_max_nm"]+1e-10),"beta_deg":b,"normal_component_sq":q,"work_band_min_nm":band["lambda_min_nm"] if band else "","work_band_max_nm":band["lambda_max_nm"] if band else ""})
 return rows


def plots(p,ints,F,centers,rayrows):
 cm=plt.get_cmap("turbo");orderlist=[r["order"] for r in ints];colors={m:matplotlib.colors.to_hex(cm(i/max(1,len(orderlist)-1))) for i,m in enumerate(orderlist)}
 chosen=ints[len(ints)//2];m0=chosen["order"];lam0=chosen["lambda_sample_center_nm"]
 chosenrows=[r for r in rayrows if r["order_m"]==m0 and r["wavelength_nm"]==lam0 and r["wavelength_role"]=="center"]
 fig=plt.figure(figsize=(14,6),constrained_layout=True);ax=fig.add_subplot(121,projection="3d")
 for r in chosenrows:
  a=np.array([r["source_x_design_mm"],r["source_y_design_mm"],r["source_z_design_mm"]]);h=np.array([r["hit_x_design_mm"],r["hit_y_design_mm"],r["hit_z_design_mm"]]);v=np.array([r["out_L_design"],r["out_M_design"],r["out_N_design"]]);b=h+D_VIS*v
  ax.plot([a[0],h[0],b[0]],[a[1],h[1],b[1]],[a[2],h[2],b[2]],color=colors[m0],alpha=.25,lw=.8)
 for r in ints:
  o=next(x for x in centers if x["m"]==r["order"] and x["role"]=="center");h=np.array(o["hit_design_mm"]);v=np.array(o["direction_design"]);b=h+D_VIS*v
  ax.plot([0,b[0]],[0,b[1]],[0,b[2]],color=colors[r["order"]],lw=.7,alpha=.65)
 corners=[]
 for x,y in [(-25,-20),(25,-20),(25,20),(-25,20)]:corners.append(F["H"]@(F["R"]@np.array([x,y,0.])))
 c=np.vstack([corners,corners[0]]);ax.plot(c[:,0],c[:,1],c[:,2],color="black",lw=2)
 ax.set_title(f"Native Optiland grating + project kernel; m={m0}, lambda={lam0:.3f} nm");ax.set_xlabel("Design X (mm)");ax.set_ylabel("Design Y (mm)");ax.set_zlabel("Design Z (mm)");ax.set_box_aspect((1,1,1))
 bx=fig.add_subplot(122)
 for r in ints:
  ll=np.linspace(r["lambda_min_nm"],r["lambda_max_nm"],100);bb=[]
  for lam in ll:
   v=analytic(F["si"],r["order"],lam/1000,1000/p["line_density_per_mm"],F["N"],F["T"]);bb.append(np.rad2deg(np.arcsin(v[0]/np.cos(F["gamma"]))))
  bx.plot(ll,bb,color=colors[r["order"]],lw=1)
 bx.set_title("Analytical beta(lambda) in assigned order bands");bx.set_xlabel("Wavelength lambda (nm)");bx.set_ylabel("Main-dispersion beta (deg)");bx.grid(alpha=.25)
 fig.suptitle("Step 1: Collimated beam to reflective echelle grating (no prism/camera/detector)",fontsize=14);fig.savefig(OUT/"step1_layout_beta.png",dpi=180);plt.close(fig)
 f=make_subplots(rows=1,cols=2,specs=[[{"type":"scene"},{"type":"xy"}]],column_widths=[.47,.53],horizontal_spacing=.05,subplot_titles=("原生 Optiland 光线交点与出射方向","工作级次区间：解析 β(λ)"))
 for r in chosenrows:
  a=[r["source_x_design_mm"],r["source_y_design_mm"],r["source_z_design_mm"]];h=np.array([r["hit_x_design_mm"],r["hit_y_design_mm"],r["hit_z_design_mm"]]);v=np.array([r["out_L_design"],r["out_M_design"],r["out_N_design"]]);b=h+D_VIS*v
  f.add_trace(go.Scatter3d(x=[a[0],h[0],b[0]],y=[a[1],h[1],b[1]],z=[a[2],h[2],b[2]],mode="lines",line={"color":colors[m0],"width":3},opacity=.55,name=f"25 mm beam, m={m0}",showlegend=False,hovertemplate=f"准直光束<br>m={m0}<br>λ={lam0:.3f} nm<extra></extra>"),row=1,col=1)
 for r in ints:
  o=next(x for x in centers if x["m"]==r["order"] and x["role"]=="center");h=np.array(o["hit_design_mm"]);v=np.array(o["direction_design"]);b=h+D_VIS*v
  f.add_trace(go.Scatter3d(x=[h[0],b[0]],y=[h[1],b[1]],z=[h[2],b[2]],mode="lines",line={"color":colors[r["order"]],"width":3},name=f"m={r['order']}",showlegend=False,customdata=[[r["order"],o["lambda_nm"]]]*2,hovertemplate="级次 m=%{customdata[0]}<br>中心 λ=%{customdata[1]:.4f} nm<br>X=%{x:.4f}<br>Y=%{y:.4f}<br>Z=%{z:.4f}<extra></extra>"),row=1,col=1)
 c=np.asarray(corners);f.add_trace(go.Mesh3d(x=c[:,0],y=c[:,1],z=c[:,2],i=[0,0],j=[1,2],k=[2,3],color="#60656b",opacity=.32,name="阶梯光栅有效面",hovertemplate="PlaneGrating有效面 50×40 mm<extra></extra>"),row=1,col=1)
 for r in ints:
  ll=np.linspace(r["lambda_min_nm"],r["lambda_max_nm"],80);bb=[]
  for lam in ll:
   v=analytic(F["si"],r["order"],lam/1000,1000/p["line_density_per_mm"],F["N"],F["T"]);bb.append(np.rad2deg(np.arcsin(v[0]/np.cos(F["gamma"]))))
  f.add_trace(go.Scatter(x=ll,y=bb,mode="lines",line={"color":colors[r["order"]],"width":1.5},name=f"m={r['order']}",showlegend=False,customdata=np.column_stack([np.full(len(ll),r["order"]),ll]),hovertemplate="m=%{customdata[0]}<br>λ=%{x:.4f} nm<br>β=%{y:.6f}°<extra></extra>"),row=1,col=2)
 f.update_xaxes(title_text="λ (nm)",row=1,col=2);f.update_yaxes(title_text="β (deg)",row=1,col=2)
 f.update_layout(title="Step 1：准直平行光束 → 反射阶梯光栅",height=780,margin={"l":10,"r":15,"t":80,"b":45},scene={"xaxis_title":"Design X (mm)","yaxis_title":"Design Y (mm)","zaxis_title":"Design Z (mm)","aspectmode":"data"},annotations=[{"text":"3D出射线延长30 mm仅作可视化参考；β曲线按每个工作级次分配区间解析计算。Optiland原生处理表面坐标、交点和孔径，项目局部扩展计算反射衍射方向。","x":.5,"y":-.06,"xref":"paper","yref":"paper","showarrow":False,"font":{"size":11}}])
 f.write_html(OUT/"step1_interactive.html",include_plotlyjs=True,full_html=True,auto_open=False,config={"responsive":True,"displaylogo":False,"scrollZoom":True})

def main():
 p,ints,hashes=inputs();F=frames(p);d=1000./p["line_density_per_mm"];K=2*d*1000*np.sin(F["alpha"])*np.cos(F["gamma"])
 if len(ints)!=88 or ints[0]["order"]!=44 or ints[-1]["order"]!=131:raise RuntimeError("Frozen work-order allocation did not match handoff")
 bylam=sorted(ints,key=lambda r:r["lambda_min_nm"]);gaps=[bylam[i+1]["lambda_min_nm"]-bylam[i]["lambda_max_nm"] for i in range(len(bylam)-1)]
 if max(abs(x) for x in gaps)>5e-10 or abs(bylam[0]["lambda_min_nm"]-200)>1e-9 or abs(bylam[-1]["lambda_max_nm"]-600)>1e-9:raise RuntimeError("Intervals do not continuously tile 200-600 nm")
 for r in ints:
  m=r["order"]
  if abs(r["lambda_min_nm"]-max(200.,K/(m+.5)))>2e-8 or abs(r["lambda_max_nm"]-min(600.,K/(m-.5)))>2e-8:raise RuntimeError(f"Boundary formula mismatch m={m}")
 o,rayrows,samples,centers,hits,frameerr=trace_orders(p,ints,F);grid=grids(p,ints,F)
 # Explicitly retain untouched default-model controls for m=0 and +/-65.
 cm=65;cl=next(r["lambda_sample_center_nm"] for r in ints if r["order"]==cm);builtin=builtin_controls(p,F,cm,cl);custom_m0=custom_m0_control(p,F,cl)
 R=np.asarray(o.surfaces[1].geometry.cs.get_effective_transform()[1],float);dirs=np.asarray([[r["out_L_design"],r["out_M_design"],r["out_N_design"]] for r in rayrows]);res=np.asarray([r["direction_residual"] for r in rayrows]);eq=np.asarray([r["scalar_grating_eq_residual_nm"] for r in rayrows]);hn=hits
 fake=RealRays(x=np.array([0.]),y=np.array([0.]),z=np.array([0.]),L=np.array([0.]),M=np.array([0.]),N=np.array([1.]),intensity=np.ones(1),wavelength=np.array([cl/1000.]));gv=tuple(float(np.asarray(v).reshape(-1)[0]) for v in o.surfaces[1].geometry.grating_vector(fake)); aperture_pass=bool(np.max(abs(hn[:,0]))<=25+1e-9 and np.max(abs(hn[:,1]))<=20+1e-9)
 checks={"source_hashes_match_frozen_v3":True,"88_work_orders_loaded":len(ints)==88,"assigned_intervals_tile_200_600":max(abs(x) for x in gaps)<=5e-10 and bylam[0]["lambda_min_nm"]==200.0 and bylam[-1]["lambda_max_nm"]==600.0,"frame_rotation_reconstructed":frameerr<2e-11,"input_frame_maps_to_frozen_s_in":np.max(abs(F["H"]@np.array([0.,0.,1.])-F["si"]))<2e-12,"surface_normal_maps_to_N":np.max(abs(F["H"]@R[:,2]-F["N"]))<2e-11,"surface_period_axis_maps_to_T":np.max(abs(F["H"]@R[:,0]-F["T"]))<2e-11,"surface_groove_axis_maps_to_G":np.max(abs(F["H"]@R[:,1]-F["G"]))<2e-11,"Optiland_g_vector_maps_to_minus_T":np.max(abs(F["H"]@R@np.array([-1.,0.,0.])+F["T"]))<2e-11,"input_side_is_negative_N":np.dot(F["si"],F["N"])<0,"native_rectangular_aperture_passes_all_25mm_pupil_rays":aperture_pass,"native_grating_vector_local_matches_expected":np.max(abs(np.asarray(gv)-np.array([-1.,0.,0.])))<2e-12,"6600_native_samples_valid":len(rayrows)==6600 and all(r["valid"] for r in rayrows),"directions_finite_unit_and_reflected":bool(np.all(np.isfinite(dirs)) and np.max(abs(np.linalg.norm(dirs,axis=1)-1))<2e-12 and np.all(dirs@F["N"]>0)),"vector_direction_residual_lt_2e_10":float(np.max(res))<2e-10,"scalar_equation_residual_lt_1e_8nm":float(np.max(abs(eq)))<1e-8,"default_unmodified_m0_control_demonstrates_failure":bool(builtin[0]["direction_residual"] is not None and builtin[0]["direction_residual"]>1e-3),"project_extension_m0_matches_ordinary_mirror":custom_m0["direction_residual"]<2e-12}
 checks={k:bool(v) for k,v in checks.items()}
 if not all(checks.values()):raise RuntimeError(f"Step1 validation failed: {checks}")
 savecsv(OUT/"order_intervals_used.csv",ints);savecsv(OUT/"native_ray_traces.csv",rayrows);savecsv(OUT/"all_propagating_order_grid.csv",grid)
 (OUT/"builtin_interaction_control.json").write_text(json.dumps({"installed_default":"DiffractiveInteractionModel, not modified","control_m":cm,"wavelength_nm":cl,"results":builtin,"acceptance":"The default m=0 result is compared with a direct mirror-control vector; +/-m are compared against the signed positive-work-order vector solution. The project-local extension has a separate m=0 ordinary-mirror control. The default model is not used by accepted traces.","project_extension_m0_control":custom_m0},indent=2,ensure_ascii=False),encoding="utf-8")
 # Serialize representative native Optiland model sequence using custom interaction.
 o.surfaces[1].geometry.grating_order=be.array(87);dct=o.to_dict()
 (OUT/"optiland_native_step1_model.json").write_text(json.dumps(dct,indent=2,ensure_ascii=False,default=lambda x:float(np.asarray(x)) if np.asarray(x).ndim==0 else np.asarray(x).tolist()),encoding="utf-8")

 plots(p,ints,F,centers,rayrows)
 param={"task_id":"TASK_OPTILAND_PAPER_PARAMS_STEP1_20261105","source_dir":str(PAPER.relative_to(REPO)),"source_sha256":hashes,"used":{"band_nm":[200.,600.],"beam_diameter_mm":p["beam_diameter_mm"],"line_density_per_mm":p["line_density_per_mm"],"period_um":d,"blaze_deg":p["blaze_deg"],"incidence_alpha_deg":p["blaze_deg"],"out_of_plane_gamma_deg":p["gamma_deg"],"K_nm":K,"selected_work_orders":[44,131],"selected_work_order_count":88,"clear_aperture_mm":[50.,40.],"source_direction_design":F["si"].tolist(),"surface_normal_design":F["N"].tolist(),"periodicity_axis_design":F["T"].tolist(),"groove_axis_design":F["G"].tolist()},"excluded_this_step":{"prism_material":p["prism_material"],"prism_apex_deg":p["prism_apex_deg"],"collimator_and_camera_focal_length_mm":[p["f_col_mm"],p["f_cam_mm"]],"slit_um":[p["slit_width_um"],p["slit_height_um"]],"detector_pixels":p["detector_pixels"],"pixel_um":p["pixel_um"],"resolution_target_nm":p["resolution_target_nm"]}}
 (OUT/"frozen_parameters_used.json").write_text(json.dumps(param,indent=2,ensure_ascii=False),encoding="utf-8")
 model_info={"surface_sequence":[{"index":0,"surface":"ObjectSurface","z_opt_mm":SRCZ,"purpose":"collimated input plane; sampled 25 mm circular pupil"},{"index":1,"surface":"PlaneGrating","purpose":"reflective ideal echelle; 50 x 40 mm clear aperture","representative_order":87}],"optiland_to_design_rotation":F["H"].tolist(),"surface_local_to_optiland_rotation":R.tolist(),"periodic_direction_design":F["T"].tolist(),"groove_direction_design":F["G"].tolist(),"built_in_grating_vector_design":(F["H"]@R@np.array([-1.,0.,0.])).tolist(),"project_interaction":"ProjectReflectiveGratingInteraction in project_grating_interaction.py; extends DiffractiveInteractionModel; not an installed-code patch","model_json_replay":"Load/import project_grating_interaction.py first, then rebuild via build_step1.py; JSON names custom interaction but is not promised to auto-deserialize without project extension."}
 (OUT/"model_coordinate_mapping.json").write_text(json.dumps(model_info,indent=2,ensure_ascii=False),encoding="utf-8")
 prop=sum(bool(x["propagating"]) for x in grid);workcells=sum(bool(x["selected_work_band"]) for x in grid)
 maxdir=float(np.max(res));maxeq=float(np.max(abs(eq)));outN=dirs@F["N"]
 checks["unmodified_default_model_not_used_in_accepted_trace"]=True
 summary={"software":{"optiland_distribution":importlib.metadata.version("optiland"),"optiland_module":optiland.__version__,"plotly":plotly.__version__},"scope":"Step 1 only: collimated parallel beam -> reflective echelle plane grating; no prism/slit/fiber/collimator/camera/detector or resolution acceptance.","validation_level":"L2 sampled directional benchmark for the ideal plane-grating model; not L3 spectrograph acceptance.","checks":checks,"clipped_center_adjustments":[{"m":r["order"],"source_center_nm":r["lambda_center_nm"],"sample_center_nm":r["lambda_sample_center_nm"]} for r in ints if r["center_clipped_to_band_midpoint"]],"interval_tiling":{"orders":[44,131],"count":88,"band_nm":[200.,600.],"max_adjacent_boundary_abs_gap_nm":float(max(abs(x) for x in gaps)),"K_nm":K},"native_trace":{"order_lambda_pairs":len(samples),"pupil_rays_per_pair":25,"total_rays":len(rayrows),"wavelength_samples_per_order":["lambda_min","lambda_center","lambda_max"],"max_vector_direction_residual":maxdir,"max_angle_residual_rad":float(2*np.arcsin(min(maxdir/2,1.))),"max_abs_scalar_grating_equation_residual_nm":maxeq,"incident_dot_N":float(np.dot(F["si"],F["N"])),"min_output_dot_N":float(np.min(outN)),"grating_hit_local_bounds_mm":{"x":[float(hn[:,0].min()),float(hn[:,0].max())],"y":[float(hn[:,1].min()),float(hn[:,1].max())]},"aperture_local_bounds_mm":{"x":[-25.,25.],"y":[-20.,20.]},"min_aperture_margin_mm":{"x":float(min(hn[:,0].min()+25,25-hn[:,0].max())),"y":float(min(hn[:,1].min()+20,20-hn[:,1].max()))}},"all_positive_propagating_order_grid":{"wavelength_step_nm":1.,"m_range":[1,max(x["order_m"] for x in grid)],"cells":len(grid),"propagating_cells":prop,"selected_work_band_cells":workcells},"interaction_status":{"installed_default":"FAIL m=0 ordinary-mirror control; evidence in builtin_interaction_control.json; installed files untouched","project_local_extension":"PASS m=0 mirror control and all assigned positive work-order vector directions; see same JSON and sampled CSV","basis":"Optiland native plane intersection, coordinate transform, rectangular aperture clip and surface records; explicit project-local vector direction extension","boundary":"RealRays, ideal reflective planar grating, same refractive medium; no efficiency/polarization/blaze facet model"},"sample_summaries":samples,"limitations":["The serialized Optiland model references a project-local interaction class; load the Python extension and build script to recreate it.","All propagating positive integer orders are an analytical 1 nm grid, separate from the 88 selected tiled work-order bands traced natively.","A 25-ray pupil pattern checks center/intermediate/edge aperture passage; it is not a converged wave-optics aperture integral.","No prism, fibers/slit divergence, imaging optics, detector, spectral PSF, FWHM, throughput, or instrument resolution was evaluated."]}
 (OUT/"step1_validation_summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
 print(json.dumps({"checks":checks,"rays":len(rayrows),"order_lambda_pairs":len(samples),"max_direction_residual":maxdir,"max_equation_residual_nm":maxeq,"all_order_grid":{"cells":len(grid),"propagating":prop,"m_max":max(x["order_m"] for x in grid)},"builtin":builtin,"project_m0":custom_m0},indent=2,ensure_ascii=False))

if __name__=="__main__":main()
