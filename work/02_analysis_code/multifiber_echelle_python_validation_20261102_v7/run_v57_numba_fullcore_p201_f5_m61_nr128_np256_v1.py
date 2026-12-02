from __future__ import annotations
import argparse, hashlib, importlib.util, json, os, time, traceback
from pathlib import Path
import numpy as np

ROOT=Path.cwd()
CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'
RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
SOURCE=RES.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json'
WAVE=CODE/'wavefront_huygens_pilot.py'
ZMX=ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx'
P201=RES/'v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p201_s3/node_01.npz'
BASELINE=CODE/'accelerate_v57_tilted_rs_numba_v2.py'
DEFAULT_OUT=RES/'v57_numba_fullcore_p201_nr128_np256_v1_f5_365p5nm_m61'
FIBER=5; LAM=365.5; ORDER=61; PATCH=201; NSUB=3; PIX_MM=.009

def sha(path:Path)->str:
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest().upper()
def dump_atomic(path:Path,obj):
    tmp=path.with_name(path.name+'.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    os.replace(tmp,path)
def save_npz_atomic(path:Path,**arrays):
    tmp=path.with_name(path.stem+'.tmp.npz')
    np.savez_compressed(tmp,**arrays);os.replace(tmp,path)
def module_from(path:Path,name:str):
    spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def make_projection(ix,iy,center,dhat):
    px=-36.864+(ix+.5)*PIX_MM; py=-36.864+(iy+.5)*PIX_MM
    XX,YY=np.meshgrid(px,py)
    projection=((np.column_stack((XX.ravel(),YY.ravel()))-center[None,:])@dhat)*1000.
    edges=np.arange(projection.min()-4.5,projection.max()+13.5,9.0)
    return px,py,projection.reshape(len(iy),len(ix)),edges,(edges[:-1]+edges[1:])/2

def node_paths(out,node):
    stem=f'node_{node:02d}'
    return out/f'{stem}.npz',out/f'{stem}.checkpoint.npz',out/f'{stem}.checkpoint.json'

def main():
    ap=argparse.ArgumentParser(description='Prepared runner: full37 Numba exact direct-RS p201 NR128xNPHI256 pupil-refinement replay; diagnostic only.')
    ap.add_argument('--output-dir',type=Path,default=DEFAULT_OUT)
    ap.add_argument('--threads',type=int,default=2)
    ap.add_argument('--rows-per-chunk',type=int,default=4)
    a=ap.parse_args()
    if a.threads<1 or a.rows_per_chunk<1: raise ValueError('threads and rows-per-chunk must be positive')
    out=a.output_dir if a.output_dir.is_absolute() else ROOT/a.output_dir
    out.mkdir(parents=True,exist_ok=True)
    fast=module_from(BASELINE,'v57_numba_tilted_rs_v2_imported')
    fast.PATCH=PATCH;fast.NSUB=NSUB;fast.LAM=LAM;fast.ORDER=ORDER;fast.FIBER=FIBER;fast.NR=128;fast.NPHI=256
    from numba import set_num_threads
    set_num_threads(a.threads)
    src_doc=json.loads(SOURCE.read_text(encoding='utf-8'))
    nodes=sorted((r for r in src_doc['nodes'] if int(r['fiber'])==FIBER),key=lambda r:int(r['node']))
    if len(nodes)!=37 or [int(r['node']) for r in nodes]!=list(range(1,38)):
        raise RuntimeError('expected exactly source nodes 1..37 for fiber5')
    input_hashes={'source_table':sha(SOURCE),'wavefront_model':sha(WAVE),'zmx':sha(ZMX),'same_key_p201_nr32_nphi64_node01_reference':sha(P201),'numba_kernel_runner':sha(BASELINE),'fullcore_orchestrator':sha(Path(__file__))}
    manifest={'identity':'v57 exact direct-RS Numba full-core p201 NR128xNPHI256 pupil-refinement replay; not a task acceptance result','physical_key':{'fiber':FIBER,'wavelength_nm':LAM,'order':ORDER,'pupil_nr':128,'pupil_nphi':256,'same_key_roi_reference':{'wavelength_nm':365.5,'order':61,'pupil_nr':32,'pupil_nphi':64,'roi_pixels':[201,201],'use':'same-ROI pupil refinement reference (NR32xNPHI64); not used to generate target samples'},'roi_requested_pixels':[PATCH,PATCH],'pixel_pitch_um':9.0,'pixel_area_quadrature':'3x3 Gauss-Legendre','source_nodes':37,'source_weights':'area_weight from bound v60 source_node_table; normalized once for aggregate'},'fixed_operator':{'detector_roi':'centered on setup_node chief-detector intersection generated directly at fiber=5, wavelength=365.5nm, order=61; identical 201x201 global sensor pixel indices enforced across all 37 source nodes, active 8192x8192 mask checked','dispersion_projection':'setup_node 365.5nm/m61 chief-ray center and unit dispersion vector fixed from node01 geometry; same physical projection for all nodes; 9um bins','source_integration':'incoherent sum of node pixel powers using source-table area_weight'},'inputs_sha256':input_hashes,'threads':a.threads,'rows_per_chunk':a.rows_per_chunk,'status':'PREPARED_NOT_STARTED'}
    manifest_path=out/'manifest.json'; top_cp=out/'checkpoint.json'
    if manifest_path.exists():
        prior=json.loads(manifest_path.read_text(encoding='utf-8'))
        if prior.get('inputs_sha256')!=input_hashes or prior.get('physical_key')!=manifest['physical_key']:
            raise RuntimeError('existing output manifest is bound to different inputs/parameters')
    else:
        dump_atomic(manifest_path,manifest)
    if top_cp.exists():
        top=json.loads(top_cp.read_text(encoding='utf-8'))
        if top.get('input_sha256')!=input_hashes: raise RuntimeError('top-level checkpoint input mismatch')
        completed={int(k):v for k,v in top.get('completed_nodes',{}).items()}
        fixed=top.get('fixed_geometry')
    else:
        completed={};fixed=None;dump_atomic(top_cp,{'identity':manifest['identity'],'input_sha256':input_hashes,'completed_nodes':{},'fixed_geometry':None,'status':'RUNNING'})
    sub,gw=np.polynomial.legendre.leggauss(NSUB); sub=sub*.0045; gw=gw/2
    if completed and fixed is None:
        first=min(completed); first_meta=json.loads((out/f'node_{first:02d}.json').read_text(encoding='utf-8')); fixed=first_meta['fixed_geometry']
    start=time.time()
    for sr in nodes:
        node=int(sr['node'])
        if node in completed:
            npz_path,_,_=node_paths(out,node)
            if not npz_path.exists() or sha(npz_path)!=completed[node]['npz_sha256']:
                raise RuntimeError(f'completed node {node} file/hash mismatch')
            continue
        npz_path,partial_npz,partial_json=node_paths(out,node)
        if npz_path.exists():
            adopted=json.loads((out/f'node_{node:02d}.json').read_text(encoding='utf-8'))
            if adopted.get('input_sha256')!=input_hashes or adopted.get('npz_sha256')!=sha(npz_path): raise RuntimeError(f'node {node}: orphan completed output hash/input mismatch')
            if fixed is not None and adopted.get('fixed_geometry')!=fixed: raise RuntimeError(f'node {node}: orphan output fixed geometry mismatch')
            fixed=adopted['fixed_geometry'];completed[node]={'npz_sha256':adopted['npz_sha256'],'area_weight':adopted['area_weight'],'roi_edge_fraction':adopted['roi_edge_fraction']}
            dump_atomic(top_cp,{'identity':manifest['identity'],'input_sha256':input_hashes,'completed_nodes':{str(k):v for k,v in sorted(completed.items())},'fixed_geometry':fixed,'last_node':node,'status':'RUNNING'})
            continue
        w,src_rows,row,origin,fc,det,center,dhat,ix,iy,Pq,N,amp,phasebase,k,pup=fast.setup_node(node)
        if len(ix)!=PATCH or len(iy)!=PATCH: raise RuntimeError(f'node {node}: active-array ROI clipped ({len(iy)}x{len(ix)}); inspect before accepting')
        px,py,proj2d,edges,x=make_projection(ix,iy,center,dhat)
        geo={'pixel_x_index':ix.tolist(),'pixel_y_index':iy.tolist(),'center_mm':np.asarray(center).tolist(),'dispersion_unit':np.asarray(dhat).tolist(),'bin_edges_um':edges.tolist(),'profile_x_um':x.tolist()}
        if fixed is None: fixed=geo
        elif geo!=fixed: raise RuntimeError(f'node {node}: fixed sensor ROI or calibration projection differs from node01')
        rows_done=0; pix=np.zeros((PATCH,PATCH),dtype=np.float64)
        if partial_json.exists() or partial_npz.exists():
            if not (partial_json.exists() and partial_npz.exists()): raise RuntimeError(f'node {node}: incomplete row checkpoint pair')
            old=json.loads(partial_json.read_text(encoding='utf-8'))
            if old.get('input_sha256')!=input_hashes or old.get('node')!=node or old.get('fixed_geometry')!=geo: raise RuntimeError(f'node {node}: row checkpoint binding mismatch')
            z=np.load(partial_npz);pix=z['pixel_map'];rows_done=int(old['completed_rows'])
            if pix.shape!=(PATCH,PATCH) or hashlib.sha256(pix[:rows_done].tobytes()).hexdigest().upper()!=old['prefix_sha256']:
                raise RuntimeError(f'node {node}: row checkpoint prefix mismatch')
        errpath=out/f'node_{node:02d}.error.json'
        try:
            for y0 in range(rows_done,PATCH,a.rows_per_chunk):
                y1=min(PATCH,y0+a.rows_per_chunk)
                pix[y0:y1]=fast.query_map(np.arange(y0,y1),np.arange(PATCH),px,py,det,sub,sub,gw,Pq,N,amp,phasebase,k)
                save_npz_atomic(partial_npz,pixel_map=pix,pixel_x_index=ix,pixel_y_index=iy)
                cpdata={'identity':manifest['identity'],'input_sha256':input_hashes,'node':node,'completed_rows':y1,'total_rows':PATCH,'prefix_sha256':hashlib.sha256(pix[:y1].tobytes()).hexdigest().upper(),'fixed_geometry':geo,'source_xy_mm':[float(row['field_x_mm']),float(row['field_y_mm'])],'area_weight':float(row['area_weight']),'status':'NODE_IN_PROGRESS'}
                dump_atomic(partial_json,cpdata)
                print(json.dumps({'node':node,'completed_nodes':len(completed),'completed_rows':y1,'total_rows':PATCH,'elapsed_s':round(time.time()-start,1)},ensure_ascii=False),flush=True)
        except Exception as e:
            dump_atomic(errpath,{'node':node,'error_type':type(e).__name__,'error':str(e),'traceback':traceback.format_exc(),'last_checkpoint':str(partial_json) if partial_json.exists() else None})
            raise
        profile=np.histogram(proj2d.ravel(),bins=edges,weights=pix.ravel()*81.0)[0]
        node_meta={'node':node,'source_xy_mm':[float(row['field_x_mm']),float(row['field_y_mm'])],'area_weight':float(row['area_weight']),'pixel_map_shape':list(pix.shape),'fixed_geometry':geo,'profile_definition':'sum 9um pixel powers by fixed calibrated dispersion-projection bins; no node recentering','roi_edge_fraction':float((pix[0].sum()+pix[-1].sum()+pix[1:-1,0].sum()+pix[1:-1,-1].sum())/max(float(pix.sum()),1e-300)),'elapsed_s':time.time()-start,'input_sha256':input_hashes}
        save_npz_atomic(npz_path,pixel_map=pix,profile=profile,profile_x_um=x,pixel_x_index=ix,pixel_y_index=iy,area_weight=np.array(row['area_weight']))
        node_meta['npz_sha256']=sha(npz_path);dump_atomic(out/f'node_{node:02d}.json',node_meta)
        completed[node]={'npz_sha256':node_meta['npz_sha256'],'area_weight':node_meta['area_weight'],'roi_edge_fraction':node_meta['roi_edge_fraction']}
        dump_atomic(top_cp,{'identity':manifest['identity'],'input_sha256':input_hashes,'completed_nodes':{str(k):v for k,v in sorted(completed.items())},'fixed_geometry':fixed,'last_node':node,'status':'RUNNING','elapsed_s':time.time()-start})
        print(json.dumps({'node_done':node,'completed_nodes':len(completed),'total_nodes':37,'roi_edge_fraction':node_meta['roi_edge_fraction']},ensure_ascii=False),flush=True)
    if len(completed)==37:
        dump_atomic(top_cp,{'identity':manifest['identity'],'input_sha256':input_hashes,'completed_nodes':{str(k):v for k,v in sorted(completed.items())},'fixed_geometry':fixed,'status':'ALL_NODE_MAPS_COMPLETE_AWAIT_PROFILE_AUDIT','elapsed_s':time.time()-start})

if __name__=='__main__': main()
