"""Render a 3D, prescription-derived view of the bound v57 Zemax model.
No OpticStudio session is started; reads the ZMX and previously exported ZOS-API
surface frames / successful chief-ray intercepts only.
"""
import json, hashlib, re, math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = Path(__file__).resolve().parents[3]
MODEL = ROOT / "work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx"
TRACE = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v58_structure_figure/native_geometry_and_rays_attempt3.json"
OUT = ROOT / "work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v59_optical_model_render"
EXPECTED_MODEL = "ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb"
EXPECTED_TRACE = "e10eb17996b08976e9ca1555f46508a630fb35dfb16187960c762da7443b11d4"

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def parse_blocks(text):
    found={}
    for m in re.finditer(r"(?m)^\s*SURF\s+(\d+)\s*$", text):
        n=int(m.group(1)); end=re.search(r"(?m)^\s*SURF\s+\d+\s*$",text[m.end():])
        b=text[m.start():m.end()+(end.start() if end else len(text)-m.end())]
        found[n]=b
    return found

def vals(block, key):
    m=re.search(rf"(?m)^\s*{key}\s+([^\r\n]+)",block)
    return m.group(1).split() if m else []
def frame(s, local):
    o=np.array(s['global_origin_mm'],float)
    A=np.array(s['local_axes_global_columns'],float)
    return o + A @ np.asarray(local,float)
def quad(ax, s, hx, hy, color, alpha, label):
    xs,ys=np.meshgrid(np.linspace(-hx,hx,2),np.linspace(-hy,hy,2))
    x0,y0=0.0,0.0
    verts=np.array([frame(s,[x+x0,y+y0,0]) for x,y in zip(xs.ravel(),ys.ravel())]).reshape(2,2,3)
    ax.plot_surface(verts[:,:,0],verts[:,:,1],verts[:,:,2],color=color,alpha=alpha,linewidth=.35,edgecolor='white',shade=True)
    # perimeter emphasizes the real finite aperture, not a component icon
    ring=np.array([verts[0,0],verts[0,1],verts[1,1],verts[1,0],verts[0,0]])
    ax.plot(*ring.T,color=color,lw=.8,alpha=.9)
    return verts.reshape(-1,3)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    mh, th=sha(MODEL),sha(TRACE)
    if mh!=EXPECTED_MODEL: raise RuntimeError(f"Bound model hash mismatch: {mh}")
    if th!=EXPECTED_TRACE: raise RuntimeError(f"Trace export hash mismatch: {th}")
    model_text=MODEL.read_text(encoding='utf-16')
    blocks=parse_blocks(model_text)
    data=json.loads(TRACE.read_text(encoding='utf-8'))
    if data['input_sha256'].lower()!=EXPECTED_MODEL: raise RuntimeError('Trace export is not bound to expected model')
    frames={s['surface']:s for s in data['surfaces']}
    wanted=[3,6,9,12,15,18,21,24,27,30,33,36]
    if not all(i in frames and i in blocks for i in wanted): raise RuntimeError('Missing prescription surface/frame')
    for c in data['cases']:
        if len(c['points'])!=12 or any(p['batch_result'][0]!=1 or p['batch_result'][1]!=0 or p['batch_result'][2]!=0 for p in c['points']):
            raise RuntimeError('Ray case does not have 12 successful, unvignetted surface intercepts')

    # Recompute every persisted ray-hit residual against the bound prescription surface equation.
    residuals=[]
    for c in data['cases']:
        for p in c['points']:
            si=p['surface']; s=frames[si]; A=np.array(s['local_axes_global_columns'],float); o=np.array(s['global_origin_mm'],float)
            loc=A.T@(np.array(p['global_xyz_mm'],float)-o); radius=s.get('radius_mm'); conic=s.get('conic')
            if radius is None or abs(float(radius))<1e-14: sag=0.0
            else:
                curv=1.0/float(radius); k=float(conic); q=loc[0]**2+loc[1]**2; rad=1-(1+k)*curv**2*q
                if rad < -1e-9: raise RuntimeError(f'Ray hit outside conic domain S{si}')
                sag=curv*q/(1+math.sqrt(max(rad,0.0)))
            residuals.append(abs(float(loc[2])-sag))
    max_residual=max(residuals)
    if max_residual>1e-5: raise RuntimeError(f'Ray/surface residual gate failed: {max_residual} mm')

    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'svg.fonttype':'none'})
    fig=plt.figure(figsize=(15,10),facecolor='white')
    ax=fig.add_subplot(111,projection='3d')
    ax.set_facecolor('#fbfcfe')
    surf_meta=[]; allpts=[]
    # Real conic OAP surfaces sampled from prescription CURV/CONI and clear aperture.
    oap_colors={3:'#8da5b8',6:'#6f879a',9:'#7997a4',33:'#7e8da8'}
    for si in (3,6,9,33):
        s=frames[si]; b=blocks[si]; curv=float(vals(b,'CURV')[0]); conic=float(vals(b,'CONI')[0])
        clap=vals(b,'CLAP'); radius=float(clap[1]) if len(clap)>1 else float(vals(b,'MEMA')[0])
        obdc=vals(b,'OBDC'); cx=float(obdc[0]) if len(obdc)>0 else 0; cy=float(obdc[1]) if len(obdc)>1 else 0
        # polar mesh capped to the clear semi-aperture, using exact conic sag.
        rr=np.linspace(0,radius,28); tt=np.linspace(0,2*np.pi,80)
        R,T=np.meshgrid(rr,tt); lx=cx+R*np.cos(T); ly=cy+R*np.sin(T); r2=lx**2+ly**2
        radicand=1-(1+conic)*curv**2*r2
        radicand=np.maximum(radicand,1e-12)
        sag=curv*r2/(1+np.sqrt(radicand))
        loc=np.stack([lx,ly,sag],axis=-1); A=np.array(s['local_axes_global_columns']); origin=np.array(s['global_origin_mm'])
        glob=origin+loc@A.T
        ax.plot_surface(glob[:,:,0],glob[:,:,1],glob[:,:,2],color=oap_colors[si],alpha=.74,linewidth=0,antialiased=True,shade=True,rstride=2,cstride=3)
        border=np.stack([cx+radius*np.cos(tt),cy+radius*np.sin(tt)],axis=-1)
        # Evaluate sag on the aperture boundary.
        rb=radius**2; zb=curv*rb/(1+math.sqrt(max(1-(1+conic)*curv**2*rb,1e-12)))
        boundary=np.array([frame(s,[x,y,zb]) for x,y in border])
        ax.plot(*boundary.T,color='#34495e',lw=.75,alpha=.8)
        surf_meta.append({'surface':si,'name':s['comment'],'kind':'conic mirror mesh','curvature_mm_inv':curv,'conic':conic,'clear_radius_mm':radius,'decenter_local_mm':[cx,cy]})
        allpts.extend(glob.reshape(-1,3))

    # Actual planar clear-aperture facets from SQAP and OBDC. Paired glass interfaces are
    # connected only with faint edge guides; sequential model does not define prism sidewalls.
    plane_colors={12:'#9a77bb',15:'#83c6c4',18:'#83c6c4',21:'#88b7d9',24:'#88b7d9',27:'#9db2db',30:'#9db2db',36:'#d47d69'}
    planes={}
    for si in (12,15,18,21,24,27,30,36):
        b=blocks[si]; s=frames[si]; sq=vals(b,'SQAP'); ob=vals(b,'OBDC')
        if len(sq)<2: continue
        hx,hy=float(sq[0]),float(sq[1]); cx=float(ob[0]) if len(ob)>0 else 0.; cy=float(ob[1]) if len(ob)>1 else 0.
        # The SQAP values are half widths; center is the prescription OBDC decenter.
        xys=[(cx-hx,cy-hy),(cx+hx,cy-hy),(cx+hx,cy+hy),(cx-hx,cy+hy),(cx-hx,cy-hy)]
        ring=np.array([frame(s,[x,y,0]) for x,y in xys])
        poly=Poly3DCollection([ring[:-1]],facecolor=plane_colors[si],edgecolor='#40566b',linewidth=.65,alpha=.36 if si!=36 else .62)
        ax.add_collection3d(poly); ax.plot(*ring.T,color=plane_colors[si],lw=.9)
        planes[si]=ring[:-1]; allpts.extend(ring)
        surf_meta.append({'surface':si,'name':s['comment'],'kind':'plane clear-aperture patch','SQAP_half_widths_mm':[hx,hy],'OBDC_local_mm':[cx,cy]})
    # Thin pale guides suggest the glass span between actual entry/exit faces only.
    for a,b in ((15,18),(21,24),(27,30)):
        va,vb=planes[a],planes[b]
        for k in range(4): ax.plot([va[k,0],vb[k,0]],[va[k,1],vb[k,1]],[va[k,2],vb[k,2]],color='#76a9a8',lw=.55,alpha=.38,linestyle=':')

    # Label main elements without stacking both faces of each prism at the same view position.
    for si in (3,6,9,12,15,21,27,33,36):
        s=frames[si]; p=np.array(s['global_origin_mm']); allpts.append(p)
        if si in (15,21,27):
            exit_i={15:18,21:24,27:30}[si]
            p=(p+np.array(frames[exit_i]['global_origin_mm']))/2
            name={15:'P1 prism (entry / exit)',21:'P2 prism (entry / exit)',27:'P3 prism (entry / exit)'}[si]
        else: name=s['comment'].replace('_',' ')
        offset={33:np.array([-80.,0.,45.]),36:np.array([-60.,25.,-85.]),3:np.array([-15.,-15.,25.]),6:np.array([-15.,-20.,-20.])}.get(si,np.zeros(3))
        ax.text(*(p+offset),f"S{si}  {name}",fontsize=7,color='#233746',ha='center',va='bottom')

    # Plot only persisted traced central-field rays; no interpolation or synthetic rays.
    ray_colors=['#d84a42','#2878b5','#2f9a6b']
    case_meta=[]
    for c,color in zip(data['cases'],ray_colors):
        pts=np.array([data['ray_seed']['origin_global_mm']]+[p['global_xyz_mm'] for p in c['points']],float)
        ax.plot(pts[:,0],pts[:,1],pts[:,2],color=color,lw=2.5,alpha=.94,marker='o',markersize=2.4)
        # emphasize direction through arrowheads at sparse segments
        for idx in (1,4,7,10):
            if idx+1<len(pts):
                d=pts[idx+1]-pts[idx]
                ax.quiver(*pts[idx],*d, length=1, normalize=False, color=color,linewidth=1.3,arrow_length_ratio=.12)
        allpts.extend(pts)
        case_meta.append({'label':c['label'],'wavelength_um':c['wavelength_um'],'order':c['order'],'intercepts':len(pts)-1,'source_added_from_saved_ray_seed':True,'all_success_error_vignette':[1,0,0]})

    arr=np.array(allpts); lo=arr.min(axis=0); hi=arr.max(axis=0); center=(lo+hi)/2; span=max(hi-lo)*.57
    ax.set_xlim(center[0]-span,center[0]+span); ax.set_ylim(center[1]-span,center[1]+span); ax.set_zlim(center[2]-span,center[2]+span)
    ax.set_box_aspect((1,1,1)); ax.view_init(elev=23,azim=-58)
    ax.set_xlabel('Global X (mm)',labelpad=9); ax.set_ylabel('Global Y (mm)',labelpad=9); ax.set_zlabel('Global Z (mm)',labelpad=9)
    ax.set_title('v57 Zemax prescription geometry + saved central-field ray intercepts',fontsize=16,pad=22,weight='bold')
    # legend
    handles=[Line2D([0],[0],color=ray_colors[i],lw=2.5,label=f"{c['wavelength_um']*1000:.0f} nm, order m={c['order']} (saved ray trace)") for i,c in enumerate(data['cases'])]
    handles += [Line2D([0],[0],color='#536f82',lw=7,alpha=.75,label='Conic OAP clear-aperture surface'),Line2D([0],[0],color='#88b7d9',lw=7,alpha=.55,label='Plane interface / detector aperture')]
    ax.legend(handles=handles,loc='upper left',bbox_to_anchor=(0.01,.98),frameon=True,framealpha=.94,fontsize=9)
    fig.text(.015,.025,'Geometry: ZMX CURV/CONI + SQAP/CLAP/OBDC in ZOS-API global frames. Rays: stored successful central-field intercepts at S3…S36.\n200/400/600 nm are three saved plot cases, not a continuous spectrum or fullband acceptance. Dashed prism edges are visual guides; sidewalls are not modeled surfaces.',fontsize=8,color='#354654')
    fig.subplots_adjust(left=.015,right=.98,bottom=.085,top=.91)
    png=OUT/'v57_zemax_actual_surface_ray_model_v59.png'; svg=OUT/'v57_zemax_actual_surface_ray_model_v59.svg'
    fig.savefig(png,dpi=240,bbox_inches='tight',facecolor='white')
    fig.savefig(svg,bbox_inches='tight',facecolor='white')
    plt.close(fig)
    audit={'task_id':data['task_id'],'report_id':data['report_id'],'input_model':str(MODEL.relative_to(ROOT)).replace('\\','/'),'input_sha256':mh,'geometry_and_ray_source':str(TRACE.relative_to(ROOT)).replace('\\','/'),'geometry_and_ray_source_sha256':th,'geometry_method':'ZMX prescription fields CURV, CONI, CLAP, SQAP, OBDC transformed through saved ZOS-API global surface frames; conic surfaces tessellated from conic sag equation.','ray_method':'Saved central-field ray seed plus sequential ray surface intercepts, exactly 12 surfaces per plotted case; no ray re-trace or interpolation. Recomputed max ray-hit surface-equation residual: '+format(max_residual,'.3e')+' mm.','surfaces_rendered':surf_meta,'ray_cases':case_meta,'limits':['Three discrete saved rays only; not a continuous spectrum or a complete field bundle.','Only sequentially defined optical surfaces shown. Prism outlines between entry/exit are dotted visual guides; no solid sidewalls/holders added.','Detector aperture is shown; pixel grid is not inferred from the surface prescription.','Wavelength/order labels reproduce saved plot-case metadata; they do not certify fullband operation.'],'outputs':{'png':png.name,'svg':svg.name}}
    (OUT/'geometry_ray_figure_audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding='utf-8')
    print('PNG',png,'bytes',png.stat().st_size,'sha256',sha(png))
    print('SVG',svg,'bytes',svg.stat().st_size,'sha256',sha(svg))
    print('SURFACES',len(surf_meta),'RAY_CASES',len(case_meta),'MODEL_SHA',mh,'TRACE_SHA',th)
if __name__=='__main__': main()
