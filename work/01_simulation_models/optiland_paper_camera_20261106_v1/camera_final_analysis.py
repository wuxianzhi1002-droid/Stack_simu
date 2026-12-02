from __future__ import annotations
import csv,json,sys
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
sys.path.insert(0,str(OUT));import build_camera_model as base
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1'));import build_prism_model as upstream

def savecsv(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def hull(p):return np.asarray(p)[ConvexHull(np.asarray(p,float)).vertices]
def make_segments(nodes,pixel=False,pitch=0.0135):
    offs=np.array([[-1,-1],[-1,1],[1,-1],[1,1]])*pitch/2;out=[]
    for a,b in zip(nodes[:-1],nodes[1:]):
        poly=hull(np.vstack([a,b]))
        if pixel:poly=hull((poly[:,None,:]+offs[None,:,:]).reshape(-1,2))
        out.append(poly)
    return out
def support(polys,x):
    aa=np.vstack(polys);bb=np.vstack([np.roll(p,-1,axis=0) for p in polys]);dx=bb[:,0]-aa[:,0]
    t=np.divide(x[:,None]-aa[None,:,0],dx[None,:],out=np.full((len(x),len(dx)),np.nan),where=np.abs(dx[None,:])>1e-14)
    mask=(t>=-1e-10)&(t<=1+1e-10);yy=aa[None,:,1]+t*(bb-aa)[None,:,1]
    lo=np.min(np.where(mask,yy,np.inf),axis=1);hi=np.max(np.where(mask,yy,-np.inf),axis=1)
    for a,b,d in zip(aa,bb,dx):
        if abs(d)<1e-14:
            at=np.abs(x-a[0])<1e-10;lo[at]=np.minimum(lo[at],min(a[1],b[1]));hi[at]=np.maximum(hi[at],max(a[1],b[1]))
    return lo,hi
def gap_nodes(na,nb,pixel=False,n_grid=2001):
    A=make_segments(na,pixel);B=make_segments(nb,pixel)
    low=max(min(p[:,0].min() for p in A),min(p[:,0].min() for p in B));high=min(max(p[:,0].max() for p in A),max(p[:,0].max() for p in B))
    if high<=low:return {'gap_mm':None,'positive':False,'main_span_mm':float(max(0,high-low)),'ncolumns':0}
    x=np.unique(np.r_[np.linspace(low,high,n_grid),np.vstack(A)[:,0],np.vstack(B)[:,0]])
    x=x[(x>=low)&(x<=high)];la,ha=support(A,x);lb,hb=support(B,x);valid=np.isfinite(la)&np.isfinite(lb)
    vals=np.maximum(la,lb)-np.minimum(ha,hb);k=np.where(valid)[0][np.argmin(vals[valid])]
    return {'gap_mm':float(vals[k]),'positive':bool(np.min(vals[valid])>0),'main_span_mm':float(high-low),'worst_main_mm':float(x[k]),'ncolumns':int(valid.sum())}
def query_gap(clouds,m,step=1,pixel=False,n_grid=2001):
    return gap_nodes([clouds[(m,j)] for j in range(0,17,step)],[clouds[(m+1,j)] for j in range(0,17,step)],pixel,n_grid)
def ray_cloud(r,F,D,field_count=5):
    return np.column_stack([r['main'],r['cross']])
def main():
    z=np.load(OUT/'raw_native_face_traces_v2.npz',allow_pickle=False);pos=z['positions_optiland_global'];meta=z['order_wavelength_metadata'];H=z['optiland_to_design_rotation'];geom=json.loads((OUT/'camera_scan_summary.json').read_text(encoding='utf-8'));D=geom['detector'];center=np.array(D['center_design_mm']);ma=base.unit(D['main_axis_design']);cr=base.unit(D['cross_axis_design']);
    finite={};point={}
    for i,(m,j,lam) in enumerate(meta):
        pd=(H@pos[i,:,-1,:].T).T-center;xy=np.column_stack([pd@ma,pd@cr]);finite[(int(m),int(j))]=xy;point[(int(m),int(j))]=xy[:25]
    rows=[];point_rows=[];coarse=[]
    for m in range(44,131):
        g9=gap_nodes([finite[(m,j)] for j in range(0,17,2)],[finite[(m+1,j)] for j in range(0,17,2)],False)
        g17=gap_nodes([finite[(m,j)] for j in range(17)],[finite[(m+1,j)] for j in range(17)],False)
        gp9=gap_nodes([finite[(m,j)] for j in range(0,17,2)],[finite[(m+1,j)] for j in range(0,17,2)],True)
        gp17=gap_nodes([finite[(m,j)] for j in range(17)],[finite[(m+1,j)] for j in range(17)],True)
        rows.append({'order_m':m,'order_m_plus_1':m+1,'gap_9nodes_mm':g9['gap_mm'],'gap_17nodes_mm':g17['gap_mm'],'gap_change_mm':g17['gap_mm']-g9['gap_mm'],'pixel_square_expanded_9nodes_mm':gp9['gap_mm'],'pixel_square_expanded_17nodes_mm':gp17['gap_mm'],'pixel_expanded_positive':gp17['positive'],'common_main_span_mm':g17['main_span_mm'],'worst_main_mm':g17['worst_main_mm'],'columns_evaluated_17nodes':g17['ncolumns']})
        p=gap_nodes([point[(m,j)] for j in range(17)],[point[(m+1,j)] for j in range(17)],False)
        point_rows.append({'order_m':m,'order_m_plus_1':m+1,'point_source_17node_gap_mm':p['gap_mm'],'positive':p['positive'],'common_main_span_mm':p['main_span_mm']})
    w=min(rows,key=lambda r:r['gap_17nodes_mm']);m=w['order_m'];m2=m+1
    # Re-run only the critical adjacent pair at 73/145 pupil points; 25 comes directly from stored native traces.
    P,Dpaper,mat,mapping,intervals=upstream.load_inputs();F=upstream.build_frames(mapping,Dpaper);c1,c2,n400,_=upstream.prism_pose(P,F,mat);cam=base.camera_design(Dpaper,F,c2,D);pupil_rows=[]
    def refine(pn,slit=(20,30)):
        cloud={};fields=base.slit_fields(P,*slit);pup=base.pupil_points(pn)
        for order in (m,m2):
            band=intervals[order-44]
            for j,lam in enumerate(np.linspace(band['lo'],band['hi'],17)):
                r=base.trace_case(P,F,mat,order,float(lam),fields,pup,c1,c2,n400,D,cam,retain=False);cloud[(order,j)]=ray_cloud(r,F,D)
        a=[cloud[(m,j)] for j in range(17)];b=[cloud[(m2,j)] for j in range(17)]
        return cloud,gap_nodes(a,b,False),gap_nodes(a,b,True)
    for pn in (25,73,145):
        if pn==25:
            g=gap_nodes([finite[(m,j)] for j in range(17)],[finite[(m2,j)] for j in range(17)],False);gp=gap_nodes([finite[(m,j)] for j in range(17)],[finite[(m2,j)] for j in range(17)],True)
        else:_,g,gp=refine(pn)
        pupil_rows.append({'order_m':m,'order_m_plus_1':m2,'wavelength_nodes':17,'pupil_points':pn,'finite_slit_gap_mm':g['gap_mm'],'pixel_square_expanded_gap_mm':gp['gap_mm'],'pixel_expanded_positive':gp['positive'],'common_main_span_mm':g['main_span_mm'],'evaluated_columns':g['ncolumns']})
    # Same all-band local-envelope check for the original 30x50 um slit on only the worst pair.
    _,oldg,oldp=refine(25,(30,50))
    # Preserve previous clearly labeled broad whole-order hull diagnostic; it is not an acceptance metric.
    old_summary=json.loads((OUT/'camera_convergence_summary.json').read_text(encoding='utf-8')) if (OUT/'camera_convergence_summary.json').exists() else {}
    all_result={'status':'PIECEWISE_LOCAL_SPECTRAL_ENVELOPE_AND_PIXEL_RESPONSE_REVIEW','scope':'17 wavelength nodes per assigned order; adjacent wavelength pairs swept as local 2D convex hulls; vertical support unioned at each common CCD column. Pixel response guard is Minkowski expansion by a 13.5 um square.','orders':[44,131],'finite_slit':'20x30 um, 5 field locations (center and corners) with -15 deg rotation applied once; 25 pupil rays globally; 73/145 pupil refinement at worst pair','minimum_9node_gap_mm':min(r['gap_9nodes_mm'] for r in rows),'minimum_17node_gap_mm':w['gap_17nodes_mm'],'worst_pair':w,'minimum_17node_pixel_square_expanded_gap_mm':min(r['pixel_square_expanded_17nodes_mm'] for r in rows),'all_87_positive_pixel_expanded':all(r['pixel_expanded_positive'] for r in rows),'point_source_minimum_17node_gap_mm':min(r['point_source_17node_gap_mm'] for r in point_rows),'pupil_convergence':pupil_rows,'old_30x50_same_pair_gap_mm':oldg['gap_mm'],'old_30x50_pixel_square_expanded_gap_mm':oldp['gap_mm'],'all_87_pair_rows':len(rows),'per_pair_sampling':rows,'point_source_per_pair':point_rows,'method':'Each adjacent lambda_j/lambda_(j+1) footprint pair has its own convex hull, expanded by square pixel support when requested. The whole order is not convexified into one polygon. At each CCD main coordinate the cross intervals from active local segments are unioned; separation is the minimum signed interval gap over common coordinates. This tests represented ray support, with wavelength and pupil refinements; not wave PSF or a formal continuous interval proof.'}
    savecsv(OUT/'full_band_local_swept_gaps_final.csv',rows);savecsv(OUT/'point_source_full_band_gaps_final.csv',point_rows);savecsv(OUT/'pupil_sampling_convergence_final.csv',pupil_rows);savecsv(OUT/'old_slit_30x50_local_envelope_final.csv',[{'order_m':m,'order_m_plus_1':m2,'slit_um':'30x50','wavelength_nodes':17,'pupil_points':25,'gap_mm':oldg['gap_mm'],'pixel_square_expanded_gap_mm':oldp['gap_mm'],'pixel_expanded_positive':oldp['positive']}]);(OUT/'camera_local_sweep_final.json').write_text(json.dumps(all_result,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
    print(json.dumps({k:v for k,v in all_result.items() if k not in ('per_pair_sampling','point_source_per_pair')},indent=2,ensure_ascii=False,allow_nan=False))
if __name__=='__main__':main()
