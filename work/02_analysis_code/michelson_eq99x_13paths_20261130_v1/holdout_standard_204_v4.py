import json,sys,importlib.util
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
R=Path(__file__).resolve().parents[3];src=R/'work/02_analysis_code/michelson_eq99x_13paths_20261130_v1/eq_band_diagnostic_v4.py';e={'__file__':str(src),'__name__':'std_holdout'};exec(compile(src.read_text(encoding='utf8').split('dnu=1/32.')[0],str(src),'exec'),e);X=e['X'];C=e['Cnorm'];n=e['nfun'](np.array([204.]));co,_=e['coeff'](np.array([204.]));act=e['actions'](204);fac=co[0][None,:]*np.exp(2j*np.pi/(204e-6)*act);pred=(CubicSpline(X,C,axis=0)(n)[0]*fac)[:,0];actual=np.load(e['D']/'gh5_204_polar_fast_gram.npz')['cross'][:,0];out={'nm':204,'train_nodes_nm':e['nodes'].tolist(),'path0_abs_actual':abs(actual).tolist(),'path0_abs_error':abs(pred-actual).tolist(),'path0_relative_error':(abs(pred-actual)/abs(actual)).tolist()};(e['D']/'holdout_standard_204_v4.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
