from pathlib import Path
import json,hashlib,numpy as np
OUT=Path(__file__).resolve().parent;TASK=OUT.parent;ROOT=OUT.parents[3];E=TASK/'executor'
def unit(x):
 a=np.asarray(x,float);return a/np.linalg.norm(a,axis=-1,keepdims=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
c=json.loads((TASK/'dispatch/candidate_entrance75_v1.json').read_text(encoding='utf8'));data=json.loads((ROOT/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json').read_text())
si=unit(data['collimated_incident_direction']);ai=unit([-np.cos(np.deg2rad(46)),0,np.sin(np.deg2rad(46))]);ci=unit(np.cross(si,ai));B=np.column_stack((ai,ci,si));C=-100*si;V=C-25*ai-(625/300)*si;S0=V+75*si;axisP=unit([25.,0.,625/300-75]);exP=unit(np.cross([0,1,0],axisP));eyP=np.array([0.,1.,0.]);axis=B@axisP;ex=B@exP;ey=B@eyP;th=np.deg2rad(-15);rot=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]);centers=np.array([-1.6,-.8,0,.8,1.6]);centUV=np.column_stack((centers,np.zeros(5)))@rot.T
rows=[];bounds={'source':[],'mirror':[],'grating_axis_reference':[]};errs={};total=0
benchmark=json.loads((OUT/'independent_full_NA_benchmark_v1.json').read_text())
for level in [2048,8192]:
 for fi in range(1,6):
  path=E/'raw'/f'fullNA_{level}_fiber{fi}_v1.npz'
  with np.load(path) as z:
   n=len(z['core_id']);assert n==32*level;total+=n
   sp=z['source_position_design_mm'];sd=z['source_direction_design'];hp=z['mirror_hit_parent_xyz_mm'];hit=z['mirror_hit_design_mm'];od=z['mirror_output_direction_design'];acc=z['mirror_accepted'];w=z['input_weight_full_NA'];q=z['direction_q_sin_theta'];core=z['core_uv_mm'];uv=(core+np.array([centers[fi-1],0]))@rot.T;esp=S0+uv[:,0,None]*ex+uv[:,1,None]*ey;esd=q[:,0,None]*ex+q[:,1,None]*ey+np.sqrt(1-np.sum(q*q,axis=1))[:,None]*axis
   assert np.max(np.abs(sp-esp))<1e-11 and np.max(np.abs(sd-esd))<1e-11;assert np.max(abs(np.linalg.norm(sd,axis=1)-1))<1e-12
   assert np.array_equal(z['core_id'],np.repeat(np.arange(32),level));assert np.array_equal(z['direction_id'],np.tile(np.arange(level),32));assert np.all(w==1/n) and w.sum()==1
   s=(sp-V)@B;d=sd@B;A=d[:,0]**2+d[:,1]**2;BB=2*(s[:,0]*d[:,0]+s[:,1]*d[:,1])-300*d[:,2];CC=s[:,0]**2+s[:,1]**2-300*s[:,2];t=-2*CC/(BB+np.sqrt(BB*BB-4*A*CC));ah=s+t[:,None]*d;aa=((ah[:,0]-25)**2+ah[:,1]**2<=12.5**2)&(t>0)
   assert np.array_equal(aa,acc);native=z['native_weight_after_mirror'];assert np.array_equal(native>0,acc)
   poserr=float(np.max(np.abs(ah[acc]-hp[acc])));norm=unit(np.column_stack((-hp[:,0]/150,-hp[:,1]/150,np.ones(n))));erd=d-2*np.sum(d*norm,axis=1)[:,None]*norm;rd=(B@erd.T).T;direrr=float(np.max(np.abs(rd[acc]-od[acc])));sagerr=float(np.max(np.abs(hp[acc,2]-(hp[acc,0]**2+hp[acc,1]**2)/300)))
   assert max(poserr,sagerr)<1e-9 and direrr<1e-11;assert np.all(np.linalg.norm(od[acc],axis=1)>1-1e-12)
   frac=float(w[acc].sum());assert frac==benchmark['fine8192' if level==8192 else 'coarse2048'][fi-1]
   p=hit[acc];dire=od[acc];dist=-(p@si)/(dire@si);g=p+dist[:,None]*dire;assert np.all(dist>0)
   block=np.zeros(len(p),bool);counts={}
   for seg,P,Q in [('source_to_mirror',sp[acc],p),('mirror_to_grating',p,g)]:
    dd=Q-P;bad=np.zeros(len(p),bool)
    for j,face in enumerate(c['unchanged_downstream']['spectral_system']['prism_pose']):
     nn=unit(face['normal_design']);fc=np.array(face['center_design_mm']);fu=unit(np.array(data['camera_main'])-np.dot(data['camera_main'],nn)*nn);fv=unit(np.cross(nn,fu));den=dd@nn;tt=np.divide((fc-P)@nn,den,out=np.full(len(p),np.inf),where=np.abs(den)>1e-14);hh=P+tt[:,None]*dd;inside=(tt>1e-9)&(tt<1-1e-9)&(abs((hh-fc)@fu)<=25)&(abs((hh-fc)@fv)<=20);bad|=inside;counts[seg+'_prismface'+str(j+1)]=int(inside.sum())
    block|=bad
   den=dire@axis;tf=np.divide((S0-p)@axis,den,out=np.full(len(p),np.inf),where=np.abs(den)>1e-14);hh=p+tf[:,None]*dire;uvh=np.column_stack(((hh-S0)@ex,(hh-S0)@ey));fiberblock=np.zeros(len(p),bool)
   for uv0 in centUV:fiberblock|=(tf>1e-9)&(tf<dist-1e-9)&(np.sum((uvh-uv0)**2,axis=1)<=.2**2)
   block|=fiberblock;counts['return_through_400um_fiber_facets']=int(fiberblock.sum())
   postfrac=float(w[acc][~block].sum());assert postfrac>.4
   rows.append({'level':level,'fiber':fi,'ray_count':n,'raw_sha256':sha(path),'fraction':frac,'fraction_after_checked_blocking':postfrac,'blocking_counts':counts,'intersection_residual_mm':poserr,'reflection_residual':direrr,'parabola_sag_residual_mm':sagerr,'raw_fiber_id_shape':list(z['fiber_id'].shape),'fiber_id_issue':'v1 32-entry core-level constant metadata; ray fiber identity independently derived from bound filename and all entries checked constant','all_checks_pass':True})
   if level==8192:
    for name,points in [('source',sp),('mirror',p),('grating_axis_reference',g)]:bounds[name].append((points-V)@B)
result={'status':'PASS_ENTRANCE_FINITE_L2','native_histories_audited':total,'rows':rows,'support_parent_local_mm':{k:{'lo':np.concatenate(v).min(0).tolist(),'hi':np.concatenate(v).max(0).tolist(),'span':np.ptp(np.concatenate(v),axis=0).tolist()} for k,v in bounds.items()},'cautions':['Finite NA/core quadrature and ideal reflection; no hardware coating efficiency or full mechanical envelope.','Prism-face checks cover modeled finite surfaces only; no closed prism side faces or unknown mounts.','Source support uses complete positive core grid; outside fiber OD envelope independently recorded in design support.']}
(OUT/'fullNA_independent_raw_audit_v1.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps({'status':result['status'],'histories':total,'fine_fractions':[r['fraction_after_checked_blocking'] for r in rows if r['level']==8192],'support':result['support_parent_local_mm'],'maximum_reflection_residual':max(r['reflection_residual'] for r in rows)},indent=2))
