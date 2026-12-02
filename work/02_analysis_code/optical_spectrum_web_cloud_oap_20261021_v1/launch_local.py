"""Start only this localhost server hidden; never stop an unknown listener."""
import json,os,socket,subprocess,sys,time
from settings import *
if __name__=='__main__':
    with socket.socket() as s:
        if s.connect_ex(('127.0.0.1',8769))==0:raise SystemExit('Port8769 already listening; inspect owner, do not replace')
    folder=OUT/'local_server_01';folder.mkdir()
    with (folder/'stdout').open('xb') as so,(folder/'stderr').open('xb') as se:
        p=subprocess.Popen([sys.executable,'-B','-X','utf8','app.py'],cwd=HERE,stdout=so,stderr=se,
                             creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
    save(folder/'receipt.json',{'time':now(),'pid':p.pid,'command':[sys.executable,'-B','-X','utf8','app.py'],'cwd':str(HERE)})
    for _ in range(30):
        with socket.socket() as s:
            if s.connect_ex(('127.0.0.1',8769))==0:print('http://127.0.0.1:8769',p.pid);break
        if p.poll() is not None:raise RuntimeError('New server exited; read own logs')
        time.sleep(.25)
    else:raise TimeoutError('New server did not open port; do not start a duplicate')
