"""Independent certificate-path repair: .tar.json sidecar attests .tar.gz."""
from pathlib import Path
import ops


def main():
    original=Path(__file__).with_name('cross_account_transition_v2.py')
    source=original.read_text(encoding='utf-8')
    assert source.count("archive=sidecar.with_suffix('')")==1
    source=source.replace("archive=sidecar.with_suffix('')", "archive=sidecar.with_suffix('.gz')")
    namespace={'__name__':'preserved_transition_certificate_v3','__file__':str(Path(__file__))}
    exec(compile(source,str(original),'exec'),namespace)
    save=ops.save
    def record(path,value):
        if 'transition_source_sha256' in value:
            value={**value,'preserved_base_source_sha256':ops.sha(original),
                   'repair':'.tar.json attestation maps to .tar.gz; no terminal/queue/numerical gate weakened'}
        save(path,value)
    ops.save=record
    namespace['main']()


if __name__=='__main__':main()
