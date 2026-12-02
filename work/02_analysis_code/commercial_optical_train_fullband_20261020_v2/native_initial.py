"""Execute explicit initial spectral plan; all native wavelengths are actual POP."""
import argparse,json,sys
from pathlib import Path
import numpy as np
from common import HERE,CONFIG,save
from native_export import main
def initial_waves():
    p=json.loads((HERE/'initial_plan.json').read_text());a,b=p['support_nm']
    return np.unique(np.r_[np.arange(a,b,p['response_step_nm']),b,p['anchors_nm'],CONFIG['native_holdout_nm']])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    sys.exit(main(a.output,initial_waves()))
