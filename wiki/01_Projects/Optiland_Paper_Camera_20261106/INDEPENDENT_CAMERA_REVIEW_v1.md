# Independent camera review v1

Reads actual native raw arrays and independently reconstructs source fields, grating/Snell/conic/reflection and CCD hits. Uses the project NumPy/SciPy environment; no random numbers. No target-file writes. Extract the Python block and run from repository root. This version audits the saved baseline raw_native_face_traces_v2.npz and preserves that version binding.

```python
from pathlib import Path
import json,csv,hashlib,math
import numpy as np
from scipy.spatial import ConvexHull
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_paper_camera_20261106_v1'
old=repo/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1'
paper=repo/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1'
g=json.loads((folder/'optical_geometry.json').read_text(encoding='utf-8'));cam=g['camera'];D=g['detector']
f=float(cam['f_parent_mm']);R=float(cam['radius_mm']);assert abs(R+2*f)<1e-10 and cam['conic']==-1.
assert abs(R+597.9513383087916)<1e-9
Q=np.column_stack([cam['ex'],cam['ey'],cam['axis']]);V=np.asarray(cam['vertex_design_mm']);assert np.max(np.abs(Q.T@Q-np.eye(3)))<1e-12 and np.linalg.det(Q)>.999999
C=np.asarray(D['center_design_mm']);N=np.asarray(D['normal_design']);mx=np.asarray(D['main_axis_design']);cy=np.asarray(D['cross_axis_design']);pitch=D['pixel_um']/1000.
oldgeom=json.loads((old/'optical_geometry.json').read_text(encoding='utf-8'));faces=oldgeom['prism']['faces']
params=json.loads((paper/'results_v3/system_parameters_v3.json').read_text(encoding='utf-8'))
mat=json.loads((paper/'material_caf2_2014.json').read_text(encoding='utf-8'))
raw=folder/'raw_native_face_traces_v2.npz';z=np.load(raw)
P=z['positions_optiland_global'];S=z['directions_optiland_global'];I=z['intensity'];H=z['optiland_to_design_rotation'];metadata=z['order_wavelength_metadata'];fields=z['field_points_du_dv_mm'];pupil=z['pupil_points_xy_mm']
assert np.max(np.abs(H-np.asarray(oldgeom['frame_mapping_optiland_to_design'])))<1e-12
assert P.shape==S.shape and P.shape[2:]==(6,3)
assert len(metadata)==1496 and len(fields)==5 and len(pupil)==25
assert np.all(I>0) and np.isfinite(P).all() and np.isfinite(S).all()
unit=lambda a:a/np.linalg.norm(a,axis=-1,keepdims=True)
dot=lambda a,b:np.sum(a*b,axis=-1)
errs={}
def err(k,a):errs[k]=float(np.max(np.abs(a)))
err('unit_directions',np.linalg.norm(S,axis=-1)-1)
si=np.asarray(params['collimated_incident_direction']);ai=unit(np.array([-math.cos(math.radians(46)),0,math.sin(math.radians(46))]));ci=unit(np.cross(si,ai));theta=math.radians(-15)
u=fields[:,0]*math.cos(theta)-fields[:,1]*math.sin(theta);v=fields[:,0]*math.sin(theta)+fields[:,1]*math.cos(theta)
source=unit(si[None,:]+u[:,None]/300*ai+v[:,None]/300*ci);expected=np.repeat(source@H,len(pupil),axis=0)
err('source_fields_once_rotated',S[:,:,0,:]-expected)
err('stored_source_fields',z['source_lmn_local_native']-expected)
initial=np.tile(np.column_stack([pupil,np.full(len(pupil),-20.)]),(len(fields),1))
err('source_plane_mm',P[:,:,0,:]-initial)
PD=P@H.T;SD=S@H.T
length=-PD[:,:,0,2]/SD[:,:,0,2];assert length.min()>0
err('grating_intersection_mm',PD[:,:,1,:]-(PD[:,:,0,:]+length[:,:,None]*SD[:,:,0,:]))
wg=SD[:,:,0,:].copy();wg[:,:,2]=0.;wg[:,:,0]+=metadata[:,0,None]*metadata[:,2,None]/(1e6/54.49)
wg[:,:,2]=np.sqrt(1-np.sum(wg[:,:,:2]**2,axis=-1));err('grating_direction',SD[:,:,1,:]-wg)
w2=(metadata[:,2]/1000.)**2;ns=np.sqrt(1+sum(a*w2/(w2-b) for a,b in zip(mat['A'],mat['B_um2'])))
for k in [2,3]:
 face=faces[k-2];normal=np.asarray(face['normal_design']);center=np.asarray(face['center_design_mm']);pin=PD[:,:,k-1,:];din=SD[:,:,k-1,:]
 t=dot(center-pin,normal)/dot(din,normal);assert t.min()>0
 err(f'face{k-1}_intersection_mm',PD[:,:,k,:]-(pin+t[:,:,None]*din))
 ratio=1/ns if k==2 else ns
 tangent=(din-dot(din,normal)[:,:,None]*normal)*ratio[:,None,None]
 expected=tangent+np.sqrt(1-dot(tangent,tangent))[:,:,None]*normal
 err(f'face{k-1}_direction',SD[:,:,k,:]-expected)
pl=(PD[:,:,3,:]-V)@Q;dl=SD[:,:,3,:]@Q
A=dl[:,:,0]**2+dl[:,:,1]**2;B=2*(pl[:,:,0]*dl[:,:,0]+pl[:,:,1]*dl[:,:,1])+4*f*dl[:,:,2];cc=pl[:,:,0]**2+pl[:,:,1]**2+4*f*pl[:,:,2]
disc=B*B-4*A*cc;assert disc.min()>0
qq=-.5*(B+np.sign(B)*np.sqrt(disc));t1=qq/A;t2=cc/qq;t=np.minimum(np.where(t1>0,t1,np.inf),np.where(t2>0,t2,np.inf));assert np.isfinite(t).all()
hit=pl+t[:,:,None]*dl
err('camera_intersection_mm',(PD[:,:,4,:]-V)@Q-hit)
err('camera_surface_equation_mm',hit[:,:,2]+(hit[:,:,0]**2+hit[:,:,1]**2)/(4*f))
n=unit(np.stack([hit[:,:,0]/(2*f),hit[:,:,1]/(2*f),np.ones_like(t)],axis=-1));ref=dl-2*dot(dl,n)[:,:,None]*n
err('camera_reflection',SD[:,:,4,:]@Q-ref)
rad=np.sqrt((hit[:,:,0]-cam['offset_mm'])**2+hit[:,:,1]**2);min_aperture_margin=float(cam['clear_radius_mm']-rad.max());assert min_aperture_margin>0
ll=dot(C-PD[:,:,4,:],N)/dot(SD[:,:,4,:],N);assert ll.min()>0
err('detector_intersection_mm',PD[:,:,5,:]-(PD[:,:,4,:]+ll[:,:,None]*SD[:,:,4,:]))
err('detector_plane_mm',dot(PD[:,:,5,:]-C,N));err('detector_no_optical_power',SD[:,:,5,:]-SD[:,:,4,:])
cloud=np.stack([dot(PD[:,:,5,:]-C,mx),dot(PD[:,:,5,:]-C,cy)],axis=-1)
assert np.max(np.abs(cloud))<13.824
# Check the actual finite CCD before the camera, and both prism faces on the return.
tin=dot(C-PD[:,:,3,:],N)/dot(SD[:,:,3,:],N);tc=dot(PD[:,:,4,:]-PD[:,:,3,:],SD[:,:,3,:]);q=PD[:,:,3,:]+tin[:,:,None]*SD[:,:,3,:]-C
blocked=(tin>0)&(tin<tc)&(np.abs(dot(q,mx))<=13.824)&(np.abs(dot(q,cy))<=13.824);assert not blocked.any()
return_blocks=[]
for face in faces:
 nn=np.asarray(face['normal_design']);center=np.asarray(face['center_design_mm']);tt=dot(center-PD[:,:,4,:],nn)/dot(SD[:,:,4,:],nn);hh=PD[:,:,4,:]+tt[:,:,None]*SD[:,:,4,:]-center
 bb=(tt>0)&(tt<ll)&(np.abs(dot(hh,face['local_u_design']))<=25)&(np.abs(dot(hh,face['local_v_design']))<=20);return_blocks.append(int(bb.sum()));assert not bb.any()
assert max(errs.values())<2e-9,errs

def polygon(points):return points[ConvexHull(points).vertices]
def expand_pixel(poly):
    offsets=np.array([[-pitch/2,-pitch/2],[-pitch/2,pitch/2],[pitch/2,-pitch/2],[pitch/2,pitch/2]])
    return polygon((poly[:,None,:]+offsets[None,:,:]).reshape(-1,2))
def polys_for(m,step=1,pixel=False):
    ii=np.where(metadata[:,0]==m)[0];ii=ii[np.argsort(metadata[ii,1])][::step]
    result=[]
    for a,b in zip(ii[:-1],ii[1:]):
        poly=polygon(np.vstack([cloud[a],cloud[b]]))
        result.append(expand_pixel(poly) if pixel else poly)
    return result
def support(polys,x):
    aa=np.vstack(polys);bb=np.vstack([np.roll(a,-1,axis=0) for a in polys]);dx=bb[:,0]-aa[:,0]
    t=np.divide(x[:,None]-aa[None,:,0],dx[None,:],out=np.full((len(x),len(dx)),np.nan),where=np.abs(dx[None,:])>1e-14)
    mask=(t>=-1e-10)&(t<=1+1e-10);yy=aa[None,:,1]+t*(bb-aa)[None,:,1]
    lo=np.min(np.where(mask,yy,np.inf),axis=1);hi=np.max(np.where(mask,yy,-np.inf),axis=1)
    for a,b,d in zip(aa,bb,dx):
        if abs(d)<1e-14:
            at=np.abs(x-a[0])<1e-10;lo[at]=np.minimum(lo[at],min(a[1],b[1]));hi[at]=np.maximum(hi[at],max(a[1],b[1]))
    return lo,hi
def intersect_count(A,B):
    count=0
    for a in A:
        for b in B:
            if np.any(np.maximum(a.min(axis=0),b.min(axis=0))>np.minimum(a.max(axis=0),b.max(axis=0))+1e-12):continue
            edge=np.vstack([np.roll(a,-1,axis=0)-a,np.roll(b,-1,axis=0)-b]);axes=np.column_stack([-edge[:,1],edge[:,0]])
            pa=a@axes.T;pb=b@axes.T
            separated=np.any((pa.max(axis=0)<pb.min(axis=0)-1e-12)|(pb.max(axis=0)<pa.min(axis=0)-1e-12))
            if not separated:count+=1
    return count
def case_gap(m,step,pixel,ngrid=2001):
    A=polys_for(m,step,pixel);B=polys_for(m+1,step,pixel)
    low=max(min(a[:,0].min() for a in A),min(b[:,0].min() for b in B));high=min(max(a[:,0].max() for a in A),max(b[:,0].max() for b in B));assert high>low
    x=np.unique(np.r_[np.linspace(low,high,ngrid),np.vstack(A)[:,0],np.vstack(B)[:,0]])
    x=x[(x>=low)&(x<=high)]
    la,ha=support(A,x);lb,hb=support(B,x);valid=np.isfinite(la)&np.isfinite(lb)
    gaps=np.maximum(la,lb)-np.minimum(ha,hb);j=np.where(valid)[0][np.argmin(gaps[valid])]
    return {'m1':int(m),'m2':int(m+1),'lambda_nodes_per_band':17 if step==1 else 9,'pixel_square_expanded':pixel,'gap_mm':float(gaps[j]),'gap_pixels':float(gaps[j]/pitch),'worst_main_mm':float(x[j]),'represented_polygon_intersections':intersect_count(A,B),'columns_evaluated':int(valid.sum())}
results=[]
for m in range(44,131):
    results.append(case_gap(m,1,False))
    results.append(case_gap(m,1,True))
worst=min([r for r in results if not r['pixel_square_expanded']],key=lambda r:r['gap_mm'])
worst_pixel=min([r for r in results if r['pixel_square_expanded']],key=lambda r:r['gap_mm'])
convergence=[]
for m in sorted({worst['m1'],worst_pixel['m1'],44,45}):
    convergence.extend([case_gap(m,2,False,4001),case_gap(m,1,False,4001),case_gap(m,2,True,4001),case_gap(m,1,True,4001)])
report={'status':'INDEPENDENT_NATIVE_GEOMETRY_AND_LOCAL_SWEEP_REVIEW','raw_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'native_cases':len(metadata),'native_rays':int(np.prod(P.shape[:2])),'source_field_raw_mm':fields.tolist(),'max_residuals':errs,'camera_clear_radius_margin_sampled_mm':min_aperture_margin,'CCD_active_edge_margin_sampled_mm':float(13.824-np.abs(cloud).max()),'incoming_detector_obstructions':int(blocked.sum()),'return_prism_face_intercepts':return_blocks,'minimum_piecewise_geometric_gap':worst,'minimum_piecewise_pixel_response_gap':worst_pixel,'adjacent_pairs':87,'all_local_geometric_supports_disjoint':all(r['represented_polygon_intersections']==0 for r in results if not r['pixel_square_expanded']),'all_pixel_expanded_supports_disjoint':all(r['represented_polygon_intersections']==0 for r in results if r['pixel_square_expanded']),'local_sweep_sampling_comparison':convergence,'pair_results':results,'limits':'Exact convex SAT for represented piecewise-linear sampled support, not a proof of unsampled continuous fields/pupil or diffractive PSF. Pixel-square expansion is a conservative phase-independent geometric response support; no diffraction included.'}
print(json.dumps({k:v for k,v in report.items() if k!='pair_results'},indent=2))

```

## Actual execution output

```json
{
  "status": "INDEPENDENT_NATIVE_GEOMETRY_AND_LOCAL_SWEEP_REVIEW",
  "raw_sha256": "c3f931aa3ddb6718e578dea93e11ec270f574e1b66d93539c2f0cb0df92368fb",
  "native_cases": 1496,
  "native_rays": 187000,
  "source_field_raw_mm": [
    [
      0.0,
      0.0
    ],
    [
      -0.01,
      -0.015
    ],
    [
      -0.01,
      0.015
    ],
    [
      0.01,
      -0.015
    ],
    [
      0.01,
      0.015
    ]
  ],
  "max_residuals": {
    "unit_directions": 1.9984014443252818e-15,
    "source_fields_once_rotated": 0.0,
    "stored_source_fields": 0.0,
    "source_plane_mm": 0.0,
    "grating_intersection_mm": 1.7763568394002505e-14,
    "grating_direction": 1.4432899320127035e-15,
    "face1_intersection_mm": 4.973799150320701e-14,
    "face1_direction": 4.440892098500626e-16,
    "face2_intersection_mm": 4.263256414560601e-14,
    "face2_direction": 1.2212453270876722e-15,
    "camera_intersection_mm": 4.23938661953116e-13,
    "camera_surface_equation_mm": 1.8673951274195133e-13,
    "camera_reflection": 1.3322676295501878e-15,
    "detector_intersection_mm": 1.6342482922482304e-13,
    "detector_plane_mm": 2.9753977059954195e-14,
    "detector_no_optical_power": 4.440892098500626e-16
  },
  "camera_clear_radius_margin_sampled_mm": 2.2918567015378066,
  "CCD_active_edge_margin_sampled_mm": 2.0289134751576565,
  "incoming_detector_obstructions": 0,
  "return_prism_face_intercepts": [
    0,
    0
  ],
  "minimum_piecewise_geometric_gap": {
    "m1": 44,
    "m2": 45,
    "lambda_nodes_per_band": 17,
    "pixel_square_expanded": false,
    "gap_mm": 0.03217421944455978,
    "gap_pixels": 2.3832755144118356,
    "worst_main_mm": 4.296663821584145,
    "represented_polygon_intersections": 0,
    "columns_evaluated": 2550
  },
  "minimum_piecewise_pixel_response_gap": {
    "m1": 44,
    "m2": 45,
    "lambda_nodes_per_band": 17,
    "pixel_square_expanded": true,
    "gap_mm": 0.018553198539240867,
    "gap_pixels": 1.374311002906731,
    "worst_main_mm": 4.3034138215841455,
    "represented_polygon_intersections": 0,
    "columns_evaluated": 2610
  },
  "adjacent_pairs": 87,
  "all_local_geometric_supports_disjoint": true,
  "all_pixel_expanded_supports_disjoint": true,
  "local_sweep_sampling_comparison": [
    {
      "m1": 44,
      "m2": 45,
      "lambda_nodes_per_band": 9,
      "pixel_square_expanded": false,
      "gap_mm": 0.03188650311658847,
      "gap_pixels": 2.361963193821368,
      "worst_main_mm": 3.425950209800623,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 4271
    },
    {
      "m1": 44,
      "m2": 45,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.03217421944455978,
      "gap_pixels": 2.3832755144118356,
      "worst_main_mm": 4.296663821584145,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 4550
    },
    {
      "m1": 44,
      "m2": 45,
      "lambda_nodes_per_band": 9,
      "pixel_square_expanded": true,
      "gap_mm": 0.018330792261377127,
      "gap_pixels": 1.3578364638057132,
      "worst_main_mm": 3.4327002098006227,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 4301
    },
    {
      "m1": 44,
      "m2": 45,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.018553198539240867,
      "gap_pixels": 1.374311002906731,
      "worst_main_mm": 4.3034138215841455,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 4610
    },
    {
      "m1": 45,
      "m2": 46,
      "lambda_nodes_per_band": 9,
      "pixel_square_expanded": false,
      "gap_mm": 0.03275232555084706,
      "gap_pixels": 2.426098188951634,
      "worst_main_mm": 6.769021889145516,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 4270
    },
    {
      "m1": 45,
      "m2": 46,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.03324759039776559,
      "gap_pixels": 2.4627844739085623,
      "worst_main_mm": 6.769021889145516,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 4558
    },
    {
      "m1": 45,
      "m2": 46,
      "lambda_nodes_per_band": 9,
      "pixel_square_expanded": true,
      "gap_mm": 0.01901189159689487,
      "gap_pixels": 1.408288266436657,
      "worst_main_mm": 6.775771889145516,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 4300
    },
    {
      "m1": 45,
      "m2": 46,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.01947779965587415,
      "gap_pixels": 1.4427999745091964,
      "worst_main_mm": 6.775771889145516,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 4620
    }
  ],
  "pair_results": [
    {
      "m1": 44,
      "m2": 45,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.03217421944455978,
      "gap_pixels": 2.3832755144118356,
      "worst_main_mm": 4.296663821584145,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2550
    },
    {
      "m1": 44,
      "m2": 45,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.018553198539240867,
      "gap_pixels": 1.374311002906731,
      "worst_main_mm": 4.3034138215841455,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2610
    },
    {
      "m1": 45,
      "m2": 46,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.03324759039776559,
      "gap_pixels": 2.4627844739085623,
      "worst_main_mm": 6.769021889145516,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2558
    },
    {
      "m1": 45,
      "m2": 46,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.01947779965587415,
      "gap_pixels": 1.4427999745091964,
      "worst_main_mm": 6.775771889145516,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2620
    },
    {
      "m1": 46,
      "m2": 47,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.035696728739962325,
      "gap_pixels": 2.644202128886098,
      "worst_main_mm": 6.619418551427259,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2556
    },
    {
      "m1": 46,
      "m2": 47,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.0219391313463575,
      "gap_pixels": 1.6251208404709259,
      "worst_main_mm": 6.626168551427259,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2618
    },
    {
      "m1": 47,
      "m2": 48,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.03820534684088628,
      "gap_pixels": 2.830025691917502,
      "worst_main_mm": 6.476202199983818,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2558
    },
    {
      "m1": 47,
      "m2": 48,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.024459813615964165,
      "gap_pixels": 1.8118380456269751,
      "worst_main_mm": 6.482952199983818,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2620
    },
    {
      "m1": 48,
      "m2": 49,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.04073284108660857,
      "gap_pixels": 3.0172474878969315,
      "worst_main_mm": 6.338972973645899,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2559
    },
    {
      "m1": 48,
      "m2": 49,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.027001747096987216,
      "gap_pixels": 2.0001294145916457,
      "worst_main_mm": 6.345722973645899,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2621
    },
    {
      "m1": 49,
      "m2": 50,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.04331797506032409,
      "gap_pixels": 3.20873889335734,
      "worst_main_mm": 6.2073637354966875,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2563
    },
    {
      "m1": 49,
      "m2": 50,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.02960116813424918,
      "gap_pixels": 2.1926791210554946,
      "worst_main_mm": 6.214113735496688,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2625
    },
    {
      "m1": 50,
      "m2": 51,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.04595849705371435,
      "gap_pixels": 3.404333115089952,
      "worst_main_mm": 6.081036790392349,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2566
    },
    {
      "m1": 50,
      "m2": 51,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.032255842789910005,
      "gap_pixels": 2.389321688141482,
      "worst_main_mm": 6.087786790392349,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2628
    },
    {
      "m1": 51,
      "m2": 52,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.04865254642989392,
      "gap_pixels": 3.60389232814029,
      "worst_main_mm": 5.959680989954087,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2565
    },
    {
      "m1": 51,
      "m2": 52,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.03496392667910264,
      "gap_pixels": 2.589920494748344,
      "worst_main_mm": 5.9664309899540875,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2627
    },
    {
      "m1": 52,
      "m2": 53,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.051398605204068915,
      "gap_pixels": 3.80730408919029,
      "worst_main_mm": 5.843009172680807,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2568
    },
    {
      "m1": 52,
      "m2": 53,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.03772391668264241,
      "gap_pixels": 2.794364198714253,
      "worst_main_mm": 5.849759172680807,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2630
    },
    {
      "m1": 53,
      "m2": 54,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.054115398014877414,
      "gap_pixels": 4.008548001102031,
      "worst_main_mm": 5.730755894757315,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2569
    },
    {
      "m1": 53,
      "m2": 54,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.04045265713697255,
      "gap_pixels": 2.9964931212572257,
      "worst_main_mm": 5.737505894757315,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2631
    },
    {
      "m1": 54,
      "m2": 55,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.056854149017398825,
      "gap_pixels": 4.211418445733246,
      "worst_main_mm": 5.622675413751675,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2571
    },
    {
      "m1": 54,
      "m2": 55,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.04320254804975576,
      "gap_pixels": 3.200188744426353,
      "worst_main_mm": 5.629425413751675,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2633
    },
    {
      "m1": 55,
      "m2": 56,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.05964626400270667,
      "gap_pixels": 4.418241777978272,
      "worst_main_mm": 5.518539892902524,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2572
    },
    {
      "m1": 55,
      "m2": 56,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.04600575933191209,
      "gap_pixels": 3.4078340245860805,
      "worst_main_mm": 5.525289892902524,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2634
    },
    {
      "m1": 56,
      "m2": 57,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.062491126951808695,
      "gap_pixels": 4.628972366800644,
      "worst_main_mm": 5.418137798338871,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2573
    },
    {
      "m1": 56,
      "m2": 57,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.04886168761330367,
      "gap_pixels": 3.6193842676521237,
      "worst_main_mm": 5.4248877983388715,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2635
    },
    {
      "m1": 57,
      "m2": 58,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.06538832701487607,
      "gap_pixels": 4.843579778879709,
      "worst_main_mm": 5.321272465461535,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2573
    },
    {
      "m1": 57,
      "m2": 58,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.0517699340380382,
      "gap_pixels": 3.8348099287435704,
      "worst_main_mm": 5.328022465461535,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2635
    },
    {
      "m1": 58,
      "m2": 59,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.06833763866348264,
      "gap_pixels": 5.062047308406121,
      "worst_main_mm": 5.227760814011478,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2573
    },
    {
      "m1": 58,
      "m2": 59,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.05473028448166595,
      "gap_pixels": 4.05409514679007,
      "worst_main_mm": 5.234510814011478,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2635
    },
    {
      "m1": 59,
      "m2": 60,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.07133900458894082,
      "gap_pixels": 5.284370710291913,
      "worst_main_mm": 5.1374321941309145,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2575
    },
    {
      "m1": 59,
      "m2": 60,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.05774269250826514,
      "gap_pixels": 4.277236482093714,
      "worst_main_mm": 5.144182194130915,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2637
    },
    {
      "m1": 60,
      "m2": 61,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.07439252095253401,
      "gap_pixels": 5.510557107595112,
      "worst_main_mm": 5.050127348093249,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2576
    },
    {
      "m1": 60,
      "m2": 61,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.06080726467370745,
      "gap_pixels": 4.5042418276820335,
      "worst_main_mm": 5.056877348093249,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2638
    },
    {
      "m1": 61,
      "m2": 62,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.07749842466177981,
      "gap_pixels": 5.7406240490207265,
      "worst_main_mm": 4.965697474391083,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2577
    },
    {
      "m1": 61,
      "m2": 62,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.06392424785018846,
      "gap_pixels": 4.735129470384331,
      "worst_main_mm": 4.972447474391084,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2639
    },
    {
      "m1": 62,
      "m2": 63,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.08065708239154645,
      "gap_pixels": 5.974598695670108,
      "worst_main_mm": 4.884003382595513,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2576
    },
    {
      "m1": 62,
      "m2": 63,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.06709401829119166,
      "gap_pixels": 4.969927280829012,
      "worst_main_mm": 4.890753382595514,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2638
    },
    {
      "m1": 63,
      "m2": 64,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.08386898110954988,
      "gap_pixels": 6.212517119225917,
      "worst_main_mm": 4.804914728874689,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2575
    },
    {
      "m1": 63,
      "m2": 64,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.07031707219700323,
      "gap_pixels": 5.208672014592832,
      "worst_main_mm": 4.811664728874689,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2637
    },
    {
      "m1": 64,
      "m2": 65,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.08713471991693034,
      "gap_pixels": 6.4544236975503955,
      "worst_main_mm": 4.728309323328327,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2576
    },
    {
      "m1": 64,
      "m2": 65,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.0735940175919012,
      "gap_pixels": 5.451408710511201,
      "worst_main_mm": 4.735059323328327,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2638
    },
    {
      "m1": 65,
      "m2": 66,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.0904550030261202,
      "gap_pixels": 6.700370594527422,
      "worst_main_mm": 4.6540725013835775,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2576
    },
    {
      "m1": 65,
      "m2": 66,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.07692556733566391,
      "gap_pixels": 5.698190173012142,
      "worst_main_mm": 4.660822501383578,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2638
    },
    {
      "m1": 66,
      "m2": 67,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.09383063373350886,
      "gap_pixels": 6.950417313593249,
      "worst_main_mm": 4.582096552443318,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2576
    },
    {
      "m1": 66,
      "m2": 67,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.08031253312709197,
      "gap_pixels": 5.949076527932738,
      "worst_main_mm": 4.588846552443318,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2639
    },
    {
      "m1": 67,
      "m2": 68,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.09726250926960311,
      "gap_pixels": 7.204630316266898,
      "worst_main_mm": 4.5122801997904896,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2576
    },
    {
      "m1": 67,
      "m2": 68,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.08375582038273954,
      "gap_pixels": 6.2041348431658925,
      "worst_main_mm": 4.51903019979049,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2638
    },
    {
      "m1": 68,
      "m2": 69,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.10075161641174901,
      "gap_pixels": 7.463082697166594,
      "worst_main_mm": 4.444528126460506,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2578
    },
    {
      "m1": 68,
      "m2": 69,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.08724680894747472,
      "gap_pixels": 6.462726588701831,
      "worst_main_mm": 4.437778126460506,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2640
    },
    {
      "m1": 69,
      "m2": 70,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.10429902777940736,
      "gap_pixels": 7.72585390958573,
      "worst_main_mm": 4.378750542407527,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2577
    },
    {
      "m1": 69,
      "m2": 70,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.09078263150176369,
      "gap_pixels": 6.724639370501014,
      "worst_main_mm": 4.372000542407527,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2639
    },
    {
      "m1": 70,
      "m2": 71,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.10790589872962908,
      "gap_pixels": 7.9930295355280805,
      "worst_main_mm": 4.314862788826064,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2576
    },
    {
      "m1": 70,
      "m2": 71,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.09437781348832885,
      "gap_pixels": 6.990949147283619,
      "worst_main_mm": 4.3081127888260635,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2638
    },
    {
      "m1": 71,
      "m2": 72,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.11157346478616148,
      "gap_pixels": 8.26470109527122,
      "worst_main_mm": 4.252784975957857,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2576
    },
    {
      "m1": 71,
      "m2": 72,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.09803358286408592,
      "gap_pixels": 7.26174687882118,
      "worst_main_mm": 4.246034975957857,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2638
    },
    {
      "m1": 72,
      "m2": 73,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.11530303954789556,
      "gap_pixels": 8.540965892436708,
      "worst_main_mm": 4.19244165111897,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2576
    },
    {
      "m1": 72,
      "m2": 73,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.1017512457623031,
      "gap_pixels": 7.537129315726156,
      "worst_main_mm": 4.18569165111897,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2638
    },
    {
      "m1": 73,
      "m2": 74,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.11909601302792527,
      "gap_pixels": 8.821926890957428,
      "worst_main_mm": 4.133761494048068,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2577
    },
    {
      "m1": 73,
      "m2": 74,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.10553218481275461,
      "gap_pixels": 7.81719887501886,
      "worst_main_mm": 4.127011494048068,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2640
    },
    {
      "m1": 74,
      "m2": 75,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.12295385037756201,
      "gap_pixels": 9.10769262056015,
      "worst_main_mm": 4.076677036979373,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2579
    },
    {
      "m1": 74,
      "m2": 75,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.10937785784795295,
      "gap_pixels": 8.102063544292811,
      "worst_main_mm": 4.069927036979372,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2642
    },
    {
      "m1": 75,
      "m2": 76,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.12687592733642195,
      "gap_pixels": 9.398216839734959,
      "worst_main_mm": 4.021124407133449,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2580
    },
    {
      "m1": 75,
      "m2": 76,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.11328732421793752,
      "gap_pixels": 8.39165364577315,
      "worst_main_mm": 4.014374407133449,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2643
    },
    {
      "m1": 76,
      "m2": 77,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.1308605318846432,
      "gap_pixels": 9.693372732195792,
      "worst_main_mm": 3.9670430895546667,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2579
    },
    {
      "m1": 76,
      "m2": 77,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.11725835080316305,
      "gap_pixels": 8.685803763197264,
      "worst_main_mm": 3.960293089554667,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2642
    },
    {
      "m1": 77,
      "m2": 78,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.1349157425511338,
      "gap_pixels": 9.993758707491393,
      "worst_main_mm": 3.9143757084402626,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2580
    },
    {
      "m1": 77,
      "m2": 78,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.12129990536906643,
      "gap_pixels": 8.985178175486402,
      "worst_main_mm": 3.907625708440263,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2643
    },
    {
      "m1": 78,
      "m2": 79,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.13904331017076466,
      "gap_pixels": 10.29950445709368,
      "worst_main_mm": 3.863067825300971,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2578
    },
    {
      "m1": 78,
      "m2": 79,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.12541373831593283,
      "gap_pixels": 9.289906541920951,
      "worst_main_mm": 3.8563178253009713,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2641
    },
    {
      "m1": 79,
      "m2": 80,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.1432450588572003,
      "gap_pixels": 10.610745100533356,
      "worst_main_mm": 3.813067752455675,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2574
    },
    {
      "m1": 79,
      "m2": 80,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.12960167366001052,
      "gap_pixels": 9.600123974815594,
      "worst_main_mm": 3.806317752455675,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2637
    },
    {
      "m1": 80,
      "m2": 81,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.14752288624338394,
      "gap_pixels": 10.927621203213626,
      "worst_main_mm": 3.764326380517566,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2573
    },
    {
      "m1": 80,
      "m2": 81,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.13386560927323465,
      "gap_pixels": 9.915971057276641,
      "worst_main_mm": 3.757576380517566,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2636
    },
    {
      "m1": 81,
      "m2": 82,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.15187876394850264,
      "gap_pixels": 11.250278811000195,
      "worst_main_mm": 3.7167970186587294,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2570
    },
    {
      "m1": 81,
      "m2": 82,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.13820751735032477,
      "gap_pixels": 10.237593877801835,
      "worst_main_mm": 3.7100470186587295,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2633
    },
    {
      "m1": 82,
      "m2": 83,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.1563147382617487,
      "gap_pixels": 11.578869500870272,
      "worst_main_mm": 3.670435246560229,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2566
    },
    {
      "m1": 82,
      "m2": 83,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.14262944509363162,
      "gap_pixels": 10.56514408100975,
      "worst_main_mm": 3.663685246560229,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2629
    },
    {
      "m1": 83,
      "m2": 84,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.16083293102799612,
      "gap_pixels": 11.913550446518231,
      "worst_main_mm": 3.6251987770594276,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2563
    },
    {
      "m1": 83,
      "m2": 84,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.14713351560079868,
      "gap_pixels": 10.898778933392496,
      "worst_main_mm": 3.618448777059428,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2626
    },
    {
      "m1": 84,
      "m2": 85,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.16543554073424094,
      "gap_pixels": 12.254484498832662,
      "worst_main_mm": 3.5810473286017066,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2561
    },
    {
      "m1": 84,
      "m2": 85,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.1517219289539895,
      "gap_pixels": 11.238661403999222,
      "worst_main_mm": 3.574297328601707,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2624
    },
    {
      "m1": 85,
      "m2": 86,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.17012484378236348,
      "gap_pixels": 12.601840280175072,
      "worst_main_mm": 3.537942506684889,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2552
    },
    {
      "m1": 85,
      "m2": 86,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.15639696349624277,
      "gap_pixels": 11.584960258980946,
      "worst_main_mm": 3.531192506684889,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2615
    },
    {
      "m1": 86,
      "m2": 87,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.1749031959490095,
      "gap_pixels": 12.955792292519222,
      "worst_main_mm": 3.4958476935652194,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2542
    },
    {
      "m1": 86,
      "m2": 87,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.16116097729583956,
      "gap_pixels": 11.93785017006219,
      "worst_main_mm": 3.4890976935652196,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2605
    },
    {
      "m1": 87,
      "m2": 88,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.17977303402785783,
      "gap_pixels": 13.31652103910058,
      "worst_main_mm": 3.454727945555767,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2539
    },
    {
      "m1": 87,
      "m2": 88,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.1660164097936878,
      "gap_pixels": 12.297511836569468,
      "worst_main_mm": 3.4479779455557673,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2602
    },
    {
      "m1": 88,
      "m2": 89,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.18473687764895974,
      "gap_pixels": 13.684213159182203,
      "worst_main_mm": 3.4145498973125483,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2534
    },
    {
      "m1": 88,
      "m2": 89,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.17096578362863246,
      "gap_pixels": 12.664132120639442,
      "worst_main_mm": 3.4077998973125485,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2597
    },
    {
      "m1": 89,
      "m2": 90,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.18979385585833208,
      "gap_pixels": 14.058804137654228,
      "worst_main_mm": 3.373292669863019,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2525
    },
    {
      "m1": 89,
      "m2": 90,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.17600823122372544,
      "gap_pixels": 13.037646757312995,
      "worst_main_mm": 3.366542669863019,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2588
    },
    {
      "m1": 90,
      "m2": 91,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.19482118744254695,
      "gap_pixels": 14.431199069818293,
      "worst_main_mm": 3.335093131903965,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2502
    },
    {
      "m1": 90,
      "m2": 91,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.1810209751181895,
      "gap_pixels": 13.408961119865888,
      "worst_main_mm": 3.3283431319039654,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2566
    },
    {
      "m1": 91,
      "m2": 92,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.19994516339642887,
      "gap_pixels": 14.810752844179916,
      "worst_main_mm": 3.2977429038691612,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2477
    },
    {
      "m1": 91,
      "m2": 92,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.18613031044323902,
      "gap_pixels": 13.78743040320289,
      "worst_main_mm": 3.2909929038691614,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2542
    },
    {
      "m1": 92,
      "m2": 93,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.20516853042186334,
      "gap_pixels": 15.197668920138025,
      "worst_main_mm": 3.261213997636893,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2465
    },
    {
      "m1": 92,
      "m2": 93,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.1913389884297212,
      "gap_pixels": 14.17325840220157,
      "worst_main_mm": 3.254463997636893,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2530
    },
    {
      "m1": 93,
      "m2": 94,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.21049412341823004,
      "gap_pixels": 15.592157290239262,
      "worst_main_mm": 3.2254796060958455,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2458
    },
    {
      "m1": 93,
      "m2": 94,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.1966498489080455,
      "gap_pixels": 14.566655474670036,
      "worst_main_mm": 3.2187296060958457,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2523
    },
    {
      "m1": 94,
      "m2": 95,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.21592486825382862,
      "gap_pixels": 15.994434685468786,
      "worst_main_mm": 3.1905140391998343,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2450
    },
    {
      "m1": 94,
      "m2": 95,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.20206582308982712,
      "gap_pixels": 14.967838747394602,
      "worst_main_mm": 3.1837640391998345,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2514
    },
    {
      "m1": 95,
      "m2": 96,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.22146119015715682,
      "gap_pixels": 16.40453260423384,
      "worst_main_mm": 3.1562926640065685,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2448
    },
    {
      "m1": 95,
      "m2": 96,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.2075866713003658,
      "gap_pixels": 15.376790466693762,
      "worst_main_mm": 3.1495426640065687,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2512
    },
    {
      "m1": 96,
      "m2": 97,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.22710368548306725,
      "gap_pixels": 16.822495220967944,
      "worst_main_mm": 3.1227918484158965,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2470
    },
    {
      "m1": 96,
      "m2": 97,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.21321223818892343,
      "gap_pixels": 15.79349912510544,
      "worst_main_mm": 3.1160418484158967,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2534
    },
    {
      "m1": 97,
      "m2": 98,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.2328602505830486,
      "gap_pixels": 17.248907450596192,
      "worst_main_mm": 3.089988908327099,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2504
    },
    {
      "m1": 97,
      "m2": 98,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.21895156156035278,
      "gap_pixels": 16.218634189655763,
      "worst_main_mm": 3.083238908327099,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2568
    },
    {
      "m1": 98,
      "m2": 99,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.2387342627022646,
      "gap_pixels": 17.68401945942701,
      "worst_main_mm": 3.0578620579753357,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2532
    },
    {
      "m1": 98,
      "m2": 99,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.22480800872214002,
      "gap_pixels": 16.65244509052889,
      "worst_main_mm": 3.051112057975336,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2596
    },
    {
      "m1": 99,
      "m2": 100,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.24472921045178775,
      "gap_pixels": 18.128089663095388,
      "worst_main_mm": 3.0263903632141,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2552
    },
    {
      "m1": 99,
      "m2": 100,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.23078505806991356,
      "gap_pixels": 17.095189486660264,
      "worst_main_mm": 3.0196403632141,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2616
    },
    {
      "m1": 100,
      "m2": 101,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.2508486978005674,
      "gap_pixels": 18.581385022264254,
      "worst_main_mm": 2.9955536975341097,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2563
    },
    {
      "m1": 100,
      "m2": 101,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.236886303063487,
      "gap_pixels": 17.5471335602583,
      "worst_main_mm": 2.98880369753411,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2627
    },
    {
      "m1": 101,
      "m2": 102,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.25709414060137176,
      "gap_pixels": 19.044010414916425,
      "worst_main_mm": 2.9653327006283945,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2576
    },
    {
      "m1": 101,
      "m2": 102,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.2431132389692067,
      "gap_pixels": 18.00838807179309,
      "worst_main_mm": 2.9585827006283947,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2640
    },
    {
      "m1": 102,
      "m2": 103,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.2629477516264713,
      "gap_pixels": 19.47761123159047,
      "worst_main_mm": 2.9345143283842647,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2582
    },
    {
      "m1": 102,
      "m2": 103,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.2489549883856277,
      "gap_pixels": 18.441110250787236,
      "worst_main_mm": 2.927764328384265,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2646
    },
    {
      "m1": 103,
      "m2": 104,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.26887991185246374,
      "gap_pixels": 19.917030507589907,
      "worst_main_mm": 2.905638448457446,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2578
    },
    {
      "m1": 103,
      "m2": 104,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.2548712385782572,
      "gap_pixels": 18.87935100579683,
      "worst_main_mm": 2.898888448457446,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2642
    },
    {
      "m1": 104,
      "m2": 105,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.2749157937964792,
      "gap_pixels": 20.364132873813272,
      "worst_main_mm": 2.877323580710838,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2565
    },
    {
      "m1": 104,
      "m2": 105,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.2608873434549962,
      "gap_pixels": 19.324988404073792,
      "worst_main_mm": 2.8705735807108383,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2629
    },
    {
      "m1": 105,
      "m2": 106,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.28106979676215704,
      "gap_pixels": 20.819984945344967,
      "worst_main_mm": 2.849552966631097,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2552
    },
    {
      "m1": 105,
      "m2": 106,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.26702116725437763,
      "gap_pixels": 19.77934572254649,
      "worst_main_mm": 2.842802966631097,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2616
    },
    {
      "m1": 106,
      "m2": 107,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.2865913616029352,
      "gap_pixels": 21.22898974836557,
      "worst_main_mm": 2.8199677069643743,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2548
    },
    {
      "m1": 106,
      "m2": 107,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.27252736347626993,
      "gap_pixels": 20.18721210935333,
      "worst_main_mm": 2.8132177069643745,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2612
    },
    {
      "m1": 107,
      "m2": 108,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.292114050301542,
      "gap_pixels": 21.638077800114225,
      "worst_main_mm": 2.793369293858486,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2543
    },
    {
      "m1": 107,
      "m2": 108,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.2780289339792452,
      "gap_pixels": 20.59473585031446,
      "worst_main_mm": 2.7866192938584864,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2607
    },
    {
      "m1": 108,
      "m2": 109,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.2976631623939632,
      "gap_pixels": 22.04912314029357,
      "worst_main_mm": 2.7672692533776337,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2538
    },
    {
      "m1": 108,
      "m2": 109,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.28355371865860435,
      "gap_pixels": 21.00397915989662,
      "worst_main_mm": 2.760519253377634,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2602
    },
    {
      "m1": 109,
      "m2": 110,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.3025079161490285,
      "gap_pixels": 22.407993788816928,
      "worst_main_mm": 2.7378150341044236,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2543
    },
    {
      "m1": 109,
      "m2": 110,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.2883763263447112,
      "gap_pixels": 21.361209358867498,
      "worst_main_mm": 2.731065034104424,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2607
    },
    {
      "m1": 110,
      "m2": 111,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.3073399110338788,
      "gap_pixels": 22.765919335842874,
      "worst_main_mm": 2.7127071816975428,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2556
    },
    {
      "m1": 110,
      "m2": 111,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.29318570131588917,
      "gap_pixels": 21.71745935673253,
      "worst_main_mm": 2.705957181697543,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2620
    },
    {
      "m1": 111,
      "m2": 112,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.3122094487157514,
      "gap_pixels": 23.1266258307964,
      "worst_main_mm": 2.6880581673896824,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2568
    },
    {
      "m1": 111,
      "m2": 112,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.29802187686075454,
      "gap_pixels": 22.075694582278114,
      "worst_main_mm": 2.6813081673896826,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2632
    },
    {
      "m1": 112,
      "m2": 113,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.3165103712179316,
      "gap_pixels": 23.445212682809746,
      "worst_main_mm": 2.6583915320092193,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2588
    },
    {
      "m1": 112,
      "m2": 113,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.3022982170464936,
      "gap_pixels": 22.39246052196249,
      "worst_main_mm": 2.6516415320092195,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2652
    },
    {
      "m1": 113,
      "m2": 114,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.3206648269424752,
      "gap_pixels": 23.752950143887055,
      "worst_main_mm": 2.6345188568382865,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2604
    },
    {
      "m1": 113,
      "m2": 114,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.30642839727868054,
      "gap_pixels": 22.69839979842078,
      "worst_main_mm": 2.6277688568382866,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2668
    },
    {
      "m1": 114,
      "m2": 115,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.3248609974303802,
      "gap_pixels": 24.06377758743557,
      "worst_main_mm": 2.611071246423959,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2610
    },
    {
      "m1": 114,
      "m2": 115,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.3105997517777688,
      "gap_pixels": 23.007389020575467,
      "worst_main_mm": 2.604321246423959,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2674
    },
    {
      "m1": 115,
      "m2": 116,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.3291001058602223,
      "gap_pixels": 24.377785619275727,
      "worst_main_mm": 2.5880370809117084,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2613
    },
    {
      "m1": 115,
      "m2": 116,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.3148134860048808,
      "gap_pixels": 23.31951748184302,
      "worst_main_mm": 2.5812870809117086,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2677
    },
    {
      "m1": 116,
      "m2": 117,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.33338008214844095,
      "gap_pixels": 24.694820899884515,
      "worst_main_mm": 2.565405104541765,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2615
    },
    {
      "m1": 116,
      "m2": 117,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.31906648254427683,
      "gap_pixels": 23.634554262539023,
      "worst_main_mm": 2.5586551045417654,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2679
    },
    {
      "m1": 117,
      "m2": 118,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.3373872387198862,
      "gap_pixels": 24.991647312584163,
      "worst_main_mm": 2.535754815022267,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2616
    },
    {
      "m1": 117,
      "m2": 118,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.3230338206866339,
      "gap_pixels": 23.92843116197288,
      "worst_main_mm": 2.529004815022267,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2680
    },
    {
      "m1": 118,
      "m2": 119,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.3411929763013841,
      "gap_pixels": 25.273553800102526,
      "worst_main_mm": 2.513659972765149,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2617
    },
    {
      "m1": 118,
      "m2": 119,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.32680942702199633,
      "gap_pixels": 24.20810570533306,
      "worst_main_mm": 2.506909972765149,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2681
    },
    {
      "m1": 119,
      "m2": 120,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.3449650685525336,
      "gap_pixels": 25.552968040928416,
      "worst_main_mm": 2.4919418084478417,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2617
    },
    {
      "m1": 119,
      "m2": 120,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.33055358835751925,
      "gap_pixels": 24.48545098944587,
      "worst_main_mm": 2.485191808447842,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2681
    },
    {
      "m1": 120,
      "m2": 121,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.34876293762273747,
      "gap_pixels": 25.83429167575833,
      "worst_main_mm": 2.4705907874896997,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2616
    },
    {
      "m1": 120,
      "m2": 121,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.3343228667951701,
      "gap_pixels": 24.76465679964223,
      "worst_main_mm": 2.4638407874897,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2680
    },
    {
      "m1": 121,
      "m2": 122,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.3525874868918919,
      "gap_pixels": 26.11759162162162,
      "worst_main_mm": 2.449597679004026,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2615
    },
    {
      "m1": 121,
      "m2": 122,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.3381181432737881,
      "gap_pixels": 25.04578839065097,
      "worst_main_mm": 2.4428476790040263,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2679
    },
    {
      "m1": 122,
      "m2": 123,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.35643968818755134,
      "gap_pixels": 26.402939865744543,
      "worst_main_mm": 2.4289535426458033,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2614
    },
    {
      "m1": 122,
      "m2": 123,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.34194036624350854,
      "gap_pixels": 25.32891601803767,
      "worst_main_mm": 2.4222035426458035,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2678
    },
    {
      "m1": 123,
      "m2": 124,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.36032058739783235,
      "gap_pixels": 26.690413881320914,
      "worst_main_mm": 2.4086497160560336,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2613
    },
    {
      "m1": 123,
      "m2": 124,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.3457905572270592,
      "gap_pixels": 25.614115350152534,
      "worst_main_mm": 2.401899716056034,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2677
    },
    {
      "m1": 124,
      "m2": 125,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.3642313105505579,
      "gap_pixels": 26.980097077819103,
      "worst_main_mm": 2.388677802866311,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2613
    },
    {
      "m1": 124,
      "m2": 125,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.3496698168440773,
      "gap_pixels": 25.901467914376095,
      "worst_main_mm": 2.3819278028663113,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2677
    },
    {
      "m1": 125,
      "m2": 126,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.36816333171656623,
      "gap_pixels": 27.27135790493083,
      "worst_main_mm": 2.359355646796825,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2612
    },
    {
      "m1": 125,
      "m2": 126,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.35356959265597254,
      "gap_pixels": 26.190340196738706,
      "worst_main_mm": 2.352605646796825,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2676
    },
    {
      "m1": 126,
      "m2": 127,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.37195192155122747,
      "gap_pixels": 27.551994188979812,
      "worst_main_mm": 2.3397526791464562,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2611
    },
    {
      "m1": 126,
      "m2": 127,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.35732512764531066,
      "gap_pixels": 26.468527973726715,
      "worst_main_mm": 2.3330026791464564,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2675
    },
    {
      "m1": 127,
      "m2": 128,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.3757646600333242,
      "gap_pixels": 27.83441926172772,
      "worst_main_mm": 2.320468465313666,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2604
    },
    {
      "m1": 127,
      "m2": 128,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.36110397288837603,
      "gap_pixels": 26.748442436176003,
      "worst_main_mm": 2.313718465313666,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2668
    },
    {
      "m1": 128,
      "m2": 129,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.37960278894448507,
      "gap_pixels": 28.118725106998895,
      "worst_main_mm": 2.301496238869218,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2593
    },
    {
      "m1": 128,
      "m2": 129,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.3649073399639775,
      "gap_pixels": 27.030173330665,
      "worst_main_mm": 2.294746238869218,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2657
    },
    {
      "m1": 129,
      "m2": 130,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.38346766669350174,
      "gap_pixels": 28.405012347666794,
      "worst_main_mm": 2.2828294804765044,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2581
    },
    {
      "m1": 129,
      "m2": 130,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.36873655570236785,
      "gap_pixels": 27.31381894091614,
      "worst_main_mm": 2.2760794804765045,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2645
    },
    {
      "m1": 130,
      "m2": 131,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": false,
      "gap_mm": 0.38736077878981234,
      "gap_pixels": 28.69339102146758,
      "worst_main_mm": 2.2644619104969874,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2402
    },
    {
      "m1": 130,
      "m2": 131,
      "lambda_nodes_per_band": 17,
      "pixel_square_expanded": true,
      "gap_mm": 0.37259307257799357,
      "gap_pixels": 27.599486857629152,
      "worst_main_mm": 2.2577119104969876,
      "represented_polygon_intersections": 0,
      "columns_evaluated": 2447
    }
  ],
  "limits": "Exact convex SAT for represented piecewise-linear sampled support, not a proof of unsampled continuous fields/pupil or diffractive PSF. Pixel-square expansion is a conservative phase-independent geometric response support; no diffraction included."
}
```
