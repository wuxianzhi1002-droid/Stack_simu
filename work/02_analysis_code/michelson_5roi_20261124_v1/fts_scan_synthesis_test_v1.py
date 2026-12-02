"""Independent direct Fourier-sum and phase-reference controls on short scan."""
import json
from pathlib import Path
import numpy as np
from fts_scan_synthesis_v1 import synthesize,reference_ratio
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1/fts_scan_synthesis_control_01'
if O.exists():raise FileExistsError(O)
n=2001;step=80e-9;s=(np.arange(n)-n//2)*step;slow=np.linspace(s[0],s[-1],9);nf=n//2+1;ix=np.array([103,305]);f=np.fft.rfftfreq(n,step);C=np.zeros((len(slow),nf,2),complex)
for j,x in enumerate(slow):
 C[j,ix[0],:]=(.3+.15j)*(1+.2*x/slow[-1]);C[j,ix[1],:]=(.17-.06j)*(1-.1*x/slow[-1])
dc=np.stack([1+.03*slow/slow[-1],2-.02*slow/slow[-1]],axis=1);opd,D,F,I=synthesize(C,dc,slow,step,n);direct=np.empty_like(F)
for k in range(2):direct[:,k]=2*np.real((.3+.15j)*(1+.2*s/slow[-1])*np.exp(-2j*np.pi*f[ix[0]]*s)+(.17-.06j)*(1-.1*s/slow[-1])*np.exp(-2j*np.pi*f[ix[1]]*s))
err=float(np.max(abs(F-direct)));dcerr=float(np.max(abs(D-np.stack([1+.03*s/slow[-1],2-.02*s/slow[-1]],axis=1))))
C[:]=0;C[:,ix[0],:]=.3+.15j;_,_,ref,_=synthesize(C,dc,slow,step,n);_,_,sample,_=synthesize(C*.37,dc,slow,step,n);ratio,valid=reference_ratio(sample,ref);ratioerr=float(np.max(abs(ratio[ix[0]]-.37)))
O.mkdir(parents=True);report={'scope':'Synthetic two-bin slow envelope versus independently evaluated direct Fourier sum, plus constant 0.37 phase-reference ratio; numerical algorithm only, no optical validation.','max_abs_direct_fringe_error':err,'max_abs_dc_error':dcerr,'reference_ratio_error':ratioerr,'pass':bool(max(err,dcerr,ratioerr)<1e-10)};(O/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));
if not report['pass']:raise ValueError('independent synthesis control failed')
