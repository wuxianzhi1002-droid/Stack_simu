from pathlib import Path
import numpy as np,json
R=Path(__file__).resolve().parent;E=R.parent/'executor';b=json.loads((R.parent/'dispatch/frozen_baseline_v1.json').read_text());S=b['source_power']['S0_per_full_fiber_W_per_nm'];acc=b['source_power']['entrance_acceptance_factor_estimate'];k=2*np.pi/400;C=6.62607015e-34*2.99792458e8;G=np.zeros(5);Syn=np.zeros(5);Elec=np.zeros(5);rows=[]
def e0(l):return .25*(l+.2*np.sin(k*(l-200))/k)
def e1(l):return .25*(l*l/2+.2*(l*np.sin(k*(l-200))/k+np.cos(k*(l-200))/k**2))
for m in range(44,132):
 z=np.load(E/'raw'/f'native_kernel_m{m:03d}_v2.npz');wl=z['wavelength_nm'];w=z['weight_by_surface'][:,:,-1].astype(float);v=(w>0)&z['ccd_inside']&~z['preccd_obstruction']&~z['return_prism'];fid=z['fiber_id'];ng=np.zeros(5)
 for j in range(16):
  good=v[j]&v[j+1];assert np.max(abs(w[j,good]-w[j+1,good]),initial=0)<1e-12
  weights=np.array([w[j,good&(fid==f)].sum() for f in range(1,6)]);span=wl[j+1]-wl[j];ng+=weights*span;G+=weights*span;Syn+=weights*(e0(wl[j+1])-e0(wl[j]));Elec+=weights*(e1(wl[j+1])-e1(wl[j]))
 rows.append(dict(order=m,accepted_equivalent_bandwidth_nm_each_fiber=ng.tolist()))
output=dict(task_id=b['task_id'],model='Independent scalar integral of actual renderer-v2 conservative both-endpoint valid masks, using true conditional native weights; no image deposition and no new native rays',full_source_W_per_fiber=S*400,entrance_accepted_unvignetted_W_per_fiber=S*acc*400,conditional_geometric_band_integral_nm=G.tolist(),expected_geometric_W_per_fiber=(G*S*acc).tolist(),expected_synthetic_throughput_weighted_W_per_fiber=(Syn*S*acc).tolist(),expected_electrons_per_fiber=(Elec*S*acc*.8*.1*1e-9/C).tolist(),expected_geometric_total_W=float((G*S*acc).sum()),expected_electron_total=float((Elec*S*acc*.8*.1*1e-9/C).sum()),scope='Applies to v2 linear-UV interpolation and conservative endpoint masks. A change of interpolation/state policy requires a new reference. Sum includes lost source/pupil samples without survivor renormalization.',rows=rows);(R/'independent_scalar_energy_reference_v1.json').write_text(json.dumps(output,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in output.items() if k!='rows'},indent=2))
