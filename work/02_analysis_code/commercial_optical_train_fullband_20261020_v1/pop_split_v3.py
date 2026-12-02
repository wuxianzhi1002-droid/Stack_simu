"""Single physical-stop application; preserve v2's double-edge-clipping result.

The actual D1mm sqrt-subcell stop is already in the native input file. At the
downstream starting surface only, enlarge its computational aperture to avoid
applying a second binary edge. Save that actually used downstream model.
"""
import argparse,sys
from pathlib import Path
import pop_split_v1 as engine
from pop_split_v2 import export as export_v2
from nominal_train import circular

def export(Z,s,app,folder,start,end,prefix,w,grid,width_mm,beamfile=None,pol='x'):
    if beamfile is not None:
        circular(Z,s.LDE.GetSurfaceAt(6),100.)
        s.LDE.GetSurfaceAt(6).Comment='D1mm stop already in file; no second aperture'
        s.UpdateStatus();s.SaveAs(str(folder/'downstream_actual_model.zmx'))
    r=export_v2(Z,s,app,folder,start,end,prefix,w,grid,width_mm,beamfile,pol)
    if beamfile is not None:
        entry=next(v for v in r['files'] if Path(v['path']).stem.endswith('_0006'))
        r['input_plane_power_relative_error']=abs(entry['power_W']/r['requested_input_W']-1.)
        if r['input_plane_power_relative_error']>1e-10:raise ValueError('File power roundtrip not exact')
        r['physical_stop_applied_once']=True
    return r

engine.export=export
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--alignment',type=Path,required=True)
    p.add_argument('--waves-nm',type=float,nargs='+',default=[200.,400.,600.]);p.add_argument('--coarse-grid',type=int,default=1024)
    p.add_argument('--grid',type=int,default=1024);p.add_argument('--width-mm',type=float,default=3.2)
    p.add_argument('--pols',nargs='+',default=['x','y']);a=p.parse_args()
    sys.exit(engine.main(a.output,a.alignment,a.waves_nm,a.coarse_grid,a.grid,a.width_mm,a.pols))
