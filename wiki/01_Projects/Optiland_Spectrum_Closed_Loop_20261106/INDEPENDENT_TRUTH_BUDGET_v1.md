# 独立输入谱与理想探测器预算

从仓库根目录使用既有项目Python环境执行以下代码块。仅读取冻结级次表；无随机数、不写执行端目录。独立解析输入和光子/电子单位基准，不代表原生光学仿真已通过。

```python
from pathlib import Path
import csv,json,math,hashlib
import numpy as np
from scipy.integrate import quad
repo=Path.cwd();old=repo/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv'
intervals={int(r['order']):(float(r['lambda_min_nm']),float(r['lambda_max_nm'])) for r in csv.DictReader(old.open(encoding='utf-8-sig'))}
base=[205.123,222.456,253.652,279.731,313.157,334.149,365.017,404.657,435.833,486.137,546.079,577.013,588.389,599.271]
lines=[{'center_nm':x,'power_W':(2+j%4)*1e-12,'kind':'isolated'} for j,x in enumerate(base)]
lines += [{'center_nm':x,'power_W':3e-12,'kind':'doublet'} for x in [588.60,588.64,589.10,589.20]]
lines += [{'center_nm':intervals[m][0],'power_W':3e-12,'kind':'FSR_boundary','boundary_orders':[m,m+1]} for m in [44,80,130]]
sigma=.006/(2*math.sqrt(2*math.log(2)));h=6.62607015e-34;c=299792458.;t=.1;qe=.8
cont=lambda x:1e-12*(1+.25*np.sin(2*np.pi*(x-200)/160)+.15*(x-400)/200)
eta=lambda x:.25*(1+.20*np.cos(2*np.pi*(x-200)/400))
Phi=lambda x:.5*(1+math.erf(x/math.sqrt(2)))
def integrate(mult):
 continuum=quad(lambda x:float(cont(x)*mult(x)),200,600,epsabs=1e-25,epsrel=1e-12,limit=100)[0]
 line_terms=[]
 for line in lines:
  mu=line['center_nm'];P=line['power_W'];zlo=max(-12.,(200-mu)/sigma);zhi=min(12.,(600-mu)/sigma)
  v=quad(lambda z:float(math.exp(-z*z/2)/math.sqrt(2*math.pi)*mult(mu+sigma*z)),zlo,zhi,epsabs=1e-13,epsrel=1e-12,limit=100)[0]*P
  line_terms.append(v)
 return continuum+sum(line_terms),continuum,line_terms
input_W,continuum_W,line_W=integrate(lambda x:1.)
optical_W,_,_=integrate(eta)
photons_per_s,_,_=integrate(lambda x:eta(x)*(x*1e-9)/(h*c))
net_electrons=t*qe*photons_per_s
Npix=2048**2;dark_per_pixel=.02*t
# Routing consumes each interior point once, even the exact FSR join. A boundary Gaussian has half of its power on either side.
assignment=[]
for lam in [200.,600.]+[line['center_nm'] for line in lines]:
 orders=[m for m,(lo,hi) in intervals.items() if lo<=lam and (lam<hi or (m==44 and lam<=600. and hi==600.))]
 assert len(orders)==1,(lam,orders);assignment.append({'lambda_nm':lam,'allocated_order':orders[0]})
report={'status':'INDEPENDENT_PRESCRIBED_INPUT_AND_IDEAL_DETECTOR_BUDGET','truth_line_count':len(lines),'line_sigma_nm':sigma,'input_continuum_power_W':continuum_W,'input_line_power_W':sum(line_W),'input_total_power_W':input_W,'power_after_assumed_optical_throughput_W_before_geometric_loss':optical_W,'optical_loss_W':input_W-optical_W,'photons_per_s_at_CCD_before_geometric_loss':photons_per_s,'expected_total_photoelectrons_before_geometric_loss':net_electrons,'dark_electrons_total':Npix*dark_per_pixel,'photoelectron_ADU_total_excluding_bias_dark':net_electrons/2,'bias_ADU_total':Npix*100.,'settings':{'exposure_s':t,'QE':qe,'gain_e_per_ADU':2.,'dark_e_per_pixel_s':.02,'read_noise_e':3.,'seed':20261106},'line_truth':lines,'unique_FSR_assignment_checks':assignment,'scope':'Numerical assumption benchmark computed independently from prescribed analytic spectra, not native optical execution or measured efficiency. Subtract actual native geometric clipping before comparing with simulated CCD deposition.'}
print(json.dumps(report,ensure_ascii=False,indent=2))

```

## 实际执行输出

```json
{
  "status": "INDEPENDENT_PRESCRIBED_INPUT_AND_IDEAL_DETECTOR_BUDGET",
  "truth_line_count": 21,
  "line_sigma_nm": 0.0025479654008640574,
  "input_continuum_power_W": 4.1273239544735163e-10,
  "input_line_power_W": 6.800000000000001e-11,
  "input_total_power_W": 4.807323954473517e-10,
  "power_after_assumed_optical_throughput_W_before_geometric_loss": 1.2220390066800116e-10,
  "optical_loss_W": 3.585284947793505e-10,
  "photons_per_s_at_CCD_before_geometric_loss": 255254951.67342186,
  "expected_total_photoelectrons_before_geometric_loss": 20420396.133873753,
  "dark_electrons_total": 8388.608,
  "photoelectron_ADU_total_excluding_bias_dark": 10210198.066936877,
  "bias_ADU_total": 419430400.0,
  "settings": {
    "exposure_s": 0.1,
    "QE": 0.8,
    "gain_e_per_ADU": 2.0,
    "dark_e_per_pixel_s": 0.02,
    "read_noise_e": 3.0,
    "seed": 20261106
  },
  "line_truth": [
    {
      "center_nm": 205.123,
      "power_W": 2e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 222.456,
      "power_W": 3e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 253.652,
      "power_W": 4e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 279.731,
      "power_W": 5e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 313.157,
      "power_W": 2e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 334.149,
      "power_W": 3e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 365.017,
      "power_W": 4e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 404.657,
      "power_W": 5e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 435.833,
      "power_W": 2e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 486.137,
      "power_W": 3e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 546.079,
      "power_W": 4e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 577.013,
      "power_W": 5e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 588.389,
      "power_W": 2e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 599.271,
      "power_W": 3e-12,
      "kind": "isolated"
    },
    {
      "center_nm": 588.6,
      "power_W": 3e-12,
      "kind": "doublet"
    },
    {
      "center_nm": 588.64,
      "power_W": 3e-12,
      "kind": "doublet"
    },
    {
      "center_nm": 589.1,
      "power_W": 3e-12,
      "kind": "doublet"
    },
    {
      "center_nm": 589.2,
      "power_W": 3e-12,
      "kind": "doublet"
    },
    {
      "center_nm": 588.2417337702772,
      "power_W": 3e-12,
      "kind": "FSR_boundary",
      "boundary_orders": [
        44,
        45
      ]
    },
    {
      "center_nm": 325.1771074879172,
      "power_W": 3e-12,
      "kind": "FSR_boundary",
      "boundary_orders": [
        80,
        81
      ]
    },
    {
      "center_nm": 200.5881774159183,
      "power_W": 3e-12,
      "kind": "FSR_boundary",
      "boundary_orders": [
        130,
        131
      ]
    }
  ],
  "unique_FSR_assignment_checks": [
    {
      "lambda_nm": 200.0,
      "allocated_order": 131
    },
    {
      "lambda_nm": 600.0,
      "allocated_order": 44
    },
    {
      "lambda_nm": 205.123,
      "allocated_order": 128
    },
    {
      "lambda_nm": 222.456,
      "allocated_order": 118
    },
    {
      "lambda_nm": 253.652,
      "allocated_order": 103
    },
    {
      "lambda_nm": 279.731,
      "allocated_order": 94
    },
    {
      "lambda_nm": 313.157,
      "allocated_order": 84
    },
    {
      "lambda_nm": 334.149,
      "allocated_order": 78
    },
    {
      "lambda_nm": 365.017,
      "allocated_order": 72
    },
    {
      "lambda_nm": 404.657,
      "allocated_order": 65
    },
    {
      "lambda_nm": 435.833,
      "allocated_order": 60
    },
    {
      "lambda_nm": 486.137,
      "allocated_order": 54
    },
    {
      "lambda_nm": 546.079,
      "allocated_order": 48
    },
    {
      "lambda_nm": 577.013,
      "allocated_order": 45
    },
    {
      "lambda_nm": 588.389,
      "allocated_order": 44
    },
    {
      "lambda_nm": 599.271,
      "allocated_order": 44
    },
    {
      "lambda_nm": 588.6,
      "allocated_order": 44
    },
    {
      "lambda_nm": 588.64,
      "allocated_order": 44
    },
    {
      "lambda_nm": 589.1,
      "allocated_order": 44
    },
    {
      "lambda_nm": 589.2,
      "allocated_order": 44
    },
    {
      "lambda_nm": 588.2417337702772,
      "allocated_order": 44
    },
    {
      "lambda_nm": 325.1771074879172,
      "allocated_order": 80
    },
    {
      "lambda_nm": 200.5881774159183,
      "allocated_order": 130
    }
  ],
  "scope": "Numerical assumption benchmark computed independently from prescribed analytic spectra, not native optical execution or measured efficiency. Subtract actual native geometric clipping before comparing with simulated CCD deposition."
}
```
