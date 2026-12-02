from pathlib import Path
import argparse,hashlib,importlib.util,json
import numpy as np

EXPECTED_P801_RUNNER='9EFCB36088599FDB0F8378F140ED5BA074B860A2A92E4B2AC25AC1F594A66AA4'
EXPECTED_P1001_RUNNER='97604CBBD92DC446468181AE1BB8D323EAB2110A1373801C1B431249E82F2FA9'
EXPECTED_P1201_RUNNER='DE074697795BA43ECD3C1760B317D62D62C3B04B515F242DA8D92FF020ABF523'
EXPECTED_P1601_RUNNER='F8F52FDF84D6E3C50834E7AD16AB06436BE40E93B7EFA80F824DF2C28B350442'
EXPECTED_P2001_RUNNER='00A38AF861E6D07FE6BD2E2A4C8B6A4A8E6B86410CCB854DEF75D29C4F31CAEB'
EXPECTED_P2401_RUNNER='7BD033D882CFCD650C93AA26571CA22F762F6F985323BF78BFC8F97AE188C2B7'
EXPECTED_P3201_RUNNER='817659F9518E78F2225E4AA6CC18DA5A078868B99DD395E1946A337CCE4809DC'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def load(path,runner_hash=None):
 path=Path(path);result=json.loads((path/'result.json').read_text(encoding='utf-8'));cp=json.loads((path/'checkpoint.json').read_text(encoding='utf-8'))
 z=np.load(path/'weighted_fullcore_virtual_roi.npz');virtual=np.asarray(z['pixel_map'],float);mask=np.asarray(z['active_mask'],bool);active=np.asarray(result['weighted_fullcore_pixel_map'],float)
 expected={int(q['node']):q['node_npz_sha256'] for q in cp['node_results']};actual={i:sha(path/f'node_{i:02d}.npz') for i in range(1,38)}
 if result.get('n_completed')!=37 or cp.get('completed_nodes')!=list(range(1,38)) or len(expected)!=37 or any(expected[i]!=actual[i] for i in expected):raise ValueError('incomplete/hash mismatch '+str(path))
 if runner_hash and result['metadata']['input_sha256']['runner']!=runner_hash:raise ValueError('runner hash mismatch '+str(path))
 if virtual.shape!=mask.shape or virtual.shape!=active.shape or np.any(active[~mask]!=0) or not np.array_equal(active[mask],virtual[mask]):raise ValueError('map/mask mismatch '+str(path))
 return {'path':path,'result':result,'cp':cp,'virtual':virtual,'mask':mask,'active':active,'result_sha':sha(path/'result.json'),'cp_sha':sha(path/'checkpoint.json'),'npz_sha':sha(path/'weighted_fullcore_virtual_roi.npz')}
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--p401',type=Path,required=True);ap.add_argument('--p601',type=Path,required=True);ap.add_argument('--p801',type=Path,required=True);ap.add_argument('--p1001',type=Path,required=True);ap.add_argument('--p1201',type=Path,required=True);ap.add_argument('--p1601',type=Path,required=True);ap.add_argument('--p2001',type=Path,required=True);ap.add_argument('--p2401',type=Path,required=True)
 ap.add_argument('--p3201',type=Path,required=True);ap.add_argument('--operator-manifest',type=Path,required=True);ap.add_argument('--analysis-module',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
 a=ap.parse_args();runs=[load(a.p401),load(a.p601),load(a.p801,EXPECTED_P801_RUNNER),load(a.p1001,EXPECTED_P1001_RUNNER),load(a.p1201,EXPECTED_P1201_RUNNER),load(a.p1601,EXPECTED_P1601_RUNNER),load(a.p2001,EXPECTED_P2001_RUNNER),load(a.p2401,EXPECTED_P2401_RUNNER),load(a.p3201,EXPECTED_P3201_RUNNER)]
 op_sha=sha(a.operator_manifest)
 for r in runs:
  m=r['result']['metadata']
  if m.get('operator_manifest_sha256')!=op_sha or (int(m['fiber']),float(m['wavelength_nm']),int(m['order']))!=(5,200.,110):raise ValueError('identity/operator mismatch')
 if runs[2]['result']['metadata']['nested_roi_reuse'].get('previous_checkpoint_sha256')!=runs[1]['cp_sha']:raise ValueError('p801 is not bound to p601 checkpoint')
 if runs[3]['result']['metadata']['nested_roi_reuse'].get('previous_checkpoint_sha256')!=runs[2]['cp_sha']:raise ValueError('p1001 is not bound to p801 checkpoint')
 if runs[4]['result']['metadata']['nested_roi_reuse'].get('previous_checkpoint_sha256')!=runs[3]['cp_sha']:raise ValueError('p1201 is not bound to p1001 checkpoint')
 if runs[5]['result']['metadata']['nested_roi_reuse'].get('previous_checkpoint_sha256')!=runs[4]['cp_sha']:raise ValueError('p1601 is not bound to p1201 checkpoint')
 if runs[6]['result']['metadata']['nested_roi_reuse'].get('previous_checkpoint_sha256')!=runs[5]['cp_sha']:raise ValueError('p2001 is not bound to p1601 checkpoint')
 if runs[7]['result']['metadata']['nested_roi_reuse'].get('previous_checkpoint_sha256')!=runs[6]['cp_sha']:raise ValueError('p2401 is not bound to p2001 checkpoint')
 if runs[8]['result']['metadata']['nested_roi_reuse'].get('previous_checkpoint_sha256')!=runs[7]['cp_sha']:raise ValueError('p3201 is not bound to p2401 checkpoint')
 spec=importlib.util.spec_from_file_location('fixedmod',a.analysis_module);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 def make_item(r):
  rec={'fiber':5,'order':110,'wavelength_nm':200.0,'role':'calibration_nominal','result_path':str(r['path']/'result.json'),'result_sha256':r['result_sha']}
  return mod.read_response(rec)
 items=[make_item(r) for r in runs]
 def w90(item,img):
  cross=item['cross'];pitch=float(item['meta']['pixel_pitch_um']);aa=pitch*abs(item['normal'][0]);bb=pitch*abs(item['normal'][1]);total=float(img.sum())
  def capture(rad):
   frac=mod.cdf_centered_square_projection(rad-cross,aa,bb)-mod.cdf_centered_square_projection(-rad-cross,aa,bb)
   return float(np.sum(img*np.clip(frac,0.,1.)))
  lo=0.;hi=float(np.max(np.abs(cross))+pitch)
  for _ in range(60):
   mid=(lo+hi)/2
   if capture(mid)>=.9*total:hi=mid
   else:lo=mid
  rad=(lo+hi)/2
  edge=img[[0,-1],:].sum()+img[:,[0,-1]].sum()-img[[0,-1],:][:,[0,-1]].sum()
  return {'W90_um':2*rad,'EE90':capture(rad)/total,'local_virtual_roi_power':total,'roi_edge_fraction':float(edge/total)}
 widths=[w90(i,r['virtual']) for i,r in zip(items,runs)]
 pilot_width=max(widths[0]['W90_um'],widths[1]['W90_um'])
 levels=[]
 for name,item,r,w in zip(['p401','p601','p801','p1001','p1201','p1601','p2001','p2401','p3201'],items,runs,widths):
  profile=mod.fixed_profile(item,pilot_width)
  pitch=float(item['meta']['pixel_pitch_um']);aa=pitch*abs(item['normal'][0]);bb=pitch*abs(item['normal'][1])
  rad=pilot_width/2;frac=mod.cdf_centered_square_projection(rad-item['cross'],aa,bb)-mod.cdf_centered_square_projection(-rad-item['cross'],aa,bb)
  virtual_ap=float(np.sum(r['virtual']*np.clip(frac,0.,1.))/r['virtual'].sum())
  m=r['result']['metadata'];virt=r['virtual'];act=r['active']
  edge=np.zeros(virt.shape,dtype=bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True
  virt_ap=virt*np.clip(frac,0.,1.);act_ap=act*np.clip(frac,0.,1.)
  active_edge=np.zeros(act.shape,dtype=bool);active_edge[[0,-1],:]=True;active_edge[:,[0,-1]]=True
  levels.append({'level':name,'result_sha256':r['result_sha'],'checkpoint_sha256':r['cp_sha'],'virtual_map_npz_sha256':r['npz_sha'],'all_37_node_hashes_match':True,
   'patch_px':int(virt.shape[0]),'virtual_roi_power':float(virt.sum()),'active_detector_power':float(act.sum()),'off_detector_power':float(virt.sum()-act.sum()),
   'off_detector_fraction_in_virtual_roi':float(1-act.sum()/virt.sum()),'active_roi_perimeter_fraction':r['result']['weighted_roi_edge_fraction'],
   'virtual_roi_perimeter_fraction':r['result']['weighted_virtual_roi_edge_fraction'],'local_virtual_W90':w,
   'pilot_fixed_aperture_um':pilot_width,'virtual_local_energy_fraction_at_pilot_width':virtual_ap,
   'active_detector_fraction_at_pilot_width':profile['captured_fraction_at_width'],
   'fixed_aperture_touches_virtual_roi_edge':bool(np.any((frac>0)&edge)),
   'virtual_fixed_aperture_edge_power_fraction':float(virt_ap[edge].sum()/max(float(virt_ap.sum()),1e-300)),
   'fixed_aperture_touches_active_roi_edge':bool(np.any((frac>0)&active_edge)),
   'active_fixed_aperture_edge_power_fraction':float(act_ap[active_edge].sum()/max(float(act_ap.sum()),1e-300)),
   'fixed_profile':profile,
   'dispersion_um_per_nm':float(m['dispersion_um_per_nm'])})
 def compare(i,j):
  x=runs[i]['virtual'];y=runs[j]['virtual'];a0=runs[i]['active'];a1=runs[j]['active'];off=(y.shape[0]-x.shape[0])//2
  if off*2+x.shape[0]!=y.shape[0]:raise ValueError('non-nested ROI shapes')
  yc=y[off:off+x.shape[0],off:off+x.shape[1]];ac=a1[off:off+a0.shape[0],off:off+a0.shape[1]]
  def d(x,y):
   e=np.abs(x-y);den=np.maximum(np.abs(x),np.abs(y))
   return {'max_abs':float(e.max()),'max_rel':float((e[den>0]/den[den>0]).max()),'exact_mismatch_count':int(np.count_nonzero(e))}
  return {'added_ring_power':float(y.sum()-x.sum()),'larger_roi_power_share_from_smaller':float(x.sum()/y.sum()),'virtual_common_crop':d(x,yc),'active_common_crop':d(a0,ac),'outer_ring_share_of_larger_roi':float((y.sum()-x.sum())/y.sum())}
 audit={'status':'PILOT_NOT_ACCEPTANCE','operator_manifest_sha256':op_sha,
  'pixel_semantics':'W90 on unmasked virtual local ROI; fixed profile on active detector pixels only, without renormalization.',
  'pilot_fixed_aperture_rule':'W=max(p401 local virtual ROI W90,p601 local virtual ROI W90); held fixed across p401 through p3201 ROI levels for comparison. Not a frozen branch calibration width.',
  'pilot_fixed_aperture_um':pilot_width,'levels':levels,'p401_to_p601':compare(0,1),'p601_to_p801':compare(1,2),'p801_to_p1001':compare(2,3),'p1001_to_p1201':compare(3,4),'p1201_to_p1601':compare(4,5),'p1601_to_p2001':compare(5,6),'p2001_to_p2401':compare(6,7),'p2401_to_p3201':compare(7,8),
  'error_statement':'Observed nested differences and local ring fractions are diagnostics only. Finite ROI does not bound uncomputed outside-ROI energy; no rigorous tail error bound or numerical convergence is claimed.',
  'limitations':['single f5/200nm/m110 anchor','branch calibration rows are incomplete; W90 is not frozen','continuous outside-ROI plane remains uncomputed','sensor clipping at this edge anchor','pupil and subpixel quadrature convergence remain pending','p3201 is a single edge-anchor ROI diagnostic and cannot bound energy outside the computed window','fixed width remains a pilot rule derived from p401/p601; ROI-edge contact is separately reported']}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'output':str(a.output),'output_sha256':sha(a.output),'pilot_width_um':pilot_width,
  'W90_um':[x['W90_um'] for x in widths],
  'FWHM_nm':[x['fixed_profile']['fwhm']['fwhm_nm'] for x in levels],
  'roi_ring_share':[None,audit['p401_to_p601']['outer_ring_share_of_larger_roi'],audit['p601_to_p801']['outer_ring_share_of_larger_roi'],audit['p801_to_p1001']['outer_ring_share_of_larger_roi'],audit['p1001_to_p1201']['outer_ring_share_of_larger_roi'],audit['p1201_to_p1601']['outer_ring_share_of_larger_roi'],audit['p1601_to_p2001']['outer_ring_share_of_larger_roi']],
  'common_active_mismatch':[None,audit['p401_to_p601']['active_common_crop']['exact_mismatch_count'],audit['p601_to_p801']['active_common_crop']['exact_mismatch_count'],audit['p801_to_p1001']['active_common_crop']['exact_mismatch_count'],audit['p1001_to_p1201']['active_common_crop']['exact_mismatch_count'],audit['p1201_to_p1601']['active_common_crop']['exact_mismatch_count'],audit['p1601_to_p2001']['active_common_crop']['exact_mismatch_count']]}))
if __name__=='__main__':main()

