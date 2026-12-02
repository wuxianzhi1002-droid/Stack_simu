"""Optiland explicit sequential arm geometry for one common planar plate.
Ideal material at 400 nm; coating/phase and reflective imaging relay not modeled.
"""
import json
from pathlib import Path
import numpy as np
from optiland import optic,materials
from optiland.rays import RealRays
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1/optiland_michelson_03';OUT.mkdir(parents=True,exist_ok=False)
a=np.pi/4;normal=np.array([-np.sin(a),0,np.cos(a)]);d=3.;back=normal*d; cf=np.array([100.,0,0]); cb=cf-normal*d
n=1.470127387399971;glass=materials.IdealMaterial(n=n)
def spec(name,pos,rot,material='air'):
 return (name,dict(x=float(pos[0]),y=float(pos[1]),z=float(pos[2]),ry=rot,material=material))
bs=spec('BS front',[0,0,0],-a);br=spec('BS rear',back,-a);compf=spec('comp front',cf,-a);compb=spec('comp rear',cb,-a)
def setmat(s,m):return (s[0],{**s[1],'material':m})
def branch(kind,move=0,xy=(0.,0.),direction=(0.,0.)):
 if kind=='reflected':
  seq=[setmat(bs,'mirror'),setmat(compf,glass),compb,spec('fixed mirror',[200,0,0],np.pi/2,'mirror'),setmat(compb,glass),compf,setmat(bs,glass),br,spec('P1',[-100,0,0],np.pi/2)]
 else:
  seq=[setmat(bs,glass),br,spec('scan mirror',[0,0,200+move],0,'mirror'),setmat(br,glass),setmat(bs,'mirror'),br,spec('P1',[-100,0,0],np.pi/2)]
 o=optic.Optic(name=kind);o.surfaces.add(index=0,z=-100)
 for i,(name,kw) in enumerate(seq,1):o.surfaces.add(index=i,comment=name,**kw)
 ray=RealRays(x=[xy[0]],y=[xy[1]],z=[-100.],L=[direction[0]],M=[direction[1]],N=[np.sqrt(1-direction[0]**2-direction[1]**2)],intensity=[1.],wavelength=[w/1000.]);trace=[]
 for i,(name,_) in enumerate(seq,1):
  o.surfaces[i].trace(ray);trace.append({'name':name,'xyz_mm':[float(ray.x[0]),float(ray.y[0]),float(ray.z[0])],'direction':[float(ray.L[0]),float(ray.M[0]),float(ray.N[0])],'opd_mm':float(ray.opd[0]),'intensity':float(ray.i[0])})
 return trace
report={'scope':'Real glass-plane geometry in Optiland at 400nm, shared plate two explicit sequential branches; single chief ray, no coating, vector field, polarization, physical apertures, ghost or imaging relay. Compensation plate is separate parallel 3mm glass element.','glass_index_note':'per wavelength from field metadata','splitter_front_mm':[0,0,0],'splitter_rear_mm':back.tolist(),'comp_front_mm':cf.tolist(),'comp_rear_mm':cb.tolist(),'runs':{}}
DATA=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data'
report['runs']={}
for path in sorted(DATA.glob('field_*.json')):
 meta=json.loads(path.read_text(encoding='utf8')); w=meta['wavelength_nm']
 if w==400.: continue
 n=float(meta['medium_index']);glass=materials.IdealMaterial(n=n)
 for direction in [(0.,0.),(.002,0.),(0.,.002)]:
  for kind,move in [('reflected',0),('transmitted',0),('transmitted',4.),('transmitted',-4.)]:
   report['runs'][f'{w:.6f}_{direction}_{kind}_{move:+.3f}mm']=branch(kind,move,(0.,0.),direction)
report['scope']='92 distinct frozen wavelength nodes excluding previously computed 400nm; actual fixed physical planes, lossless real C79-80 index at each node, 3 probe directions; chief or controlled rays only, not actual upstream P0 or wave overlap.'
(OUT/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf8');print('Optiland ray runs',len(report['runs']))
