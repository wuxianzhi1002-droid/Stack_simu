# 实际执行的参数筛选代码

仅执行本文Python代码块，工作目录必须为仓库根目录。读取旧模型纯函数，不导入其带输出副作用的模块；不修改旧工程。

```python
from pathlib import Path
import ast, contextlib, hashlib, io, json, platform
import numpy as np
ROOT=Path.cwd()
MODEL=ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/design_model_v3.py'
MATERIAL=MODEL.parent/'material_caf2_2014.json'
FROZEN=ROOT/'work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/frozen_prescription.json'
# Read only: select pure definitions; do not import the original module (its top level creates an output directory).
tree=ast.parse(MODEL.read_text(encoding='utf-8'))
mat=json.loads(MATERIAL.read_text(encoding='utf-8'))
g={'np':np,'RAD':np.pi/180,'CA_A':np.array(mat['A']),'CA_B':np.array(mat['B_um2'])}
for node in tree.body:
    if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PARAM' for t in node.targets):
        exec(compile(ast.Module(body=[node],type_ignores=[]),str(MODEL),'exec'),g)
for node in tree.body:
    if isinstance(node,ast.FunctionDef) and node.name in ['caf2','unit','dot','snell','setup','grating','trace','K','intervals','footprint','fieldjac']:
        exec(compile(ast.Module(body=[node],type_ignores=[]),str(MODEL),'exec'),g)
DET=2048*.0135

def calc(angle=63.,sigma=79.,apex=65.,fc=120.,fa=150.,w=20.,h=30.,rot=0.,count=129,circle=False,retain=False):
    par=dict(g['PARAM'],beam_diameter_mm=6.,blaze_deg=angle,line_density_per_mm=sigma,prism_apex_deg=apex,f_col_mm=fc,f_cam_mm=fa,slit_width_um=w,slit_height_um=h,slit_rotation_deg=rot)
    sy,curves=g['footprint'](par,count)
    lam=np.concatenate([c['l'] for c in curves]);m=np.concatenate([np.full_like(c['l'],c['m']) for c in curves])
    x=np.concatenate([c['x'] for c in curves]);y=np.concatenate([c['y'] for c in curves])
    j=g['fieldjac'](lam,m,par,sy)
    xp,yp=g['trace'](lam+.0001,m,par,sy);xm,ym=g['trace'](lam-.0001,m,par,sy)
    v=np.stack([xp-xm,yp-ym],axis=-1)/.0002
    n=np.stack([j[:,1,1],-j[:,0,1]],axis=-1)
    q=n/np.sum(n*v,axis=-1)[:,None] # local wavelength gradient, q.Jv=0, q.dX/dlambda=1
    slit=np.abs(np.sum(q*j[:,:,0],axis=-1))*w/1000
    pix=.027*np.linalg.norm(q,axis=-1)
    if circle:
        ex=np.linalg.norm(j[:,0,:],axis=-1)*w/2000
        ey=np.linalg.norm(j[:,1,:],axis=-1)*w/2000
    else:
        ex=(abs(j[:,0,0])*w+abs(j[:,0,1])*h)/2000
        ey=(abs(j[:,1,0])*w+abs(j[:,1,1])*h)/2000
    N=6*sigma/np.cos(np.deg2rad(angle));dif=lam/(m*N)
    gap_entries=[];pair_geom=[]
    for a,b in zip(curves,curves[1:]):
        lo=max(min(a['y']),min(b['y']));hi=min(max(a['y']),max(b['y']))
        if hi<=lo: continue
        yy=np.linspace(lo,hi,count)
        la=np.interp(yy,a['y'],a['l']);lb=np.interp(yy,b['y'],b['l'])
        xa,_=g['trace'](la,a['m'],par,sy);xb,_=g['trace'](lb,b['m'],par,sy)
        ja=g['fieldjac'](la,a['m'],par,sy);jb=g['fieldjac'](lb,b['m'],par,sy)
        if circle:
            half=(np.linalg.norm(ja[:,0,:],axis=-1)+np.linalg.norm(jb[:,0,:],axis=-1))*w/2000
        else:
            half=((abs(ja[:,0,0])+abs(jb[:,0,0]))*w+(abs(ja[:,0,1])+abs(jb[:,0,1]))*h)/2000
        sep=abs(xa-xb);k=int(np.argmin(sep-half));gap_entries.append(float((sep-half)[k]))
        pair_geom.append((sep,half))
    order_intervals=sorted([(c['l'][0],c['l'][-1]) for c in curves])
    coverage_gap=max([order_intervals[i+1][0]-order_intervals[i][1] for i in range(len(order_intervals)-1)]+[0.])
    ans=dict(angle_deg=angle,sigma_per_mm=sigma,prism_apex_deg=apex,f_col_mm=fc,f_cam_mm=fa,slit_um=[w,h],rotation_deg=rot,circular_source=circle,
      orders=[curves[0]['m'],curves[-1]['m']],order_count=len(curves),K_nm=g['K'](par),N_illuminated=N,grating_footprint_disp_mm=6/np.cos(np.deg2rad(angle)),
      coverage_gap_nm=coverage_gap,max_diffraction_scale_nm=float(max(dif)),max_rectified_slit_width_nm=float(max(slit)),max_two_pixel_gradient_scale_nm=float(max(pix)),max_raw_y_slit_width_nm=float(max(2*ey/abs(v[:,1]))),
      cross_span_mm=float(max(x+ex)-min(x-ex)),main_span_mm=float(max(y+ey)-min(y-ey)),min_linear_geometric_edge_gap_mm=min(gap_entries),
      accepted_NA_paraxial=3/fc,uniform_NA022_fraction=(3/fc/.22)**2,format_fits_27p648=bool(max(x+ex)-min(x-ex)<DET and max(y+ey)-min(y-ey)<DET))
    if retain:
        return ans,(x,y,ex,ey,slit,pix,pair_geom)
    return ans

cases={
 'fixed_300mm':dict(angle=46,sigma=54.49,apex=55,fc=300,fa=300,w=20,h=30,rot=-15),
 'scaled_72mm':dict(angle=46,sigma=54.49,apex=55,fc=72,fa=72,w=20,h=30,rot=-15),
 '46deg_150mm':dict(angle=46,sigma=54.49,apex=55,fc=150,fa=180,w=20,h=30,rot=0),
 'balanced_63deg':dict(angle=63,sigma=79,apex=65,fc=120,fa=150,w=20,h=30,rot=0),
 'compact_75deg':dict(angle=75,sigma=79,apex=70,fc=100,fa=120,w=20,h=30,rot=0),
 'full_200um_core':dict(angle=75,sigma=79,apex=70,fc=300,fa=100,w=200,h=200,rot=0,circle=True)}
results={name:calc(**par) for name,par in cases.items()}
# Grid screening, not a global optical-prescription optimization.
# Criteria are design margins chosen for this analysis, not measured acceptance tests.
passing=[];tested=0;invalid=[]
for angle in [46.,63.,75.]:
 for sigma in [31.6,54.49,79.]:
  for apex in [55.,60.,65.,70.]:
   try:
    base,z=calc(angle=angle,sigma=sigma,apex=apex,count=17,retain=True)
   except ValueError as e:
    invalid.append([angle,sigma,apex,str(e)]);continue
   x,y,ex,ey,slit,pix,pairs=z
   for fc in [72.,100.,120.,150.,200.,300.]:
    for fa in [72.,100.,120.,150.,180.,200.,300.]:
     tested+=1;s=120/fc;t=fa/150
     spx=float((max(x+ex*s)-min(x-ex*s))*t);spy=float((max(y+ey*s)-min(y-ey*s))*t)
     gap=float(min(np.min(sep-half*s) for sep,half in pairs)*t)
     sl=float(max(slit)*s);pi=float(max(pix)/t)
     if base['max_diffraction_scale_nm']<=.020 and sl<=.030 and pi<=.035 and max(spx,spy)<=25 and gap>=.0405:
      passing.append(dict(angle=angle,sigma=sigma,apex=apex,fc=fc,fa=fa,sum_f_mm=fc+fa,diff_nm=base['max_diffraction_scale_nm'],slit_nm=sl,two_pix_nm=pi,cross_span_mm=spx,main_span_mm=spy,gap_mm=gap))
passing.sort(key=lambda a:(a['sum_f_mm'],a['angle'],a['sigma'],a['apex']))
# Independent numerical density check for the chosen balanced candidate.
fine=calc(**cases['balanced_63deg'],count=257)
convergence={key:fine[key]-results['balanced_63deg'][key] for key in ['max_rectified_slit_width_nm','max_two_pixel_gradient_scale_nm','cross_span_mm','main_span_mm','min_linear_geometric_edge_gap_mm']}
# Ideal 1-D incoherent circular-pupil LSF surrogate, NOT a system Huygens/FFT PSF.
# delta=lambda/(mN) sets pupil transfer cutoff 1/delta; source and detector are rectangular.
# No actual aberrations, wavefront, coatings, polarization, coherence or ray-derived pupil phases.
def ideal_lsf(par,lam,dx=.0001):
 p=dict(g['PARAM'],blaze_deg=par['angle'],line_density_per_mm=par['sigma'],prism_apex_deg=par['apex'],f_col_mm=par['fc'],f_cam_mm=par['fa'],slit_rotation_deg=par['rot'])
 sy=g['setup'](p);m=int(np.floor(g['K'](p)/lam+.5));j=g['fieldjac'](lam,m,p,sy)
 xp,yp=g['trace'](lam+.0001,m,p,sy);xm,ym=g['trace'](lam-.0001,m,p,sy);v=np.array([xp-xm,yp-ym])/.0002
 n=np.array([j[1,1],-j[0,1]]);q=n/np.dot(n,v);sw=abs(np.dot(q,j[:,0]))*par['w']/1000
 delta=lam/(m*6*par['sigma']/np.cos(np.deg2rad(par['angle'])))
 nfft=int(round(6.5536/dx));freq=np.fft.rfftfreq(nfft,dx);nu=np.clip(freq*delta,0,1)
 mtf=2/np.pi*(np.arccos(nu)-nu*np.sqrt(1-nu*nu))
 mtf*=np.sinc(sw*freq)*np.sinc(.0135*q[0]*freq)*np.sinc(.0135*q[1]*freq)
 ls=np.fft.irfft(mtf,nfft);i=np.where(ls[:nfft//2]<ls[0]/2)[0][0]
 return float(2*dx*(i-1+(ls[0]/2-ls[i-1])/(ls[i]-ls[i-1])))
lsf={name:{str(l):ideal_lsf(cases[name],l) for l in [200.,400.,600.]} for name in ['fixed_300mm','balanced_63deg','compact_75deg']}
lsf_delta=ideal_lsf(cases['balanced_63deg'],600.,.00005)-lsf['balanced_63deg']['600.0']
output=dict(scope='6 mm first-order parameter feasibility; no native solver or hardware-resolution validation',environment=dict(python=platform.python_version(),numpy=np.__version__),
 source_hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [MODEL,MATERIAL,FROZEN]},cases=results,
 grid=dict(tested=tested,invalid_base_geometries=invalid,passing_count=len(passing),best_by_sum_focal_lengths=passing[:12],best_angle_le_65=next((a for a in passing if a['angle']<=65),None)),
 balanced_129_to_257_delta=convergence,ideal_1d_lsf_fwhm_nm=lsf,ideal_1d_lsf_dx_halving_delta_nm=lsf_delta)
print(json.dumps(output,ensure_ascii=False,indent=2))
```
