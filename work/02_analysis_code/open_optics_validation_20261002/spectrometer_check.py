"""Read-only replay of v008 ray prescription, not factory optical validation."""
import argparse,sys
from pathlib import Path
import numpy as np
from run_validation import ROOT,save

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);a=ap.parse_args();out=Path(a.out)
    folder=ROOT/'work/01_simulation_models/04_Mechanical_CAD/free_space_v008/beam_envelope_1mm'
    sys.path.insert(0,str(folder))
    from parameters import BeamParameters
    from spectrometer_model import prescription,spectral_rays,input_ray,disperse,sphere_hit,plane,caf2_index
    b=BeamParameters();q=prescription(b);data=[];pix=b.ccd_active_width_mm/b.ccd_pixels_x
    for radius in [.5,5.,20.]:
        try:
            rows=spectral_rays(q,b,pupil_radius_mm=radius)
            spot=[]
            for order in b.spectral_orders:
                rr=[r for r in rows if r['order']==order and r['fraction']==0]
                coords=np.array([r['detector_xy_mm'] for r in rr]);lam=rr[0]['wavelength_nm']
                pts=[]
                for w in [lam-.001,lam+.001]:
                    ii=input_ray(q,b,(0.,0.));r=disperse(q,b,w,order,ii['points'][-1],ii['direction'])
                    hit,n,d=sphere_hit(r['exit'],r['direction'],q['detector_mirror'],q['camera_normal'],b)
                    image=plane(hit,d,q['detector_center'],q['camera_axis'])
                    pts.append(np.array([np.dot(image-q['detector_center'],v) for v in (q['detector_x'],q['detector_y'])]))
                deriv=(pts[1]-pts[0])/.002;scale=np.linalg.norm(deriv);unit=deriv/scale
                projected=coords@unit
                spot.append({'order':order,'wavelength_nm':lam,'dispersion_mm_per_nm':scale,
                    'nm_per_pixel_along_trace':pix/scale,'geometric_point_slit_RMS_equivalent_nm':float(np.std(projected)/scale),
                    'chief_inside_active_area':rr[0]['inside_active_area']})
            data.append({'pupil_radius_mm':radius,'success':True,'rays':len(rows),'all_inside_active_area':all(r['inside_active_area'] for r in rows),'spot':spot})
        except Exception as e:data.append({'pupil_radius_mm':radius,'success':False,'error':str(e)})
    try:caf2_index(200.);uv=True
    except ValueError as e:uv=False;uv_error=str(e)
    save(out/'spectrometer_check.json',{'source_folder':str(folder.relative_to(ROOT)),'proxy_not_vendor':True,'samples':data,
        'model_accepts_200nm':uv,'UV_error':None if uv else uv_error,
        'includes_diffraction_slit_illumination_pixel_response':False,
        'can_replace_old_ILS':False,'reason':'Sparse orders, material validity lower bound 230nm, and geometric spots alone do not establish a spectrometer ILS.'})
    print(data,flush=True)

if __name__=='__main__':main()
