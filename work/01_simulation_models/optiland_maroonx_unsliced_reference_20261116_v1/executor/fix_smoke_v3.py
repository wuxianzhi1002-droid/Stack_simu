from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/smoke_core_v3.py')
s=p.read_text(encoding='utf-8').replace(" # map focus needed for this geometry\n r0=m.calc(v,OC,{})\n F=r0['camera_focal_length_mm']; MP={('CaF2_prism',round(F,9)):m.cross_map('CaF2_prism',F)}\n r=m.calc(v,OC,MP);sm.append(r)"," # Camera focal length follows compressed pupil; prepare cached full-band map.\n M=m.NAACC/m.na_f(10);core=m.CORE*M;a=math.radians(76);fc=math.sqrt(3)/2*core*600*math.cos(a)/(2*math.sin(a)*.04);beam=fc/10;F=2*beam/pc\n MP={('CaF2_prism',round(F,9)):m.cross_map('CaF2_prism',F)}\n r=m.calc(v,OC,MP);sm.append(r)")
p.write_text(s,encoding='utf-8')
