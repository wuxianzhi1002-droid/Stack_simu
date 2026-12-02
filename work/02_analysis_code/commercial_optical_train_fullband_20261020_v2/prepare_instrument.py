"""Freeze actual existing full-band source/QE/ILS/sampling inputs locally."""
import argparse,json,sys
from pathlib import Path
import numpy as np
from common import HERE,ANALYSIS,CONFIG,sha,save
sys.path.insert(0,str(ANALYSIS/'external_beam_spectrum_bridge_20261020_v1'))
from local_runtime_v2 import runtime
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    web,*_,frozen=runtime();parameters=web.validate({'start_nm':200.,'stop_nm':600.,'output_step_nm':.02,'check_level':'spectral'})
    axis,m,old=web.instrument(parameters);left=np.clip(np.searchsorted(m.internal_nm,axis,side='left'),1,len(m.internal_nm)-1)-1
    alpha=(axis-m.internal_nm[left])/(m.internal_nm[left+1]-m.internal_nm[left])
    t=np.linspace(0.,1.,len(m.internal_nm));synthetic=np.stack([.2+.05*np.sin((i+1)*t*20) for i in range(5)])
    expected=np.stack([old(v) for v in synthetic])
    np.savez_compressed(out/'instrument.npz',axis_nm=axis,internal_nm=m.internal_nm,electron_weight=m.electron_weight,left=left,alpha=alpha,
                        unit_response=m.reference_sampled,synthetic=synthetic,synthetic_expected=expected)
    save(out/'instrument.json',{'parameters':parameters,'sigma_nm':m.ils_sigma_nm,'internal_step_nm':m.internal_step_nm,
             'truncate_sigma':m.ils_truncate_sigma,'exposure_ratio':m.exposure_ratio,'frozen_sources':frozen,
             'data_sha256':sha(out/'instrument.npz'),'source_sha256':sha(__file__),'shape':[5,len(axis)],'internal_points':len(m.internal_nm),
             'source':'Existing EQ99X digitized nominal spectrum, not a newly measured source'})
    print(json.dumps({'output_shape':[5,len(axis)],'internal_points':len(m.internal_nm),'internal_range':[float(m.internal_nm[0]),float(m.internal_nm[-1])]}))
