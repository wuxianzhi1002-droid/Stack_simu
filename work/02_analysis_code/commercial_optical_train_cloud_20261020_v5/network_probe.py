"""Read-only direct versus existing local HTTP CONNECT route; no SSH credentials."""
import socket,time,json,datetime
from collect_nodes import OUT,save

def probe(proxy):
    start=time.monotonic();s=None
    try:
        s=socket.create_connection(('127.0.0.1',7890) if proxy else ('36.103.199.179',22),timeout=7)
        s.settimeout(7);header=b''
        if proxy:
            s.sendall(b'CONNECT 36.103.199.179:22 HTTP/1.1\r\nHost: 36.103.199.179:22\r\n\r\n')
            while b'\r\n\r\n' not in header and len(header)<8192:header+=s.recv(1)
            if b' 200 ' not in header.split(b'\r\n')[0]:raise RuntimeError(header.decode(errors='replace'))
        banner=s.recv(1024).decode(errors='replace')
        return {'pass':banner.startswith('SSH-2.0-'),'route':'local_HTTP_CONNECT' if proxy else 'direct',
                'response':header.decode(errors='replace'),'banner':banner,'seconds':time.monotonic()-start}
    except Exception as exc:return {'pass':False,'route':'local_HTTP_CONNECT' if proxy else 'direct',
                                    'error':repr(exc),'seconds':time.monotonic()-start}
    finally:
        if s:s.close()

if __name__=='__main__':
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
    result={'timestamp':stamp,'target':'36.103.199.179:22','read_only':True,'no_credentials':True,
            'tests':[probe(False),probe(True)]}
    save(OUT/('network_probe_'+stamp+'.json'),result);print(json.dumps(result),flush=True)
