from pathlib import Path
import json,re,math,hashlib
import numpy as np
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[3]
MODEL=ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx'
DATA=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/native_geometry_and_rays_attempt3.json'
OUT=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/v57_native_global_layout_figure.svg'
EXPECTED='ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if sha(MODEL)!=EXPECTED:raise SystemExit('Bound model SHA mismatch')
d=json.loads(DATA.read_text(encoding='utf-8'))
if d.get('input_sha256')!=EXPECTED or d.get('task_id')!='TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01' or d.get('errors'):raise SystemExit('Native trace identity/error gate failed')
if len(d.get('surfaces',[]))!=39 or d.get('v57_existing_endpoint_crosscheck',{}).get('delta_mm',1)>1e-6:raise SystemExit('Model frame/reference gate failed')
for c in d['cases']:
 if not c.get('reached_detector') or len(c['points'])!=12 or any(p['batch_result'][:3]!=[1,0,0] for p in c['points']):raise SystemExit('Native ray completeness/status gate failed')
# Parse aperture/decenter/surface data from the exact bound UTF-16 Zemax file.
t=MODEL.read_text(encoding='utf-16'); blocks={};cur=None
for ln in t.splitlines():
 m=re.match(r'SURF\s+(\d+)',ln)
 if m:cur=int(m.group(1));blocks[cur]=[ln]
 elif cur is not None:blocks[cur].append(ln)
def rec(i,key):
 m=re.search(r'^\s*'+re.escape(key)+r'\s+([^\r\n]+)','\n'.join(blocks[i]),re.M)
 return [float(x) for x in m.group(1).split()] if m else None
surf={q['surface']:q for q in d['surfaces']}
def sag(i,x,y):
 q=surf[i];r=q['radius_mm']
 if r is None or abs(r)<1e-14:return 0.0
 c=1/r;k=q['conic'];z=1-(1+k)*c*c*(x*x+y*y)
 if z < -1e-9:raise ValueError('conic domain error')
 return c*(x*x+y*y)/(1+math.sqrt(max(0,z)))
def world(i,x,y):
 q=surf[i];R=np.asarray(q['local_axes_global_columns'],float);o=np.asarray(q['global_origin_mm'],float)
 return o+R@np.asarray([x,y,sag(i,x,y)],float)
def proj(v):
 x,y,z=map(float,v);return (0.866025403784*(x-y),0.5*(x+y)-0.707106781187*z)
optics=[(3,'R1 relay OAP','mirror'),(6,'R2 relay OAP','mirror'),(9,'C spectrometer OAP','mirror'),(12,'Echelle grating','grating'),(15,'P1 entry','prism'),(18,'P1 exit','prism'),(21,'P2 entry','prism'),(24,'P2 exit','prism'),(27,'P3 entry','prism'),(30,'P3 exit','prism'),(33,'Camera OAP','mirror'),(36,'Fixed detector','detector')]
patches=[]
for si,label,group in optics:
 ob=rec(si,'OBDC') or [0,0];cl=rec(si,'CLAP');sq=rec(si,'SQAP');verts=[]
 if cl and len(cl)>1:
  rad=cl[1];verts=[world(si,ob[0]+rad*math.cos(2*math.pi*k/64),ob[1]+rad*math.sin(2*math.pi*k/64)) for k in range(64)]
 elif sq and len(sq)>1:
  a,b=sq[:2];verts=[world(si,ob[0]-a,ob[1]-b),world(si,ob[0]+a,ob[1]-b),world(si,ob[0]+a,ob[1]+b),world(si,ob[0]-a,ob[1]+b)]
 patches.append((si,label,group,verts))
case={q['label']:q for q in d['cases']}; ref=case['400nm_m56_reference']
source=np.asarray(d['ray_seed']['origin_global_mm'],float)
common=[source]+[np.asarray(p['global_xyz_mm'],float) for p in ref['points'][:4]]
colors={'200nm_m111':'#8b4bb7','400nm_m56_reference':'#1976b9','600nm_m37':'#dc7418'}
labels={'200nm_m111':'200 nm  ·  m=111','400nm_m56_reference':'400 nm  ·  m=56','600nm_m37':'600 nm  ·  m=37'}
paths={k:[np.asarray(ref['points'][3]['global_xyz_mm'],float)]+[np.asarray(p['global_xyz_mm'],float) for p in c['points'][4:]] for k,c in case.items()}
# Confirm each hit lies on the prescribed surface equation in its ZOS-API global frame.
res=[]
for c in d['cases']:
 for pt in c['points']:
  i=pt['surface'];q=surf[i];R=np.asarray(q['local_axes_global_columns'],float);o=np.asarray(q['global_origin_mm'],float);loc=R.T@(np.asarray(pt['global_xyz_mm'],float)-o)
  res.append(abs(float(loc[2])-sag(i,float(loc[0]),float(loc[1]))))
if max(res)>1e-5:raise SystemExit(f'Surface equation residual too large: {max(res)}')
# normal-vector glyphs show actual surface tilt; vector display length is fixed at 70 mm.
normal_lines=[]
for i in [3,6,9,12,33]:
 pt=np.asarray(next(p['global_xyz_mm'] for p in ref['points'] if p['surface']==i),float);q=surf[i];R=np.asarray(q['local_axes_global_columns'],float);o=np.asarray(q['global_origin_mm'],float);loc=R.T@(pt-o);r=q['radius_mm']
 if r is None or abs(r)<1e-14:n=np.array([0.,0.,1.])
 else:
  c=1/r;k=q['conic'];den=math.sqrt(max(1e-12,1-(1+k)*c*c*(loc[0]**2+loc[1]**2)));n=np.array([-c*loc[0]/den,-c*loc[1]/den,1.])
 n/=np.linalg.norm(n);normal_lines.append((pt,pt+R@n*45))
allp=[v for _,_,_,vs in patches for v in vs]+common+[v for ps in paths.values() for v in ps]+[v for pair in normal_lines for v in pair]
uv=np.asarray([proj(p) for p in allp]);umin,vmin=uv.min(axis=0);umax,vmax=uv.max(axis=0)
W,H=2400,1420;x0,y0,pw,ph=70,115,1570,1070;margin=50
scale=min((pw-2*margin)/(umax-umin),(ph-2*margin)/(vmax-vmin));ox=x0+margin+(pw-2*margin-scale*(umax-umin))/2-scale*umin;oy=y0+margin+(ph-2*margin-scale*(vmax-vmin))/2+scale*vmax
def scr(v):u,w=proj(v);return ox+scale*u,oy-scale*w
def pstr(v):x,y=scr(v);return f'{x:.2f},{y:.2f}'
def esc(s):return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">',
'<title id="title">v57 native Zemax 3D optical layout and traced rays</title>','<desc id="desc">Global 3D optical surfaces and actual OpticStudio ray paths for 200, 400, and 600 nm.</desc>',
'<defs><marker id="arr" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0 0 L10 5 L0 10Z" fill="context-stroke"/></marker><marker id="narr" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0 0 L9 4.5 L0 9Z" fill="#d74b42"/></marker>',
'<style>text{font-family:Segoe UI,Arial,sans-serif}.title{font-size:32px;font-weight:700;fill:#18324b}.sub{font-size:16px;fill:#52677d}.small{font-size:12px;fill:#42566b}.tiny{font-size:10.5px;fill:#52677d}.panel{fill:#fff;stroke:#d4dde7;stroke-width:1.5}.ray{fill:none;stroke-width:4;stroke-linecap:round;stroke-linejoin:round}.badge{fill:#18324b;stroke:#fff;stroke-width:1.5}.badgeTxt{font-size:10px;font-weight:700;fill:#fff;text-anchor:middle;dominant-baseline:central}</style></defs>',
'<rect width="100%" height="100%" fill="#f4f7fa"/>',
'<text class="title" x="60" y="56">v57 Zemax 实际三维布局与代表性光线</text>',
'<text class="sub" x="60" y="84">ZOS-API 全局面矩阵 + 原生顺序光线追迹 · XYZ 正交等比例投影（mm）</text>',
f'<rect class="panel" x="{x0}" y="{y0}" width="{pw}" height="{ph}" rx="14"/>',
f'<text class="sub" x="{x0+20}" y="{y0+30}">Global XYZ isometric view · model-positioned apertures · actual surface-hit paths</text>']
fill={'mirror':'#63788f','grating':'#8654a5','prism':'#20a39e','detector':'#d59a2a'}
# Actual CLAP/SQAP outlines transformed by each surface's global matrix and prescription decenter.
for si,label,group,verts in patches:
 if len(verts)<3:continue
 svg.append(f'<polygon points="{" ".join(pstr(v) for v in verts)}" fill="{fill[group]}" fill-opacity="0.035" stroke="{fill[group]}" stroke-width="1.25" stroke-opacity="0.9"/>')
 hit=np.asarray(next(p['global_xyz_mm'] for p in ref['points'] if p['surface']==si),float);x,y=scr(hit)
 svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4.5" fill="{fill[group]}" stroke="white" stroke-width="1.2"/><circle class="badge" cx="{x+9:.2f}" cy="{y-9:.2f}" r="9"/><text class="badgeTxt" x="{x+9:.2f}" y="{y-9:.2f}">{si}</text>')
# Shared input ray before the grating; the three test cases use the same object-field ray and upstream optics.
svg.append(f'<polyline points="{" ".join(pstr(v) for v in common)}" fill="none" stroke="#243b53" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" marker-mid="url(#arr)"/>')
# Distinct wavelength/order ray paths after the grating; dashed portions lie inside the three glass blocks.
seq=[12,15,18,21,24,27,30,33,36]
for key,pts in paths.items():
 col=colors[key]
 for j in range(len(pts)-1):
  a,b=scr(pts[j]),scr(pts[j+1]);dash=' stroke-dasharray="7 4"' if (seq[j],seq[j+1]) in {(15,18),(21,24),(27,30)} else ''
  marker=' marker-end="url(#arr)"' if j in (0,6) else ''
  svg.append(f'<path class="ray" d="M{a[0]:.2f},{a[1]:.2f} L{b[0]:.2f},{b[1]:.2f}" stroke="{col}"{dash}{marker}/>')
for a,b in normal_lines:
 p,q=scr(a),scr(b);svg.append(f'<path d="M{p[0]:.2f},{p[1]:.2f} L{q[0]:.2f},{q[1]:.2f}" stroke="#d74b42" stroke-width="1.8" marker-end="url(#narr)"/>')
sx,sy=scr(source);svg.append(f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="6" fill="#18324b"/><text class="small" x="{sx+8:.2f}" y="{sy+18:.2f}">S0 central field</text>')
# Global XYZ direction triad (screen glyph; coordinate directions are exact).
bx,by=x0+pw-105,y0+ph-95
for lab,dx,dy,col in [('X',0.866, -0.5, '#cf4d4d'),('Y',-0.866, -0.5, '#3d8b57'),('Z',0.0,0.707, '#3e6fb0')]:
 ex,ey=bx+58*dx,by+58*dy;svg.append(f'<path d="M{bx:.1f},{by:.1f} L{ex:.1f},{ey:.1f}" stroke="{col}" stroke-width="2.5" marker-end="url(#arr)"/><text class="small" x="{ex+4:.1f}" y="{ey-3:.1f}" fill="{col}">{lab}</text>')
svg.append(f'<text class="tiny" x="{bx-70:.1f}" y="{by+28:.1f}">global XYZ directions</text>')
# Legend panel and frame-origin coordinate table.
rx=1675;svg.append(f'<rect class="panel" x="{rx}" y="115" width="665" height="1070" rx="14"/>');svg.append(f'<text class="sub" x="{rx+22}" y="150">Native traced rays · central field (x,y)=(0,0)</text>')
y=181
for key in ['200nm_m111','400nm_m56_reference','600nm_m37']:
 c=case[key];det=c['points'][-1]['detector_local_xyz_mm'];svg.append(f'<line x1="{rx+24}" y1="{y-5}" x2="{rx+68}" y2="{y-5}" stroke="{colors[key]}" stroke-width="4"/>');svg.append(f'<text class="small" x="{rx+82}" y="{y}">{labels[key]} · detector ({det[0]:.3f}, {det[1]:.3f}) mm</text>');y+=27
svg.append(f'<text class="small" x="{rx+22}" y="{y+2}">Each path: success=1, error=0, vignette=0 at 12 surfaces.</text>');y+=39
svg.append(f'<text class="sub" x="{rx+22}" y="{y}">Optical surfaces and global frame origins (mm)</text>');y+=24
svg.append(f'<text class="tiny" x="{rx+22}" y="{y}">Surface / element</text><text class="tiny" x="{rx+255}" y="{y}">X, Y, Z</text>');y+=18
rows=[(3,'R1 relay OAP'),(6,'R2 relay OAP'),(9,'C spectrometer OAP'),(12,'Echelle grating'),(15,'P1 entrance'),(18,'P1 exit'),(21,'P2 entrance'),(24,'P2 exit'),(27,'P3 entrance'),(30,'P3 exit'),(33,'Camera OAP'),(36,'Fixed detector')]
for si,name in rows:
 xyz=surf[si]['global_origin_mm'];svg.append(f'<text class="tiny" x="{rx+22}" y="{y}">S{si}  {name}</text><text class="tiny" x="{rx+255}" y="{y}">{xyz[0]:.1f}, {xyz[1]:.1f}, {xyz[2]:.1f}</text>');y+=21
svg.append(f'<line x1="{rx+22}" y1="{y+2}" x2="{rx+640}" y2="{y+2}" stroke="#d4dde7"/>');y+=27
svg.append(f'<text class="sub" x="{rx+22}" y="{y}">Interpretation and limits</text>');y+=23
notes=['Surface patches are real CLAP/SQAP aperture contours transformed',
       'through native global frames; the four OAP contours include conic sag.',
       'Red arrows show local normals; 45 mm glyph length; direction comes from the model.',
       'Dashed colored ray segments pass from entry to exit inside SUPRASIL.',
       'The 200/600 nm wavelengths and orders 111/37 were set in memory for',
       'this figure only; saved ZMX remains 400 nm/order 56. No file was saved.',
       'One central-field real ray per case; not full-core PSF, efficiency,',
       'full-band coverage, or a resolution/LSF qualification.']
for line in notes:svg.append(f'<text class="tiny" x="{rx+22}" y="{y}">{esc(line)}</text>');y+=17
svg.append(f'<text class="tiny" x="60" y="1240">Model: {MODEL.relative_to(ROOT).as_posix()} · SHA-256 {EXPECTED}</text>')
svg.append(f'<text class="tiny" x="60" y="1260">Native frame/ray source: {DATA.relative_to(ROOT).as_posix()} · maximum surface-equation residual {max(res):.2e} mm · 400 nm detector cross-check {d["v57_existing_endpoint_crosscheck"]["delta_mm"]:.2e} mm</text>')
svg.append('</svg>');OUT.write_text('\n'.join(svg),encoding='utf-8');ET.parse(OUT)
print(json.dumps({'svg':str(OUT),'bytes':OUT.stat().st_size,'max_surface_equation_residual_mm':max(res),'detector_crosscheck_mm':d['v57_existing_endpoint_crosscheck']['delta_mm'],'cases':[(q['label'],q['reached_detector'],q['points'][-1]['detector_local_xyz_mm']) for q in d['cases']]},ensure_ascii=False))
