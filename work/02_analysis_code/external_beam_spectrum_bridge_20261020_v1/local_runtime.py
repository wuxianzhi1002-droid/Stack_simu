"""Load the actual 8769 scientific sources, never import its Flask app.

Read-only dependencies, no SSH, server, task resumption or production fallback.
"""
from pathlib import Path
import hashlib,importlib.util,sys

ROOT=Path(__file__).resolve().parents[3]
ANALYSIS=ROOT/'work/02_analysis_code'
HERE=Path(__file__).resolve().parent


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def runtime():
    for folder in ('multi_roi_gpu_20261010','optical_spectrum_web_multi_roi_20261009',
                   'system_realism_stage2_ports_20261019_v1','system_realism_stage2_incident_20261019_v1'):
        sys.path.insert(0,str(ANALYSIS/folder))
    from source_bridge import verify_sources
    hashes=verify_sources()
    spec=importlib.util.spec_from_file_location('external_beam_retained_web_simulator',ANALYSIS/'optical_spectrum_web_multi_roi_20261009/simulator.py')
    web=importlib.util.module_from_spec(spec);spec.loader.exec_module(web)
    from receiver_port import raw_receiver
    from power_contract import FixedReceiver,raw_sample_power
    from incident_port import RFIncidentPort,attach_port
    import finufft
    return web,raw_receiver,FixedReceiver,raw_sample_power,RFIncidentPort,attach_port,finufft,hashes


def wavelengths(config):
    import numpy as np
    lo,hi=config['band_nm'];step=config['node_step_nm']
    nodes=np.arange(np.floor(lo)-1,np.ceil(hi)+1+step/2,step,dtype=np.float64)
    hold=lo+np.asarray(config['holdout_fractions'],dtype=np.float64)*(hi-lo)
    return nodes,hold
