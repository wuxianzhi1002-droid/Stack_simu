from pathlib import Path
import numpy as np,json,hashlib,importlib.util,argparse
T=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('globalbody',T/'review/B3_global_body_controls_v1.py');B=importlib.util.module_from_spec(s);s.loader.exec_module(B);E=B.E
CASES={c['case_id']:c for c in json.loads((T/'executor/b2/case_list_v1.json').read_text(encoding='utf-8'))['cases']}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('output');ap.add_argument('--pattern',default='*.npz');ap.add_argument('--raw-dir',default='executor/b3/raw');ap.add_argument('--summary-dir',default='executor/b3/results');ap.add_argument('--catalog');args=ap.parse_args();rows=[]
 paths=[T/r['raw'] for r in json.loads((T/args.catalog).read_text(encoding='utf-8'))['rows']] if args.catalog else sorted((T/args.raw_dir).glob(args.pattern))
 for raw in paths:
  summary=raw.parent.parent/'results'/raw.with_suffix('.json').name
  if not summary.is_file():continue
  meta=json.loads(summary.read_text(encoding='utf-8'));arm=next(a for a in E.GEOM['arms'] if a['name']==meta['arm']);c=CASES[meta['case_id']];q=int(meta['q']);original_meta=meta.copy();
  if 'master_q_minus1_raw' in meta:
   mp=T.parents[2]/meta['master_q_minus1_raw'];ms=mp.parent.parent/'results'/mp.with_suffix('.json').name;base=json.loads(ms.read_text(encoding='utf-8'));assert hashlib.sha256(mp.read_bytes()).hexdigest()==meta['master_raw_sha256'];meta['native_upstream_input_sha256']=base['native_upstream_input_sha256']
  up=T/'executor/b2/results'/f"B2_{c['case_id']}_m{c['order']:03d}_l{c['wavelength_nm']:.9f}nm_v5.npz"
  with np.load(up) as u,np.load(raw) as d:
   sel=u['valid'][:,-1].astype(bool);p0=u['positions'][:,-1];di=u['directions'][:,-1];w=d['source_weight'];ctrl=d['is_geometry_control'].astype(bool);fid=d['fiber_id'];actual=d['valid'].astype(bool);p=d['positions'];dirs=d['directions'];expected=E.expected(p0[sel],di[sel],c['wavelength_nm'],arm,q);tests={}
   tests['population']=len(w)==23445 and int(ctrl.sum())==8085;tests['source_identity']=bool(np.array_equal(d['ray_id'],u['ray_id']) and np.array_equal(w,u['source_weight']) and np.array_equal(fid,u['fiber_id']));tests['bound_upstream_hash']=meta['native_upstream_input_sha256']==hashlib.sha256(up.read_bytes()).hexdigest();tests['input_positions_directions']=bool(np.max(np.abs(p[:,0]-p0))<1e-12 and np.max(np.abs(dirs[:,0]-di))<1e-12);tests['no_revival']=bool(not actual[~sel].any());respos=float(np.max(np.abs(p[sel]-expected['positions'])));prop=(expected['radicands']>=-1e-12).all(1);ed=expected['directions'];nd=dirs[sel];resdir=float(max(np.max(np.abs(nd[:,:3]-ed[:,:3])),np.max(np.abs(nd[prop,3]-ed[prop,3])) if prop.any() else np.max(np.abs(nd[:,:3]-ed[:,:3]))));tests['native_positions']=respos<1e-8;tests['native_directions']=resdir<1e-10;tests['propagation']=bool(actual[sel,:3].all() and np.array_equal(actual[sel,3],prop));steps=[]
   for j in range(1,4):
    dt=np.sum((p[:,j]-p[:,j-1])*dirs[:,j-1],axis=1);lr=np.linalg.norm(p[:,j]-p[:,j-1]-dt[:,None]*dirs[:,j-1],axis=1);steps.append(dict(stage=j,min_forward_mm=float(dt[sel].min()),max_line_residual_mm=float(lr[sel].max())))
   tests['forward_and_line']=all(x['min_forward_mm']>0 and x['max_line_residual_mm']<1e-8 for x in steps);findings=B.findings(p[sel],arm['name']);tests['declared_body_clear']=not findings;tests['unit_direction']=bool(np.max(np.abs(np.linalg.norm(dirs[actual],axis=1)-1))<1e-10)
   rows.append(dict(raw=str(raw.relative_to(T)),sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),case=c,arm=arm['name'],q=q,tests={k:bool(v) for k,v in tests.items()},max_position_residual_mm=respos,max_direction_residual=resdir,steps=steps,body_findings=findings,expected_propagating_count=int(prop.sum()),native_propagating_count=int(actual[:,3].sum()),relay_to_grism_weight_each_fiber=[[float(w[(fid==k)&actual[:,j]].sum()) for j in range(4)] for k in range(1,6)],controls_each_stage=[int((ctrl&actual[:,j]).sum()) for j in range(4)]))
 out=dict(task_id=E.GEOM['task_id'],cases=rows,passed=bool(rows and all(all(r['tests'].values()) for r in rows)),scope='Finite native continuation/source identity/Snell/phase/declared-body subset. Per-case q from bound summary. No camera/CCD/efficiency or full-band convergence qualification.')
 (T/'review'/args.output).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(cases=len(rows),passed=out['passed'],bad=[r for r in rows if not all(r['tests'].values())]),ensure_ascii=False))
if __name__=='__main__':main()
