"""Preserve the submitted snapshot; prepare a separately frozen correction."""
from pathlib import Path
import shutil
SOURCE=Path(__file__).parent
TARGET=SOURCE.with_name(SOURCE.name+'_v2')
TARGET.mkdir(exist_ok=False)
for p in SOURCE.iterdir():
    if p.is_file() and p.suffix in ('.py','.json','.sbatch') and p.name not in ('submission.json','freeze_manifest.json','prepare_v2.py'):
        shutil.copyfile(p,TARGET/p.name)
p=TARGET/'run_noise.py';s=p.read_text(encoding='utf-8')
marker='def cubic(xp,grid,values,locations):'
helper='''def realize_accepted(case,axis,internal,rng):
    # Preserve the formal 0.05-nm admission check. Record rejected draws;
    # accepted distributions are explicitly conditional, not clipped curves.
    rejected=[]
    for attempt in range(32):
        try:
            metadata,components=formal.realize_noise(case,axis,internal,rng)
            metadata['admission_rejected_draws']=rejected
            metadata['admission_sampling']='Original amplitude intervals; conditional on formal total-axis admission. No clipping or gate relaxation.'
            return metadata,components
        except ValueError as exc:
            if 'In-spec total spectrometer wavelength error' not in str(exc):raise
            tb=exc.__traceback__;peak=None
            while tb:
                if tb.tb_frame.f_code.co_name=='realize_noise':peak=tb.tb_frame.f_locals.get('total_error_peak')
                tb=tb.tb_next
            rejected.append(dict(attempt=attempt+1,error=str(exc),total_axis_peak_nm=peak))
    raise RuntimeError('32 formal-admission draws rejected; retain failure instead of lowering gate')

'''
s=s.replace(marker,helper+marker).replace("noise,components=formal.realize_noise(label,axis,b.internal,rng)","noise,components=realize_accepted(label,axis,b.internal,rng)")
p.write_text(s,encoding='utf-8',newline='\n')
p=TARGET/'test_contract.py';s=p.read_text(encoding='utf-8').replace('import formal_noise_v10 as noise','import formal_noise_v10 as noise\nfrom run_noise import realize_accepted')
s=s.replace("m,c=noise.realize_noise(factor+'_'+level,axis,internal,np.random.default_rng(2026101410+tested))", "m,c=realize_accepted(factor+'_'+level,axis,internal,np.random.default_rng(2026101410+tested))")
p.write_text(s,encoding='utf-8',newline='\n')
p=TARGET/'remote_batch.sbatch';s=p.read_text(encoding='utf-8').replace('multi_roi_stage3_expanded_20261014"','multi_roi_stage3_expanded_20261014_v2"')
p.write_text(s,encoding='utf-8',newline='\n')
print('Prepared isolated v2; original submitted snapshot preserved')
