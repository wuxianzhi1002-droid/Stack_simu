"""CPU-only sampling, AST isolation and V18 noise sampler contracts."""
import ast
import copy
import json
from pathlib import Path
import numpy as np
import formal_noise_v10 as noise
from run_noise import realize_accepted
HERE=Path(__file__).parent
design=json.loads((HERE/'design.json').read_text())
assert len(design['cases'])==28
assert sum(c['kind']=='Latin_hypercube' for c in design['cases'])==20
lo,hi=np.array(design['bounds'])
assert all(np.all((np.array(c['parameters'])>=lo)&(np.array(c['parameters'])<=hi)) for c in design['cases'])
assert len(set(design['search_seeds']))==2
assert not set(json.loads((HERE/'known_instrument.json').read_text()))&set(design['parameter_names'])
source=(HERE/'invert_blind.py').read_text(encoding='utf-8')
assert 'generation.json' not in source[source.index('def main(args):'):]
assert 'from seven_backend import' in source
assert 'g = UnknownFilm(config=known' in source
assert "--instrument" in source
ast.parse(source)
axis=np.linspace(200,600,20001);internal=np.arange(199.5,600.502,.002)
original=copy.deepcopy(noise.CONFIG);noise.CONFIG['REFLECTOR_ANGLE_NOMINAL_DEG']=0.
tested=0
for level in noise.NOISE_LEVELS:
    if level=='clean':continue
    for factor in noise.NOISE_FACTORS:
        m,c=realize_accepted(factor+'_'+level,axis,internal,np.random.default_rng(2026101410+tested))
        assert np.isfinite(c['true_pixel_center_wavelengths_nm']).all()
        assert np.all(np.diff(c['true_pixel_center_wavelengths_nm'])>0)
        assert np.allclose(c['true_pixel_center_wavelengths_nm'],axis-c['spectrometer_axis_error_total_nm'])
        tested+=1
noise.CONFIG=original
print(json.dumps(dict(passed=True,cases=28,LHS=20,challenges=8,noise_factor_levels=tested,
                     scope='Sampling, AST interfaces and formal realization only; no optical/GPU certification')))
