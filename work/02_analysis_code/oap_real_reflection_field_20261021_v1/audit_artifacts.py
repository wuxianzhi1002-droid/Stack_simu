"""Independent saved-array, native report normalization, provenance audit.

Reads only completed native cases. No optical model, field fit or threshold change.
Native text precision is limited, so its power/peak closure tolerance is 1e-4.
"""
import argparse, importlib.metadata, json, platform, re, shutil, sys
import numpy as np
from common import HERE, ROOT, OUT, SOURCE, save, sha
from native_fields import read_zbf, READER, OLD

def main(run,name):
    folder=OUT/run; output=OUT/name; output.mkdir(exist_ok=False)
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    assert all(sha(HERE/k)==v for k,v in manifest['code_sha256'].items())
    assert sha(SOURCE)==manifest['original_model_sha256']
    rows=[]; files={}
    for path in sorted(folder.glob('*/complete.json')):
        d=json.loads(path.read_text(encoding='utf-8')); case=path.parent
        with np.load(case/'fields.npz') as arrays:
            f=read_zbf(d['downstream']['path'])
            for key in ('Ex','Ey','x_m','y_m','index','wavelength_vacuum_m'):
                assert np.array_equal(arrays[key],f[key]),(case.name,key)
        assert sha(case/'corrected_physical_model.zmx')==d['model_sha256']
        for stage,record in [('after_oap',d['upstream']),('at_rf',d['downstream'])]:
            f=read_zbf(case/(stage+'.zbf'))
            with (case/(stage+'_pop_report.txt')).open(encoding='utf-16') as stream:
                header=stream.read(1100)
            power=float(re.search(r'总功率\s*=\s*([\d.Ee+\-]+)',header).group(1))
            peak=float(re.search(r'峰值辐照度\s*=\s*([\d.Ee+\-]+)',header).group(1))
            computed_peak=float(np.max(abs(f['Ex'])**2+abs(f['Ey'])**2)/(f['dx_m']*f['dy_m'])*1e-6)
            power_error=abs(f['raw_power_sum']/power-1); peak_error=abs(computed_peak/peak-1)
            assert power_error<1e-4 and peak_error<1e-4,(case.name,stage,power_error,peak_error)
            assert sha(case/(stage+'.zbf'))==record['sha256']
            rows.append({'case':case.name,'stage':stage,'native_report_power_W':power,
                         'array_sum_power_W':f['raw_power_sum'],'power_relative_error':power_error,
                         'native_report_peak_W_per_mm2':peak,'array_peak_W_per_mm2':computed_peak,
                         'peak_relative_error':peak_error,'pass':True})
        for p in case.iterdir():
            if p.is_file(): files[str(p.relative_to(OUT))]=sha(p)
    wanted=len(manifest['waves_nm'])*len(manifest['polarizations'])*len(manifest['grids'])
    assert len(rows)==2*wanted,('incomplete native cases',len(rows),wanted)
    # Small explicit local source copies only; no environments or large input datasets.
    frozen=output/'frozen_code'; frozen.mkdir()
    allow=list(HERE.glob('*.py'))+[SOURCE,READER,OLD/'zbf_stop.py',READER.parent/'connect_probe.py']
    copied=[]
    for p in allow:
        target=frozen/('original_nominal.zmx' if p==SOURCE else p.name)
        assert not target.exists(); shutil.copy2(p,target); assert sha(target)==sha(p)
        copied.append({'source':str(p),'saved':str(target),'sha256':sha(target)})
    versions={}
    for name in ('numpy','scipy','matplotlib','pythonnet'):
        try: versions[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError: versions[name]=None
    result={'run_id':run,'passed':True,'native_case_count':wanted,'normalization_rows':rows,
            'native_text_rounding_tolerance':1e-4,'file_sha256':files,'frozen_inputs':copied,
            'python':sys.version,'executable':sys.executable,'platform':platform.platform(),'packages':versions,
            'units':'Native sample |Ex|^2+|Ey|^2 sums to W; divide by cell area for irradiance, not V/m',
            'source_unchanged':True,'sampling_qualification_not_implied':True}
    save(output/'artifact_audit.json',result); print({'passed':True,'cases':wanted,'report':str(output/'artifact_audit.json')},flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run-id',required=True);p.add_argument('--name',required=True)
    args=p.parse_args();main(args.run_id,args.name)
