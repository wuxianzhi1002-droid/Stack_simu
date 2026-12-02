"""Conical-grating separation plus finite prism-body forward layout search."""
from pathlib import Path
import sys,json,math,hashlib
import numpy as np
from scipy.optimize import differential_evolution
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v18')))
import layout_geometry as lg
from optimize_layout import serial
def configure():
 D=lg.DATA;alpha=np.deg2rad(63.435);gamma=np.deg2rad(10.);sa,ca,sg,cg=np.sin(alpha),np.cos(alpha),np.sin(gamma),np.cos(gamma)
 oldRg=np.array(D['T']['Echelle_79lpm']['R']);idealold=np.array([[0,-ca,sa],[1,0,0],[0,sa,ca]])
 block=oldRg@idealold.T;Rg=block@np.array([[0,-ca,sa],[cg,sa*sg,ca*sg],[-sg,sa*cg,ca*cg]])
 # Place a single fixed grating 800mm along the native C central reflected beam.
 k=next(i for i,t in enumerate(D['meta']) if abs(t[0]-.4)<1e-10 and t[2]==3);cc=D['upstream'][k,-2];dc=lg.norm(D['start'][k]-cc);P=cc+800*dc
 oldd=D['d0'];oldy=oldRg[:,0];oldx=lg.norm(np.cross(oldy,oldd))
 inc=Rg.T@dc;t=inc[:2].copy();t[1]+=56*.4*.079;newd=Rg@np.array([*t,-np.sign(inc[2])*np.sqrt(1-t@t)])
 newy=lg.norm(Rg[:,0]-newd*(Rg[:,0]@newd));newx=lg.norm(np.cross(newy,newd));U=np.column_stack((newx,newy,newd))@np.column_stack((oldx,oldy,oldd)).T
 D['faces']=[(U@a,U@b) for a,b in D['faces']];D['ref']=U@D['ref'];D['ex']=U@D['ex'];D['ey']=U@D['ey'];D['d0']=newd
 D['T']['Echelle_79lpm']['P']=P.tolist();D['T']['Echelle_79lpm']['R']=Rg.tolist();D['T']['Echelle_79lpm']['aperture']={'type':'rect','half':[70,120]}
 for i,meta in enumerate(D['meta']):
  pre=D['upstream'][i,-2];di=lg.norm(D['start'][i]-pre);s=((P-pre)@Rg[:,2])/(di@Rg[:,2]);hit=pre+s*di
  m=round(2*cg*sa/(meta[0]*.079));loc=Rg.T@di;ta=loc[:2].copy();ta[1]+=m*meta[0]*.079
  do=Rg@np.array([*ta,-np.sign(loc[2])*np.sqrt(max(0,1-ta@ta))]);D['start'][i]=hit;D['dir'][i]=do;D['upstream'][i,-1]=hit;meta[1]=m
 return {'conical_incidence_groove_deg':10.0,'reference_order':56,'grating_distance_from_C_chief_mm':800.,'grating_pose_source':D['T']['Echelle_79lpm'],'post_grating_chief_direction':newd.tolist(),'grating_input_direction':dc.tolist(),'out_vs_retro_angle_deg':float(np.rad2deg(np.arccos(np.clip(newd@(-dc),-1,1)))),'downstream_rigid_rotation':U.tolist()}
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 if (OUT/'layout_candidate.json').exists():raise FileExistsError('preserve search')
 conical=configure();r=differential_evolution(lg.objective,[(150,700),(80,350),(100,500),(160,650),(80,600),(80,600)],popsize=8,maxiter=150,seed=20261101,polish=False,workers=1,tol=1e-8)
 q=lg.layout(r.x);report={'task_id':'TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01','report_id':'REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01','phase':'P1 conical physical seed','x':r.x.tolist(),'objective':float(r.fun),'optimizer_success':bool(r.success),'nfev':r.nfev,'min_forward_mm':float(q['forward'].min()),'nonforward_penalty':q['bad'],'body_collision_count':q['collisions'],'collision_summary':q['collision_summary'],'conical':conical,'layout':serial(q),'fixed_upstream_surfaces':DUMP_UPSTREAM(),'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in C.iterdir() if p.is_file()},'dependencies_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [lg.C/'layout_geometry.py',lg.C/'optimize_layout.py']},'limitations':['Chief-only independent layout screen, not native qualification.','Conical vector and native forward-body checks remain required.']}
 (OUT/'layout_candidate.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k not in ['layout','fixed_upstream_surfaces','source_sha256','dependencies_sha256']}),flush=True)
def DUMP_UPSTREAM():return [lg.DATA['T'][name] for name in ['R1_relay_OAP','R2_relay_OAP','C_spectrometer_OAP','Echelle_79lpm']]
if __name__=='__main__':main()
