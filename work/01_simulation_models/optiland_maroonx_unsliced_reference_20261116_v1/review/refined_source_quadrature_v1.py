"""Configurable full-source quadrature ONLY; physical source and entrance relay frozen.
Source and angular quadrature independent. No optical surface or trace implemented here.
Stable logical labels are scoped by sampling_config_id; bit-packed IDs avoid old >=100core collision.
"""
from pathlib import Path
import json,numpy as np
from optiland.rays import RealRays
T=Path(__file__).resolve().parents[1]
P=json.loads((T/'executor/b2/stageB_b2_parameters_v1.json').read_text(encoding='utf-8'))

def count(nc,na):return 10*nc*na+5*(nc+1)*(na+1)
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def disk(n,lo,hi):
 k=np.arange(n,dtype=float);r=np.sqrt(lo*lo+(hi*hi-lo*lo)*(k+.5)/n);phi=k*np.pi*(3-np.sqrt(5.));return np.column_stack((r*np.cos(phi),r*np.sin(phi)))
def sample(lam,nc,na):
 assert isinstance(nc,int) and isinstance(na,int) and 1<=nc<32767 and 1<=na<32767
 M=P['relay_M'];F=P['fcol_mm'];off=P['parent_oap_offset_mm'];nacc=P['accepted_input_NA'];nsrc=P['source_NA'];frac=(nacc/nsrc)**2
 axis=unit(np.array([off,0.,off*off/(4*F)])-np.array([0.,0.,F]));ex=unit(np.cross([0.,1.,0.],axis));ey=np.array([0.,1.,0.]);focus=np.array([0.,0.,F]);core=disk(nc,0.,.1)
 ac=disk(na,0.,nacc/M);rj=disk(na,nacc/M,nsrc/M)
 pc=2*np.pi*np.arange(nc)/nc;pa=2*np.pi*np.arange(na)/na;cc=np.vstack(([0.,0.],.1*np.column_stack((np.cos(pc),np.sin(pc)))));aa=np.vstack(([0.,0.],nacc/M*np.column_stack((np.cos(pa),np.sin(pa)))))
 chunks=[]
 for fi in range(1,6):
  for ctrl,b,cs,angs,power in [(False,0,core,ac,frac),(False,1,core,rj,1-frac),(True,0,cc,aa,0.)]:
   ncore,nang=len(cs),len(angs);n=ncore*nang;cy=(fi-3)*P['fiber_pitch_mm'];posc=focus+M*cs[:,0,None]*ex+M*(cs[:,1]+cy)[:,None]*ey;dirs=angs[:,0,None]*ex+angs[:,1,None]*ey+np.sqrt(1-(angs*angs).sum(1))[:,None]*axis
   ci=np.repeat(np.arange(ncore,dtype=np.int64)-(1 if ctrl else 0),nang);ai=np.tile(np.arange(nang,dtype=np.int64)-(1 if ctrl else 0),ncore);fid=np.full(n,fi,np.int16);cflag=np.full(n,ctrl,bool);branch=np.full(n,b==0,bool);w=np.full(n,0. if ctrl else power/(nc*na))
   rid=(np.int64(fi)<<52)+(np.int64(ctrl)<<51)+(np.int64(b)<<50)+((ci+(1 if ctrl else 0))<<25)+(ai+(1 if ctrl else 0));pos=np.repeat(posc,nang,axis=0);dire=np.tile(dirs,(ncore,1));sine=np.tile(angs,(ncore,1));cp=np.repeat(cs,nang,axis=0)
   chunks.append(dict(ray_id=rid,fiber_id=fid,core_id=ci.astype(np.int16),angle_id=ai.astype(np.int16),source_weight=w,is_geometry_control=cflag,accepted_branch=branch,source_position=pos,source_direction=dire,source_core_input_xy_mm=cp,source_angle_input_sine_xy=sine*M,source_angle_output_sine_xy=sine))
 ids={k:np.concatenate([c[k] for c in chunks]) for k in chunks[0]};n=len(ids['ray_id']);assert n==count(nc,na) and len(np.unique(ids['ray_id']))==n
 ids['sampling_config_id']=np.full(n,f'core{nc}_angle{na}',dtype='U40');ids['source_lambda_nm']=np.full(n,lam);ids['echelle_order']=np.full(n,round(2e6*np.sin(np.deg2rad(P['blaze_deg']))/(P['echelle_density_per_mm']*lam)),np.int16)
 pos=ids['source_position'];d=ids['source_direction'];w=ids['source_weight'];ctrl=ids['is_geometry_control'];branch=ids['accepted_branch'];intensity=np.where(ctrl,1.,np.where(branch,w,0.))
 rays=RealRays(x=pos[:,0],y=pos[:,1],z=pos[:,2],L=d[:,0],M=d[:,1],N=d[:,2],intensity=intensity,wavelength=np.full(n,lam/1000.))
 return rays,ids
