"""First physical obstruction audit of saved native-sheet TMA seed."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
C=Path(__file__).resolve().parent;ROOT=C.parents[2];OUT=ROOT/'work/04_results_and_datasets'/C.name
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v30')))
import optimize_native_branch_tma as helper
b=helper.base
def main():
 p=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v30/folded_tma_search.json';r=json.loads(p.read_text(encoding='utf-8'));x=np.array(r['best']['x']);xy,valid,points,times=b.trace(x);poses,det,Rdet=b.prescription(x);o=b.O;d=b.D
 hit=points[-1]+times[-1,:,None]*(points[-1]-points[-2])/np.linalg.norm(points[-1]-points[-2],axis=1)[:,None]
 # Use geometric detector intersection from last reflected outgoing direction.
 lastP,lastR,lastc,lastK=poses[-1];prev=points[-2];incoming=(points[-1]-prev);incoming/=np.linalg.norm(incoming,axis=1)[:,None];lp=(points[-1]-lastP)@lastR;n=b.old.norm(np.column_stack((lastc*lp[:,0],lastc*lp[:,1],(1+lastK)*lastc*lp[:,2]-1)))@lastR.T;out=incoming-2*np.sum(incoming*n,axis=1)[:,None]*n;hit=points[-1]+times[-1,:,None]*out
 vertices=[o,*points,hit];first=np.full(len(o),99);causes=np.full(len(o),'none',dtype=object);counts=[]
 for seg in range(4):
  start,end=vertices[seg:seg+2];v=end-start;length=np.linalg.norm(v,axis=1);dire=v/length[:,None]
  for num,(P,R,c,k) in enumerate(poses):
   if num in [seg-1,seg]:continue
   pl,dl,t,g=helper.intersect((start-P)@R,dire@R,np.zeros(3),c,k);q=r['camera_local_surface_poses'][num]['aperture'];inside=np.sum((pl[:,:2]-[q['dx'],q['dy']])**2,axis=1)<=q['radius']**2
   blocked=g&(t>1e-6)&(t<length-1e-6)&inside;new=blocked&(first>seg);first[new]=seg;causes[new]=f'camera_M{num+1}_on_segment{seg}'
   if blocked.any():counts.append({'segment':seg,'blocker':num+1,'rays':int(blocked.sum())})
 summary={'task_id':r['task_id'],'report_id':r['report_id'],'input_version':'v30','entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'input_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rays':len(o),'independent_native_sag_valid':float(valid.mean()),'first_blocked_fraction':float(np.mean(first<99)),'all_block_counts':counts,'first_causes':{q:int(np.sum(causes==q)) for q in set(causes)},'native_replay_allowed_by_camera_surface_gate':bool(np.all(first==99)),'limits':'Independent finite conic camera self-obstruction only; upstream/prism and full source/pupil native audit remain required.'}
 OUT.mkdir(parents=True,exist_ok=True);(OUT/'tma_physical_gate.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary))
if __name__=='__main__':main()
