"""Compatibility provenance interface; does not load generation parameters."""
from pathlib import Path
import hashlib
ROOT=Path(__file__).resolve().parent.parent
def verify_sources():
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'frozen').iterdir()) if p.is_file()}
def gpu_source_hashes():
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(__file__).parent.glob('*.py'))}
def availability():
    import cupy as cp
    prop=cp.cuda.runtime.getDeviceProperties(0);name=prop['name']
    return {'available':cp.cuda.runtime.getDeviceCount()==1,'visible_devices':cp.cuda.runtime.getDeviceCount(),
            'device_name':name.decode() if isinstance(name,bytes) else name,'cupy':cp.__version__,
            'driver_version':cp.cuda.runtime.driverGetVersion(),'runtime_version':cp.cuda.runtime.runtimeGetVersion()}
