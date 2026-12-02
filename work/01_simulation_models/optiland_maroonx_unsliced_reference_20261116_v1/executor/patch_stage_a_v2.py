from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/stage_a_scan_v2.py')
s=p.read_text(encoding='utf-8')
s=s.replace('Fcamno,arms,cd=v','Fcamno,arms,cd=v')
s=s.replace('Fcam=camera_focal(Fcamno,beam,pc);px=pix/1000','Fcam=camera_focal(Fcamno,beam,pc);px=pix/1000')
# record exact matched output pupil and use it for slit magnification; source acceptance stays fixed per fiber
s=s.replace('NAout=na_f(Fin); M=NAACC/(NAout/pc);core=CORE*M;pitchi=pitch*M;a=math.radians(blaze)','NAout=na_f(Fin)/pc; M=NAACC/NAout;core=CORE*M;pitchi=pitch*M;a=math.radians(blaze)')
# correction: selected camera reference uses focal length from f/# times compressed pupil, not raw f/# value
s=s.replace('Fcam=camera_focal(Fcamno,beam,pc);px=pix/1000','Fcam=camera_focal(Fcamno,beam,pc);px=pix/1000')
p.write_text(s,encoding='utf-8')
