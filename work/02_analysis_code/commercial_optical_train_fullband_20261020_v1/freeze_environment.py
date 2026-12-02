"""Archive small used local sources and hash external software/catalog inputs.

No environments, large data or secrets copied. The snapshot is source evidence,
not a portable installation; reproduce_controls still uses the project runtimes.
"""
from pathlib import Path
import argparse,hashlib,importlib.metadata,json,platform,shutil,sys
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
EXTRA=[
 'work/02_analysis_code/commercial_oap_validation_20261019_v1/collimator_freeform_v3.py',
 'work/02_analysis_code/commercial_oap_validation_20261019_v1/import_vendor.py',
 'work/02_analysis_code/commercial_oap_validation_20261019_v1/collect_vendor_assets.py',
 'work/02_analysis_code/zemax_pop_validation_20261019_v1/connect_probe.py',
 'work/02_analysis_code/zemax_pop_validation_20261019_v1/zbf_reader.py',
 'work/02_analysis_code/external_beam_spectrum_bridge_20261020_v1/local_runtime.py',
 'work/02_analysis_code/external_beam_spectrum_bridge_20261020_v1/local_runtime_v2.py',
 'work/02_analysis_code/open_optics_tilt_relay_20261002/spatial.py',
 'work/02_analysis_code/open_optics_validation_20261002/interfaces.py',
 'work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/simulator.py',
 'work/02_analysis_code/optical_spectrum_web_multi_roi_20261009/continuous_receiver.py',
 'work/02_analysis_code/system_realism_stage2_ports_20261019_v1/receiver_port.py',
 'work/02_analysis_code/system_realism_stage2_ports_20261019_v1/power_contract.py',
 'work/02_analysis_code/system_realism_stage2_incident_20261019_v1/incident_port.py',
 'work/02_analysis_code/tmm_joint_inversion_v10.py',
 'work/02_analysis_code/gpu_acc/v16_optimizer/eq99x_spectrometer.py',
 'work/02_analysis_code/multi_roi_known_film_fullband_20261009/run.py',
 'work/02_analysis_code/multi_roi_gpu_20261010/source_bridge.py',
 'work/05_reference_materials/commercial_oap_20261019_v1/models_01/EO_25469_DUV_203p2/optical_model_06.zmx']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(out):
    out=out.resolve();out.mkdir(parents=True,exist_ok=False)
    sources=list(p for p in HERE.iterdir() if p.is_file())+[ROOT/p for p in EXTRA]
    report={'python':sys.version,'executable':sys.executable,'platform':platform.platform(),'packages':{},'sources':{}}
    for package in ('numpy','scipy','pythonnet','clr_loader','finufft','matplotlib'):
        try:report['packages'][package]=importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:report['packages'][package]='not installed in THIS runtime'
    for src in sources:
        rel=src.relative_to(ROOT);dst=out/'source_snapshot'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
        report['sources'][str(rel)]={'source':str(src),'sha256':sha(src),'snapshot':str(dst),'snapshot_sha256':sha(dst)}
    external=[Path('D:/Users/wuxianzhi/Documents/Zemax/Glasscat/CORNING.AGF'),Path('D:/Users/wuxianzhi/Documents/Zemax/Coatings/COATING.DAT'),
              Path('D:/Program Files/Ansys Zemax OpticStudio 2024 R1.00/ZOSAPI.dll'),Path('D:/Program Files/Ansys Zemax OpticStudio 2024 R1.00/ZOSAPI_Interfaces.dll')]
    report['external_inputs']={str(p):{'sha256':sha(p),'copied':False} for p in external}
    (out/'source_environment_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'source_files':len(sources),'packages':report['packages'],'external_hashes':len(external)}),flush=True)
    return 0
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);sys.exit(main(p.parse_args().output))
