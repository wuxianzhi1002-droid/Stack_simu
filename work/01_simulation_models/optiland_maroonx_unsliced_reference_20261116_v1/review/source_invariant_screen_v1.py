from pathlib import Path
import math,json,hashlib
T=Path(__file__).resolve().parents[1]
C=json.loads((T/'dispatch/frozen_contract_v1.json').read_text(encoding='utf-8'))
w=C['source']['core_diameter_um']/1000
na=C['source']['NA'];eta=C['requirements']['min_entrance_geometric_acceptance_each_fiber']
na_acc=na*math.sqrt(eta)
area=math.pi*(w/2)**2
na_from_f=lambda f:1/math.sqrt(1+4*f*f)
relay=[]
for f in C['scan']['entrance_fnumber']:
 nout=na_from_f(f)
 M=na_acc/nout
 relay.append({'spectrograph_F':f,'image_NA':nout,'relay_sine_invariant_magnification':M,'relayed_core_full_diameter_mm':w*M,'input_accepted_sine_NA':na_acc,'input_angular_fraction':(na_acc/na)**2})
rows=[]
for theta in C['scan']['blaze_deg']:
 a=math.radians(theta)
 for q in relay:
  # Restricted near-Littrow geometric circular-source FWHM, no real aberration or wave PSF.
  fc=(math.sqrt(3)/2)*600*q['relayed_core_full_diameter_mm']/(2*math.tan(a)*.04)
  D=fc/q['spectrograph_F']
  for g in C['scan']['echelle_lines_mm']:
   K=2e6*math.sin(a)/g
   mlo=max(1,math.ceil(K/600-.5));mhi=math.floor(K/200+.5)
   orders=[m for m in range(mlo,mhi+1) if min(600,K/(m-.5))>max(200,K/(m+.5))]
   rows.append({'blaze_deg':theta,'spectrograph_F':q['spectrograph_F'],'density_lines_mm':g,'collimator_f_for_restricted_600nm_geometric_FWHM_004_mm':fc,'circular_beam_diameter_mm':D,'projected_grating_length_mm':D/math.cos(a),'blaze_constant_m_times_nm':K,'order_min':min(orders),'order_max':max(orders),'order_count':len(orders)})
cam=[]
for f in C['scan']['camera_fnumber']:
 nout=na_from_f(f);M=na_acc/nout
 for pix in C['requirements']['detector_pixel_um']:
  h=w*M*1000/pix
  cam.append({'camera_F':f,'pixel_um':pix,'isotropic_sine_invariant_image_magnification':M,'ideal_unaberrated_core_support_pixels':h,'five_fiber_group_with_2px_inner_gaps_pixels':5*h+8,'five_fiber_group_with_10px_inner_gaps_pixels':5*h+40})
result={'task_id':C['task_id'],'scope':'Independent analytical planning audit only, not native trace, not full architecture bound; circular isotropic accepted cone at exactly40%, ideal sine-invariant relay and pupil imaging, near-Littrow no conical angle','full_core_area_mm2_each':area,'full_etendue_mm2_sr_each':area*math.pi*na**2,'accepted_etendue_mm2_sr_each':area*math.pi*na**2*eta,'accepted_NA':na_acc,'accepted_cone_geometric_F':1/(2*math.tan(math.asin(na_acc))),'relay':relay,'restricted_size_and_order_rows':rows,'reference_camera_support':cam,'caveats':['f-number vs sin(NA) is explicitly defined; near-Littrow FWHM formula remains paraxial','Anamorphic or anisotropic pupil systems must obey two-axis invariants; the circular image support numbers are not a universal minimum','These are necessary budget screens only; no assertion of physical cross-dispersion, package fit, source convergence, optical efficiency or resolution qualification'],'contract_sha256':hashlib.sha256((T/'dispatch/frozen_contract_v1.json').read_bytes()).hexdigest()}
(T/'review/source_invariant_screen_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'accepted_NA':na_acc,'relay':relay,'reference_F2_support':[r for r in cam if r['camera_F']==2],'size_examples_F10':[r for r in rows if r['spectrograph_F']==10 and r['density_lines_mm']==54.49]},ensure_ascii=False))
