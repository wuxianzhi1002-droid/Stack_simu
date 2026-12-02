from pathlib import Path
import math,itertools,json,csv,gzip,hashlib,time,sys
T=Path(__file__).resolve().parents[1]
C=json.loads((T/'dispatch/frozen_contract_v1.json').read_text(encoding='utf-8'))
S=C['scan'];Q=C['requirements'];A=.22*math.sqrt(.4)
def source_budget(blaze,F):
 M=A*math.sqrt(1+4*F*F);core=.2*M
 fc=math.sqrt(3)/2*600*core/(2*math.tan(math.radians(blaze))*.04)
 return M,core,fc,fc/F

def science_geom(blaze,g,pc,arms):
 a=math.radians(blaze);K=2e6*math.sin(a)/g
 orders=[]
 for m in range(max(1,math.ceil(K/600-.5)),math.floor(K/200+.5)+1):
  lo=max(200.,K/(m+.5));hi=min(600.,K/(m-.5))
  if hi>lo:orders.append((m,lo,hi))
 # Equal-count 1/lambda partitions are a reproducible starting point, not optimized physical splitter.
 cuts=[1/((1-j/arms)/200+(j/arms)/600) for j in range(1,arms)]
 bounds=[200.,*cuts,600.];data=[]
 for j in range(arms):
  lo=max(200.,bounds[j]-(2 if j else 0));hi=min(600.,bounds[j+1]+(2 if j<arms-1 else 0));angles=[];invalid=[];cnt=0
  for m,ol,oh in orders:
   l=max(lo,ol);h=min(hi,oh)
   if h<=l:continue
   cnt+=1
   for L in [l,h]:
    sb=m*L*g*1e-6-math.sin(a)
    if abs(sb)>1:invalid.append([m,L,'grating_evanescent']);continue
    sx=pc*math.sin(math.asin(sb)-a)
    if abs(sx)>=1:invalid.append([m,L,'relay_angular_limit']);continue
    angles.append(sx/math.sqrt(1-sx*sx))
  data.append({'band_nm':[lo,hi],'active_orders':cnt,'center_orders':sum(lo<=K/m<=hi for m,_,_ in orders),'span_over_f':max(angles)-min(angles) if angles else math.inf,'invalid_endpoints':invalid})
 return {'K':K,'science_orders':orders,'cuts_nm':cuts,'arms':data}

# Independent smoke controls before allowing full scan.
M,core,fc,D=source_budget(76,10)
assert abs(fc-902.4389090163868)<1e-9
assert abs(core-.5572561350043623)<1e-13
assert abs((math.sqrt(3)/2)*600*core/(2*math.tan(math.radians(76))*fc)-.04)<1e-14
G={(b,g,pc,n):science_geom(b,g,pc,n) for b in S['blaze_deg'] for g in S['echelle_lines_mm'] for pc in S['pupil_compression'] for n in [1,2,3]}
# Raw grating and compressed chief law checked at actual endpoints, not a F-number mislabeled as angle multiplier.
assert G[(76,79,3,1)]['arms'][0]['span_over_f']>G[(76,79,1,1)]['arms'][0]['span_over_f']*2.99
if '--smoke' in sys.argv:
 print(json.dumps({'smoke':'PASS','F10_M':M,'F10_core_mm':core,'R4_F10_fcol_mm':fc,'R4_F10_D_mm':D,'geometry_cache_cases':len(G)}));raise SystemExit
axes=[S['physical_fiber_pitch_mm'],S['blaze_deg'],S['echelle_lines_mm'],S['entrance_fnumber'],S['pupil_compression'],S['camera_fnumber'],Q['detector_pixel_um'],Q['detector_axis_pixels'],Q['detector_axis_pixels'],[1,2,3],S['cross_disperser']]
count=0;passing=0;best={n:[] for n in [1,2,3]};start=time.time()
out=T/'review/independent_scalar_full_grid_v1.csv.gz'
with gzip.open(out,'wt',encoding='utf-8',newline='',compresslevel=3) as f:
 writer=None
 for pitch,b,g,Fi,pc,Fc,pix,nx,ny,n,cd in itertools.product(*axes):
  M,core,fcol,D=source_budget(b,Fi);P=G[(b,g,pc,n)];Fcam=Fc*D/pc;pixel=pix/1000
  Mcam=A*math.sqrt(1+4*Fc*Fc);h=.2*Mcam;p=pitch*Mcam;gap=(p-h)/pixel
  groupH=4*p+h;source_span_counts=[a['center_orders']*groupH+max(0,a['center_orders']-1)*2*pixel for a in P['arms']]
  xspans=[Fcam*a['span_over_f']+h for a in P['arms']]
  invalid=sum(len(a['invalid_endpoints']) for a in P['arms'])
  # This is ONLY a necessary strip screen with isotropic reference image support, not actual cross-dispersion acceptance.
  screen=not invalid and gap>=2 and max(xspans)<=nx*pixel and max(source_span_counts)<=ny*pixel
  row={'pitch_mm':pitch,'blaze_deg':b,'echelle_lines_mm':g,'entrance_F':Fi,'pupil_compression':pc,'camera_F':Fc,'pixel_um':pix,'Nx':nx,'Ny':ny,'arms':n,'cross_kind':cd,'entrance_M':M,'relayed_core_mm':core,'fcol_mm':fcol,'beam_mm':D,'grating_projected_mm':D/math.cos(math.radians(b)),'camera_focal_mm':Fcam,'camera_pupil_mm':D/pc,'camera_core_support_mm':h,'same_wave_gap_pixels':gap,'max_arm_echelle_only_x_mm':max(xspans),'max_arm_isotropic_strip_height_mm':max(source_span_counts),'science_orders':len(P['science_orders']),'invalid_assigned_endpoints':invalid,'detector_total_area_mm2':n*nx*ny*pixel*pixel,'necessary_strip_screen':screen,'physical_cross_dispersion_pass':False,'instrument_pass':False}
  if writer is None:writer=csv.DictWriter(f,fieldnames=list(row));writer.writeheader()
  writer.writerow(row);count+=1;passing+=screen
  rank=(not screen,gap<10,row['detector_total_area_mm2'],max(row['grating_projected_mm'],nx*pixel,ny*pixel),row['camera_F'],Fi)
  pool=best[n];pool.append((rank,row));pool.sort(key=lambda x:x[0]);del pool[32:]
assert count==388800,count
meta={'task_id':C['task_id'],'rows':count,'necessary_strip_screen_rows':passing,'runtime_seconds':time.time()-start,'definition':'Independent scalar reference screen; exact nominal angular compression and FSR bounds, no actual cross-dispersion separation claim','geometry_cache_cases':len(G),'grid_file':str(out),'grid_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'contract_sha256':hashlib.sha256((T/'dispatch/frozen_contract_v1.json').read_bytes()).hexdigest(),'shortlist_pools_not_validated_candidates':{str(n):[r for _,r in v] for n,v in best.items()},'geometries':{str(key):v for key,v in G.items()},'caveats':['Source image sizing is an isotropic sine-invariant reference, not a universal bound for anamorphic systems','Strip packing is evaluated at science-center common column only; cross-axis physical mapping and finite-source edges can invalidate any row','Focal lengths and apertures are planning values without real relay/camera prescription or native reflection trace','Arm initial cuts are inverse-wavelength equal-order-count cuts with4nm overlaps, not finalized coatings or physical channels'],'native_run':False,'instrument_qualified':False}
(T/'review/independent_scalar_full_grid_v1.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:meta[k] for k in ['rows','necessary_strip_screen_rows','runtime_seconds','grid_file','grid_sha256']}))
