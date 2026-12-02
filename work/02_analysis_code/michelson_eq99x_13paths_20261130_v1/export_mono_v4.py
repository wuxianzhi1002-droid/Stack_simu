import csv,json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];D=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/corrected_v4';out=[];contrib=[]
for w in [200,400,499,600]:
 z=np.load(D/f"gh5_{w}_polar_fast_gram.npz");C=z["cross"];G=z["gram"];pr=z["Pr"];ps=G.sum(axis=(1,2)).real;total=C.sum(axis=1)
 for i,core in enumerate([0,1,2,4,3]):
  out.append(dict(wavelength_nm=w,roi=i,core=core,sample_power_per_source_W=float(ps[i]),reference_power_per_source_W=float(pr[i]),cross_real=float(total[i].real),cross_imag=float(total[i].imag),fringe_amplitude=float(2*abs(total[i])),visibility=float(2*abs(total[i])/(ps[i]+pr[i]))))
  for j in range(13):contrib.append(dict(wavelength_nm=w,roi=i,core=core,path=j,cross_real=float(C[i,j].real),cross_imag=float(C[i,j].imag),path_alone_power=float(G[i,j,j].real)))
for name,rows in [("monochromatic_13path_v4.csv",out),("monochromatic_path_contributions_v4.csv",contrib)]:
 with (D/name).open("w",newline="",encoding="utf8") as f:
  a=csv.DictWriter(f,fieldnames=rows[0]);a.writeheader();a.writerows(rows)
print("saved",len(out),"total rows and",len(contrib),"path rows")
