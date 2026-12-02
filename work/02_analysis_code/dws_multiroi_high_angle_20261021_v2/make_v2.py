"""Create v2 with explicit matched wavefront curvature and beam-walk phase."""
from pathlib import Path
root=Path(__file__).resolve().parents[3]
old=root/'work/02_analysis_code/dws_multiroi_high_angle_20261021_v1/high_angle.py'
new=Path(__file__).with_name('high_angle.py')
s=old.read_text(encoding='utf-8')
s=s.replace("'beam_walk_lever_m':[0.,0.05,0.1]", "'beam_walk_lever_m':[0.,0.05,0.1],\n 'reference_curvature_m':1.0,'measurement_curvature_m':1.0")
s=s.replace("mode=np.exp(-(qx*qx+qy*qy)/wf**2)\n        beat.append(np.sum(mode*em*np.conj(er)))", "Rm=C['measurement_curvature_m'];Rr=C['reference_curvature_m']\n        curvature=np.exp(1j*k*((xr*xr+yr*yr)/(2*Rm)-(x*x+y*y)/(2*Rr)))\n        mode=np.exp(-(qx*qx+qy*qy)/wf**2)\n        beat.append(np.sum(mode*em*np.conj(er)*curvature))")
s=s.replace("'relative_beat_amplitude':(np.abs(hw)/np.abs(h0)).tolist()", "'relative_beat_amplitude':(np.abs(hw)/np.abs(h0)).tolist(),\n                     'curvature_m':[C['measurement_curvature_m'],C['reference_curvature_m']]")
new.write_text(s,encoding='utf-8')
