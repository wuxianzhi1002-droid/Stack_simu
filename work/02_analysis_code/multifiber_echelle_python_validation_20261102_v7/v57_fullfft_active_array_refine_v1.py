from __future__ import annotations
import json,hashlib,importlib.util,sys,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
spec=importlib.util.spec_from_file_location("fft_core",HERE/"v57_pupil_fft_fullwindow.py");fft=importlib.util.module_from_spec(spec);spec.loader.exec_module(fft);w=fft.w
TABLE=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json"
F=int(sys.argv[1]) if len(sys.argv)>1 else 5;LAM=float(sys.argv[2]) if len(sys.argv)>2 else 365.5;M=int(sys.argv[3]) if len(sys.argv)>3 else 60;NR=int(sys.argv[4]) if len(sys.argv)>4 else 32;NPHI=int(sys.argv[5]) if len(sys.argv)>5 else 64;NFFT=int(sys.argv[6]) if len(sys.argv)>6 else 2048;NODE=int(sys.argv[7]) if len(sys.argv)>7 else 0
fft.LAM=LAM;fft.ORDER=M;fft.FIBER=F;fft.NR=NR;fft.NPHI=NPHI;fft.NFFT=NFFT
D=json.loads(TABLE.read_text(encoding="utf-8"));nodes=[x for x in D["nodes"] if int(x["fiber"])==F and (NODE==0 or int(x["node"])==NODE)];det=w.SURF["Fixed_8192_detector"];half=float(w.DET_HALF);pitch=0.009;grid_step=float(fft.GRID_DX);outdir=RES/"fullfft_active_array_refine_v1"/f"f{F}_{LAM:g}_m{M}_n{NODE or 'all'}_fft{NFFT}_p{NR}x{NPHI}";outdir.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def calc(src):
 origin=np.array([src["field_x_mm"],src["field_y_mm"],0.]);chief=w.chief_detector(origin,LAM/1000.,M)
 if chief.get("status")!="ok":return {"node":src["node"],"status":"chief_fail"}
 q0=det["P"]+np.r_[chief["xy"],0.]@det["R"].T;tr=w.trace_path(origin,[0,0,1],LAM/1000.,M)
 if tr.get("status")!="ok":return {"node":src["node"],"status":"trace_fail","at":tr.get("at")}
 p0=tr["hits"][-1]["p"];d0=tr["direction"];z=float(np.dot(q0-p0,d0));ex=det["R"][:,0]-np.dot(det["R"][:,0],d0)*d0;ex/=np.linalg.norm(ex);ey=np.cross(d0,ex)
 pupil=w.pupil_data(origin,LAM,M,NR,NPHI);Ffield,I,axis,step,total,field=fft.pupil_fft(pupil,p0,q0,d0,ex,ey,z,False)
 # Map every FFT intensity sample, not a local pixel patch, along d0 to the complete active detector square.
 uu,vv=np.meshgrid(axis,axis);den=float(np.dot(det["R"][:,2],d0));base=q0-det["P"];plane=uu[...,None]*ex+vv[...,None]*ey
 t=-(base@det["R"][:,2]+np.einsum("ijk,k->ij",plane,det["R"][:,2]))/den
 hit=base+plane+t[...,None]*d0
 loc=hit@det["R"];inside=(np.abs(loc[...,0])<half)&(np.abs(loc[...,1])<half)
 weights=I*(step**2);allp=float(weights.sum());got=float(weights[inside].sum());boundary=(np.abs(np.abs(loc[...,0])-half)<=abs(step)/max(abs(den),1e-12))|(np.abs(np.abs(loc[...,1])-half)<=abs(step)/max(abs(den),1e-12));bound=float(weights[boundary].sum())
 # exact chief index under the detector-local origin convention
 pix=np.floor((chief["xy"]+half)/pitch).astype(int)
 return {"node":int(src["node"]),"area_weight":float(src["area_weight"]),"chief_xy_mm":np.asarray(chief["xy"]).tolist(),"center_pixel_index_xy":pix.tolist(),"inside_array_chief":bool(np.all((pix>=0)&(pix<8192))),"fft_total_parseval":allp,"pupil_parseval_total":float(total),"full_active_array_capture_power":got,"full_active_array_capture_fraction_of_fft":got/max(allp,1e-300),"fft_fraction_in_boundary_uncertainty_strip":bound/max(allp,1e-300),"fft_grid_pitch_mm":float(step),"fft_grid_extent_mm":float(NFFT*step),"detector_cosine":abs(den),"fft_weighted_mask_samples":int(inside.sum()),"status":"ok"}
start=time.time();rows=[]
for src in nodes:
 rows.append(calc(src));(outdir/"partial_checkpoint.json").write_text(json.dumps({"completed_nodes":len(rows),"results":rows},indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
good=[r for r in rows if r["status"]=="ok"];denom=sum(float(x["area_weight"])*float(x["pupil_parseval_total"]) for x in good);capt=sum(float(x["area_weight"])*float(x["full_active_array_capture_power"]) for x in good)
source={"runner_sha256":sha(Path(__file__)),"v57_zmx_sha256":"DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB","v53_surface_table_sha256":"66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5","v60_source_table_sha256":sha(TABLE),"wavefront_code_sha256":sha(HERE/"wavefront_huygens_pilot.py"),"fft_code_sha256":sha(HERE/"v57_pupil_fft_fullwindow.py")}
out={"identity":"v57 whole sampled FFT-plane integration clipped by active detector square; single node or selected fiber nodes","fiber":F,"wavelength_nm":LAM,"order":M,"source_nodes":len(nodes),"requested_fft_n":NFFT,"requested_node":NODE,"successful_nodes":len(good),"source_area_weights":"original v60 1/37 weights; no renormalization after clipping","detector_active_square_half_width_mm":half,"detector_active_square_full_width_mm":2*half,"detector_pixels":8192,"pixel_pitch_mm":pitch,"fft_sampling":{"n":NFFT,"grid_pitch_mm":good[0]["fft_grid_pitch_mm"],"grid_extent_mm":float(NFFT*good[0]["fft_grid_pitch_mm"])},"integration":"sum full sampled FFT intensity over FFT plane cells whose ray projection to detector lies inside local x,y bounds [-36.864,+36.864]mm; report boundary-strip mass as discretization sensitivity; no local 101-pixel window restriction","per_source_results":rows,"finite_core_weighted_parseval_power":denom,"finite_core_full_array_capture_power":capt,"finite_core_full_array_capture_fraction":capt/max(denom,1e-300),"weighted_boundary_strip_fraction_of_parseval":sum(float(x["area_weight"])*float(x.get("fft_fraction_in_boundary_uncertainty_strip",0))*float(x.get("fft_total_parseval",0)) for x in good)/max(denom,1e-300),"elapsed_wall_s":time.time()-start,"input_sha256":source,"status":"sampled FFT plane intersected with active detector; plane extent is finite and convergence/remote wings must be checked; no grating efficiencies, detector QE, cross-order extraction/crosstalk, NA/angular convergence or fullband qualification"}
outp=outdir/"result.json";outp.write_text(json.dumps(out,indent=2,ensure_ascii=False)+"\n",encoding="utf-8");print(json.dumps({"output":str(outp),"sha256":sha(outp),"successful_nodes":len(good),"capture_fraction":out["finite_core_full_array_capture_fraction"],"boundary_fraction":out["weighted_boundary_strip_fraction_of_parseval"],"elapsed_wall_s":out["elapsed_wall_s"]},ensure_ascii=False),flush=True)
