"""Verify explicit remotely returned audit archive and extract into new results folder."""
from pathlib import Path
import tarfile,hashlib,json
ROOT=Path(__file__).resolve().parents[3];D=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/remote_audit_capture_01';p=D/'audit_outputs_01.tar';expected='a1115eedb23f5574e0c490c608a3fa1562dd9c3abfbc7c12e12acf683c8093ad';actual=hashlib.sha256(p.read_bytes()).hexdigest()
if actual!=expected:raise ValueError('archive hash mismatch')
with tarfile.open(p) as t:
 for m in t.getmembers():
  if m.issym() or m.islnk() or Path(m.name).is_absolute() or '..' in Path(m.name).parts:raise ValueError('unsafe member')
 t.extractall(D)
(D/'capture.json').write_text(json.dumps({'archive_sha256':actual,'scope':'Selected completed and failed GPU controls; immutable returned audit evidence.'},indent=2));print('verified',actual)
