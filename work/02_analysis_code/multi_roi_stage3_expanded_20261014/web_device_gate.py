"""Per-allocation device transfer gate; never alter the archived 5090 gate."""
import argparse
import json
from pathlib import Path
import sys


def prepare(original, output, code):
    sys.path.insert(0, str(code))
    from source_bridge import availability, verify_sources, gpu_source_hashes
    runtime = availability()
    if not runtime['available']:
        raise RuntimeError('Selected GPU unavailable: ' + str(runtime))
    base = json.loads(original.read_text(encoding='utf-8'))
    if base['sources'] != verify_sources() or base['gpu_sources'] != gpu_source_hashes():
        raise RuntimeError('Frozen source hash mismatch; device gate cannot override this')
    if not base.get('gpu_qualified') or not base.get('inverse_qualified'):
        raise RuntimeError('Archived GPU/inverse qualification not passed')
    report = dict(base)
    if runtime == base['runtime']:
        transfer = dict(status='archived_runtime_reused', runtime=runtime)
    else:
        from validate_gpu import qualify
        # Same frozen kernels; reduced continuous band includes spatial, NUFFT,
        # response, batched proxy, local Jacobian, ranking and endpoint closure.
        check = qualify(dict(start_nm=400., stop_nm=402., grid=256,
                             pupil_radial=16, pupil_azimuthal=64,
                             roi_radial=12, roi_azimuthal=48))
        transfer = dict(status='device_transfer_passed', checks=check,
                        scope='Reduced-band device portability only; not full-band/configuration convergence certification')
        (output.parent/'device_transfer_checks.json').write_text(
            json.dumps(transfer, indent=2), encoding='utf-8')
        if not check.get('gpu_qualified') or not check.get('inverse_qualified'):
            raise RuntimeError('Device portability closure failed; GPU job stopped, no CPU fallback')
        report['runtime'] = runtime
    report['device_transfer'] = transfer
    report['archived_qualification_path'] = str(original)
    report['scope'] = 'Archived 5090 baseline plus explicit device portability check; see device_transfer scope'
    output.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(dict(stage='device_gate_passed', runtime=runtime,
                          transfer_status=transfer['status'])), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--original', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--code', type=Path, required=True)
    a = p.parse_args()
    prepare(a.original, a.output, a.code)
