# Final independent native prism review, version2

Adds an independent grating-local coordinate check to the preserved first review. Executed successfully on corrected outputs; supersedes the initial review for final acceptance. Reproduce by extracting the Python block and running from repository root with work/06_environment/open_optics_validation_20261001/Scripts/python.exe. Standard library only; no random numbers or target-file writes.

```python
from pathlib import Path
import csv,json,math,hashlib
repo=Path.cwd();source=repo/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1'
p=json.loads((source/'results_v3/system_parameters_v3.json').read_text(encoding='utf-8'))
mat=json.loads((source/'material_caf2_2014.json').read_text(encoding='utf-8'))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def add(a,b):return [x+y for x,y in zip(a,b)]
def scale(a,t):return [x*t for x in a]
def sub(a,b):return add(a,scale(b,-1))
def norm(a):return math.sqrt(dot(a,a))
def unit(a):return scale(a,1/norm(a))
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def index(lam):
    w2=(lam/1000.)**2
    return math.sqrt(1+sum(A*w2/(w2-B) for A,B in zip(mat['A'],mat['B_um2'])))
def snell(s,N,nin,nout):
    ci=dot(s,N)
    assert ci>0
    t=scale(sub(s,scale(N,ci)),nin/nout)
    q=1-dot(t,t)
    assert q>=0
    return add(t,scale(N,math.sqrt(q)))
h1,h2=p['prism_forward_normals'];si=p['collimated_incident_direction'];sg=p['reference_grating_out'];d_nm=1e6/p['parameters']['line_density_per_mm']
def grating(product):
    x=si[0]+product/d_nm;y=si[1]
    return [x,y,math.sqrt(1-x*x-y*y)]
def prism(s,lam,constant=None):
    n=index(lam) if constant is None else constant
    return snell(snell(s,h1,1.,n),h2,n,1.)
axis=p['camera_axis'];main=p['camera_main'];cx=p['camera_cross']
assert abs(dot(axis,main))<1e-10 and abs(dot(axis,cx))<1e-10
slope=lambda s:dot(s,cx)/dot(s,axis)

from collections import defaultdict
modelbase=repo/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1'
geom=json.loads((modelbase/'optical_geometry.json').read_text(encoding='utf-8'))
H=geom['frame_mapping_optiland_to_design'];faces=geom['prism']['faces']
c1=scale(sg,80.);n400=index(400.);inside=snell(sg,h1,1.,n400);c2=add(c1,scale(inside,45.))
assert norm(sub(c1,faces[0]['center_design_mm']))<1e-10 and norm(sub(c2,faces[1]['center_design_mm']))<1e-10
for normal,face in zip([h1,h2],faces):assert norm(sub(normal,face['normal_design']))<1e-12
ob=geom['observation_plane'];axis=ob['normal_design'];main=ob['main_axis_design'];cx=ob['cross_axis_design'];pc=ob['center_design_mm']
expected_axis=snell(inside,h2,n400,1.)
assert norm(sub(axis,expected_axis))<1e-12 and norm(sub(pc,add(c2,scale(axis,100.))))<1e-10
assert all(abs(dot(a,b))<1e-12 for a,b in [(axis,main),(axis,cx),(main,cx)])
intervals={}
with (source/'results_v3/order_intervals_v3.csv').open(encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f):intervals[int(r['order'])]=(float(r['lambda_min_nm']),float(r['lambda_max_nm']))
errs=defaultdict(float);groups={};counts=defaultdict(int);tested_input=set();blocked_input_segments=0
def err(key,value):errs[key]=max(errs[key],abs(value))
def v(row,keys):return [float(row[k]) for k in keys]
def xyz(row,label):return v(row,[label+'_'+a+'_mm' for a in 'xyz'])
def dirs(row,label):return v(row,[label+'_out_'+a for a in 'LMN'])
file=modelbase/'ray_traces_all_conditions.csv'
with file.open(encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f):
        condition=r['condition'];m=int(r['order']);lam=float(r['wavelength_nm']);u=float(r['pupil_x_mm']);w=float(r['pupil_y_mm'])
        assert 200-1e-10<=lam<=600+1e-10 and math.hypot(u,w)<=12.5+1e-10
        assert intervals[m][0]-1e-10<=lam<=intervals[m][1]+1e-10
        counts[condition]+=1
        src=xyz(r,'source');gpos=xyz(r,'grating');gd=dirs(r,'grating')
        expected_src=[dot(a,[u,w,-20.]) for a in H]
        err('source_position_mm',norm(sub(src,expected_src)))
        t=-src[2]/si[2];assert t>0
        err('grating_position_mm',norm(sub(gpos,add(src,scale(si,t)))))
        if (u,w) not in tested_input:
            tested_input.add((u,w))
            for face in faces:
                N=face['normal_design'];denom=dot(si,N)
                if abs(denom)>1e-12:
                    tf=dot(sub(face['center_design_mm'],src),N)/denom
                    if 0<tf<t:
                        pt=add(src,scale(si,tf));rel=sub(pt,face['center_design_mm'])
                        if abs(dot(rel,face['local_u_design']))<=25 and abs(dot(rel,face['local_v_design']))<=20:blocked_input_segments+=1

        expected_g=grating(m*lam)
        err('grating_direction',norm(sub(gd,expected_g)))
        assert float(r['intensity_after_grating'])>0
        err('grating_local_coordinate_mm',float(r['grating_x_local_mm'])-gpos[0])
        err('grating_local_coordinate_mm',float(r['grating_y_local_mm'])-gpos[1])
        nc=index(lam);err('material_reference_index',float(r['n_CaF2_reference'])-nc)
        adopted=nc if condition=='dispersive_CaF2' else n400
        loc=[];end=gpos;out=gd
        if condition!='no_prism':
            err('adopted_index',float(r['n_used_for_trace'])-adopted)
            for k,(center,N,nin,nout) in enumerate([(c1,h1,1.,adopted),(c2,h2,adopted,1.)],1):
                hit=xyz(r,'face'+str(k));dout=dirs(r,'face'+str(k))
                length=dot(sub(center,end),N)/dot(out,N);assert length>0
                expect_hit=add(end,scale(out,length));expect_out=snell(out,N,nin,nout)
                err('face'+str(k)+'_position_mm',norm(sub(hit,expect_hit)))
                err('face'+str(k)+'_direction',norm(sub(dout,expect_out)))
                err('direction_unit_norm',norm(dout)-1)
                assert all(math.isfinite(a) for a in hit+dout) and float(r['intensity_after_face'+str(k)])>0
                axes=[faces[k-1]['local_u_design'],faces[k-1]['local_v_design']]
                local=[dot(sub(hit,center),a) for a in axes]
                for val,letter in zip(local,'uv'):err('face_local_mm',val-float(r[f'face{k}_{letter}_local_mm']))
                loc.extend(local);end=hit;out=dout
        else:loc=[float('nan')]*4
        length=dot(sub(pc,end),axis)/dot(out,axis);assert length>0
        on_plane=add(end,scale(out,length));delta=sub(on_plane,pc)
        obs=[dot(delta,cx),dot(delta,main)]
        err('observation_plane_mm',max(abs(obs[0]-float(r['observation_cross_mm'])),abs(obs[1]-float(r['observation_main_mm']))))
        key=(condition,m,r['entry_id'])
        if key not in groups:groups[key]={'rows':[],'meta':r,'out':out,'gdir':gd}
        gr=groups[key];gr['rows'].append([u,w]+obs+loc+[float(r['grating_x_local_mm']),float(r['grating_y_local_mm'])])
        err('bundle_direction_spread',norm(sub(out,gr['out'])))
assert blocked_input_segments==0
assert set(counts)=={'no_prism','constant_index','dispersive_CaF2'}
assert max(errs.values())<2e-9,dict(errs)
margin=defaultdict(lambda:float('inf'));max_affine=0.
for key,gp in groups.items():
    rr=gp['rows'];assert len(rr)==25
    center=next(x for x in rr if abs(x[0])+abs(x[1])<1e-10)
    eu=next(x for x in rr if abs(x[0]-12.5)+abs(x[1])<1e-10)
    ev=next(x for x in rr if abs(x[0])+abs(x[1]-12.5)<1e-10)
    coeff=[];bounds=[]
    for j in range(2,10):
        if not math.isfinite(center[j]):coeff.append(None);bounds.append(None);continue
        a=(eu[j]-center[j])/12.5;b=(ev[j]-center[j])/12.5
        residual=max(abs(x[j]-center[j]-a*x[0]-b*x[1]) for x in rr)
        max_affine=max(max_affine,residual);half=12.5*math.hypot(a,b)
        coeff.append([a,b]);bounds.append([center[j]-half,center[j]+half])
    assert max_affine<1e-8
    gp.update(center=center[2:4],B=coeff[:2],bounds=bounds)
    for idx,half,name in [(2,25.,'face1_u'),(3,20.,'face1_v'),(4,25.,'face2_u'),(5,20.,'face2_v'),(6,25.,'grating_x'),(7,20.,'grating_y')]:
        bd=bounds[idx]
        if bd is not None:
            mg=min(bd[0]+half,half-bd[1]);assert mg>0
            margin[(key[0],name)]=min(margin[(key[0],name)],mg)

def ellipse_radius(g,point):
    B=g['B'];dx=point[0]-g['center'][0];dy=point[1]-g['center'][1]
    det=B[0][0]*B[1][1]-B[0][1]*B[1][0];assert abs(det)>1e-8
    a=(dx*B[1][1]-dy*B[0][1])/det
    b=(B[0][0]*dy-B[1][0]*dx)/det
    return math.hypot(a,b)/12.5
pairgroups=defaultdict(list)
for key,gp in groups.items():
    if gp['meta']['sample_kind']=='matched_q':pairgroups[(key[0],key[2])].append((key[1],gp))
results=[];lookup={}
for (cond,entry),items in pairgroups.items():
    assert len(items)==2
    (m,a),(m2,b)=sorted(items,key=lambda x:x[0]);assert m2==m+1
    la=float(a['meta']['wavelength_nm']);lb=float(b['meta']['wavelength_nm']);q=m*la
    err('matched_product_nm',q-m2*lb)
    assert abs(q-float(a['meta']['q_nm']))<1e-9
    frac=float(a['meta']['q_fraction']);assert frac in [0.,.25,.5,.75,1.]
    qlo=max(m*intervals[m][0],m2*intervals[m2][0]);qhi=min(m*intervals[m][1],m2*intervals[m2][1])
    assert abs(q-(qlo+frac*(qhi-qlo)))<1e-8
    pre=math.atan2(norm(cross(a['gdir'],b['gdir'])),dot(a['gdir'],b['gdir']))
    err('pre_prism_angle_rad',pre)
    oa=a['out'];obv=b['out']
    dc=math.atan2(dot(obv,cx),dot(obv,axis))-math.atan2(dot(oa,cx),dot(oa,axis))
    sep=math.atan2(norm(cross(oa,obv)),dot(oa,obv))
    if cond!='dispersive_CaF2':assert abs(dc)<1e-12 and sep<1e-12
    else:assert dc>0 and sep>0
    ha=(a['bounds'][0][1]-a['bounds'][0][0])/2;hb=(b['bounds'][0][1]-b['bounds'][0][0])/2
    centersep=abs(a['center'][0]-b['center'][0]);gap=centersep-ha-hb
    radii=[ellipse_radius(a,b['center']),ellipse_radius(b,a['center'])]
    assert min(radii)<1.,'No positive-area overlap witness'
    rr={'condition':cond,'m1':m,'m2':m2,'fraction':frac,'lambda1_nm':la,'lambda2_nm':lb,'cross_angle_deg':math.degrees(dc),'total_angle_rad':sep,'f300_angular_equivalent_mm':300*abs(math.tan(dc)),'physical_cross_center_gap_mm':centersep,'full_beam_cross_widths_mm':[2*ha,2*hb],'physical_cross_envelope_gap_mm':gap,'center_containment_normalized_radii':radii,'pre_prism_angle_rad':pre}
    results.append(rr);lookup[(cond,m,frac)]=rr
with (modelbase/'matched_adjacent_order_separation.csv').open(encoding='utf-8-sig',newline='') as f:
    exported=list(csv.DictReader(f))
for r in exported:
    rr=lookup[(r['condition'],int(r['order_m']),float(r['q_fraction']))]
    for col,key in [('cross_angle_m_plus_1_minus_m_deg','cross_angle_deg'),('f300_cross_center_separation_mm','f300_angular_equivalent_mm'),('observation_plane_cross_center_separation_mm','physical_cross_center_gap_mm'),('cross_envelope_gap_mm','physical_cross_envelope_gap_mm')]:
        err('pair_export_residual',float(r[col])-rr[key])
    assert r['beam_area_overlap_confirmed']=='True'
assert len(exported)==1305 and len(results)==1305
per_condition={}
for cond in counts:
    subset=[r for r in results if r['condition']==cond];assert len(subset)==435
    assert sorted({r['m1'] for r in subset})==list(range(44,131))
    per_condition[cond]={'native_rows':counts[cond],'matched_cases':len(subset),'worst_cross_angle_case':min(subset,key=lambda r:abs(r['cross_angle_deg'])),'max_abs_cross_angle_deg':max(abs(r['cross_angle_deg']) for r in subset),'all_2d_overlap_confirmed':all(min(r['center_containment_normalized_radii'])<1 for r in subset),'max_normalized_overlap_witness':max(min(r['center_containment_normalized_radii']) for r in subset)}
assert max(v for k,v in errs.items() if k!='matched_product_nm')<2e-9,dict(errs)
models={}
for cond in counts:
    model=json.loads((modelbase/f'optiland_model_{cond}.json').read_text(encoding='utf-8'))
    ss=model['surface_group']['surfaces'];models[cond]=len(ss)
    assert len(ss)==(2 if cond=='no_prism' else 4)
    assert ss[1]['interaction_model']['type']=='ProjectReflectiveGratingInteraction'
report={'status':'PASS_L2_SCOPED','native_rows':sum(counts.values()),'unique_input_pupil_points_tested_for_early_prism_interception':len(tested_input),'blocked_input_segments':blocked_input_segments,'actual_prism_apex_deg':math.degrees(math.acos(dot(h1,h2))),'reference_incidence_deg':math.degrees(math.acos(dot(sg,h1))),'bundles':len(groups),'per_condition':per_condition,'max_independent_residuals':dict(errs),'full_disk_affine_fit_max_residual_mm':max_affine,'full_disk_minimum_face_margins_mm':{cond:{name:value for (c,name),value in margin.items() if c==cond} for cond in counts},'native_model_surface_counts':models,'input_native_csv_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'scope':'Native ideal plane/refraction model, same-m-lambda angular sorting and physical free-space beam overlap. No camera, slit PSF or instrument resolution acceptance.'}
manifest=json.loads((modelbase/'manifest.json').read_text(encoding='utf-8'))
for table,folder in [('inputs',repo),('outputs',modelbase)]:
    for entry in manifest[table]:
        artifact=folder/entry['path']
        assert artifact.resolve().is_relative_to(repo.resolve())
        assert artifact.stat().st_size==entry['bytes'],str(artifact)
        assert hashlib.sha256(artifact.read_bytes()).hexdigest()==entry['sha256'],str(artifact)
assert hashlib.sha256((modelbase/manifest['source_code']['path']).read_bytes()).hexdigest()==manifest['source_code']['sha256']
report.update(manifest_inputs_verified=len(manifest['inputs']),manifest_outputs_verified=len(manifest['outputs']),actual_source_sha256=manifest['source_code']['sha256'])
print(json.dumps(report,indent=2))

```

## Actual execution output

```json
{
  "status": "PASS_L2_SCOPED",
  "native_rows": 85050,
  "unique_input_pupil_points_tested_for_early_prism_interception": 25,
  "blocked_input_segments": 0,
  "actual_prism_apex_deg": 55.00000000000001,
  "reference_incidence_deg": 41.74168511043256,
  "bundles": 3402,
  "per_condition": {
    "no_prism": {
      "native_rows": 28350,
      "matched_cases": 435,
      "worst_cross_angle_case": {
        "condition": "no_prism",
        "m1": 44,
        "m2": 45,
        "fraction": 0.0,
        "lambda1_nm": 588.3886472901999,
        "lambda2_nm": 575.3133440170843,
        "cross_angle_deg": 0.0,
        "total_angle_rad": 0.0,
        "f300_angular_equivalent_mm": 0.0,
        "physical_cross_center_gap_mm": 0.0,
        "full_beam_cross_widths_mm": [
          29.463388333897427,
          29.463388333897427
        ],
        "physical_cross_envelope_gap_mm": -29.463388333897427,
        "center_containment_normalized_radii": [
          0.0,
          0.0
        ],
        "pre_prism_angle_rad": 0.0
      },
      "max_abs_cross_angle_deg": 1.2722218725854067e-14,
      "all_2d_overlap_confirmed": true,
      "max_normalized_overlap_witness": 1.5513876621598107e-14
    },
    "constant_index": {
      "native_rows": 28350,
      "matched_cases": 435,
      "worst_cross_angle_case": {
        "condition": "constant_index",
        "m1": 44,
        "m2": 45,
        "fraction": 0.0,
        "lambda1_nm": 588.3886472901999,
        "lambda2_nm": 575.3133440170843,
        "cross_angle_deg": 0.0,
        "total_angle_rad": 0.0,
        "f300_angular_equivalent_mm": 0.0,
        "physical_cross_center_gap_mm": 0.0,
        "full_beam_cross_widths_mm": [
          25.892956687404034,
          25.892956687404034
        ],
        "physical_cross_envelope_gap_mm": -25.892956687404034,
        "center_containment_normalized_radii": [
          0.0,
          0.0
        ],
        "pre_prism_angle_rad": 0.0
      },
      "max_abs_cross_angle_deg": 4.452805672896715e-14,
      "all_2d_overlap_confirmed": true,
      "max_normalized_overlap_witness": 1.3460081757625052e-14
    },
    "dispersive_CaF2": {
      "native_rows": 28350,
      "matched_cases": 435,
      "worst_cross_angle_case": {
        "condition": "dispersive_CaF2",
        "m1": 44,
        "m2": 45,
        "fraction": 1.0,
        "lambda1_nm": 600.0,
        "lambda2_nm": 586.6666666666666,
        "cross_angle_deg": 0.021540919478733336,
        "total_angle_rad": 0.0003759012405818464,
        "f300_angular_equivalent_mm": 0.11278799595730345,
        "physical_cross_center_gap_mm": 0.04189500524720491,
        "full_beam_cross_widths_mm": [
          26.048773671851745,
          26.04314515963525
        ],
        "physical_cross_envelope_gap_mm": -26.00406441049629,
        "center_containment_normalized_radii": [
          0.0033460609934061972,
          0.0033467889674027905
        ],
        "pre_prism_angle_rad": 0.0
      },
      "max_abs_cross_angle_deg": 0.0970117860578319,
      "all_2d_overlap_confirmed": true,
      "max_normalized_overlap_witness": 0.01541774910084797
    }
  },
  "max_independent_residuals": {
    "source_position_mm": 3.552713678800501e-15,
    "grating_position_mm": 1.735298323520279e-14,
    "grating_direction": 2.047338255141143e-15,
    "grating_local_coordinate_mm": 1.7763568394002505e-15,
    "material_reference_index": 0.0,
    "observation_plane_mm": 6.394884621840902e-14,
    "bundle_direction_spread": 0.0,
    "adopted_index": 0.0,
    "face1_position_mm": 6.174596954403704e-14,
    "face1_direction": 4.335559509131367e-16,
    "direction_unit_norm": 8.881784197001252e-16,
    "face_local_mm": 1.0658141036401503e-14,
    "face2_position_mm": 4.9227844771419234e-14,
    "face2_direction": 1.355199909595506e-15,
    "matched_product_nm": 7.275957614183426e-12,
    "pre_prism_angle_rad": 7.843099031870521e-16,
    "pair_export_residual": 1.0658141036401503e-13
  },
  "full_disk_affine_fit_max_residual_mm": 1.0402789740737717e-13,
  "full_disk_minimum_face_margins_mm": {
    "no_prism": {
      "grating_x": 7.0055432546784075,
      "grating_y": 7.2774910929059065
    },
    "constant_index": {
      "face1_u": 10.453418364591045,
      "face1_v": 2.642726697107598,
      "face2_u": 9.678776377498503,
      "face2_v": 2.6362129190945645,
      "grating_x": 7.0055432546784075,
      "grating_y": 7.2774910929059065
    },
    "dispersive_CaF2": {
      "face1_u": 10.453418364591045,
      "face1_v": 2.642726697107598,
      "face2_u": 9.6756153154626,
      "face2_v": 1.3580299882827944,
      "grating_x": 7.0055432546784075,
      "grating_y": 7.2774910929059065
    }
  },
  "native_model_surface_counts": {
    "no_prism": 2,
    "constant_index": 4,
    "dispersive_CaF2": 4
  },
  "input_native_csv_sha256": "fd38ece616f8bf91845dcb49ac642a9f9922ff05bdca1fcb97af5f8dbc4fb36b",
  "scope": "Native ideal plane/refraction model, same-m-lambda angular sorting and physical free-space beam overlap. No camera, slit PSF or instrument resolution acceptance.",
  "manifest_inputs_verified": 8,
  "manifest_outputs_verified": 17,
  "actual_source_sha256": "007c9874c1e172b38f4fb9c4e05a92de151eb8359d8e6f343964bdb3e094c3f6"
}
```

## Reproduce

From repository root, read this file, extract the first Python fenced block, and execute with work/06_environment/open_optics_validation_20261001/Scripts/python.exe. Standard library only, no seed, stdout JSON. Reads frozen V3 sources, native geometry/models, all-condition CSV, pair CSV and final manifest; writes no target files. The original review and its coordinate-check omission are preserved separately. Validation is L2 for the explicitly defined ideal geometric scope.
