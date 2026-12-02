from pathlib import Path
import numpy as np,json,hashlib,sys
R=Path(__file__).resolve().parent;E=R.parent/"executor";ref=json.loads((R/"independent_scalar_energy_reference_v1.json").read_text());out=[]
for tag in sys.argv[1:]:
 p=E/"raw"/f"ccd_{tag}_simultaneous_frame.npz"; q=E/"raw"/f"ccd_{tag}_five_fiber_contributions.npz"
 a=np.load(p);b=np.load(q);g=a["geometric_W_per_pixel"].astype(float);ee=a["expected_electrons"].astype(float);adu=a["expected_ADU"].astype(float);fg=b["fiber_contribution_W_per_pixel"].astype(float);fe=b["fiber_expected_electrons"].astype(float)
 gw=fg.sum(axis=(1,2));es=fe.sum(axis=(1,2));row=dict(tag=tag,shape=list(g.shape),frame_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),contributions_sha256=hashlib.sha256(q.read_bytes()).hexdigest(),geometric_W_per_fiber=gw.tolist(),electrons_per_fiber=es.tolist(),geometric_relative_error_vs_scalar=(gw/np.array(ref["expected_geometric_W_per_fiber"])-1).tolist(),electron_relative_error_vs_scalar=(es/np.array(ref["expected_electrons_per_fiber"])-1).tolist(),sum_fibers_vs_frame_relative_L1_W=float(np.abs(g-fg.sum(0)).sum()/g.sum()),sum_fibers_vs_frame_relative_L1_e=float(np.abs(ee-fe.sum(0)).sum()/ee.sum()),ADU_max_abs_roundtrip_e=float(np.abs((adu-100)*2-.002-ee).max()),nonzero_geometric_pixels=int(np.count_nonzero(g)),nonzero_electron_pixels=int(np.count_nonzero(ee)),geometric_total_W=float(g.sum()),electron_total=float(ee.sum()),all_finite=bool(np.isfinite(g).all() and np.isfinite(ee).all()))
 row["scalar_pass"]=bool(max(abs(np.array(row["geometric_relative_error_vs_scalar"])))<2e-6 and max(abs(np.array(row["electron_relative_error_vs_scalar"])))<2e-6)
 out.append(row)
if len(sys.argv)>2:
 a=np.load(E/"raw"/f"ccd_{sys.argv[1]}_simultaneous_frame.npz");b=np.load(E/"raw"/f"ccd_{sys.argv[2]}_simultaneous_frame.npz");out.append(dict(comparison=sys.argv[1:3],CCD_geometric_relative_L1=float(np.abs(a["geometric_W_per_pixel"].astype(float)-b["geometric_W_per_pixel"]).sum()/b["geometric_W_per_pixel"].sum()),CCD_electron_relative_L1=float(np.abs(a["expected_electrons"].astype(float)-b["expected_electrons"]).sum()/b["expected_electrons"].sum())))
result=dict(task_id=ref["task_id"],checks=out);(R/("ccd_audit_"+"_".join(sys.argv[1:])+".json")).write_text(json.dumps(result,indent=2),encoding="utf8");print(json.dumps(result,indent=2))
