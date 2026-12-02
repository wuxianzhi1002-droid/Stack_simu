"""File-management-only extraction: validate every byte, avoid ownership/mtime RPCs."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import tarfile
import time


def sha(path):
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--manifest-sha',required=True)
    args=parser.parse_args();root=args.root.resolve()
    assert str(root)=='/data/run01/scxm685/system_realism_stage2_scxm685_migration_20261020_v1'
    manifest_path=root/'deployment_expected_v5.json'
    assert sha(manifest_path)==args.manifest_sha
    manifest=json.loads(manifest_path.read_text())
    assert sha(root/'bundle.tar.gz')==manifest['bundle_sha256']
    expected=manifest['files'];seen=set();written=skipped=bad=0;started=time.monotonic()
    with tarfile.open(root/'bundle.tar.gz','r|gz') as archive:
        for member in archive:
            assert member.isfile() and member.name in expected and member.name not in seen
            seen.add(member.name);target=root/member.name
            assert target.resolve().is_relative_to(root) and not target.is_symlink()
            stream=archive.extractfile(member);assert stream is not None
            if target.is_file() and sha(target)==expected[member.name]:
                skipped+=1;continue
            target.parent.mkdir(parents=True,exist_ok=True)
            if target.exists():
                bad+=1;assert bad<=1,'Multiple bad existing files; stop and investigate'
                preserved=root/'deployment_partial_retained_v5'
                preserved.mkdir(exist_ok=True)
                # At most one explicit in-flight tar file, retained before repair.
                target.rename(preserved/(hashlib.sha256(member.name.encode()).hexdigest()+'.partial'))
            with target.open('xb') as output:shutil.copyfileobj(stream,output)
            assert sha(target)==expected[member.name],member.name
            written+=1
            if (written+skipped)%500==0:
                print(json.dumps(dict(checked=written+skipped,written=written,skipped=skipped)),flush=True)
    assert seen==set(expected)
    result=dict(passed=True,checked=len(seen),written=written,skipped=skipped,
                retained_partial_files=bad,elapsed_seconds=time.monotonic()-started,
                no_ownership_or_timestamp_changes=True,scientific_arrays_unchanged=True)
    with (root/'deployment_repair_v5.json').open('x') as stream:json.dump(result,stream,indent=2)
    with (root/'PACKAGE_READY').open('x') as stream:stream.write(manifest['bundle_manifest_sha256']+'\n')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
