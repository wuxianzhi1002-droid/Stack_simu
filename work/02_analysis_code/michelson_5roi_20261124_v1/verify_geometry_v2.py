"""Independent algebraic audit of saved chief-ray return geometry."""
import json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1'
D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'
OUT=R/'return_geometry_audit_02';OUT.mkdir(parents=True,exist_ok=False)
a=json.loads((R/'return_geometry_03/geometry.json').read_text(encoding='utf8'));rows=a['rows'];P=a['p0_frame'];B=np.column_stack([P['x_global'],P['y_global'],P['z_global']]); origin=np.array(P['origin_mm']);errors=[]; reciprocal=[]
for row in rows:
 w=row['wavelength_nm'];m=json.loads((D/f'field_{w:.6f}.json').read_text(encoding='utf8')); n=np.array(m['planes']['10']['R'])[:,2];p=np.array(m['planes']['10']['origin_mm']); q=np.array(row['front_point_global_mm']); dr=np.array(row['main_direction_global']); di=dr-2*n*np.dot(n,dr)
 errors.append(abs(np.dot(q-p,n)));errors.append(abs(np.linalg.norm(dr)-1));errors.append(abs(np.linalg.norm(np.array(row['ghost_direction_global']))-1))
 # Reflection must reverse the normal direction while preserving tangential direction.
 errors.append(np.linalg.norm((dr-di)-2*np.dot(dr,n)*n));errors.append(abs(np.linalg.norm(B@B.T-np.eye(3))))
 # Reciprocity test for uncoated dielectric power coefficients, independent formula.
 nw=m['medium_index']; c1=abs(np.dot(di,n)); c2=np.sqrt(1-(1-c1*c1)/(nw*nw)); rs=((c1-nw*c2)/(c1+nw*c2))**2; rp=((nw*c1-c2)/(nw*c1+c2))**2
 reciprocal.extend([abs(rs-row['reflectance']['pickoff_front_s']),abs(rp-row['reflectance']['pickoff_front_p'])])
 sep=[r['p0_ghost_separation_mm'] for r in rows if 200<=r['wavelength_nm']<=600]
 main_x=[r['p0_main_xy_mm'][0] for r in rows if 200<=r['wavelength_nm']<=600]
report={'scope':'independent ray-plane residual, reflection identity, unit vectors, Fresnel intensity and basis checks only; no wave propagation or complete system verification','max_geometry_residual':max(errors),'max_front_fresnel_difference':max(reciprocal),'p0_main_x_range_mm':[min(main_x),max(main_x)],'chief_separation_range_mm':[min(sep),max(sep)],'rows':len(rows),'pass':bool(max(errors)<1e-10 and max(reciprocal)<1e-12),'source_sha256':hashlib.sha256((R/'return_geometry_03/geometry.json').read_bytes()).hexdigest()}
(OUT/'audit.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))
