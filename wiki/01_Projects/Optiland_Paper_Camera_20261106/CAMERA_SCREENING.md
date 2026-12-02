# Camera candidate screening

Standard Python plus NumPy/SciPy in the project environment; no random numbers. Reads the accepted prism-output CSV, no native model is modified. Actual code saved here; extract this Python block and run from repository root. This is independent design screening, not accepted Optiland performance.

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
cm=c2+200*z
results=[]
for orientation in ['main','cross']:
 for offset in [30.,45.,60.]:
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
  result={'orientation':orientation,'offset_mm':offset,'parent_f_mm':f,'radius_mm':R,'conic':-1.,'vertex_design_mm':vertex.tolist(),'axis_in_design':z.tolist(),'ex_design':ex.tolist(),'ey_design':ey.tolist(),'patch_center_design_mm':cm.tolist(),'focus_design_mm':focus.tolist(),'camera_entry_distance_from_nominal_exit_mm':200.,'required_sampled_clear_radius_mm':float(clear_radius),'candidate_clear_diameter_mm':75.,'best_flat_plane_parameters_mm_slope':opt.x.tolist(),'plane_center_design_mm':fc.tolist(),'plane_normal_design':fn.tolist(),'plane_main_design':fx.tolist(),'plane_cross_design':fy.tolist(),'min_positive_focus_path_mm':tmin,'max_spot_width_main_cross_mm':wid.max(axis=0).tolist(),'95percentile_spot_width_main_cross_mm':np.percentile(wid,95,axis=0).tolist(),'format_center_width_main_cross_mm':np.ptp(cent,axis=0).tolist(),'minimum_sampled_geometric_cross_edge_gap_mm':min(gaps)[0],'worst_gap_case':min(gaps),'rms_spot_residual_mm':float(np.sqrt(np.mean(opt.fun**2))),'status':'INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE'}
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
      "orientation": "main",
      "offset_mm": 30.0,
      "parent_f_mm": 299.248115565993,
      "radius_mm": -598.496231131986,
      "conic": -1.0,
      "vertex_design_mm": [
        180.63513791656055,
        149.70922980600966,
        216.1422327522506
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
        201.04660000190057,
        149.25005795341482,
        194.14844483496327
      ],
      "focus_design_mm": [
        10.177180711338991,
        -33.040013821331826,
        51.53289690262349
      ],
      "camera_entry_distance_from_nominal_exit_mm": 200.0,
      "required_sampled_clear_radius_mm": 24.960973226380087,
      "candidate_clear_diameter_mm": 75.0,
      "best_flat_plane_parameters_mm_slope": [
        0.04095169292533535,
        0.0010111992326253879,
        -0.01452226289354504
      ],
      "plane_center_design_mm": [
        10.151125958513576,
        -33.06489744480735,
        51.51342907553914
      ],
      "plane_normal_design": [
        -0.641901655556427,
        -0.5961324754845578,
        -0.4822741297919379
      ],
      "plane_main_design": [
        0.634863615817958,
        -0.06046675789575349,
        -0.7702544777540243
      ],
      "plane_cross_design": [
        0.4300121555310575,
        -0.8006059223252282,
        0.4172765308920504
      ],
      "min_positive_focus_path_mm": 299.05733478844195,
      "max_spot_width_main_cross_mm": [
        0.06660332239627742,
        0.061217397013251684
      ],
      "95percentile_spot_width_main_cross_mm": [
        0.05460226528432543,
        0.050936520055233005
      ],
      "format_center_width_main_cross_mm": [
        13.863667054491604,
        23.45556655977776
      ],
      "minimum_sampled_geometric_cross_edge_gap_mm": 0.05672218127132567,
      "worst_gap_case": [
        0.05672218127132567,
        44,
        588.3886472901999
      ],
      "rms_spot_residual_mm": 0.010131729277438306,
      "status": "INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE"
    },
    {
      "orientation": "main",
      "offset_mm": 45.0,
      "parent_f_mm": 298.3028994996389,
      "radius_mm": -596.6057989992778,
      "conic": -1.0,
      "vertex_design_mm": [
        170.75367711120555,
        150.2864682653527,
        227.45227083907338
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
        201.04660000190057,
        149.25005795341482,
        194.14844483496327
      ],
      "focus_design_mm": [
        0.8341346575139426,
        -31.885536902645754,
        63.36287607118928
      ],
      "camera_entry_distance_from_nominal_exit_mm": 200.0,
      "required_sampled_clear_radius_mm": 24.941805875342464,
      "candidate_clear_diameter_mm": 75.0,
      "best_flat_plane_parameters_mm_slope": [
        0.03989404939089353,
        0.0011062502243608197,
        -0.020967261368645476
      ],
      "plane_center_design_mm": [
        0.8075103709102042,
        -31.909624343871208,
        63.34548418472301
      ],
      "plane_normal_design": [
        -0.6757715492955878,
        -0.5871539802271785,
        -0.4456265439423726
      ],
      "plane_main_design": [
        0.6021036561823431,
        -0.09095486727521757,
        -0.7932202716338018
      ],
      "plane_cross_design": [
        0.425210536528078,
        -0.8043490632942454,
        0.4149922698113476
      ],
      "min_positive_focus_path_mm": 298.6151010616913,
      "max_spot_width_main_cross_mm": [
        0.09416249267053711,
        0.0883406220791354
      ],
      "95percentile_spot_width_main_cross_mm": [
        0.07881506265808547,
        0.07448040586992839
      ],
      "format_center_width_main_cross_mm": [
        13.863666505634356,
        23.459303406891912
      ],
      "minimum_sampled_geometric_cross_edge_gap_mm": 0.029900783184568347,
      "worst_gap_case": [
        0.029900783184568347,
        44,
        588.3886472901999
      ],
      "rms_spot_residual_mm": 0.014829626946824426,
      "status": "INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE"
    },
    {
      "orientation": "main",
      "offset_mm": 60.0,
      "parent_f_mm": 296.9693845669907,
      "radius_mm": -593.9387691339814,
      "conic": -1.0,
      "vertex_design_mm": [
        161.09339942477652,
        151.10083879145043,
        238.97590298101977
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
        201.04660000190057,
        149.25005795341482,
        194.14844483496327
      ],
      "focus_design_mm": [
        -8.066545158459178,
        -30.256795850450345,
        75.6200433500023
      ],
      "camera_entry_distance_from_nominal_exit_mm": 200.0,
      "required_sampled_clear_radius_mm": 24.922411066564337,
      "candidate_clear_diameter_mm": 75.0,
      "best_flat_plane_parameters_mm_slope": [
        0.03865104616450282,
        0.001132439415462171,
        -0.02741594017488368
      ],
      "plane_center_design_mm": [
        -8.093486631216503,
        -30.279922942761072,
        75.60477252761031
      ],
      "plane_normal_design": [
        -0.7081792557024975,
        -0.5765677272214271,
        -0.40749453704236865
      ],
      "plane_main_design": [
        0.5675012890935291,
        -0.1214863391342437,
        -0.8143607040378006
      ],
      "plane_cross_design": [
        0.4200290807430352,
        -0.8079670323289667,
        0.4132370336739961
      ],
      "min_positive_focus_path_mm": 298.16868453045873,
      "max_spot_width_main_cross_mm": [
        0.12245919985154075,
        0.11616939378559543
      ],
      "95percentile_spot_width_main_cross_mm": [
        0.10391526039352539,
        0.09857024170566397
      ],
      "format_center_width_main_cross_mm": [
        13.86363878534764,
        23.464023605021655
      ],
      "minimum_sampled_geometric_cross_edge_gap_mm": 0.002225072579776999,
      "worst_gap_case": [
        0.002225072579776999,
        44,
        588.3886472901999
      ],
      "rms_spot_residual_mm": 0.01966479294471256,
      "status": "INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE"
    },
    {
      "orientation": "cross",
      "offset_mm": 30.0,
      "parent_f_mm": 299.248115565993,
      "radius_mm": -598.496231131986,
      "conic": -1.0,
      "vertex_design_mm": [
        214.65379953150028,
        125.95324603405632,
        207.2887646772578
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
        201.04660000190057,
        149.25005795341482,
        194.14844483496327
      ],
      "focus_design_mm": [
        44.19584232627872,
        -56.795997593285165,
        42.67942882763069
      ],
      "camera_entry_distance_from_nominal_exit_mm": 200.0,
      "required_sampled_clear_radius_mm": 25.03885430543304,
      "candidate_clear_diameter_mm": 75.0,
      "best_flat_plane_parameters_mm_slope": [
        0.03561421706105624,
        0.014348099623382533,
        -0.0004147422355430175
      ],
      "plane_center_design_mm": [
        44.177221936511884,
        -56.82045815644121,
        42.66144732625032
      ],
      "plane_normal_design": [
        -0.5130208890759759,
        -0.6864480249209685,
        -0.5153626649785535
      ],
      "plane_main_design": [
        0.7020907449110321,
        0.009849223800752382,
        -0.7120193668017709
      ],
      "plane_cross_design": [
        0.49384021027248015,
        -0.7271121659500852,
        0.47689594760849924
      ],
      "min_positive_focus_path_mm": 298.61968979801185,
      "max_spot_width_main_cross_mm": [
        0.07451438309454517,
        0.05921950993643499
      ],
      "95percentile_spot_width_main_cross_mm": [
        0.06384864461356599,
        0.05419189977948058
      ],
      "format_center_width_main_cross_mm": [
        13.87476379105168,
        23.450604374693697
      ],
      "minimum_sampled_geometric_cross_edge_gap_mm": 0.05505357136584621,
      "worst_gap_case": [
        0.05505357136584621,
        44,
        600.0
      ],
      "rms_spot_residual_mm": 0.010865567484717505,
      "status": "INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE"
    },
    {
      "orientation": "cross",
      "offset_mm": 45.0,
      "parent_f_mm": 298.3028994996389,
      "radius_mm": -596.6057989992778,
      "conic": -1.0,
      "vertex_design_mm": [
        221.78166953361514,
        114.6524926074227,
        214.1720687265842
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
        201.04660000190057,
        149.25005795341482,
        194.14844483496327
      ],
      "focus_design_mm": [
        51.86212707992354,
        -67.51951256057576,
        50.0826739587001
      ],
      "camera_entry_distance_from_nominal_exit_mm": 200.0,
      "required_sampled_clear_radius_mm": 25.059021814035756,
      "candidate_clear_diameter_mm": 75.0,
      "best_flat_plane_parameters_mm_slope": [
        0.03174230006819798,
        0.020978484800425183,
        0.00022175657112476378
      ],
      "plane_center_design_mm": [
        51.846342218906855,
        -67.54244844308546,
        50.06743069560439
      ],
      "plane_normal_design": [
        -0.4824872632043296,
        -0.7225595376207057,
        -0.4950896438413431
      ],
      "plane_main_design": [
        0.7049330635771879,
        0.015158203904668557,
        -0.7091118421871581
      ],
      "plane_cross_design": [
        0.5198801945845566,
        -0.6911424914210792,
        0.5020424681548237
      ],
      "min_positive_focus_path_mm": 298.0377230100759,
      "max_spot_width_main_cross_mm": [
        0.10325092371375177,
        0.08638030952525177
      ],
      "95percentile_spot_width_main_cross_mm": [
        0.08913118331519465,
        0.07847930152362216
      ],
      "format_center_width_main_cross_mm": [
        13.881299720309691,
        23.450399333944375
      ],
      "minimum_sampled_geometric_cross_edge_gap_mm": 0.029676747562128902,
      "worst_gap_case": [
        0.029676747562128902,
        45,
        588.0980849952417
      ],
      "rms_spot_residual_mm": 0.015697625017417786,
      "status": "INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE"
    },
    {
      "orientation": "cross",
      "offset_mm": 60.0,
      "parent_f_mm": 296.9693845669907,
      "radius_mm": -593.9387691339814,
      "conic": -1.0,
      "vertex_design_mm": [
        229.13072265465598,
        103.58887124754374,
        221.26896683103422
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
        201.04660000190057,
        149.25005795341482,
        194.14844483496327
      ],
      "focus_design_mm": [
        59.970778071420284,
        -77.76876339435704,
        57.91310720001675
      ],
      "camera_entry_distance_from_nominal_exit_mm": 200.0,
      "required_sampled_clear_radius_mm": 25.07943314948985,
      "candidate_clear_diameter_mm": 75.0,
      "best_flat_plane_parameters_mm_slope": [
        0.027518707951357732,
        0.027396404809043214,
        0.0008882650319695722
      ],
      "plane_center_design_mm": [
        59.95783732361127,
        -77.78958760983747,
        57.90061046511998
      ],
      "plane_normal_design": [
        -0.45056883858575386,
        -0.7570257454184761,
        -0.47318045444532647
      ],
      "plane_main_design": [
        0.7072629752156867,
        0.020739775590359416,
        -0.7066462662446582
      ],
      "plane_cross_design": [
        0.5447630728899857,
        -0.6530558034977274,
        0.526071584419267
      ],
      "min_positive_focus_path_mm": 297.4494219775962,
      "max_spot_width_main_cross_mm": [
        0.1324959383441353,
        0.11421607222845509
      ],
      "95percentile_spot_width_main_cross_mm": [
        0.11477888522257274,
        0.10347539172405425
      ],
      "format_center_width_main_cross_mm": [
        13.888415116277036,
        23.45019541606126
      ],
      "minimum_sampled_geometric_cross_edge_gap_mm": 0.002757775045566291,
      "worst_gap_case": [
        0.002757775045566291,
        45,
        588.0980849952417
      ],
      "rms_spot_residual_mm": 0.020655835128203258,
      "status": "INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE"
    }
  ],
  "assumptions": "Independent quadric intersection/reflection of stored native prism outputs; geometric point source only, no slit/diffraction/pixel response/obstruction validation. All candidates have an explicit physical OAP conic; a single fixed optimized flat focal plane per candidate."
}
```

The initial wrapper printed the complete result but lacked json in its outer saving namespace. This output was reproduced from the saved identical code to preserve it; no native model was rerun.
