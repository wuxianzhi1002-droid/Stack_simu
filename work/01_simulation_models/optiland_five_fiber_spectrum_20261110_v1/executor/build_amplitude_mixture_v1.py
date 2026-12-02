from pathlib import Path
import argparse,json,hashlib
import numpy as np
ROOT=Path.cwd(); OUT=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor/raw'; FACTORS=np.array([.6,.8,1.,1.2,1.4])
def build(input_path,output_path,tag):
 z=np.load(ROOT/input_path); individual=z['fiber_expected_electrons'].astype(np.float64); geom=z['fiber_contribution_W_per_pixel'].astype(np.float64); e=np.einsum('f,fxy->xy',FACTORS,individual).astype(np.float32); w=np.einsum('f,fxy->xy',FACTORS,geom).astype(np.float32)
 out=ROOT/output_path;np.savez_compressed(out,expected_electrons=e,geometric_W_per_pixel=w,amplitude_factors=FACTORS,source_tag='linear combination of already rendered independent fiber forward contributions',step_nm=z['step_nm'])
 q={'tag':tag,'input_contribution_file':input_path,'output_file':output_path,'factors':FACTORS.tolist(),'sum_expected_electrons':float(e.sum()),'sum_geometric_W':float(w.sum()),'method':'linear superposition of saved independent per-fiber forward contributions; no new ray trace'};print(json.dumps(q));return q
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--input',required=True);ap.add_argument('--output',required=True);ap.add_argument('--tag',required=True);a=ap.parse_args();build(a.input,a.output,a.tag)
