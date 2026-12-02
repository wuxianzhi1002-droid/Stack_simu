from __future__ import annotations
import importlib.util, json, hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location("wave",HERE/"wavefront_huygens_pilot.py"); w=importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
spec2=importlib.util.spec_from_file_location("fft",HERE/"v57_pupil_fft_fullwindow.py"); fft=importlib.util.module_from_spec(spec2); spec2.loader.exec_module(fft)
RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
TABLE=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json"
LAM=365.5; ORDER=61; FIBER=5; NODE=21; NPHI=64; SUB=.5; PATCH=101
D=json.loads(TABLE.read_text(encoding="utf-8")); src=next(x for x in D["nodes"] if int(x["fiber"])==FIBER and int(x["node"])==NODE)
origin=np.array([src["field_x_mm"],src["field_y_mm"],0.]); det=w.SURF["Fixed_8192_detector"]
center=w.chief_detector(origin,LAM/1000,ORDER); q0=det["P"]+np.r_[center["xy"],0.]@det["R"].T
tr=w.trace_path(origin,[0,0,1],LAM/1000,ORDER); p0=tr["hits"][-1]["p"]; d0=tr["direction"]; z=float(np.dot(q0-p0,d0)); ex=det["R"][:,0]-np.dot(det["R"][:,0],d0)*d0; ex/=np.linalg.norm(ex); ey=np.cross(d0,ex)
lo=w.chief_detector(origin,(LAM-.005)/1000,ORDER)["xy"]*1000; hi=w.chief_detector(origin,(LAM+.005)/1000,ORDER)["xy"]*1000; disp=(hi-lo)/.01; dhat=disp/np.linalg.norm(disp)
fft.LAM=LAM; fft.ORDER=ORDER; fft.FIBER=FIBER; fft.PIX=9.; fft.NR=32; fft.NPHI=NPHI
results=[]
for nr in [32,48,64,96,128]:
 w._nr=nr
 pupil=w.pupil_data(origin,LAM,ORDER,nr,NPHI); F,I,axis,step,total,field=fft.pupil_fft(pupil,p0,q0,d0,ex,ey,z,False)
 pix,pm,qpts,cosdet=fft.window_map(I,axis,det,center["xy"],q0,ex,ey,d0,dhat,PATCH,SUB)
 ix0=int(np.floor((center["xy"][0]*1000+36.864e3)/9.)); iy0=int(np.floor((center["xy"][1]*1000+36.864e3)/9.)); offs=np.arange(-(PATCH//2),PATCH//2+1); px=-36.864e3+(ix0+offs+.5)*9.; py=-36.864e3+(iy0+offs+.5)*9.; PX,PY=np.meshgrid(px,py); ss=(PX-center["xy"][0]*1000)*dhat[0]+(PY-center["xy"][1]*1000)*dhat[1]; bins=np.floor((ss+4.5)/9.).astype(int); ids=np.arange(bins.min(),bins.max()+1); prof=np.array([pix[bins==i].sum() for i in ids]); peak=int(np.argmax(prof)); half=prof[peak]/2
 def fw():
  L=next((i for i in range(peak-1,-1,-1) if prof[i]<half<=prof[i+1]),None); R=next((i for i in range(peak,len(prof)-1) if prof[i]>=half>prof[i+1]),None)
  if L is None or R is None:return None
  xl=ids[L]*9+(half-prof[L])*(9)/(prof[L+1]-prof[L]); xr=ids[R]*9+(half-prof[R])*(9)/(prof[R+1]-prof[R]);return (xr-xl)/np.linalg.norm(disp)
 results.append({"nr":nr,"nphi":NPHI,"ray_count":len(pupil["points"]),"accepted_fraction":pupil["accepted_fraction"],"pupil_area_mm2":float(pupil["area"].sum()),"parseval_power":total,"window_capture_fraction":float(pix.sum()/total),"fwhm_nm":fw(),"profile":prof.tolist()}); print(json.dumps({k:v for k,v in results[-1].items() if k!="profile"}),flush=True)
OUT=RES/"pupil_convergence_m61_f5_365p5"; OUT.mkdir(parents=True,exist_ok=True)
script_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(); out={"identity":"single source node radial pupil convergence; no full-core claim","fiber":FIBER,"node":NODE,"wavelength_nm":LAM,"order":ORDER,"NPHI":NPHI,"pixel_substep_um":SUB,"patch_px":PATCH,"results":results,"runner_sha256":script_sha,"v60_source_table_sha256":hashlib.sha256(TABLE.read_bytes()).hexdigest().upper()}
p=OUT/"result.json"; p.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8"); print("RESULT",p,hashlib.sha256(p.read_bytes()).hexdigest().upper())
