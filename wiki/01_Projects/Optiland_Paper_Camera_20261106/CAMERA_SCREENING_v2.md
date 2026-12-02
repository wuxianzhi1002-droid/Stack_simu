# Candidate screening v2

Changes camera spacing to350mm so the300mm return focus lies downstream of the prism, scans30/35/40mm OAP offsets, and explicitly tests whether the full square detector intercepts an incoming sampled ray. Standard-library Python plus NumPy/SciPy. No randomness; no target/native model writes. Extract the Python block and run from repository root in work/06_environment/open_optics_validation_20261001/Scripts/python.exe.

```python
from pathlib import Path
import numpy as np,csv,json,math,hashlib
from scipy.optimize import least_squares
repo=Path.cwd();prism=repo/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1'
file=prism/'ray_traces_all_conditions.csv'
assert hashlib.sha256(file.read_bytes()).hexdigest()=='fd38ece616f8bf91845dcb49ac642a9f9922ff05bdca1fcb97af5f8dbc4fb36b'
paper=json.loads((repo/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json').read_text(encoding='utf-8'))
geom=json.loads((prism/'optical_geometry.json').read_text(encoding='utf-8'))
rows=[];keys=[];idx={};info={}
with file.open(encoding='utf-8-sig',newline='') as f:
 for r in csv.DictReader(f):
  if r['condition']!='dispersive_CaF2':continue
  k=(int(r['order']),r['entry_id'])
  if k not in idx:idx[k]=len(idx);info[k]=r;keys.append(k)
  rows.append([*[float(r['face2_'+a+'_mm']) for a in 'xyz'],*[float(r['face2_out_'+a]) for a in 'LMN']])
data=np.asarray(rows).reshape(len(keys),25,6);positions=data[:,:,:3];directions=data[:,:,3:]
unit=lambda x:x/np.linalg.norm(x)
z=unit(np.asarray(paper['camera_axis']));main=unit(np.asarray(paper['camera_main']));cross=unit(np.cross(z,main));c2=np.asarray(geom['prism']['faces'][1]['center_design_mm'])
cm=c2+350*z
results=[]
for orientation in ['main','cross']:
 for offset in [30.,35.,40.]:
  ex=main if orientation=='main' else cross;ey=unit(np.cross(z,ex));Q=np.column_stack([ex,ey,z])
  f=(300+math.sqrt(300**2-offset**2))/2;R=-2*f;sag=-offset**2/(4*f)
  vertex=cm-offset*ex-sag*z;focus=vertex-f*z
  p=(positions-vertex)@Q;v=directions@Q
  A=v[:,:,0]**2+v[:,:,1]**2;B=2*(p[:,:,0]*v[:,:,0]+p[:,:,1]*v[:,:,1])+4*f*v[:,:,2];C=p[:,:,0]**2+p[:,:,1]**2+4*f*p[:,:,2]
  disc=B*B-4*A*C;assert disc.min()>0
  q=-.5*(B+np.sign(B)*np.sqrt(disc));t1=q/np.where(A==0,np.nan,A);t2=C/q
  t=np.minimum(np.where(t1>0,t1,np.inf),np.where(t2>0,t2,np.inf));assert np.all(np.isfinite(t))
  hit=p+t[:,:,None]*v
  clear_radius=np.sqrt((hit[:,:,0]-offset)**2+hit[:,:,1]**2).max()
  n=np.stack([hit[:,:,0]/(2*f),hit[:,:,1]/(2*f),np.ones_like(t)],axis=-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
  out=v-2*np.sum(v*n,axis=-1,keepdims=True)*n
  hit=vertex+hit@Q.T;out=out@Q.T
  axis=unit(focus-cm);mx=unit(main-np.dot(main,axis)*axis);cy=unit(np.cross(axis,mx))
  def image(par,return_vectors=False):
   center=focus+par[0]*axis;N=unit(axis+par[1]*mx+par[2]*cy)
   u=unit(mx-np.dot(mx,N)*N);w=unit(np.cross(N,u))
   dist=np.sum((center-hit)*N,axis=-1)/np.sum(out*N,axis=-1)
   pts=hit+dist[:,:,None]*out-center
   xy=np.stack([pts@u,pts@w],axis=-1)
   if return_vectors:return xy,center,N,u,w,float(dist.min())
   residual=(xy-xy.mean(axis=1,keepdims=True)).reshape(-1)
   return residual
  opt=least_squares(image,[0,0,0],bounds=([-5,-.1,-.1],[5,.1,.1]),diff_step=1e-4,ftol=1e-9,xtol=1e-9,gtol=1e-9,max_nfev=30)
  xy,fc,fn,fx,fy,tmin=image(opt.x,True);cent=xy.mean(axis=1);wid=np.ptp(xy,axis=1)
  gaps=[]
  for k,i in idx.items():
   r=info[k]
   if r['sample_kind']!='matched_q':continue
   m=k[0];mlo=int(r['adjacent_m'])
   if m!=mlo:continue
   j=idx[(m+1,k[1])]
   delta=cent[j]-cent[i]
   # Initial common-q geometric cross interval check; final native review must
   # compare the real traces at common main-image coordinate.
   gap=abs(delta[1])-.5*(wid[i,1]+wid[j,1]);gaps.append((gap,m,float(r['wavelength_nm'])))
  sensor_mid=.5*(cent.min(axis=0)+cent.max(axis=0))
  sensor_center=fc+sensor_mid[0]*fx+sensor_mid[1]*fy
  incoming_t=np.sum((sensor_center-positions)*fn,axis=-1)/np.sum(directions*fn,axis=-1)
  mirror_t=np.sum((hit-positions)*directions,axis=-1)
  crossing=positions+incoming_t[:,:,None]*directions-sensor_center
  blocked=(incoming_t>0)&(incoming_t<mirror_t)&(np.abs(crossing@fx)<=13.824)&(np.abs(crossing@fy)<=13.824)
  result={'sampled_detector_obstruction_count':int(blocked.sum()),'sensor_center_design_mm':sensor_center.tolist(),'sensor_center_shift_main_cross_mm':sensor_mid.tolist(),'orientation':orientation,'offset_mm':offset,'parent_f_mm':f,'radius_mm':R,'conic':-1.,'vertex_design_mm':vertex.tolist(),'axis_in_design':z.tolist(),'ex_design':ex.tolist(),'ey_design':ey.tolist(),'patch_center_design_mm':cm.tolist(),'focus_design_mm':focus.tolist(),'camera_entry_distance_from_nominal_exit_mm':350.,'required_sampled_clear_radius_mm':float(clear_radius),'candidate_clear_diameter_mm':75.,'best_flat_plane_parameters_mm_slope':opt.x.tolist(),'plane_center_design_mm':fc.tolist(),'plane_normal_design':fn.tolist(),'plane_main_design':fx.tolist(),'plane_cross_design':fy.tolist(),'min_positive_focus_path_mm':tmin,'max_spot_width_main_cross_mm':wid.max(axis=0).tolist(),'95percentile_spot_width_main_cross_mm':np.percentile(wid,95,axis=0).tolist(),'format_center_width_main_cross_mm':np.ptp(cent,axis=0).tolist(),'minimum_sampled_geometric_cross_edge_gap_mm':min(gaps)[0],'worst_gap_case':min(gaps),'rms_spot_residual_mm':float(np.sqrt(np.mean(opt.fun**2))),'status':'INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE'}
  results.append(result)
report={'input_native_csv_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'bundles':len(keys),'pupil_rays_per_bundle':25,'screen_candidates':results,'assumptions':'Independent quadric intersection/reflection of stored native prism outputs; geometric point source only, no slit/diffraction/pixel response/obstruction validation. All candidates have an explicit physical OAP conic; a single fixed optimized flat focal plane per candidate.'}
print(json.dumps(report,indent=2))

```

## Actual output

```json
{
  "input_native_csv_sha256": "fd38ece616f8bf91845dcb49ac642a9f9922ff05bdca1fcb97af5f8dbc4fb36b",
  "bundles": 1134,
  "pupil_rays_per_bundle": 25,
  "screen_candidates": [
    {
      "sampled_detector_obstruction_count": 7,
      "sensor_center_design_mm": [
        95.6078296982651,
        58.491753780863185,
        133.8804980666015
      ],
      "sensor_center_shift_main_cross_mm": [
        0.12280956769571993,
        -0.01762947483242705
      ],
      "orientation": "main",
      "offset_mm": 30.0,
      "parent_f_mm": 299.248115565993,
      "radius_mm": -598.496231131986,
      "conic": -1.0,
      "vertex_design_mm": [
        266.0782610333863,
        241.31343754597785,
        298.653697630628
      ],
      "axis_in_design": [
        0.5696208207788382,
        0.6106947182664545,
        0.5500764325225164
      ],
      "ex_design": [
        0.6946583704589973,
        0.0,
        -0.7193398003386512
      ],
      "ey_design": [
        -0.43929701670566024,
        0.7918661257317778,
        -0.4242241978388917
      ],
      "patch_center_design_mm": [
        286.4897231187263,
        240.854265693383,
        276.6599097133407
      ],
      "focus_design_mm": [
        95.62030382816474,
        58.56419391863636,
        134.0443617810009
      ],
      "camera_entry_distance_from_nominal_exit_mm": 350.0,
      "required_sampled_clear_radius_mm": 31.575358391143837,
      "candidate_clear_diameter_mm": 75.0,
      "best_flat_plane_parameters_mm_slope": [
        0.12989976085227897,
        -0.0024179943903276024,
        -0.0195578342502443
      ],
      "plane_center_design_mm": [
        95.53765752176521,
        58.48526246287208,
        133.98260936243346
      ],
      "plane_normal_design": [
        -0.6462311508655812,
        -0.5918838009754236,
        -0.48172488600219904
      ],
      "plane_main_design": [
        0.632653838395087,
        -0.06250054835650688,
        -0.7719085452429576
      ],
      "plane_cross_design": [
        0.42677209423169826,
        -0.8035964457350601,
        0.4148473598651309
      ],
      "min_positive_focus_path_mm": 298.98738424476886,
      "max_spot_width_main_cross_mm": [
        0.07990013923334693,
        0.06667391750863416
      ],
      "95percentile_spot_width_main_cross_mm": [
        0.05786868600486043,
        0.05383927057597582
      ],
      "format_center_width_main_cross_mm": [
        13.864664651409457,
        23.46262147754854
      ],
      "minimum_sampled_geometric_cross_edge_gap_mm": 0.051479603685638864,
      "worst_gap_case": [
        0.051479603685638864,
        44,
        588.3886472901999
      ],
      "rms_spot_residual_mm": 0.010435997971168091,
      "status": "INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE"
    },
    {
      "sampled_detector_obstruction_count": 0,
      "sensor_center_design_mm": [
        92.44645296686238,
        58.82323527335643,
        137.77274824705017
      ],
      "sensor_center_shift_main_cross_mm": [
        0.12927196526769258,
        -0.01771502425668192
      ],
      "orientation": "main",
      "offset_mm": 35.0,
      "parent_f_mm": 298.9756691543958,
      "radius_mm": -597.9513383087916,
      "conic": -1.0,
      "vertex_design_mm": [
        262.7601603296835,
        241.4798191305509,
        302.4002629824662
      ],
      "axis_in_design": [
        0.5696208207788382,
        0.6106947182664545,
        0.5500764325225164
      ],
      "ex_design": [
        0.6946583704589973,
        0.0,
        -0.7193398003386512
      ],
      "ey_design": [
        -0.43929701670566024,
        0.7918661257317778,
        -0.4242241978388917
      ],
      "patch_center_design_mm": [
        286.4897231187263,
        240.854265693383,
        276.6599097133407
      ],
      "focus_design_mm": [
        92.45739427305418,
        58.896957087782454,
        137.94079348298402
      ],
      "camera_entry_distance_from_nominal_exit_mm": 350.0,
      "required_sampled_clear_radius_mm": 31.56762317436719,
      "candidate_clear_diameter_mm": 75.0,
      "best_flat_plane_parameters_mm_slope": [
        0.12957102876768664,
        -0.002381267965877162,
        -0.02170751114667876
      ],
      "plane_center_design_mm": [
        92.3735910448451,
        58.81836910222303,
        137.88088022098498
      ],
      "plane_normal_design": [
        -0.6576383063018436,
        -0.5890248271143618,
        -0.4696398738686257
      ],
      "plane_main_design": [
        0.6218949973380871,
        -0.07265021463724475,
        -0.7797233859510839
      ],
      "plane_cross_design": [
        0.42515699496809783,
        -0.8048426550301981,
        0.4140891573968563
      ],
      "min_positive_focus_path_mm": 298.8307376118516,
      "max_spot_width_main_cross_mm": [
        0.08918237969669818,
        0.07467061137511877
      ],
      "95percentile_spot_width_main_cross_mm": [
        0.0654873569325015,
        0.060358075128065014
      ],
      "format_center_width_main_cross_mm": [
        13.86412644556586,
        23.4640336991311
      ],
      "minimum_sampled_geometric_cross_edge_gap_mm": 0.04357552662738229,
      "worst_gap_case": [
        0.04357552662738229,
        44,
        588.3886472901999
      ],
      "rms_spot_residual_mm": 0.011941313070159047,
      "status": "INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE"
    },
    {
      "sampled_detector_obstruction_count": 0,
      "sensor_center_design_mm": [
        89.33342399311836,
        59.206570994193996,
        141.71172595445353
      ],
      "sensor_center_shift_main_cross_mm": [
        0.13575371327961427,
        -0.01780024382641976
      ],
      "orientation": "main",
      "offset_mm": 40.0,
      "parent_f_mm": 298.660687473185,
      "radius_mm": -597.32137494637,
      "conic": -1.0,
      "vertex_design_mm": [
        259.46628860117016,
        241.672176779617,
        306.1702259836698
      ],
      "axis_in_design": [
        0.5696208207788382,
        0.6106947182664545,
        0.5500764325225164
      ],
      "ex_design": [
        0.6946583704589973,
        0.0,
        -0.7193398003386512
      ],
      "ey_design": [
        -0.43929701670566024,
        0.7918661257317778,
        -0.4242241978388917
      ],
      "patch_center_design_mm": [
        286.4897231187263,
        240.854265693383,
        276.6599097133407
      ],
      "focus_design_mm": [
        89.34294266832242,
        59.281672385914646,
        141.884020483698
      ],
      "camera_entry_distance_from_nominal_exit_mm": 350.0,
      "required_sampled_clear_radius_mm": 31.559862986316055,
      "candidate_clear_diameter_mm": 75.0,
      "best_flat_plane_parameters_mm_slope": [
        0.1292193451121612,
        -0.002349712090209797,
        -0.023857482660666895
      ],
      "plane_center_design_mm": [
        89.25802540878651,
        59.203463413922954,
        141.82596830988746
      ],
      "plane_normal_design": [
        -0.6688834934399557,
        -0.5859903574321083,
        -0.4573949859805533
      ],
      "plane_main_design": [
        0.6109369500067602,
        -0.08280270403043298,
        -0.7873371293935566
      ],
      "plane_cross_design": [
        0.4234984242237485,
        -0.8060763073070927,
        0.41338852364109413
      ],
      "min_positive_focus_path_mm": 298.67373728487235,
      "max_spot_width_main_cross_mm": [
        0.09849542686694779,
        0.08337190650932769
      ],
      "95percentile_spot_width_main_cross_mm": [
        0.0735018309473637,
        0.06804540232460354
      ],
      "format_center_width_main_cross_mm": [
        13.863585384759304,
        23.46555405525101
      ],
      "minimum_sampled_geometric_cross_edge_gap_mm": 0.03482054164862891,
      "worst_gap_case": [
        0.03482054164862891,
        44,
        588.3886472901999
      ],
      "rms_spot_residual_mm": 0.01347668384319594,
      "status": "INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE"
    },
    {
      "sampled_detector_obstruction_count": 0,
      "sensor_center_design_mm": [
        129.61152869787435,
        34.75630787449638,
        125.0454808628182
      ],
      "sensor_center_shift_main_cross_mm": [
        0.085547239599427,
        -0.04521446853056954
      ],
      "orientation": "cross",
      "offset_mm": 30.0,
      "parent_f_mm": 299.248115565993,
      "radius_mm": -598.496231131986,
      "conic": -1.0,
      "vertex_design_mm": [
        300.09692264832603,
        217.5574537740245,
        289.80022955563527
      ],
      "axis_in_design": [
        0.5696208207788382,
        0.6106947182664545,
        0.5500764325225164
      ],
      "ex_design": [
        -0.43929701670566024,
        0.7918661257317778,
        -0.4242241978388917
      ],
      "ey_design": [
        -0.6946583704589974,
        -1.1102230246251565e-16,
        0.7193398003386511
      ],
      "patch_center_design_mm": [
        286.4897231187263,
        240.854265693383,
        276.6599097133407
      ],
      "focus_design_mm": [
        129.63896544310447,
        34.808210146683024,
        125.19089370600815
      ],
      "camera_entry_distance_from_nominal_exit_mm": 350.0,
      "required_sampled_clear_radius_mm": 31.674486018242657,
      "candidate_clear_diameter_mm": 75.0,
      "best_flat_plane_parameters_mm_slope": [
        0.12460056118413022,
        0.010982730029076406,
        -0.005533586521369305
      ],
      "plane_center_design_mm": [
        129.573819801676,
        34.72263196618004,
        125.12798329135308
      ],
      "plane_normal_design": [
        -0.5179013587913077,
        -0.6827465953231936,
        -0.5153981656318776
      ],
      "plane_main_design": [
        0.7003881466067859,
        0.007498306734334741,
        -0.7137227889655965
      ],
      "plane_cross_design": [
        0.49115641770705654,
        -0.7306167681970521,
        0.47430423925415893
      ],
      "min_positive_focus_path_mm": 298.4903477265847,
      "max_spot_width_main_cross_mm": [
        0.07808812985521829,
        0.07596901296035696
      ],
      "95percentile_spot_width_main_cross_mm": [
        0.06349931463398573,
        0.05706965639541384
      ],
      "format_center_width_main_cross_mm": [
        13.878927116622052,
        23.456386810041572
      ],
      "minimum_sampled_geometric_cross_edge_gap_mm": 0.07274008609438631,
      "worst_gap_case": [
        0.07274008609438631,
        44,
        600.0
      ],
      "rms_spot_residual_mm": 0.010408533882672282,
      "status": "INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE"
    },
    {
      "sampled_detector_obstruction_count": 0,
      "sensor_center_design_mm": [
        132.1175633745497,
        31.132110579119583,
        127.46524220686092
      ],
      "sensor_center_shift_main_cross_mm": [
        0.0857569013935735,
        -0.04992209195973274
      ],
      "orientation": "cross",
      "offset_mm": 35.0,
      "parent_f_mm": 298.9756691543958,
      "radius_mm": -597.9513383087916,
      "conic": -1.0,
      "vertex_design_mm": [
        302.4485988804465,
        213.7645047299387,
        292.0712168949746
      ],
      "axis_in_design": [
        0.5696208207788382,
        0.6106947182664545,
        0.5500764325225164
      ],
      "ex_design": [
        -0.43929701670566024,
        0.7918661257317778,
        -0.4242241978388917
      ],
      "ey_design": [
        -0.6946583704589974,
        -1.1102230246251565e-16,
        0.7193398003386511
      ],
      "patch_center_design_mm": [
        286.4897231187263,
        240.854265693383,
        276.6599097133407
      ],
      "focus_design_mm": [
        132.1458328238172,
        31.18164268717024,
        127.61174739549244
      ],
      "camera_entry_distance_from_nominal_exit_mm": 350.0,
      "required_sampled_clear_radius_mm": 31.683386726266257,
      "candidate_clear_diameter_mm": 75.0,
      "best_flat_plane_parameters_mm_slope": [
        0.12335074609303237,
        0.013224599788468686,
        -0.005339070570371203
      ],
      "plane_center_design_mm": [
        132.0823713770746,
        31.095431772226576,
        127.5504633887401
      ],
      "plane_normal_design": [
        -0.5079256361388073,
        -0.695019503721045,
        -0.5088805730231215
      ],
      "plane_main_design": [
        0.701436128011282,
        0.009191223781807582,
        -0.7126730524763324
      ],
      "plane_cross_design": [
        0.4999989064723328,
        -0.7189321322995275,
        0.4828433313961438
      ],
      "min_positive_focus_path_mm": 298.2484817246363,
      "max_spot_width_main_cross_mm": [
        0.08718070375449738,
        0.0839760931299427
      ],
      "95percentile_spot_width_main_cross_mm": [
        0.07142012247159302,
        0.063704883668479
      ],
      "format_center_width_main_cross_mm": [
        13.881029557208354,
        23.45637877242323
      ],
      "minimum_sampled_geometric_cross_edge_gap_mm": 0.06576187116625754,
      "worst_gap_case": [
        0.06576187116625754,
        44,
        600.0
      ],
      "rms_spot_residual_mm": 0.011947695178295177,
      "status": "INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE"
    },
    {
      "sampled_detector_obstruction_count": 0,
      "sensor_center_design_mm": [
        134.67198726300245,
        27.55983422320616,
        129.9317338062241
      ],
      "sensor_center_shift_main_cross_mm": [
        0.08596602144498222,
        -0.05464192267207402
      ],
      "orientation": "cross",
      "offset_mm": 40.0,
      "parent_f_mm": 298.660687473185,
      "radius_mm": -597.32137494637,
      "conic": -1.0,
      "vertex_design_mm": [
        304.82450408775645,
        209.99753175034587,
        294.36560188367946
      ],
      "axis_in_design": [
        0.5696208207788382,
        0.6106947182664545,
        0.5500764325225164
      ],
      "ex_design": [
        -0.43929701670566024,
        0.7918661257317778,
        -0.4242241978388917
      ],
      "ey_design": [
        -0.6946583704589974,
        -1.1102230246251565e-16,
        0.7193398003386511
      ],
      "patch_center_design_mm": [
        286.4897231187263,
        240.854265693383,
        276.6599097133407
      ],
      "focus_design_mm": [
        134.7011581549087,
        27.607027356643528,
        130.07939638370766
      ],
      "camera_entry_distance_from_nominal_exit_mm": 350.0,
      "required_sampled_clear_radius_mm": 31.692314306136126,
      "candidate_clear_diameter_mm": 75.0,
      "best_flat_plane_parameters_mm_slope": [
        0.12206241349152613,
        0.015448969904247352,
        -0.0051418203301333955
      ],
      "plane_center_design_mm": [
        134.63939922630905,
        27.520262448037577,
        130.01975647961484
      ],
      "plane_normal_design": [
        -0.49779328317136046,
        -0.7071138018105262,
        -0.502187134959212
      ],
      "plane_main_design": [
        0.7024315524034257,
        0.01092403543745117,
        -0.7116674642260068
      ],
      "plane_cross_design": [
        0.5087157963122348,
        -0.7070153723497286,
        0.4912611340657671
      ],
      "min_positive_focus_path_mm": 298.00597656779223,
      "max_spot_width_main_cross_mm": [
        0.09628902065972866,
        0.09201080862858468
      ],
      "95percentile_spot_width_main_cross_mm": [
        0.07994123596343193,
        0.07035463712066904
      ],
      "format_center_width_main_cross_mm": [
        13.883202513427342,
        23.456369281830625
      ],
      "minimum_sampled_geometric_cross_edge_gap_mm": 0.0576891868747067,
      "worst_gap_case": [
        0.0576891868747067,
        44,
        600.0
      ],
      "rms_spot_residual_mm": 0.013517883823830706,
      "status": "INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE"
    }
  ],
  "assumptions": "Independent quadric intersection/reflection of stored native prism outputs; geometric point source only, no slit/diffraction/pixel response/obstruction validation. All candidates have an explicit physical OAP conic; a single fixed optimized flat focal plane per candidate."
}
```
