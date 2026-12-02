"""Read back native images/rays and compare exact saved optical definitions; no new Zemax run."""
from pathlib import Path
import ast,hashlib,json,re,sys
import numpy as np
from PIL import Image
from export_native import ROOT,OUT,SOURCE,sha

KEYS={'TYPE','CURV','CONI','DISZ','GLAS','PARM','XDAT','STOP','ELAP','CLAP','SQAP','OBDC','COAT'}
def surfaces(path):
    text=path.read_text(encoding='utf-16');sections={}
    for block in re.split(r'(?m)^SURF ',text)[1:]:
        lines=block.splitlines();number=int(lines[0]);rows=[]
        for line in lines[1:]:
            words=line.strip().split()
            if words and words[0] in KEYS:rows.append(words)
            if words and words[0] in {'DIAM','MEMA'} and number not in (0,1,5,16):rows.append(words)
        sections[number]=rows
    return sections,float(re.search(r'(?m)^ENPD (\S+)',text).group(1))

if __name__=='__main__':
    code=Path(__file__).parent
    for p in code.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'))
    report=json.loads((OUT/'native_export_03/native_layout_report.json').read_text(encoding='utf-8'))
    assert report['passed'] and report['original_unchanged'] and report['optical_surfaces_unchanged']
    exact=OUT/'native_export_01/actual_simulation_400nm.zmx';assert sha(exact)==sha(SOURCE)==report['source_sha256']
    original,pupil=surfaces(SOURCE);assert pupil==1.
    for name,expected in [('actual_model_display_only.zmx',1.),('actual_pupil.zmx',1.),('oap_coverage.zmx',22.86)]:
        model=OUT/'native_export_03'/name;definition,p=surfaces(model)
        assert definition==original and p==expected,(name,'Optical definition changed')
    images=[]
    for item in report['exports']:
        p=Path(item['path']);assert sha(p)==item['sha256']
        with Image.open(p) as img:
            img.load();assert img.size==(1800,1200)
            pix=np.asarray(img.convert('RGB'));nonwhite=int(np.any(pix<240,axis=-1).sum())
            assert nonwhite>1000
        images.append({'file':p.name,'dimensions':[1800,1200],'nonwhite_pixels':nonwhite,'sha256':sha(p)})
    for name in ('actual_pupil','oap_coverage'):
        with np.load(OUT/'native_export_03'/(name+'_native_rays.npz')) as d:r=d['rays']
        assert r.shape[0]==49 and np.isfinite(r).all() and np.all(r[:,0]==1) and np.all(r[:,2:4]==0)
        assert np.max(abs(np.linalg.norm(r[:,7:10],axis=1)-1))<1e-12
    result={'passed':True,'source_sha256':sha(SOURCE),'source_byte_identical_copy':True,
       'all_17_optical_surface_definitions_match':len(original)==17,'actual_pupil_unchanged_mm':1.,
       'optional_coverage_entrance_pupil_mm':22.86,'auto_sized_reference_outlines_excluded':[0,1,5,16],
       'no_self_built_mesh_no_fitted_surface':True,'native_rays_valid':[49,49],'native_images':images,
       'local_code_sha256':{p.name:sha(p) for p in sorted(code.glob('*.py'))},
       'python':sys.version,'limits':'One effective point-source geometry, not finite-source ensemble/POP irradiance or actual EQ99X internals'}
    with (OUT/'delivery_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2),flush=True)
