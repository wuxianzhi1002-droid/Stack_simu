from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/stage_a_scan_v2.py')
s=p.read_text(encoding='utf-8')
s=s.replace('NAout=na_f(Fin)/pc; M=NAACC/NAout;core=CORE*M;pitchi=pitch*M;a=math.radians(blaze)','NAout=na_f(Fin); M=NAACC/NAout;core=CORE*M;pitchi=pitch*M;a=math.radians(blaze)')
s=s.replace('Fcam=camera_focal(Fcamno,beam,pc);px=pix/1000','Dcompressed=beam/pc; Fcam=Fcamno*Dcompressed;px=pix/1000')
s=s.replace('NAout=na_f(Fin)/pc','NAout=na_f(Fin)')
s=s.replace("'relay_output_NA':NAout/pc","'relay_output_NA':min(.999,NAout*pc), 'compressed_pupil_diameter_mm':Dcompressed")
# fixed-incidence parasitic order family includes q=0 in sidecar; mark grism model honestly.
s=s.replace("'cross_disperser_orders':orders_cd","'cross_disperser_orders':orders_cd")
p.write_text(s,encoding='utf-8')
