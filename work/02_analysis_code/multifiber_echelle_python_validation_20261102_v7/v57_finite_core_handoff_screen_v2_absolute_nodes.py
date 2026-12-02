from __future__ import annotations
import json, hashlib, sys, time
from pathlib import Path
import numpy as np
CODE=Path(__file__).resolve().parent; ROOT=CODE.parents[2]
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
sys.path.insert(0,str(CODE)); import wavefront_huygens_pilot as w
SCHEDULE=json.loads((RES/'v57_fullband_lsf_candidate_schedule_20261103.json').read_text(encoding='utf-8'))
SRC=json.loads((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_text(encoding='utf-8'))['nodes']
DET=w.SURF['Fixed_8192_detector']; HALF=w.DET_HALF; PX=0.009
# For each detected order handoff, evaluate 37 physical v60 source nodes at left/mid/right,
# for changing order and its adjacent candidate order(s), chief direction only.
tasks={}
for h in SCHEDULE['handoff_transition_probes']:
    f=int(h['fiber']); m=int(h['order']); lo,hi=map(float,h['bracket_nm'])
    for lam in (lo,(lo+hi)/2,hi):
        # Keep transition scan to changing order and its immediate neighbors.
        for mm in (m-1,m,m+1):
            if 37 <= mm <= 111: tasks[(f,mm,round(lam,9))]=False
# Add the 50 lowest centerline margins, including adjacent orders, at each exact sample.
for x in SCHEDULE['lowest_centerline_margins_px']:
    f=int(x['fiber']);m=int(x['order']);lam=float(x['wavelength_nm'])
    for mm in (m-1,m,m+1):
        if 37 <= mm <= 111: tasks[(f,mm,lam)]=True
nodes={(f):sorted([r for r in SRC if int(r['fiber'])==f],key=lambda r:int(r['node'])) for f in range(1,6)}
def tr(origin,lam,m):
    try:q=w.trace_path(origin,[0.,0.,1.],lam/1000.,m)
    except Exception as e:return {'status':'exception','first_loss':'exception','error':str(e)}
    if q['status']!='ok': return {'status':q['status'],'first_loss':q.get('at')}
    den=float(DET['R'][:,2]@q['direction'])
    if abs(den)<1e-12:return {'status':'parallel','first_loss':'detector_plane'}
    t=float((DET['P']-q['p'])@DET['R'][:,2]/den)
    if t<=0:return {'status':'behind','first_loss':'detector_plane'}
    xy=(DET['R'].T@(q['p']+t*q['direction']-DET['P']))[:2]
    margin=float(HALF-max(abs(xy[0]),abs(xy[1])))
    return {'status':'detector_plane','first_loss':None if margin>=0 else 'active_detector_edge','xy_mm':xy.tolist(),'margin_mm':margin,'margin_px':margin/PX,'inside':margin>=0}
start=time.time(); rows=[]
for j,(f,m,lam) in enumerate(sorted(tasks),1):
    rr=[]
    nlist=nodes[f] if tasks[(f,m,lam)] else sorted(nodes[f],key=lambda q:abs(int(q['node'])-21))[:5]
    for q in nlist:
        # v60 field_x_mm/field_y_mm are already absolute object-space coordinates for this source node; do not subtract offset_x/y a second time.
        origin=np.array([float(q['field_x_mm']),float(q['field_y_mm']),0.])
        z=tr(origin,lam,m); z.update(node=int(q['node']),origin_mm=origin[:2].tolist()); rr.append(z)
    margins=[x['margin_px'] for x in rr if 'margin_px' in x]
    rows.append({'fiber':f,'order':m,'wavelength_nm':lam,'n_source_nodes':len(rr),'full_37_node_check':bool(tasks[(f,m,lam)]),'inside_count':sum(bool(x.get('inside')) for x in rr),'accept_fraction_equal_node_weight':sum(bool(x.get('inside')) for x in rr)/len(rr),'min_margin_px':min(margins) if margins else None,'max_margin_px':max(margins) if margins else None,'first_loss_counts':{k:sum(x.get('first_loss')==k for x in rr) for k in sorted(set(str(x.get('first_loss')) for x in rr))},'source_results':rr})
    if j%250==0: print(f'progress {j}/{len(tasks)} CPU/wall={time.time()-start:.1f}s',flush=True)
inputs={'schedule_sha256':hashlib.sha256((RES/'v57_fullband_lsf_candidate_schedule_20261103.json').read_bytes()).hexdigest().upper(),'source_nodes_sha256':hashlib.sha256((ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json').read_bytes()).hexdigest().upper(),'trace_code_sha256':hashlib.sha256((CODE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper(),'v57_zmx_sha256':'DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB'}
out={'identity':'v57 fixed candidate; finite-core center-ray geometric handoff screen','algorithm':'At each 0.25nm handoff left/mid/right, trace changing order ±1 using five spatial sentinel nodes (center and four extremes selected from v60 37-node stencil); at 50 lowest centerline margin wavelengths, trace m±1 using all 37 saved v60 nodes; source origins use field_x_mm/field_y_mm directly (absolute node coordinates); chief direction only; equal-node count only, not physical power weighting','unique_fiber_order_lambda_tasks':len(tasks),'source_traces':sum(x['n_source_nodes'] for x in rows),'elapsed_wall_s':time.time()-start,'detector_pixels':8192,'pixel_pitch_um':9,'input_sha256':inputs,'scope':'Finite source positions only; no NA cone, no diffraction/LSF, no order efficiency/assignment, no package solids. 37 nodes are the available v60 quadrature, not a rigorous bound.','rows':rows,'status':'SCREENING ONLY; not full-band acceptance'}
outp=RES/'v57_finite_core_handoff_screen_v2_absolute_nodes.json';outp.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps({'output':str(outp),'tasks':len(tasks),'traces':out['source_traces'],'wall_s':out['elapsed_wall_s']},ensure_ascii=False),flush=True)
