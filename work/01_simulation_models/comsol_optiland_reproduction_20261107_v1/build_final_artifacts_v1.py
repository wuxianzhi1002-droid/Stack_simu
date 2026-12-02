from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='4'
import numpy as np,json,csv,re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
P=Path(__file__).resolve().parent;S=P/'stage2';Q=P/'stage4';plan={x['order']:x for x in json.loads((S/'stage2_case_plan_v1.json').read_text())};rows=[]
for m in range(44,132):
 if m==45:
  attempt='';model=S/'stage2_order_45_representative_v2.mph';java=S/'Stage2Order045V2.java';raw=S/'order_045_v2_stdout.log';run=S/'order_045_v2_run.json';cache=S/'order_045_native_v2p3.npz'
 else:
  assembly=json.loads((S/f'order_{m:03d}_assembly_v1.json').read_text());raw=S/assembly['case_to_attempt_log']['8'];attempt=int(re.search(r'attempt(\d+)',raw.name).group(1));java=S/f'Stage2Order{m:03d}A{attempt:02d}V4.java';run=S/f'order_{m:03d}_v4_attempt{attempt:02d}_run.json';model=S/(f'stage2_order_{m}_representative_v4.mph' if m in (44,46,47) else f'stage2_order_{m}_attempt{attempt:02d}_representative_v4.mph');cache=S/('order_044_native_merged_v1.npz' if m==44 else f'order_{m:03d}_native_v4p3.npz')
 for f in (model,java,raw,run,cache):assert f.exists(),str(f)
 rows.append({'order':m,'case_index':8,'wavelength_nm':plan[m]['base_wavelength_nm'][8],'science_rays':4704,'calibration_rays':480,'representative_mph':str(model.relative_to(P)).replace('\\','/'),'java':str(java.relative_to(P)).replace('\\','/'),'raw_stdout':str(raw.relative_to(P)).replace('\\','/'),'run_metadata':str(run.relative_to(P)).replace('\\','/'),'science_cache':str(cache.relative_to(P)).replace('\\','/'),'note':'m44 case8 in model is supplemental path rerun; primary science cache preserves original v1' if m==44 else 'single-wavelength representative, not full-band detector simulation'})
with (P/'native_representatives_index_v1.csv').open('w',newline='',encoding='utf8') as h:w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
z=np.load(Q/'science_ccd_stage4_v1.npz');power=z['pixel_power_W'];fig,ax=plt.subplots(figsize=(9,8));v=power[power>0];im=ax.imshow(np.ma.masked_less_equal(power,0),origin='lower',cmap='magma',norm=LogNorm(vmin=max(np.quantile(v,.005),1e-24),vmax=np.quantile(v,.999)),extent=[-13.824,13.824,-13.824,13.824]);fig.colorbar(im,ax=ax,label='W per pixel');ax.set_xlabel('CCD u (mm)');ax.set_ylabel('CCD v (mm)');ax.set_title('21-line and continuum expected CCD (geometric model)');fig.tight_layout();fig.savefig(P/'21line_full_ccd_v1.png',dpi=240);plt.close(fig)
with (Q/'recovered_spectrum_stage4_v1.csv').open(newline='',encoding='utf8') as f:r=list(csv.DictReader(f))
x=np.array([float(v['lambda_nm']) for v in r]);y=np.array([float(v['power_W_per_nm']) for v in r]);fig,ax=plt.subplots(figsize=(13,5));ax.plot(x,y,lw=.65,color='#175688');ax.set_yscale('log');ax.set_xlabel('Wavelength (nm)');ax.set_ylabel('Input-equivalent power density (W/nm)');ax.set_title('21-line and continuum: recovered full-band spectrum (0.01 nm bins)');ax.grid(alpha=.25);fig.tight_layout();fig.savefig(P/'21line_full_spectrum_v1.png',dpi=240);plt.close(fig);print('indexed',len(rows),'representatives; saved two figures')
