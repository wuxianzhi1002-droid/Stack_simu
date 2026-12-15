from trace import *
spec=op.load_eq99x_spectrum()
original=ko.launch_eq99x_rays
pivot=g['p_oap3']
rot=Rotation.from_euler('z',90,degrees=True).as_matrix()
def move(v):return (v-pivot)@rot.T+pivot
gg={k:(move(v) if k.startswith('p_') else rot@v) if k.startswith(('d_','n_','p_')) and k!='p_cav' else v for k,v in g.items()}
def launchrot(*args,**kw):
 b=original(g,*args[1:],**kw)
 b.set_pos_dir(move(b.pos),b.dir@rot.T)
 return b
if __name__=='__main__':
 dump('geometry.json',gg)
 dump('primitives.json',op._run_unit_tests())
 rows=[]
 hits={}
 def observe(name,pts):
  name={'BS1_front':'BS','BS1_rear':'BS','RF_Sample':'RF'}.get(name,name)
  center=gg.get('p_'+name.lower(),C if name=='BS' else -1.5*Z)
  if len(pts):hits[name]=max(hits.get(name,0),np.max(np.linalg.norm(pts-center,axis=1)))
 for w in W:
  for na in [.0125,.015]:
   for turn in [0,1]:
    ko.launch_eq99x_rays=[original,launchrot][turn]
    result=ko.trace_kohler_case([g,gg][turn],spec,{w:idx(w)},w,na,100000,observe=observe if turn else None)
    for i,r in enumerate(result['roi_stats']):
     rows.append([w,na,turn,i,result['spot_d95_mm'],result['roi_uniformity_min_over_max'],r['chief_tilt_air_mrad'],r['p_lossless_uW']])
  print(w)
 pd.DataFrame(rows,columns='nm NA turn roi d95 uniform tilt_mrad uW'.split()).to_csv(O/'illum.csv',index=False)
 dump('illum_hits.json',hits)
