"""Safely unpack existing immutable archives using Windows extended paths."""
from pathlib import Path
import argparse,os,tarfile
ap=argparse.ArgumentParser();ap.add_argument('--archive',type=Path,required=True);ap.add_argument('--target',type=Path,required=True);a=ap.parse_args()
target=a.target.resolve();assert not target.exists()
def local(path):return Path('\\\\?\\'+str(path)) if os.name=='nt' else path
local(target).mkdir()
with tarfile.open(a.archive) as tf:
    for m in tf.getmembers():
        dest=(target/m.name).resolve();assert dest.is_relative_to(target)
        if m.isdir():local(dest).mkdir(parents=True,exist_ok=True)
        elif m.isfile():
            local(dest.parent).mkdir(parents=True,exist_ok=True)
            with tf.extractfile(m) as stream:local(dest).write_bytes(stream.read())
        else:raise ValueError('No symbolic links, devices or other nonregular members')
print(str(local(target)))
