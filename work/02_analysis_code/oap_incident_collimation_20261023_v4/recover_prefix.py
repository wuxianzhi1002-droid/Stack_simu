"""Recover complete members from a truncated local gzip archive, transparently.

Never labels an incomplete archive as hash-verified or as a complete delivery.
Whole NPZ members are separately opened, decompressed and CRC/finite checked.
"""
from pathlib import Path
import json
import tarfile
import traceback
import hashlib
import numpy as np
from prepare import OUT

dest = OUT/'partial_01'
dest.mkdir(exist_ok=False)
records = []
failure = None
try:
    with tarfile.open(OUT/'collection.tar.gz', 'r|gz') as tar:
        for member in tar:
            path = (dest/member.name).resolve()
            assert path.is_relative_to(dest.resolve()) and not member.issym() and not member.islnk()
            if member.isdir():
                path.mkdir(exist_ok=True, parents=True)
                continue
            if not member.isfile():
                raise ValueError('Unexpected archive member type')
            content = tar.extractfile(member).read()
            assert len(content) == member.size
            path.parent.mkdir(exist_ok=True, parents=True)
            with path.open('xb') as f:
                f.write(content)
            record = dict(file=member.name, bytes=len(content), sha256=hashlib.sha256(content).hexdigest())
            if path.suffix == '.npz':
                with np.load(path) as arrays:
                    for key in arrays.files:
                        assert np.isfinite(arrays[key]).all()
                    record['npz_all_members_CRC_and_finite'] = True
            if path.suffix == '.json':
                json.loads(content)
                record['json_parse_pass'] = True
            records.append(record)
except (EOFError, tarfile.ReadError, OSError):
    failure = traceback.format_exc()
report = dict(complete_members=records, archive_bytes=(OUT/'collection.tar.gz').stat().st_size,
              whole_archive_verified=False, truncation=failure, claimed_complete_delivery=False,
              summary_present=(dest/'output/summary.json').exists())
(OUT/'prefix_recovery.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(dict(complete_files=len(records), summary_present=report['summary_present'],
                      last_files=[r['file'] for r in records[-8:]], whole_archive_verified=False), indent=2))
