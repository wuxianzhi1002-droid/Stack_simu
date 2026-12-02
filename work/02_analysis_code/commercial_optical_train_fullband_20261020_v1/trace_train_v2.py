"""Actual API C79-80 ray audit, preserves failed F_SILICA audit."""
from pathlib import Path
import argparse,json,sys,traceback
import numpy as np
from nominal_train_v2 import connect,sha,build,align,rays,matrix,index,PARTS

def main(out):
    out=out.resolve();out.mkdir(parents=True,exist_ok=False);app=None
    report={'sources':PARTS,'source_hashes':{p.name:sha(p) for p in Path(__file__).parent.glob('*.py')},'cases':[],
            'fullband_qualified':False,'actual_source_qualified':False,'commercial_coating_qualified':False}
    try:
        Z,c,app=connect();s=app.PrimarySystem;report['alignment']=cfg=align(Z,s)
        for w in (199.,200.,400.,600.,601.):
            build(Z,s,cfg['mount_y_deg'],cfg['rf_decenter_mm'])
            s.SystemData.Wavelengths.GetWavelength(1).Wavelength=w/1000.;s.UpdateStatus()
            s.SaveAs(str(out/f'nominal_{w:g}nm.zmx'))
            raw=rays(Z,s,pupil_radius_mm=.45);R,o=matrix(s,15)
            np.savez_compressed(out/f'rays_{w:g}.npz',rays=raw,RF_R=R,RF_origin_mm=o)
            chief=raw[0]
            record={'wavelength_nm':w,'status':str(s.GetCurrentStatus()),'valid':bool(np.all(raw[:,2:4]==0)),
                    'chief_RF_xyz_mm':chief[4:7].tolist(),'chief_RF_lmn':chief[7:10].tolist(),
                    'medium_index':float(index(w)),'carrier_k_over_k0_xy':(index(w)*chief[7:9]).tolist(),
                    'RF_R':R.tolist(),'RF_origin_mm':o.tolist(),'minimum_forward_cosine':float(raw[:,9].min())}
            report['cases'].append(record);print(json.dumps(record),flush=True)
        report['ray_controls_pass']=all(v['valid'] and not v['status'] and v['minimum_forward_cosine']>0 for v in report['cases'])
    except Exception:report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        (out/'ray_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return 0 if report.get('ray_controls_pass') else 1

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);sys.exit(main(p.parse_args().output))
