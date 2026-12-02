# 独立面积加权线剖面审查

实际代码如下；用项目Python环境从仓库根目录执行代码块。无随机数，不写执行端模型目录。

```python
from pathlib import Path
import json,hashlib,math
import numpy as np
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_paper_camera_20261106_v1';paper=repo/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1';old=repo/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1'
g=json.loads((folder/'optical_geometry.json').read_text(encoding='utf-8'));og=json.loads((old/'optical_geometry.json').read_text(encoding='utf-8'));params=json.loads((paper/'results_v3/system_parameters_v3.json').read_text(encoding='utf-8'));mat=json.loads((paper/'material_caf2_2014.json').read_text(encoding='utf-8'))
D=g['detector'];cam=g['camera'];H=np.asarray(og['frame_mapping_optiland_to_design']);Q=np.column_stack([cam['ex'],cam['ey'],cam['axis']]);V=np.asarray(cam['vertex_design_mm']);f=cam['f_parent_mm'];center=np.asarray(D['center_design_mm']);normal=np.asarray(D['normal_design']);main=np.asarray(D['main_axis_design']);cross=np.asarray(D['cross_axis_design']);pitch=.0135
unit=lambda a:a/np.linalg.norm(a,axis=-1,keepdims=True)
dot=lambda a,b:np.sum(a*b,axis=-1)
si=np.asarray(params['collimated_incident_direction']);ai=unit(np.array([-math.cos(math.radians(46)),0,math.sin(math.radians(46))]));ci=unit(np.cross(si,ai))
def independently_trace(lam,fields,pupil):
 theta=math.radians(-15);u=fields[:,0]*math.cos(theta)-fields[:,1]*math.sin(theta);v=fields[:,0]*math.sin(theta)+fields[:,1]*math.cos(theta)
 direction=np.repeat(unit(si+u[:,None]/300*ai+v[:,None]/300*ci),len(pupil),axis=0)
 point=np.tile(np.column_stack([pupil,np.full(len(pupil),-20.)])@H.T,(len(fields),1))
 t=-point[:,2]/direction[:,2];point=point+t[:,None]*direction
 direction=direction.copy();direction[:,0]+=44*lam/(1e6/54.49);direction[:,2]=np.sqrt(1-direction[:,0]**2-direction[:,1]**2)
 w2=(lam/1000.)**2;n=math.sqrt(1+sum(a*w2/(w2-b) for a,b in zip(mat['A'],mat['B_um2'])))
 for k,face in enumerate(og['prism']['faces']):
  norm=np.asarray(face['normal_design']);c=np.asarray(face['center_design_mm']);t=dot(c-point,norm)/dot(direction,norm);assert t.min()>0;point+=t[:,None]*direction
  tangent=(direction-dot(direction,norm)[:,None]*norm)*(1/n if k==0 else n);direction=tangent+np.sqrt(1-dot(tangent,tangent))[:,None]*norm
 pl=(point-V)@Q;dl=direction@Q;A=dl[:,0]**2+dl[:,1]**2;B=2*(pl[:,0]*dl[:,0]+pl[:,1]*dl[:,1])+4*f*dl[:,2];cc=pl[:,0]**2+pl[:,1]**2+4*f*pl[:,2];disc=B*B-4*A*cc
 qq=-.5*(B+np.sign(B)*np.sqrt(disc));roots=np.stack([qq/A,cc/qq]);t=np.min(np.where(roots>0,roots,np.inf),axis=0);hit=pl+t[:,None]*dl
 norm=unit(np.column_stack([hit[:,0]/(2*f),hit[:,1]/(2*f),np.ones(len(hit))]));ref=dl-2*dot(dl,norm)[:,None]*norm;point=hit@Q.T+V;direction=ref@Q.T
 t=dot(center-point,normal)/dot(direction,normal);assert t.min()>0;point+=t[:,None]*direction
 return np.column_stack([dot(point-center,main),dot(point-center,cross)])
raw=folder/'line_profile_dense_44_588nm.npz';z=np.load(raw);data=json.loads((folder/'line_profile_dense_convergence.json').read_text(encoding='utf-8'));lam=data['wavelength_nm']
slope=(independently_trace(lam+.01,np.zeros((1,2)),np.zeros((1,2)))[0,0]-independently_trace(lam-.01,np.zeros((1,2)),np.zeros((1,2)))[0,0])/.02
assert abs(slope-data['d_main_d_lambda_mm_per_nm'])<1e-9
results=[]
for label,ns,nr,na in [('low',9,6,32),('refined',13,10,64)]:
 fields=z[label+'_slit_fields_mm'];pupil=z[label+'_pupil_xy_mm'];weights=z[label+'_weights'];m=z[label+'_main_mm'];c=z[label+'_cross_mm'];ix=z[label+'_pixel_i'];iy=z[label+'_pixel_j'];valid=z[label+'_valid'];intensity=z[label+'_intensity']
 x,w=np.polynomial.legendre.leggauss(ns);field_expected=np.array([(a*.01,b*.015) for a in x for b in x]);wf=np.array([a*b for a in w for b in w]);wf/=wf.sum();s,wr=np.polynomial.legendre.leggauss(nr);s=(s+1)/2;wr/=2;ang=2*np.pi*np.arange(na)/na
 pup_expected=np.array([[12.5*np.sqrt(a)*np.cos(t),12.5*np.sqrt(a)*np.sin(t)] for a in s for t in ang]);wp=np.repeat(wr/na,na);wp/=wp.sum();weight_expected=np.repeat(wf,len(pupil))*np.tile(wp,len(fields))
 assert np.max(np.abs(fields-field_expected))<1e-15 and np.max(np.abs(pupil-pup_expected))<1e-13 and np.max(np.abs(weights-weight_expected))<1e-15
 assert len(m)==ns*ns*nr*na and valid.all() and np.isfinite(m).all() and np.isfinite(c).all() and (intensity>0).all()
 predicted=independently_trace(lam,fields,pupil);residual=float(np.max(np.abs(predicted-np.column_stack([m,c]))));assert residual<2e-9
 assert np.array_equal(ix,np.floor(m/pitch+1024).astype(int)) and np.array_equal(iy,np.floor(c/pitch+1024).astype(int))
 prof=np.bincount(ix,weights=weights*intensity,minlength=2048);prof/=prof.sum();profile_error=float(np.max(np.abs(prof-z[label+'_profile'])));assert profile_error<1e-14
 half=prof.max()/2;above=np.where(prof>=half)[0];a,b=above[[0,-1]];left=(a-1)+(half-prof[a-1])/(prof[a]-prof[a-1]);right=b+(half-prof[b])/(prof[b+1]-prof[b]);fw=float(right-left);width=fw*pitch/abs(slope);key='low_quadrature' if label=='low' else 'refined_quadrature';assert abs(width-data[key]['equivalent_geometric_slit_pixel_width_nm_no_diffraction'])<1e-9
 results.append({'quadrature':label,'rays':len(m),'weight_sum':float(weights.sum()),'max_independent_CCD_position_residual_mm':residual,'max_pixel_profile_residual':profile_error,'contiguous_above_half':bool(np.all(np.diff(above)==1)),'fwhm_pixel':fw,'geometric_slit_pixel_equivalent_width_nm':width})
report={'status':'INDEPENDENT_DENSE_PROFILE_GEOMETRY_AND_WEIGHTED_PIXEL_REVIEW_PASS','raw_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'order':44,'wavelength_nm':lam,'independent_d_main_d_lambda_mm_per_nm':float(slope),'results':results,'target_0p04nm_accepted':False,'scope':'Independent analytic grating/Snell/quadric/reflection/fixed-plane reconstruction, quadrature weights and actual physical-pixel binning. No target propagation functions used; no diffraction PSF or full-band line-width qualification.'}
print(json.dumps(report,indent=2))

```

## 实际执行输出

```json
{
  "status": "INDEPENDENT_DENSE_PROFILE_GEOMETRY_AND_WEIGHTED_PIXEL_REVIEW_PASS",
  "raw_sha256": "aedfcc86f0cab945d225f5cfd5115b4147f3332daf5c6fd9d1ac43a30cf0284a",
  "order": 44,
  "wavelength_nm": 588.3886472901999,
  "independent_d_main_d_lambda_mm_per_nm": 1.0140382864913366,
  "results": [
    {
      "quadrature": "low",
      "rays": 15552,
      "weight_sum": 1.0,
      "max_independent_CCD_position_residual_mm": 6.004086117172847e-13,
      "max_pixel_profile_residual": 0.0,
      "contiguous_above_half": true,
      "fwhm_pixel": 5.021643270497975,
      "geometric_slit_pixel_equivalent_width_nm": 0.06685367313525183
    },
    {
      "quadrature": "refined",
      "rays": 108160,
      "weight_sum": 1.0000000000000002,
      "max_independent_CCD_position_residual_mm": 6.163958232718869e-13,
      "max_pixel_profile_residual": 0.0,
      "contiguous_above_half": true,
      "fwhm_pixel": 5.039198863438287,
      "geometric_slit_pixel_equivalent_width_nm": 0.06708739261887631
    }
  ],
  "target_0p04nm_accepted": false,
  "scope": "Independent analytic grating/Snell/quadric/reflection/fixed-plane reconstruction, quadrature weights and actual physical-pixel binning. No target propagation functions used; no diffraction PSF or full-band line-width qualification."
}
```
