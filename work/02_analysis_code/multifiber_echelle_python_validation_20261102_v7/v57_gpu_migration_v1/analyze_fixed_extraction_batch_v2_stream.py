from __future__ import annotations
import argparse, hashlib, json, os, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import analyze_fixed_extraction_batch_v1 as core

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest().upper()

def atomic_json(path,obj):
    path=Path(path); tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    os.replace(tmp,path)

def main():
    ap=argparse.ArgumentParser(description='Resumable branch-streamed fixed-aperture W90/profile analysis')
    ap.add_argument('--operator-manifest',type=Path,required=True)
    ap.add_argument('--response-manifest',type=Path,required=True)
    ap.add_argument('--output-dir',type=Path,required=True)
    ap.add_argument('--allow-incomplete-branch-pilot',action='store_true')
    ap.add_argument('--resume',action='store_true')
    z=ap.parse_args()
    op=json.loads(z.operator_manifest.read_text(encoding='utf-8')); opsha=sha(z.operator_manifest); rmsha=sha(z.response_manifest)
    recs=[json.loads(x) for x in z.response_manifest.read_text(encoding='utf-8').splitlines() if x.strip()]
    if not recs: raise ValueError('empty response manifest')
    expected={(int(r['fiber']),int(r['order']),float(r['wavelength_nm']),r['role'],r.get('handoff_id')) for r in op['calibration_rows']}
    expected_hold={(int(r['fiber']),int(r['order']),float(r['wavelength_nm']),r['role'],r.get('handoff_id')) for r in op['holdout_rows']}
    groups={}
    for rec in recs:
        key=(int(rec['fiber']),int(rec['order']),float(rec['wavelength_nm']),rec['role'],rec.get('handoff_id'))
        allowed=expected_hold if rec['role'].endswith('holdout') else expected
        if key not in allowed: raise ValueError(f'response key absent from operator schedule: {key}')
        groups.setdefault(key[:2],[]).append(rec)
    z.output_dir.mkdir(parents=True,exist_ok=True)
    branches=[]
    for branch,items in sorted(groups.items()):
        tag=f'f{branch[0]}_m{branch[1]}'
        bdir=z.output_dir/tag; bdir.mkdir(parents=True,exist_ok=True)
        checkpoint=bdir/'checkpoint.json'; out=bdir/'response_records.jsonl'
        if checkpoint.exists():
            old=json.loads(checkpoint.read_text(encoding='utf-8'))
            if not z.resume: raise FileExistsError(f'branch already exists; use --resume: {bdir}')
            if old.get('operator_manifest_sha256')!=opsha or old.get('response_manifest_sha256')!=rmsha:
                raise ValueError(f'resume input hash mismatch for {tag}')
            if old.get('status')=='BRANCH_COMPLETE' and out.exists() and sha(out)==old.get('branch_records_sha256'):
                branches.append(old); continue
            raise ValueError(f'incomplete or modified branch output; preserve and inspect manually: {bdir}')
        cal=[r for r in items if not r['role'].endswith('holdout')]
        expected_branch={k for k in expected if k[:2]==branch}
        got={(int(r['fiber']),int(r['order']),float(r['wavelength_nm']),r['role'],r.get('handoff_id')) for r in cal}
        missing=sorted(expected_branch-got)
        if missing and not z.allow_incomplete_branch_pilot:
            width=None; width_status='branch_incomplete_no_frozen_W'
        else:
            widths=[]
            for rec in cal:
                item=core.read_response(rec); widths.append(float(item['W90_um'])); del item
            width=max(widths,default=None)
            width_status='pilot_max_observed_W90_not_frozen' if missing else 'frozen_calibration_max_W90'
        tmp=out.with_suffix('.jsonl.tmp')
        count=0
        with tmp.open('w',encoding='utf-8',newline='\n') as f:
            for rec in sorted(items,key=lambda r:(float(r['wavelength_nm']),r['role'],int(r.get('handoff_id') or -1))):
                item=core.read_response(rec); usew=width if width is not None else float(item['W90_um'])
                prof=core.fixed_profile(item,usew)
                row={'fiber':branch[0],'order':branch[1],'wavelength_nm':rec['wavelength_nm'],'role':rec['role'],'handoff_id':rec.get('handoff_id'),'result_path':item['path'],'result_sha256':item['sha256'],'response_manifest_sha256':rmsha,'operator_manifest_sha256':opsha,'map_shape':list(item['img'].shape),'completed_nodes':37,'W90_i_um':item['W90_um'],'EE90_at_W90_i':item['EE90'],'W90_full_pixel_center_inclusion_um':item['W90_center_pixel_um'],'W90_pixel_rule_delta_um':item['W90_center_pixel_um']-item['W90_um'],'centerline_shift_sensitivity':item['centerline_shift_sensitivity'],'W_branch_um_applied':usew,'width_status':width_status,'roi_edge_perimeter_fraction':item['edge_perimeter_fraction'],'centerline_source':'independent chief-ray PCHIP center from response metadata','centerline_holdout_residual_um':item['centerline_residual_um'],'centerline_mm':item['centerline_mm'],'tangent':item['tangent'],'normal':item['normal'],'fixed_profile':prof,'not_acceptance':True}
                f.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n'); count+=1; del item
            f.flush(); os.fsync(f.fileno())
        os.replace(tmp,out)
        meta={'fiber':branch[0],'order':branch[1],'expected_calibration_count':len(expected_branch),'observed_calibration_count':len(cal),'missing_calibration_count':len(missing),'missing_keys_sample':[list(k) for k in missing[:8]],'W_branch_um':width,'width_status':width_status,'record_count':count,'branch_records_path':str(out.resolve()),'branch_records_sha256':sha(out),'operator_manifest_sha256':opsha,'response_manifest_sha256':rmsha,'status':'BRANCH_COMPLETE'}
        atomic_json(checkpoint,meta); branches.append(meta)
    summary={'operator_manifest_path':str(z.operator_manifest.resolve()),'operator_manifest_sha256':opsha,'response_manifest_path':str(z.response_manifest.resolve()),'response_manifest_sha256':rmsha,'input_records':len(recs),'branches':branches,'status':'PILOT_ONLY' if any(b['missing_calibration_count'] for b in branches) else 'CALIBRATION_SET_COMPLETE_REQUIRES_HOLDOUT_AND_CONVERGENCE','limits':['p101/p201/p401 cropped maps define EE90 relative only to captured ROI power; total outside-ROI loss needs nested ROI growth','one response map is loaded at a time; each branch output is independently hash-checkpointed','holdout responses do not tune W_branch','local linear wavelength map remains a pilot until independent full-band fixed map validation','not a full-band acceptance result']}
    atomic_json(z.output_dir/'summary.json',summary)
    print(json.dumps({'summary':str((z.output_dir/'summary.json').resolve()),'records':len(recs),'branches':len(branches),'operator_sha256':opsha,'response_manifest_sha256':rmsha,'status':summary['status']},ensure_ascii=False))
if __name__=='__main__': main()
