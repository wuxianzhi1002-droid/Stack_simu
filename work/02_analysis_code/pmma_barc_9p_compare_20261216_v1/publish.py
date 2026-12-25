"""Fingerprint and publish only the three assigned project paths."""
from physics import *
from report import CODE_REL, OUT_REL, REPORT, REPORT_REL
import argparse
import shutil
import re
from PIL import Image
from datetime import datetime, timezone

MANIFEST='manifest_sha256.json'


def locations(root=None):
    if root is None:
        return ((CODE_REL,CODE),(OUT_REL,OUT),(REPORT_REL,REPORT))
    return tuple((p,root/p) for p in (CODE_REL,OUT_REL,REPORT_REL))


def hash_paths(sources):
    files={}
    for rel,path in sources:
        if not path.exists() or path.is_symlink():
            raise ValueError(f'Missing or linked delivery object: {path}')
        if path.is_file():
            files[rel.as_posix()]=cb.file_sha256(path)
            continue
        for f in path.rglob('*'):
            if f.is_symlink():
                raise ValueError(f'Unexpected symlink: {f}')
            if f.is_file() and not (rel==OUT_REL and f==path/MANIFEST):
                if '__pycache__' in f.parts or f.suffix=='.pyc':
                    raise ValueError(f'Unexpected bytecode in package: {f}')
                files[(rel/f.relative_to(path)).as_posix()]=cb.file_sha256(f)
    return files


def seal():
    verified=verify_upstream(OUT/'frozen_input_hashes.json')
    tasks=read(OUT/'plan.json')
    observations=read(OUT/'observation_seal.json')
    solutions=read(OUT/'solution_seal_before_score.json')
    assert len(tasks)==264 and set(tasks)==set(observations)==set(solutions)
    assert len(read(OUT/'all_scored_cases.json'))==464
    figures=sorted((OUT/'figures').glob('*.png'))
    assert len(figures)==3
    report_text=REPORT.read_text(encoding='utf-8')
    expected_links={f'../../{OUT_REL.as_posix()}/figures/{f.name}' for f in figures}
    assert set(re.findall(r'!\[[^\]]+\]\(([^)]+)\)',report_text))==expected_links
    figure_meta={}
    for f in figures:
        with Image.open(f) as img:
            assert img.width>=4000 and img.height>=2400
            dpi=img.info['dpi']
            assert min(dpi)>299 and max(dpi)<301
            figure_meta[f.name]={'pixels':[img.width,img.height],'dpi':list(dpi)}
            img.verify()
    for key in tasks:
        for relative,expected in [(f'observations/{key}.npz',observations[key]),
                                  (f'solutions/{key}.json',solutions[key])]:
            if cb.file_sha256(OUT/relative)!=expected:
                raise ValueError(f'Changed scored input: {relative}')
    manifest={'excludes_self':(OUT_REL/MANIFEST).as_posix(),
              'sealed_utc':datetime.now(timezone.utc).isoformat(),
              'frozen_inputs_verified':verified['count'],
              'figures':figure_meta,
              'sha256':hash_paths(locations())}
    write(OUT/MANIFEST,manifest)
    print('Sealed',len(manifest['sha256']),'files',flush=True)


def verify_install():
    actual=read(ROOT/OUT_REL/MANIFEST)
    if hash_paths(locations(ROOT))!=actual['sha256']:
        raise ValueError('Main-project package fingerprint mismatch')
    verify_upstream(ROOT/OUT_REL/'frozen_input_hashes.json')
    print('Main-project delivery verified',len(actual['sha256']),'files',flush=True)


def deliver():
    expected=read(OUT/MANIFEST)
    if hash_paths(locations())!=expected['sha256']:
        raise ValueError('Staged package fingerprint mismatch')
    target=locations(ROOT)
    if any(p.exists() for _,p in target):
        verify_install()
        if read(ROOT/OUT_REL/MANIFEST)!=expected:
            raise ValueError('A main-project target belongs to another package')
        return
    for (rel,source),(_,dest) in zip(locations(),target):
        if not dest.resolve().is_relative_to(ROOT):
            raise ValueError(f'Invalid destination {dest}')
        if source.is_dir():
            shutil.copytree(source,dest)
        else:
            dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open('xb') as f:
                f.write(source.read_bytes())
    verify_install()


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('command',choices=['seal','deliver','verify'])
    cmd=ap.parse_args().command
    {'seal':seal,'deliver':deliver,'verify':verify_install}[cmd]()


if __name__=='__main__':
    main()
