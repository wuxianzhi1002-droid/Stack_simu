from __future__ import annotations
import argparse, hashlib, json, math
from pathlib import Path
import numpy as np


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest().upper()


def clip(poly, nx, ny, bound, keep_greater):
    if not poly:
        return []
    out = []
    def val(p): return nx*p[0] + ny*p[1] - bound
    for a, b in zip(poly, poly[1:] + poly[:1]):
        va, vb = val(a), val(b)
        ina = va >= -1e-12 if keep_greater else va <= 1e-12
        inb = vb >= -1e-12 if keep_greater else vb <= 1e-12
        if ina and inb:
            out.append(b)
        elif ina and not inb:
            den = va-vb
            if abs(den) > 1e-30:
                t=va/den; out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
        elif not ina and inb:
            den = va-vb
            if abs(den) > 1e-30:
                t=va/den; out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
            out.append(b)
    return out


def area(poly):
    if len(poly)<3:return 0.0
    return abs(sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))*0.5)


def fwhm(x, y):
    x=np.asarray(x,float); y=np.asarray(y,float)
    p=int(np.argmax(y)); h=float(y[p]*0.5)
    crossings=[]
    for i in range(len(y)-1):
        if (y[i]-h)*(y[i+1]-h)<0:
            t=(h-y[i])/(y[i+1]-y[i]); crossings.append(float(x[i]+t*(x[i+1]-x[i])))
    lefts=[z for z in crossings if z<x[p]]; rights=[z for z in crossings if z>x[p]]
    xl=max(lefts) if lefts else None; xr=min(rights) if rights else None
    return {'peak_um':float(x[p]),'peak_value':float(y[p]),'half_max':h,'left_um':xl,'right_um':xr,
            'fwhm_um':None if xl is None or xr is None else float(xr-xl),
            'all_half_level_crossings_um':crossings,'n_half_level_crossings':len(crossings),
            'status':'OK' if xl is not None and xr is not None else 'MISSING_HALF_CROSSING'}


def main():
    ap=argparse.ArgumentParser(description='Fixed calibrated W90 strip extraction from a full-core pixel-area map')
    ap.add_argument('--response',type=Path,required=True)
    ap.add_argument('--w90-result',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    z=ap.parse_args()
    d=json.loads(z.response.read_text(encoding='utf-8')); m=d['metadata']
    w=json.loads(z.w90_result.read_text(encoding='utf-8'))
    if int(d.get('n_completed',-1))!=37 or np.asarray(d['weighted_fullcore_pixel_map']).shape!=(201,201):
        raise ValueError('expected completed 37-node 201x201 full-core calibration response')
    row=w['results'][0]
    if (int(row['fiber']),int(row['order']),float(row['wavelength_nm']))!=(int(m['fiber']),int(m['order']),float(m['wavelength_nm'])):
        raise ValueError('W90 calibration key does not match response')
    pitch=float(m['pixel_pitch_um']); W=float(row['W90_uniform_pixel_area_overlap_um'])
    if pitch!=9.0: raise ValueError('expected 9um pixels')
    img=np.asarray(d['weighted_fullcore_pixel_map'],dtype=np.float64)
    dh=np.asarray(m['dispersion_vector_local'],float); dh/=np.linalg.norm(dh)
    nh=np.array([-dh[1],dh[0]])
    ix0=int(m['pixel_center_indices']['ix0']); iy0=int(m['pixel_center_indices']['iy0']); roi_center_mm=np.array([-36.864+(ix0+0.5)*pitch/1000,-36.864+(iy0+0.5)*pitch/1000]); off=(np.asarray(m['coarse_detector_center_local_mm'],float)-roi_center_mm)*1000
    # Pixel centers in the calibration-centered local frame; metadata offset is calibrated center minus ROI-center pixel.
    h,wid=img.shape; xx=(np.arange(wid)-(wid-1)/2)*pitch-off[0]; yy=(np.arange(h)-(h-1)/2)*pitch-off[1]
    # Fixed 9um spectral bins centered on the independently calibrated monochromatic center.
    corners=[]
    for cy in [yy[0]-pitch/2,yy[-1]+pitch/2]:
        for cx in [xx[0]-pitch/2,xx[-1]+pitch/2]: corners.append(cx*dh[0]+cy*dh[1])
    lo=math.floor(min(corners)/pitch-0.5)*pitch+pitch/2
    hi=math.ceil(max(corners)/pitch-0.5)*pitch+pitch/2
    edges=np.arange(lo,hi+pitch*1.001,pitch); centers=(edges[:-1]+edges[1:])/2
    prof=np.zeros(len(centers),float); total=float(img.sum()*pitch*pitch); strip_power=0.0
    half=W/2
    for iy,cy in enumerate(yy):
        for ix,cx in enumerate(xx):
            val=float(img[iy,ix])
            if val<=0:continue
            poly=[(cx-pitch/2,cy-pitch/2),(cx+pitch/2,cy-pitch/2),(cx+pitch/2,cy+pitch/2),(cx-pitch/2,cy+pitch/2)]
            # Clip this physical pixel square to the fixed cross-dispersion strip.
            p0=clip(poly,nh[0],nh[1],-half,True); p0=clip(p0,nh[0],nh[1],half,False)
            if not p0:continue
            strip_power += val*area(p0)
            # Split its area into fixed dispersion bins by exact polygon intersections.
            smin=min(p[0]*dh[0]+p[1]*dh[1] for p in p0); smax=max(p[0]*dh[0]+p[1]*dh[1] for p in p0)
            j0=max(0,int(np.searchsorted(edges,smin,side='right')-1)); j1=min(len(centers)-1,int(np.searchsorted(edges,smax,side='left')))
            for j in range(j0,j1+1):
                q=clip(p0,dh[0],dh[1],float(edges[j]),True)
                q=clip(q,dh[0],dh[1],float(edges[j+1]),False)
                if q:prof[j]+=val*area(q)
    stat=fwhm(centers,prof)
    out={'schema':'v57-fixed-calibration-strip-profile-v2','status':'CALIBRATION_CANDIDATE_ONLY_ROI_TRUNCATED','not_acceptance':True,
         'response_key':{'fiber':m['fiber'],'wavelength_nm':m['wavelength_nm'],'order':m['order']},
         'input_sha256':{'response':sha256(z.response),'w90_calibration':sha256(z.w90_result)},
         'source_response':{'completed_nodes':d['n_completed'],'roi_shape':list(img.shape),'roi_edge_perimeter_power_fraction':d['weighted_roi_edge_fraction'],'roi_pixel_power_sum':total},
         'operator':{'calibrated_center_offset_um_from_roi_center':off.tolist(),'dispersion_unit':dh.tolist(),'cross_unit':nh.tolist(),'pixel_pitch_um':pitch,'spectral_bin_width_um':pitch,'fixed_cross_strip_W90_um':W,'subpixel_model':'piecewise-uniform intensity within each pixel square; exact polygon area clipping for cross-strip and dispersion bins','background_subtraction':'none','per_node_recenter':'false'},
         'extracted_strip_power':strip_power,'strip_fraction_of_roi_power':strip_power/total if total else None,'fwhm_projection_um':stat,
         'dispersion_um_per_nm':m['dispersion_um_per_nm'],'fwhm_nm':None if stat['fwhm_um'] is None else stat['fwhm_um']/float(m['dispersion_um_per_nm']),
         'limits':['W90 is derived from the same single calibration response, not independently frozen across calibration set','201x201 ROI has ~2% perimeter energy and substantial energy outside nested 101x101; finite-ROI truncation remains','no independent holdout; 794-point holdout schedule not run','engineering candidate only; taskbook specifies independent calibration/holdout but no numeric stripe width']}
    z.output.parent.mkdir(parents=True,exist_ok=True)
    z.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    np.savez_compressed(z.output.with_suffix('.npz'),profile=prof,bin_centers_um=centers)
    out['output_sha256']=sha256(z.output);out['profile_npz_sha256']=sha256(z.output.with_suffix('.npz'))
    z.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'result':str(z.output),'sha256':sha256(z.output),'npz':str(z.output.with_suffix('.npz')),'npz_sha256':sha256(z.output.with_suffix('.npz')),'strip_fraction':out['strip_fraction_of_roi_power'],'fwhm_um':stat['fwhm_um'],'fwhm_nm':out['fwhm_nm'],'crossings':stat['n_half_level_crossings']},separators=(',',':')))

if __name__=='__main__': main()