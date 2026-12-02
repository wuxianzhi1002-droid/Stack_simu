from pathlib import Path
import json,numpy as np
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3];E=OUT.parent/'executor'
d=json.loads((ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json').read_text());u=lambda x:np.array(x)/np.linalg.norm(x);si=u(d['collimated_incident_direction']);ai=u([-np.cos(np.deg2rad(46)),0,np.sin(np.deg2rad(46))]);ci=u(np.cross(si,ai));B=np.column_stack([ai,ci,si]);V=-100*si-25*ai-(625/300)*si
rows=[];ntotal=0
for m in range(44,132):
 p=E/'raw'/f'downstream_order_m{m:03d}_3wl_v1.npz'
 with np.load(p) as z:
  pos=z['position_design_mm'];wt=z['weight_by_surface'];count=0;discneg=0;goodcnt=0
  for k in range(1,6):
   loc=(pos[:,:,k-1]-V)@B;dl=(pos[:,:,k]-pos[:,:,k-1])@B;A=-(dl[:,:,0]**2+dl[:,:,1]**2)/300;BB=dl[:,:,2]-(loc[:,:,0]*dl[:,:,0]+loc[:,:,1]*dl[:,:,1])/150;C=loc[:,:,2]-(loc[:,:,0]**2+loc[:,:,1]**2)/300;disc=BB*BB-4*A*C;sq=np.sqrt(np.maximum(disc,0));r1=np.divide(-BB-sq,2*A,out=np.full_like(A,np.nan),where=abs(A)>1e-14);r2=np.divide(-BB+sq,2*A,out=np.full_like(A,np.nan),where=abs(A)>1e-14);rt=np.where((r1>1e-8)&(r1<1-1e-8),r1,np.where((r2>1e-8)&(r2<1-1e-8),r2,np.nan));xx=loc[:,:,0]+rt*dl[:,:,0];yy=loc[:,:,1]+rt*dl[:,:,1];bad=(np.isfinite(rt))&((xx-25)**2+yy**2<=12.5**2);false=bad&(disc<0)&(wt[:,:,k-1]>0);count+=int(false.sum());discneg+=int(((disc<0)&(wt[:,:,k-1]>0)).sum());goodcnt+=int((bad&(disc>=0)&(wt[:,:,k-1]>0)).sum())
  rows.append({'order':m,'legacy_negative_disc_false_positive_with_positive_input':count,'negative_disc_with_positive_input':discneg,'positive_disc_front_OAP_hits_with_positive_input':goodcnt});ntotal+=count
res={'false_positive_total_with_positive_input':ntotal,'rows':rows,'interpretation':'No new rays. Independent check of the old clamped-negative-discriminant mask bug in stored all88 coarse segments.'};(OUT/'front_return_mask_independent_audit_v1.json').write_text(json.dumps(res,indent=2),encoding='utf8');print(json.dumps({'false_positives':ntotal,'orders_affected':[r for r in rows if r['legacy_negative_disc_false_positive_with_positive_input']],'true_positive_disc_hits':sum(r['positive_disc_front_OAP_hits_with_positive_input'] for r in rows)},indent=2))
