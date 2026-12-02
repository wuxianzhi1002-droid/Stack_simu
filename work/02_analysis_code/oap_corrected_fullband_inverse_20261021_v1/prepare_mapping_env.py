"""Isolated local array-registration environment; never modify native/global env."""
import subprocess,sys
from common import *
if __name__=='__main__':
    target=ROOT/'work/06_environment/oap_frame_map_20261021_v1'
    assert not target.exists()
    subprocess.run([sys.executable,'-m','venv','--system-site-packages',str(target)],check=True)
    python=target/'Scripts/python.exe'
    r=subprocess.run([str(python),'-m','pip','install','--no-deps','finufft==2.5.1'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
    (OUT/'mapping_environment_install.stdout').write_bytes(r.stdout);(OUT/'mapping_environment_install.stderr').write_bytes(r.stderr)
    save(OUT/'mapping_environment.json',{'python':str(python),'finufft':'2.5.1','returncode':r.returncode,'global_or_native_environment_modified':False,
        'prior_pack_smoke':'Import failed before calculation: missing finufft; no numerical output existed'})
    raise SystemExit(r.returncode)
