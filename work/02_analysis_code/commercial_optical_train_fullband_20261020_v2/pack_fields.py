"""Persist RF envelopes and exact chief/Jones source tables, optional streaming.

No spectral interpolation of complex fields; every packed wavelength is an
actual POP pair. Relative x/y polarization phase is preserved (common gauge).
"""
import argparse,json,time,sys,traceback
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from common import HERE,CONFIG,sha,save,update
from rf_map import register
from geometry import source_table

def pack(native,out,watch,expected=None):
    out=out.resolve();out.mkdir(parents=True,exist_ok=False);manifest={'records':[],'completed':False,'configuration':CONFIG,
        'approximation':'Exact center POP; chief/Jones-exact local shift-invariant finite-source diffraction proxy','field_interpolation':False}
    done=set();grid=CONFIG['spatial']['grid'];dx=CONFIG['spatial']['window_mm']*1e-3/grid
    ax=(np.arange(grid)-grid//2)*dx;X,Y=np.meshgrid(ax,ax)
    try:
        while True:
            cases={}
            for f in native.glob('*/case.json'):
                row=json.loads(f.read_text(encoding='utf-8'));cases.setdefault(row['wavelength_nm'],{})[row['polarization']]=row
            for w,pair in sorted(cases.items()):
                if w in done or set(pair)!=set(('x','y')):continue
                rows=[pair['x'],pair['y']];r=rows[0]
                c=SimpleNamespace(n=grid,dx=dx,nr=r['medium_index'],w=w)
                actual=[];checks=[]
                for row in rows:
                    if sha(row['downstream']['final']['path'])!=row['downstream']['final']['sha256']:raise ValueError('Native beam hash changed')
                    E,check=register(row,c);actual.append(E);checks.append(check)
                E=np.asarray(actual);carrier=r['medium_index']*np.asarray(r['chief'][7:9])
                E*=np.exp(-1j*2*np.pi/(w*1e-9)*(carrier[0]*X+carrier[1]*Y))[None,None]
                base,tables=source_table(w,r['planes'],CONFIG['source']['quadrature_orders'],CONFIG['source']['fwhm_um'])
                error_position=float(np.max(abs(base['center_mm']-np.asarray(r['chief'][4:7]))))
                error_carrier=float(np.max(abs(base['carrier']-carrier)))
                if error_position>1e-9 or error_carrier>1e-11:raise ValueError(f'Analytic ray differs from actual API: {error_position}mm/{error_carrier}')
                file=out/f'field_{w:.6f}.npz';np.savez_compressed(file,envelope=E,wavelength_nm=w,central_carrier=carrier,medium_index=c.nr,x_m=ax,y_m=ax)
                metadata={'wavelength_nm':w,'file':file.name,'sha256':sha(file),'source_tables':tables,'planes':r['planes'],
                          'carrier':carrier.tolist(),'medium_index':c.nr,'actual_API_position_error_mm':error_position,
                          'actual_API_carrier_error':error_carrier,'mapping_checks':checks,
                          'native_beams':[{'path':row['downstream']['final']['path'],'sha256':row['downstream']['final']['sha256']} for row in rows]}
                save(out/f'field_{w:.6f}.json',metadata);manifest['records'].append(metadata);done.add(w)
                update(out/'fields.json',manifest);print(f'PACKED {len(done)} {w:.6f}nm',flush=True)
            state=json.loads((native/'series.json').read_text(encoding='utf-8')) if (native/'series.json').exists() else {}
            if state.get('error'):raise RuntimeError('Native exporter failed: '+state['error'])
            if state.get('exports_pass'):
                if len(done)*2!=len(state['cases']):raise ValueError('Packed/native case mismatch')
                manifest['completed']=True;break
            if not watch:break
            time.sleep(.5)
    except Exception:manifest['error']=traceback.format_exc();print(manifest['error'],flush=True)
    update(out/'fields.json',manifest)
    return 0 if manifest['completed'] else 1
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--native',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--watch',action='store_true')
    a=p.parse_args();sys.exit(pack(a.native,a.output,a.watch))
