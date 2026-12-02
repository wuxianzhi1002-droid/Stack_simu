"""Frozen 13-path coefficient-separated spectral interpolation (NumPy/CuPy)."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
ROOT=Path(__file__).resolve().parents[3];B=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';sys.path.insert(0,str(B/'frozen_snapshot/work/02_analysis_code/multi_roi_gpu_20261010'));sys.path.insert(0,str(B/'code'));from source_bridge import build_equations;from model import center_carrier
class SpectralModel:
 def __init__(self,wavelengths,paths,xp=np,nufft=None):
  self.xp=xp;self.knots=np.asarray(wavelengths,float);assert len(self.knots)>=4 and np.all(np.diff(self.knots)>0);self.eq=build_equations(xp,nufft or object(),xp is not np);self.cfg=json.loads((B/'code/config.json').read_text(encoding='utf8'));self.meta=json.loads((D/f'field_{self.knots[0]:.6f}.json').read_text(encoding='utf8'));u=self.cfg['case'];self.p={'gap_um':u['gap_um'],'theta_deg':.1,**dict(zip(['hsq_nm','pss_nm','soc_nm','tio2_nm'],u['film_nm']))}; nodes=[np.load(x) for x in paths];self.slow=nodes[0]['slow_opd_m'];assert len(self.slow)==33 and all(np.array_equal(x['slow_opd_m'],self.slow) for x in nodes);factor=self.eq.central_factors(xp.asarray(self.knots),self.p);self.geometry={}
  for key in ('gram_a','gram_b','gram_cross_slow','reference_arm_a','reference_arm_b','reference_cross_slow'):
   a=xp.asarray(np.stack([x[key] for x in nodes])); self.geometry[key]=a/(factor[:,None] if key=='gram_a' else factor[:,None,None] if key.startswith('gram_') else 1)
  for x in nodes:x.close()
  self.spline=CubicSpline(self.knots,np.eye(len(self.knots)),axis=0)
 def evaluate(self,wavelengths):
  xp=self.xp;w=np.atleast_1d(np.asarray(wavelengths,float));
  if np.any(w<self.knots[0]) or np.any(w>self.knots[-1]):raise ValueError('spectral extrapolation forbidden')
  weights=xp.asarray(self.spline(w));factor=self.eq.central_factors(xp.asarray(w),self.p);car=center_carrier(xp.asarray(w),self.meta['planes'],xp);phi=4*xp.pi*self.cfg['case']['gap_um']*1000*xp.sqrt(1-xp.sum(car*car,axis=1))/xp.asarray(w);v=xp.exp(1j*xp.arange(13)[None,:]*phi[:,None]);out={}
  for key in self.geometry:
   val=xp.tensordot(weights,self.geometry[key],axes=(1,0))
   if key=='gram_a':out['sample_arm_a']=xp.einsum('ni,nrij,nj->nr',v,val*factor[:,None],v.conj()).real
   elif key in ('gram_b','gram_cross_slow'):
    r=xp.einsum('ni,nsrij,nj->nsr',v,val*factor[:,None,None],v.conj());out['sample_arm_b' if key=='gram_b' else 'sample_cross_slow']=r.real if key=='gram_b' else r
   else:out[key]=val
  return out
