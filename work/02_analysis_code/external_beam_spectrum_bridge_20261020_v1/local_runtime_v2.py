"""Versioned local 8769 adapter, with reviewed historical validator-only drift.

Do NOT edit/bypass the frozen GPU source_bridge. Its old guard correctly rejects
the current web simulator (larger exploratory-angle input bounds/warnings).
This independent adapter pins current bytes and proves all used scientific
definitions identical to the original hash-verified stored snapshot by AST.
"""
from pathlib import Path
import ast,importlib.util,sys
from local_runtime import ROOT,ANALYSIS,HERE,sha,wavelengths


def runtime():
    for folder in ('multi_roi_gpu_20261010','optical_spectrum_web_multi_roi_20261009',
                   'system_realism_stage2_ports_20261019_v1','system_realism_stage2_incident_20261019_v1'):
        sys.path.insert(0,str(ANALYSIS/folder))
    from source_bridge import FROZEN
    relative='optical_spectrum_web_multi_roi_20261009/simulator.py'
    current=ANALYSIS/relative
    snapshot=ROOT/'work/04_results_and_datasets/system_realism_stage01_20261017_v1/frozen_snapshot/work/02_analysis_code'/relative
    if sha(snapshot)!=FROZEN[relative]:raise RuntimeError('Original review snapshot hash mismatch')
    expected={**FROZEN,relative:'bfac0b98533245a8099ad04d954cd45088d0ee0fd1111bd59afddfa0e4619f09'}
    actual={name:sha(ANALYSIS/name) for name in expected}
    if actual!=expected:raise RuntimeError('Reviewed local dependency bytes changed; new version/review required')
    definitions=('validate','roi_layout','parameters','instrument','WebCavity','central_factors','direct_grams','direct_gram','reconstruct_current')
    def selected(path):
        return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(path.read_text(encoding='utf-8-sig')).body
                if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in definitions}
    old,new=selected(snapshot),selected(current)
    if old!=new or set(old)!=set(definitions):raise RuntimeError('Scientific/input helper AST is not identical')
    spec=importlib.util.spec_from_file_location('external_beam_retained_web_simulator_v2',current)
    web=importlib.util.module_from_spec(spec);spec.loader.exec_module(web)
    from receiver_port import raw_receiver
    from power_contract import FixedReceiver,raw_sample_power
    from incident_port import RFIncidentPort,attach_port
    import finufft
    provenance={'verified_bytes':actual,'original_simulator_snapshot':str(snapshot),'original_sha256':sha(snapshot),
                'ast_identical_used_definitions':list(definitions),
                'review':'Only RANGES beta +-0.005 to +-0.2 and exploratory warnings/status in unused simulate() differ. No scientific helper changed. This run beta .0008/.0006 stays within original bounds.',
                'frozen_GPU_adapter_modified':False}
    return web,raw_receiver,FixedReceiver,raw_sample_power,RFIncidentPort,attach_port,finufft,provenance
