"""Read actual native pairs; right-handed RF mapping and streaming immutable upload."""
import argparse,copy,json,subprocess,time,traceback
from types import SimpleNamespace
import numpy as np
from common import *
from field_map import register,controls
from geometry import source_table

def upload(npz,meta):
    files=[npz,meta];remote=REMOTE
    # File names come only from generated numeric wavelength labels.
    for p in files:assert p.name.startswith('field_') and '/' not in p.name
    scp=['scp','-F','C:/Users/wuxianzhi/paratera_config','-o','BatchMode=yes','-o','ConnectTimeout=8']
    subprocess.run(scp+[str(p) for p in files]+['GPU-cloud4090:'+remote+'/incoming/'],check=True,timeout=80)
    lines=''.join(sha(p)+'  incoming/'+p.name+'\n' for p in files)
    command=f'cd {remote} && sha256sum -c - && test ! -e data/{meta.name} && mv -n incoming/{npz.name} data/{npz.name} && mv -n incoming/{meta.name} data/{meta.name}'
    r=subprocess.run(SSH+[command],input=lines.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
    if r.returncode:raise RuntimeError('Upload state uncertain; reconcile before retry: '+r.stderr.decode(errors='replace'))
    return {'time':now(),'files':{p.name:sha(p) for p in files},'remote':remote,'stdout':r.stdout.decode()}

def main(args):
    native=OUT/args.native;data=OUT/'data';folder=OUT/args.record;folder.mkdir(exist_ok=False)
    cfg=json.loads((HERE/'config.json').read_text(encoding='utf-8'));grid=cfg['spatial']['grid'];dx=cfg['spatial']['window_mm']*1e-3/grid
    ax=(np.arange(grid)-grid//2)*dx;X,Y=np.meshgrid(ax,ax);D=np.diag([-1.,1.,-1.]);done=set();records=[];start=time.monotonic()
    receipt={'records':records,'completed':False,'time':now(),'frame_controls':controls(),'legacy_field_sampling_pass':False}
    try:
        while True:
            cases={}
            for p in native.glob('*/case.json'):
                d=json.loads(p.read_text(encoding='utf-8'));cases.setdefault(d['wavelength_nm'],{})[d['polarization']]=d
            for w,pair in sorted(cases.items(),key=lambda a:(a[0]!=400.,a[0])):
                if w in done or set(pair)!=set(('x','y')):continue
                rows=[];planes=copy.deepcopy(pair['x']['planes']);R=np.asarray(planes['15']['R']);B=R@D
                assert np.max(abs(B.T@B-np.eye(3)))<1e-12 and abs(np.linalg.det(B)-1)<1e-12
                planes['15']['R']=B.tolist()
                for pol in ('x','y'):
                    r=copy.deepcopy(pair[pol]);raw=np.asarray(r['chief']);r['chief']=(raw.copy()).tolist()
                    r['chief'][4:7]=(D@raw[4:7]).tolist();r['chief'][7:10]=(-D@raw[7:10]).tolist()
                    r['downstream']['beam_center_local_mm']=(D@raw[4:7]).tolist();rows.append(r)
                r=rows[0];c=SimpleNamespace(n=grid,dx=dx,nr=r['medium_index'],w=w);fields=[];checks=[]
                for row in rows:
                    p=Path(row['downstream']['final']['path']);assert sha(p)==row['downstream']['final']['sha256']
                    E,check=register(row,c);fields.append(E);checks.append(check)
                E=np.array(fields);carrier=c.nr*np.array(r['chief'][7:9])
                E*=np.exp(-1j*2*np.pi/(w*1e-9)*(carrier[0]*X+carrier[1]*Y))[None,None]
                base,tables=source_table(w,planes,cfg['source']['quadrature_orders'],cfg['source']['fwhm_um'])
                pe=float(np.max(abs(base['center_mm']-np.array(r['chief'][4:7]))));ce=float(np.max(abs(base['carrier']-carrier)))
                assert pe<1e-9 and ce<1e-11,('Analytic/native physical frame mismatch',w,pe,ce)
                npz=data/f'field_{w:.6f}.npz';meta=npz.with_suffix('.json');assert not npz.exists()
                np.savez_compressed(npz,envelope=E,wavelength_nm=w,central_carrier=carrier,medium_index=c.nr,x_m=ax,y_m=ax)
                md={'wavelength_nm':w,'file':npz.name,'sha256':sha(npz),'source_tables':tables,'planes':planes,
                    'native_planes':pair['x']['planes'],'carrier':carrier.tolist(),'medium_index':c.nr,'mapping_checks':checks,
                    'actual_API_position_error_mm':pe,'actual_API_carrier_error':ce,
                    'frame':'physical forward right-handed B=R_native diag(-1,1,-1)',
                    'native_beams':[row['downstream']['final'] for row in rows],'native_source_config_sha256':sha(HERE/'config.json')}
                save(meta,md);row={'wavelength_nm':w,'file':npz.name,'metadata':meta.name,'sha256':sha(npz),'metadata_sha256':sha(meta)}
                if args.upload:save(folder/f'upload_{len(records):03}.json',upload(npz,meta))
                records.append(row);done.add(w);state(folder/'pack_state.json',receipt)
                print(json.dumps({'packed':len(done),'w':w,'seconds':time.monotonic()-start,'position_error_mm':pe,'carrier_error':ce}),flush=True)
            series=json.loads((native/'series.json').read_text(encoding='utf-8')) if (native/'series.json').exists() else {}
            if series.get('error'):raise RuntimeError(series['error'])
            if series.get('exports_pass') and len(done)*2==len(series['cases']):receipt['completed']=True;break
            if args.limit and len(done)>=args.limit:break
            if now()>json.loads((OUT/'authorization.json').read_text(encoding='utf-8'))['local_wait_deadline']:raise TimeoutError('Original one-hour local wait deadline, not reset')
            time.sleep(1.)
    except Exception:receipt['error']=traceback.format_exc();print(receipt['error'],flush=True)
    state(folder/'pack_state.json',receipt)
    if receipt['completed']:save(data/'inputs_initial_01.json',{'records':records,'orders':[3,5]})
    return 0 if receipt['completed'] or args.limit and len(done)>=args.limit else 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--native',required=True);p.add_argument('--record',required=True);p.add_argument('--upload',action='store_true');p.add_argument('--limit',type=int)
    raise SystemExit(main(p.parse_args()))
