from __future__ import annotations
import json,sys
from pathlib import Path
import numpy as np
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
sys.path.insert(0,str(OUT));import build_camera_model as base
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1'));import build_prism_model as upstream

def quadrature(ns,nr,na,width=20.,height=30.):
    x,w=np.polynomial.legendre.leggauss(ns);du=x*width/2000.;dv=x*height/2000.;fields=np.array([(a,b) for a in du for b in dv]);wf=np.array([a*b for a in w for b in w]);wf/=wf.sum()
    s,wr=np.polynomial.legendre.leggauss(nr);s=(s+1)/2;wr=wr/2;ang=2*np.pi*np.arange(na)/na;R=12.5
    pupil=np.array([[R*np.sqrt(si)*np.cos(t),R*np.sqrt(si)*np.sin(t)] for si in s for t in ang]);wp=np.repeat(wr/na,na);wp/=wp.sum();weights=np.repeat(wf,len(pupil))*np.tile(wp,len(fields))
    return fields,pupil,weights

def fwhm(profile):
    p=np.asarray(profile,float);ix=np.arange(len(p));im=int(np.argmax(p));h=p[im]/2;above=np.where(p>=h)[0];lo=int(above[0]);hi=int(above[-1]);left=lo-.5;right=hi+.5
    if lo>0 and p[lo]!=p[lo-1]:left=(lo-1)+(h-p[lo-1])/(p[lo]-p[lo-1])
    if hi<len(p)-1 and p[hi]!=p[hi+1]:right=hi+(h-p[hi])/(p[hi+1]-p[hi])
    return float(right-left)
def profile(P,F,mat,m,lam,width,height,c1,c2,n400,D,cam,ns,nr,na):
    fields,pupil,weights=quadrature(ns,nr,na,width,height);r=base.trace_case(P,F,mat,m,lam,fields,pupil,c1,c2,n400,D,cam,False);pitch=D['pixel_um']/1000.;nx=D['pixels'][0];ny=D['pixels'][1]
    ix=np.floor(r['main']/pitch+nx/2).astype(int);iy=np.floor(r['cross']/pitch+ny/2).astype(int);valid=r['inside']&(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)&(r['intensity']>0)
    prof=np.bincount(ix[valid],weights=weights[valid]*r['intensity'][valid],minlength=nx);prof/=prof.sum();fw=fwhm(prof);return {'profile':prof,'fwhm_pixel':fw,'fwhm_mm':fw*pitch,'weights':weights,'main':r['main'],'cross':r['cross'],'ix':ix,'iy':iy,'valid':valid,'intensity':r['intensity'],'fields':fields,'pupil':pupil}
def main():
    P,Dpaper,mat,mapping,intervals=upstream.load_inputs();F=upstream.build_frames(mapping,Dpaper);c1,c2,n400,_=upstream.prism_pose(P,F,mat);D=base.candidate_detector();cam=base.camera_design(Dpaper,F,c2,D);order=44;lam=588.3886472901999
    low=profile(P,F,mat,order,lam,20,30,c1,c2,n400,D,cam,9,6,32);high=profile(P,F,mat,order,lam,20,30,c1,c2,n400,D,cam,13,10,64)
    slope=base  # native dispersion derivative uses one central collimated ray at lambda +/- 0.01 nm.
    h=0.01;pm=np.array([[0.,0.]])
    a=base.trace_case(P,F,mat,order,lam-h,np.array([[0.,0.]]),pm,c1,c2,n400,D,cam)['main'][0];b=base.trace_case(P,F,mat,order,lam+h,np.array([[0.,0.]]),pm,c1,c2,n400,D,cam)['main'][0];disp=float((b-a)/(2*h))
    out={'order':order,'wavelength_nm':lam,'slit_um':[20,30],'f_col_mm':300,'slit_rotation_deg':-15,'pixel_pitch_um':D['pixel_um'],'low_quadrature':{'slit_gauss_nodes_per_axis':9,'pupil_radial_gauss_nodes':6,'pupil_azimuth_samples':32,'rays':int(len(low['weights'])),'fwhm_pixels':low['fwhm_pixel'],'fwhm_mm':low['fwhm_mm'],'equivalent_geometric_slit_pixel_width_nm_no_diffraction':low['fwhm_mm']/abs(disp)},'refined_quadrature':{'slit_gauss_nodes_per_axis':13,'pupil_radial_gauss_nodes':10,'pupil_azimuth_samples':64,'rays':int(len(high['weights'])),'fwhm_pixels':high['fwhm_pixel'],'fwhm_mm':high['fwhm_mm'],'equivalent_geometric_slit_pixel_width_nm_no_diffraction':high['fwhm_mm']/abs(disp)},'change':{'fwhm_pixel':high['fwhm_pixel']-low['fwhm_pixel'],'fwhm_mm':high['fwhm_mm']-low['fwhm_mm'],'equivalent_width_nm':high['fwhm_mm']/abs(disp)-low['fwhm_mm']/abs(disp)},'d_main_d_lambda_mm_per_nm':disp,'weighted_transmission_fraction_low':float(np.sum(low['weights']*low['valid']*low['intensity'])),'weighted_transmission_fraction_refined':float(np.sum(high['weights']*high['valid']*high['intensity'])),'profile_interpretation':'Pixel-integrated geometric + uniformly illuminated finite-slit profile; no diffraction PSF. Width uses the outermost half-maximum samples and is not instrument FWHM.','accepted_0p04nm':False}
    np.savez_compressed(OUT/'line_profile_dense_44_588nm.npz',low_main_mm=low['main'],low_cross_mm=low['cross'],low_weights=low['weights'],low_pixel_i=low['ix'],low_pixel_j=low['iy'],low_valid=low['valid'],low_intensity=low['intensity'],low_slit_fields_mm=low['fields'],low_pupil_xy_mm=low['pupil'],low_profile=low['profile'],refined_main_mm=high['main'],refined_cross_mm=high['cross'],refined_weights=high['weights'],refined_pixel_i=high['ix'],refined_pixel_j=high['iy'],refined_valid=high['valid'],refined_intensity=high['intensity'],refined_slit_fields_mm=high['fields'],refined_pupil_xy_mm=high['pupil'],refined_profile=high['profile'])
    (OUT/'line_profile_dense_convergence.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
