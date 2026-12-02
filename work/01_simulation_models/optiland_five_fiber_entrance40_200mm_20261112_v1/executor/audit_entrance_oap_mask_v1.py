import sys,json,numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import build_entrance_native_v1 as N
ctx=N.make_context();B=ctx['B'];v=ctx['vertex_design'];f=ctx['f'];rows=[];total_old=0;total_bad=0;affected=[]
for m in range(44,132):
 p=HERE/'raw'/f'downstream_order_m{m:03d}_3wl_v1.npz'
 with np.load(p) as z:
  pos=z['position_design_mm'];w=z['weight_by_surface'];stored=z['entrance_OAP_return_intersection']
  for li in range(3):
   exact=np.zeros(pos.shape[1],bool);oldany=np.zeros_like(exact);impact=np.zeros_like(exact)
   for k in range(5):
    P=pos[li,:,k,:];D=pos[li,:,k+1,:]-P;loc=(B.T@(P-v).T).T;dl=(B.T@D.T).T
    A=-(dl[:,0]**2+dl[:,1]**2)/(4*f);Bb=dl[:,2]-(loc[:,0]*dl[:,0]+loc[:,1]*dl[:,1])/(2*f);C=loc[:,2]-(loc[:,0]**2+loc[:,1]**2)/(4*f);disc=Bb*Bb-4*A*C;root=np.sqrt(np.maximum(disc,0));r1=np.divide(-Bb-root,2*A,out=np.full(len(A),np.nan),where=np.abs(A)>1e-14);r2=np.divide(-Bb+root,2*A,out=np.full(len(A),np.nan),where=np.abs(A)>1e-14);oldt=np.where((r1>1e-8)&(r1<1-1e-8),r1,np.where((r2>1e-8)&(r2<1-1e-8),r2,np.nan));ox=loc[:,0]+oldt*dl[:,0];oy=loc[:,1]+oldt*dl[:,1];oldhit=np.isfinite(oldt)&(((ox-25)**2+oy**2)<=12.5**2)
    # robust quadratic/linear roots for physical forward segment hits
    t1=np.full(len(A),np.nan);lin=np.abs(A)<=1e-14;good=~lin&(disc>=0)
    sq=np.sqrt(np.maximum(disc,0));q1=np.divide(-Bb-sq,2*A,out=np.full(len(A),np.nan),where=good);q2=np.divide(-Bb+sq,2*A,out=np.full(len(A),np.nan),where=good);t1=np.where((q1>1e-8)&(q1<1-1e-8),q1,np.where((q2>1e-8)&(q2<1-1e-8),q2,t1));lt=np.divide(-C,Bb,out=np.full(len(A),np.nan),where=lin&(np.abs(Bb)>1e-14));t1=np.where(np.isfinite(t1),t1,np.where((lt>1e-8)&(lt<1-1e-8),lt,np.nan));x=loc[:,0]+t1*dl[:,0];y=loc[:,1]+t1*dl[:,1];validhit=np.isfinite(t1)&(((x-25)**2+y**2)<=12.5**2)
    oldany|=oldhit;exact|=validhit
    first=oldhit&~validhit&(w[li,:,k]>0)
    impact|=first
   old_mask=stored[li].astype(bool);false=old_mask&~exact; total_old+=int(old_mask.sum());total_bad+=int(false.sum())
   badweight=float(w[li,false,0].sum());impactweight=float(w[li,impact,0].sum())
   if impactweight>1e-15 or badweight>1e-15:
    affected.append({'order':m,'lambda_index':li,'lambda_nm':float(z['wavelength_nm'][li]),'stored_OAP_return_count':int(old_mask.sum()),'exact_OAP_return_count':int(exact.sum()),'false_old_hit_with_positive_prefilter_weight':int(impact.sum()),'false_old_hit_prefilter_weight':impactweight,'all_false_mask_prefilter_weight':badweight})
   rows.append({'order':m,'lambda_index':li,'lambda_nm':float(z['wavelength_nm'][li]),'stored_mask_count':int(old_mask.sum()),'exact_mask_count':int(exact.sum()),'false_old_mask_count':int(false.sum()),'false_old_mask_initial_weight':badweight,'false_first_hit_initial_weight':impactweight})
out={'task_id':'TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01','method':'Independent exact line/paraboloid segment intersection audit; correct discriminant gating plus linear-root branch. Old mask emulated to identify false-positive effects.','orders':88,'wavelengths_per_order':3,'surface_segments_per_ray':5,'total_stored_mask_hits':total_old,'total_false_old_mask_ray_nodes':total_bad,'positive_weight_affected_cases':affected,'all_comparisons':rows,'status':'RETRACE_CASES' if affected else 'NO_WEIGHTED_IMPACT'}
N.dump(HERE/'results_entrance_oap_mask_audit_v1.json',out);print(json.dumps({'status':out['status'],'stored_hits':total_old,'false_ray_nodes':total_bad,'affected':affected[:10],'affected_count':len(affected)},indent=2))
