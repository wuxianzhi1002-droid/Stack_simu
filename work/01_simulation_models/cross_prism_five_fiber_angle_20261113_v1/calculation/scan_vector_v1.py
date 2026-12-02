from pathlib import Path
import sys,json,time,csv,hashlib
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import prism_model_v2 as M
OUT=M.OUT

def verify():
 st,chief=M.prescription([60]);faceerr=max(np.linalg.norm(st[0][i]-np.array(M.faces[i]['normal_design'])) for i in [0,1]);assert faceerr<1e-10
 p=M.BASE/'executor/raw/entrance_scene_core32_mirror48_v1.npz'
 with np.load(p) as z:
  sp=z['source_position_design_mm'];hit=z['mirror_hit_design_mm'];given=z['mirror_output_direction_design'];en=M.NATIVE;Q=np.array(en['parent_axes_design_columns']).T;V=np.array(en['vertex_design_mm']);loc=(hit-V)@Q;norm=M.unit(np.column_stack((-loc[:,0]/150,-loc[:,1]/150,np.ones(len(loc)))))@Q.T;ki=M.unit(hit-sp);ko=ki-2*np.sum(ki*norm,axis=1)[:,None]*norm;front=float(np.max(abs(ko-given)));assert front<1e-10
 p=M.BASE/'executor/raw/downstream_order_m065_3wl_v1.npz'
 with np.load(p) as z:
  errors=[]
  for li,w in enumerate(z['wavelength_nm']):
   pred,ok=M.grating(given,65,w);gg=z['weight_by_surface'][li,:,1]>0;gr=float(np.max(abs(pred[gg]-z['direction_design'][li,gg,1])));out,ok,_,_=M.stack(pred,w,[60]);good=z['weight_by_surface'][li,:,3]>0;sn=float(np.max(abs(out[good]-z['direction_design'][li,good,3])));assert max(gr,sn)<1e-10;errors.append({'wl':float(w),'grating_max':gr,'prism_max':sn})
 v={'front_reflection_max':front,'prism60_face_normal_max':faceerr,'native_m65_vector_checks':errors,'scope':'Independent analytical direction model agrees with prior native ray interactions; ideal camera and new prism stacks are calculation only.'};(OUT/'native_interaction_validation_v1.json').write_text(json.dumps(v,indent=2),encoding='utf8');return v

def prep(nw=33,edge=8):
 kin=M.rays(edge,edge).reshape(5,-1,3);npt=kin.shape[1];allk=[];allw=[]
 for band in M.INTERVALS:
  m=int(band['order']);lo=band['lambda_min_nm'];hi=band['lambda_max_nm'];wl=np.linspace(lo,hi,nw);wl[-1]=np.nextafter(hi,lo);k,ok=M.grating(kin[None],m,wl[:,None,None]);assert ok.all();allk.append(k);allw.append(np.broadcast_to(wl[:,None,None],k.shape[:-1]))
 return np.array(allk),np.array(allw),npt

def tracks(xy):
 # [order, wavelength, fiber, pupil/core support, xy]. Pupil/core index0 is the central ray.
 center=xy[:,:,:,0,:];slope=np.gradient(center[:,:,:,1],axis=1)/np.gradient(center[:,:,:,0],axis=1);dx=xy[...,0]-center[:,:,:,0,None];dy=xy[...,1]-center[:,:,:,1,None];half=np.nanmax(abs(dy-slope[:,:,:,None]*dx),axis=-1)
 c=center.transpose(0,2,1,3).reshape(440,-1,2);h=half.transpose(0,2,1).reshape(440,-1);out=[]
 for i in range(440):
  good=np.isfinite(c[i]).all(1)&np.isfinite(h[i]);x=c[i,good,0];y=c[i,good,1];hh=h[i,good];ix=np.argsort(x);out.append((x[ix],y[ix],hh[ix]))
 return out

def pairgap(a,b):
 if min(len(a[0]),len(b[0]))<2:return None
 lo=max(a[0][0],b[0][0]);hi=min(a[0][-1],b[0][-1])
 if hi<=lo:return None
 x=np.linspace(lo,hi,129);ya=np.interp(x,a[0],a[1]);yb=np.interp(x,b[0],b[1]);ha=np.interp(x,a[0],a[2]);hb=np.interp(x,b[0],b[2]);g=abs(ya-yb)-ha-hb;ix=np.argmin(g);return float(g[ix]),float(x[ix])

def separation(curves):
 same=(np.inf,None);intra=(np.inf,None)
 for oi in range(88):
  for fi in range(5):
   a=oi*5+fi
   if oi<87:
    b=(oi+1)*5+fi;g=pairgap(curves[a],curves[b])
    if g and g[0]<same[0]:same=(g[0],{'order':44+oi,'order2':45+oi,'fiber':fi+1,'x_mm':g[1]})
   for fj in range(fi+1,5):
    b=oi*5+fj;g=pairgap(curves[a],curves[b])
    if g and g[0]<intra[0]:intra=(g[0],{'order':44+oi,'fiber':fi+1,'fiber2':fj+1,'x_mm':g[1]})
 valid=[c for c in curves if len(c[0])>=2]
 if not valid:return {'single_fiber_adjacent_order_gap_mm':None,'same_order_different_fibers_gap_mm':None,'all_traces_sampled_gap_mm':None}
 x=np.linspace(min(c[0][0] for c in valid),max(c[0][-1] for c in valid),601);Y=np.full((440,len(x)),np.inf);H=np.zeros_like(Y)
 for i,c in enumerate(curves):
  if len(c[0])<2:continue
  mask=(x>=c[0][0])&(x<=c[0][-1]);Y[i,mask]=np.interp(x[mask],c[0],c[1]);H[i,mask]=np.interp(x[mask],c[0],c[2])
 order=np.argsort(Y,axis=0);ys=np.take_along_axis(Y,order,0);hs=np.take_along_axis(H,order,0)
 with np.errstate(invalid='ignore'):gap=ys[1:]-ys[:-1]-hs[1:]-hs[:-1]
 gap[~np.isfinite(gap)]=np.inf;ii,jj=np.unravel_index(np.argmin(gap),gap.shape);a=order[ii,jj];b=order[ii+1,jj]
 return {'single_fiber_adjacent_order_gap_mm':same[0],'single_fiber_gap_witness':same[1],'same_order_different_fibers_gap_mm':intra[0],'same_order_gap_witness':intra[1],'all_traces_sampled_gap_mm':float(gap[ii,jj]),'all_gap_witness':{'order':44+int(a//5),'fiber':int(a%5)+1,'order2':44+int(b//5),'fiber2':int(b%5)+1,'x_mm':float(x[jj])},'method':'Finite core/pupil edge support, local linear trace-normal envelope; 33 wavelengths/order, 129 pairwise x checks and 601 global x checks. Negative gap is a sampled overlap diagnostic, not full PSF/crosstalk.'}

def run_case(k,w,npt,angles,name):
 t=time.time();o,ok,chief,minq=M.stack(k,w,angles);xy,fw=M.image(o,chief);mask=ok&fw;valid=xy[mask];center=xy[:,:,:,0,:];cs=center[np.isfinite(center).all(-1)];span=np.ptp(valid,axis=0) if len(valid) else np.array([np.nan,np.nan]);samecenter=np.ptp(cs,axis=0) if len(cs) else np.array([np.nan,np.nan]);r={'name':name,'apices_deg':angles,'chief400_output_design':chief.tolist(),'support_rays_tested':int(ok.size),'invalid_refraction_support_count':int((~ok).sum()),'nonforward_image_count':int((ok&~fw).sum()),'min_internal_radicand':minq,'ideal_f450_uncut_span_xy_mm':span.tolist(),'centers_span_xy_mm':samecenter.tolist(),'fits_CCD_span_with_free_recenter_only':bool(np.all(span<=[24.192,48.384])),'seconds':time.time()-t}
 if mask.all():
  r.update(separation(tracks(xy)));r['both_sampled_separation_criteria_pass']=bool(r['single_fiber_adjacent_order_gap_mm']>=0 and r['same_order_different_fibers_gap_mm']>=0 and r['all_traces_sampled_gap_mm']>=0)
 else:r['both_sampled_separation_criteria_pass']=False
 # Same-optical-axis ray family dispersion, avoiding field/trace grouping assumptions.
 ss,oo,ref,_=M.stack(np.broadcast_to(M.SG,(3,3)),np.array([200.,400.,600.]),angles);uv,f=M.image(ss,ref);r['chief_fullband_y_span_mm']=float(np.ptp(uv[:,1])) if oo.all() and f.all() else None
 return r

def main():
 verify();k,w,npt=prep();cases=[([a],f'single{a}') for a in [40,55,60,62,65,70,75,78,80]]+[(a,name) for a,name in [([40,40],'two40'),([55,40],'55plus40'),([55,55],'two55'),([60,60],'two60'),([40,40,40],'three40'),([60,60,60],'three60'),([30]*4,'four30'),([30]*6,'six30'),([30]*8,'eight30'),([30]*12,'twelve30')]]
 out=[]
 for angles,name in cases:
  r=run_case(k,w,npt,angles,name);out.append(r);print(json.dumps(r,ensure_ascii=False,separators=(',',':')),flush=True)
 (OUT/'vector_angle_scan_v1.json').write_text(json.dumps({'model':'Analytical vector Snell + validated native front/echelle direction model; virtual uncut ideal f450 camera recentered/oriented once on 400nm reference per candidate. No new native full optical model or mechanical layout.','core_boundary_points':8,'mirror_boundary_points':8,'wavelengths_per_order':33,'cases':out},indent=2),encoding='utf8')
 with (OUT/'vector_angle_scan_summary_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
  keys=['name','apices_deg','invalid_refraction_support_count','nonforward_image_count','ideal_f450_uncut_span_xy_mm','chief_fullband_y_span_mm','single_fiber_adjacent_order_gap_mm','same_order_different_fibers_gap_mm','all_traces_sampled_gap_mm','both_sampled_separation_criteria_pass','fits_CCD_span_with_free_recenter_only'];wr=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore');wr.writeheader();wr.writerows(out)
if __name__=='__main__':main()
