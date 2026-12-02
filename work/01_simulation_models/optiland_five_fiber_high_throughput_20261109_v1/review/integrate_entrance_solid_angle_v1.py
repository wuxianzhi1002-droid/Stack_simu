from pathlib import Path
import json,numpy as np
from numpy.polynomial.legendre import leggauss
R=Path(__file__).resolve().parent;j=json.loads((R/'native_entrance_acceptance_v1.json').read_text());f=j['mirror']['parent_f_mm'];off=j['mirror']['offset_mm'];rad=j['mirror']['clear_local_xy_diameter_mm']/2;focus=np.array([0,0,f]);chief=np.array(j['source']['axis_direction']);du=np.array([1.,0.,0.]);du-=chief*(du@chief);du/=np.linalg.norm(du);dv=np.cross(chief,du);th=np.deg2rad(-15);U=np.cos(th)*du+np.sin(th)*dv;V=-np.sin(th)*du+np.cos(th)*dv
rows=[]
for tag,cnr,cna,nr,na in [('coarse',2,24,12,64),('fine',4,24,24,128),('finer',4,24,48,256)]:
 core=np.array([[.1*np.sqrt((k+.5)/cnr)*np.cos(2*np.pi*i/cna),.1*np.sqrt((k+.5)/cnr)*np.sin(2*np.pi*i/cna)] for k in range(cnr) for i in range(cna)]);t,w=leggauss(nr);t=(t+1)/2;w=w/2;rr=np.repeat(rad*np.sqrt(t),na);aa=np.tile(np.arange(na)*2*np.pi/na,nr);x=off+rr*np.cos(aa);y=rr*np.sin(aa);z=(x*x+y*y)/(4*f);surface=np.column_stack([x,y,z]);normal_unnorm=np.column_stack([-x/(2*f),-y/(2*f),np.ones(len(x))]);area_weights=np.repeat(np.pi*rad**2*w/na,na);frac=[];maxna=0
 for center in np.arange(-2,3)*.8:
  values=[]
  for q in core:
   source=focus+(center+q[0])*U+q[1]*V;delta=surface-source;dist=np.linalg.norm(delta,axis=1);direction=delta/dist[:,None];cost=direction@chief;na2=1-cost*cost;maxna=max(maxna,float(np.sqrt(na2.max())));integrand=cost*np.abs(np.sum(direction*normal_unnorm,axis=1))/(dist*dist);values.append(float(np.sum(area_weights*integrand*(na2<=.22**2))/(np.pi*.22**2)))
  frac.append(float(np.mean(values)))
 rows.append(dict(grid=tag,core_nodes_per_fiber=len(core),mirror_surface_nodes=nr*na,accepted_fraction_per_fiber=frac,min_fiber_fraction=min(frac),max_source_ray_NA_to_any_quadrature_point=maxna))
out=dict(task_id=j['task_id'],scope='Independent projected-solid-angle integral over actual native OAP clear aperture, uniform source radiance. All sampled aperture points fall inside full NA.22 source cone. This is entrance acceptance only.',formula='eta = integral[cos(theta_source) * abs(direction dot unnormalized_surface_normal) / distance^2 dxdy] / (pi * NA_source^2)',rows=rows,last_two_absolute_difference_per_fiber=(np.array(rows[-1]['accepted_fraction_per_fiber'])-rows[-2]['accepted_fraction_per_fiber']).tolist(),native_source_uniform_angle_quadrature_reference=j['rows'],limits='Native angle-disk sample levels differ by up to5.56 percentage points; their 83.33/86.5-88.9% must not be labeled converged. Surface integral is a separate quadrature in the same physical geometry. No instrument resolution or full-path throughput.')
(R/'entrance_solid_angle_quadrature_v1.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in out.items() if k!='native_source_uniform_angle_quadrature_reference'},indent=2))
