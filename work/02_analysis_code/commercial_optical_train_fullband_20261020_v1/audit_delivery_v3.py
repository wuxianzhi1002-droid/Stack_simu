"""Use the strictly matched upstream grids to isolate duplicate-stop effect.

V1/V2's historical comparison mixed coarse512/1024 as well as the stop fix;
it is retained, but is not a single-factor attribution experiment.
"""
from pathlib import Path
import argparse,json,sys
import audit_delivery_v2 as previous

def main(results,out):
    rc=previous.main(results,out);path=out/'delivery_audit.json';report=previous.initial.load(path)
    report['earlier_mixed_historical_comparison']=report['historical_double_stop_effect']
    report['historical_double_stop_effect']=previous.initial.compare(results/'cavity_sampling_03/smoke_report.json',results/'cavity_single_stop_05/smoke_report.json')
    report['historical_double_stop_effect']['matched_configuration']='Both coarse1024, fine2048/W6.4mm, RF512/W1.6mm, identical ray alignment/material; only duplicate stop application differs'
    report['earlier_comparison_correction']='Audit01/02 also changed upstream coarse512 to1024; their 7.06018e-5 is a mixed historical comparison, not isolated stop attribution'
    report['source_freeze']=str((results/'source_freeze_05/source_environment_manifest.json').resolve())
    path.write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'controlled_double_stop':report['historical_double_stop_effect']},indent=2));return rc
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--results',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();sys.exit(main(a.results,a.output))
