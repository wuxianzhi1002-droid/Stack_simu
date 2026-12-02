"""Non-numerical local AST/hash audit. No backend import or optical evaluation."""
import ast,json
from common import HERE,ROOT,OUT,sha,save
files=sorted(HERE.glob('*.py'))
for p in files:ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p))
def optimization_calls(path):
    tree=ast.parse(path.read_text(encoding='utf-8-sig'))
    return [ast.dump(n) for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in ('differential_evolution','least_squares')]
assert optimization_calls(OUT/'frozen/invert_blind.py')==optimization_calls(HERE/'run_inverse_v2.py')
backend=ast.parse((HERE/'inverse_backend_v2.py').read_text(encoding='utf-8'))
subclass=next(n for n in backend.body if isinstance(n,ast.ClassDef) and n.name=='UnknownFilm')
assert {n.name for n in subclass.body if isinstance(n,ast.FunctionDef)}=={'__init__','scalar_prediction'}
known=json.loads((OUT/'data/known.json').read_text(encoding='utf-8'))
assert not set(known)&{'gap_um','beta_x_deg','beta_y_deg','film_nm','hsq_nm','pss_nm','soc_nm','tio2_nm','case','truth'}
for line in (OUT/'SHA256SUMS').read_text(encoding='ascii').splitlines():
    digest,name=line.split('  ',1)
    path=HERE/name[5:] if name.startswith('code/') else HERE/'launch.sh' if name=='launch.sh' else OUT/name
    assert sha(path)==digest,(name,'Frozen deployed file changed')
save(OUT/'local_static_audit_01.json',dict(passed=True,Python_AST_pass=True,optimizer_call_AST_identical=True,
    candidate_methods_inherited_unchanged=True,no_unknowns_in_known_config=True,deployed_hashes_unchanged=True,
    files={p.name:sha(p) for p in files},shell_sha256=sha(HERE/'launch.sh'),
    note='Historical unused/failed files preserved; static checks do not certify physical-model adequacy'))
print('All local Python AST, optimizer calls, truth separation, and deployed hashes verified')
