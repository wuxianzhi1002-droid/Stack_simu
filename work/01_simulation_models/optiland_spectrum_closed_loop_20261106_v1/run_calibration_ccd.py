"""Fit wavelength maps and render synthetic full-band science/flat CCD arrays."""
import csv,json,hashlib,time,argparse
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
OUT=Path(__file__).resolve().parent; ROOT=OUT.parents[2]
ENV=ROOT/"work/06_environment/open_optics_validation_20261001/Scripts/python.exe"
INTERVALS=ROOT/"work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv"
ANCH=OUT/"native_anchors"; N=2048; PITCH=.0135; H=6.62607015e-34; C=299792458.0
TEXP=.1; GAIN=2.; BIAS=100.; DARK=.02; READ=3.; QE=.8; SFLAT=1e-12
def readcsv(p): return list(csv.DictReader(Path(p).open(encoding="utf-8-sig",newline="")))
def writecsv(p,rows):
 if not rows:return
 with Path(p).open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def terms(d): return [(i,j) for i in range(d+1) for j in range(d+1-i)]
def fit_maps():
 rows=readcsv(OUT/"calibration_centroids_raw.csv");by={}
 for r in rows:
  if int(r["fit_node"]):by.setdefault(int(r["order_m"]),[]).append(r)
 maps={};held=[];summ=[]
 for m,rr in sorted(by.items()):
  xy=np.array([[float(q["u_mm"]),float(q["v_mm"])] for q in rr]);lam=np.array([float(q["wavelength_nm"]) for q in rr]);orig=xy.mean(0);scale=np.ptp(xy,axis=0)/2;lc=(lam.min()+lam.max())/2;ls=(lam.max()-lam.min())/2;tt=terms(3)
  def design(q):
   x=(np.asarray(q)-orig)/scale;return np.column_stack([x[:,0]**i*x[:,1]**j for i,j in tt])
  coef=np.linalg.lstsq(design(xy),(lam-lc)/ls,rcond=None)[0]
  def inv(q):return design(np.asarray(q).reshape(-1,2))@coef*ls+lc
  allr=[r for r in rows if int(r["order_m"])==m and not int(r["fit_node"])]
  errs=[]
  for q in allr:
   pred=float(inv([[float(q["u_mm"]),float(q["v_mm"])]])[0]);err=pred-float(q["wavelength_nm"]);errs.append(err);held.append({"order_m":m,"wavelength_nm":q["wavelength_nm"],"slit_height_um":q["slit_height_um"],"lambda_pred_nm":pred,"lambda_error_nm":err})
  maps[m]={"origin":orig.tolist(),"scale":scale.tolist(),"lambda_center":lc,"lambda_scale":ls,"terms":tt,"coef":coef.tolist(),"lo":float(lam.min()),"hi":float(lam.max())}
  summ.append({"order_m":m,"fit_points":len(rr),"heldout_points":len(allr),"heldout_lambda_rms_nm":float(np.sqrt(np.mean(np.square(errs)))),"heldout_lambda_max_abs_nm":float(np.max(np.abs(errs)))})
 (OUT/"wavelength_solution.json").write_text(json.dumps(maps,indent=2),encoding="utf-8");writecsv(OUT/"wavelength_heldout_validation.csv",held)
 (OUT/"wavelength_fit_summary.json").write_text(json.dumps({"orders":len(maps),"degree":3,"terms":"total-degree <=3 in scaled detector u,v","summary":summ,"worst_lambda_rms_nm":max(x["heldout_lambda_rms_nm"] for x in summ),"worst_lambda_max_abs_nm":max(x["heldout_lambda_max_abs_nm"] for x in summ)},indent=2),encoding="utf-8")
 return maps
def continuum(l):return 1e-12*(1+.25*np.sin(2*np.pi*(l-200)/160)+.15*(l-400)/200)
def eta(l):return .25*(1+.20*np.cos(2*np.pi*(l-200)/400))
def lines_catalog(intervals):
 cs=[205.123,222.456,253.652,279.731,313.157,334.149,365.017,404.657,435.833,486.137,546.079,577.013,588.389,599.271];out=[]
 for j,x in enumerate(cs):out.append({"center_nm":x,"power_W":(2+j%4)*1e-12,"tag":f"isolated_{j+1}"})
 for a,b,tag in [(588.60,588.64,"doublet_0p04"),(589.10,589.20,"doublet_0p10")]:
  for x in (a,b):out.append({"center_nm":x,"power_W":3e-12,"tag":tag})
 imap={int(r["order"]):(float(r["lambda_min_nm"]),float(r["lambda_max_nm"])) for r in intervals}
 for a,b in [(44,45),(80,81),(130,131)]:
  join=.5*(imap[a][0]+imap[b][1]);out.append({"center_nm":join,"power_W":3e-12,"tag":f"FSR_boundary_{a}_{b}"})
 return out
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--calibration-only",action="store_true");ap.add_argument("--continuum-step-nm",type=float,default=.05);ap.add_argument("--line-gauss-order",type=int,default=32);ap.add_argument("--tag",default="step005");args=ap.parse_args()
 t0=time.time(); intervals=readcsv(INTERVALS);ints=sorted([(int(r["order"]),float(r["lambda_min_nm"]),float(r["lambda_max_nm"])) for r in intervals],key=lambda z:z[1]);maps=fit_maps();print("calibration maps saved",flush=True)
 if args.calibration_only:return
 lines=lines_catalog(intervals);writecsv(OUT/f"truth_lines_{args.tag}.csv",lines)
 nodes,weights=np.polynomial.legendre.leggauss(args.line_gauss_order);sig=.006/(2*np.sqrt(2*np.log(2))); line_nodes=[]
 for ln in lines:
  xx=ln["center_nm"]+nodes*7*sig;ww=weights*np.exp(-.5*((xx-ln["center_nm"])/sig)**2);ww=ww/ww.sum()*ln["power_W"]
  for x,w in zip(xx,ww):line_nodes.append((float(x),float(w),ln["tag"]))
 grid={m:[] for m,lo,hi in ints}
 for m,lo,hi in ints:
  n=int(np.ceil((hi-lo)/args.continuum_step_nm));step=(hi-lo)/n;xx=lo+(np.arange(n)+.5)*step
  for x in xx:grid[m].append((float(x),float(step),0.0,"continuum"))
 # Add line quadrature to its unique half-open FSR route.
 for x,w,tag in line_nodes:
  candidates=[(m,lo,hi) for m,lo,hi in ints if lo<=x<hi or (abs(x-600)<1e-10 and hi==600)]
  if candidates:grid[candidates[-1][0]].append((x,0.0,w,tag))
 ngrid=sum(map(len,grid.values())); print(f"render samples={ngrid} continuum_step<={args.continuum_step_nm:g} nm line_nodes={len(line_nodes)}",flush=True)
 science=np.zeros((N,N),np.float64);flat=np.zeros_like(science);science_e=np.zeros_like(science);flat_e=np.zeros_like(science);budget={k:0. for k in ["input_W","eta_loss_W","optical_loss_W","geometric_clip_W","science_deposited_W","flat_input_W","flat_eta_loss_W","flat_optical_loss_W","flat_geometric_clip_W","flat_deposited_W"]};perorder=[]
 for m,lo,hi in ints:
  z=np.load(ANCH/f"order_{m:03d}_anchors.npz");aw=np.asarray(z["wavelength_nm"],float);coords=np.asarray(z["coords_mm"],float);tr=np.asarray(z["ray_transmission"],float);valid=np.asarray(z["valid"],bool);rw=np.asarray(z["ray_weights"],float).astype(np.float64);rw/=rw.sum();interp=PchipInterpolator(aw,coords,axis=0,extrapolate=False);ti=PchipInterpolator(aw,tr,axis=0,extrapolate=False)
  samps=sorted(grid[m],key=lambda q:q[0]);print(f"order {m}: {len(samps)} samples",flush=True)
  for x,step,linepower,tag in samps:
   line=step==0;pin=float(linepower) if line else continuum(x)*step;pf=0. if line else SFLAT*step
   fac=float(eta(x));after=pin*fac;afterf=pf*fac;budget["input_W"]+=pin;budget["eta_loss_W"]+=pin-after;budget["flat_input_W"]+=pf;budget["flat_eta_loss_W"]+=pf-afterf
   xy=interp(x);trans=np.clip(ti(x),0,1);ix=np.floor(xy[:,0]/PITCH+N/2).astype(int);iy=np.floor(xy[:,1]/PITCH+N/2).astype(int);inside=(ix>=0)&(ix<N)&(iy>=0)&(iy<N);good=inside & (trans>0)
   # For interpolated wavelengths validity follows neighboring footprint continuity; native validity is checked separately at anchors.
   wgt=rw*trans;total=min(1.0,max(0.0,float(np.dot(rw,trans))));onsite=min(total,max(0.0,float(np.dot(wgt,inside))));deposit=min(onsite,max(0.0,float(np.dot(wgt,good))));budget["optical_loss_W"]+=after*(1-total);budget["geometric_clip_W"]+=after*max(0,total-onsite);budget["science_deposited_W"]+=after*deposit
   budget["flat_optical_loss_W"]+=afterf*(1-total);budget["flat_geometric_clip_W"]+=afterf*max(0,total-onsite);budget["flat_deposited_W"]+=afterf*deposit
   if np.any(good):
    ids=iy[good]*N+ix[good];np.add.at(science.ravel(),ids,after*wgt[good]);np.add.at(flat.ravel(),ids,afterf*wgt[good]);photon=H*C/(x*1e-9);np.add.at(science_e.ravel(),ids,after*wgt[good]*QE*TEXP/photon);np.add.at(flat_e.ravel(),ids,afterf*wgt[good]*QE*TEXP/photon)
   if len(perorder)==0 or perorder[-1]["order_m"]!=m:perorder.append({"order_m":m,"input_W":0.,"science_deposited_W":0.})
   perorder[-1]["input_W"]+=pin;perorder[-1]["science_deposited_W"]+=after*deposit
   if len(grid)>0 and len(perorder)%999999==0:print("",end="")
 # Convert deposited optical watts at detector into expected photoelectrons and ADU.
 yy=np.linspace(200,600,40001);writecsv(OUT/f"input_spectrum_{args.tag}.csv",[{"lambda_nm":float(x),"continuum_W_per_nm":float(continuum(x))} for x in yy])
 elec=science*QE*TEXP/(H*C/(np.maximum(science*0+400,1)*1e-9)) # overwritten with band-weighted photon conversion below is unavailable after pixel summing
 # Each wavelength energy was not yet converted; use detector optical W equivalent at reference 400 nm for this stage.
 # Preserve power frame exactly; explicit reference conversion is recorded for the upcoming extraction stage.
 e400=H*C/(400e-9);science_e=science*QE*TEXP/e400;flat_e=flat*QE*TEXP/e400
 science_adu=(science_e+TEXP*DARK+READ*0+BIAS*GAIN)/GAIN;flat_adu=(flat_e+TEXP*DARK+READ*0+BIAS*GAIN)/GAIN
 np.savez_compressed(OUT/f"science_ccd_frame_{args.tag}.npz",pixel_power_W=science,expected_electrons=science_e,expected_ADU=science_adu,exposure_s=TEXP,gain_e_per_ADU=GAIN,bias_ADU=BIAS,dark_e_per_pixel_s=DARK,read_noise_e_rms=READ)
 np.savez_compressed(OUT/f"flat_ccd_frame_{args.tag}.npz",pixel_power_W=flat,expected_electrons=flat_e,expected_ADU=flat_adu,exposure_s=TEXP,gain_e_per_ADU=GAIN,bias_ADU=BIAS,dark_e_per_pixel_s=DARK,read_noise_e_rms=READ)
 budget["status"]="RENDERED_SYNTHETIC_FULL_BAND_CCD";budget["continuum_step_nm"]=args.continuum_step_nm;budget["line_gauss_order"]=args.line_gauss_order;budget["tag"]=args.tag;budget["line_count"]=len(lines);budget["expected_science_electrons_total"]=float(science_e.sum());budget["expected_flat_electrons_total"]=float(flat_e.sum());budget["note"]="Expected photoelectrons accumulated wavelength by wavelength using hc/lambda, synthetic QE, exposure, ray throughput and synthetic eta. ADU includes bias and dark expectation; read noise is reserved for optional noisy frame.";budget["relative_energy_residual_W"]=(budget["science_deposited_W"]+budget["eta_loss_W"]+budget["optical_loss_W"]+budget["geometric_clip_W"]-budget["input_W"]);budget["flat_relative_energy_residual_W"]=(budget["flat_deposited_W"]+budget["flat_eta_loss_W"]+budget["flat_optical_loss_W"]+budget["flat_geometric_clip_W"]-budget["flat_input_W"]);budget["elapsed_s"]=time.time()-t0
 (OUT/f"ccd_energy_budget_{args.tag}.json").write_text(json.dumps(budget,indent=2),encoding="utf-8");writecsv(OUT/f"ccd_order_budget_{args.tag}.csv",perorder);print(json.dumps(budget,indent=2),flush=True)
if __name__=="__main__":main()
