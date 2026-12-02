from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/angular_reference_kernel_v3.py')
s=p.read_text(encoding='utf-8').replace("out[(rad<0)|(cos<=0)]=np.nan","out[(rad<0)|(cos>=0)]=np.nan")
p.write_text(s,encoding='utf-8')