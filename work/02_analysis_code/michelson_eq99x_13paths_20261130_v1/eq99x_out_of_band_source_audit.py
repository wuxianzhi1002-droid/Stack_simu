from pathlib import Path
import json,numpy as np,hashlib
R=Path(__file__).resolve().parents[3]
p=R/'wiki/02_Literature/Materials/EQ-99X_datasheet_digitized_220_580nm_5nm.csv'
a=np.genfromtxt(p,delimiter=',',names=True,encoding='utf-8-sig');w=a['wavelength_nm'];L=a['approx_spectral_radiance_mW_mm2_sr_nm'];m=(w>=200)&(w<=600);n=(w>=600)&(w<=800)
out={'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source_only_radiant_integral_600_800_over_200_600':float(np.trapz(L[n],w[n])/np.trapz(L[m],w[m])),'source_only_photon_integral_600_800_over_200_600':float(np.trapz((L*w)[n],w[n])/np.trapz((L*w)[m],w[m])),'note':'Source-only comparison. It is not a detector background prediction; out-of-band transmission and detector sensitivity are unknown.'}
(R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/eq99x_out_of_band_source_audit.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps(out,indent=2))
