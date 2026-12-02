"""Read-only native ray audit: mirror intersection, normals, reflection and signed onward travel.

No optical model is changed or saved. Native local results are transformed to
one global frame before testing any direction or reflection-law statement.
"""
from pathlib import Path
import datetime,json,sys,traceback
import numpy as np
from export_native import ROOT,OUT,SOURCE,sha,connect

def trace(Z,s,surface,points):
    tool=s.Tools.OpenBatchRayTrace()
    try:
        data=tool.CreateNormUnpol(len(points),Z.Tools.RayTrace.RaysType.Real,surface)
        mode=__import__('System').Enum.Parse(Z.Tools.RayTrace.OPDMode,'None')
        for x,y in points:data.AddRay(1,0.,0.,float(x),float(y),mode)
        tool.RunAndWaitForCompletion();data.StartReadingResults()
        result=np.array([[float(v) for v in data.ReadNextResult(0,0,0,*([0.]*11))] for _ in points])
    finally:tool.Close()
    assert np.all(result[:,0]==1) and np.all(result[:,2:4]==0) and np.isfinite(result).all()
    matrix=s.LDE.GetGlobalMatrix(surface,*([0.]*12));assert matrix[0]
    m=np.array([float(v) for v in matrix[1:]]);R=m[:9].reshape(3,3);o=m[9:]
    assert np.allclose(R.T@R,np.eye(3),atol=1e-12)
    return {'raw':result,'matrix':m,'point':result[:,4:7]@R.T+o,
            'direction':result[:,7:10]@R.T,'normal':result[:,10:13]@R.T}

def main():
    folder=OUT/'reflection_diagnostic_01';folder.mkdir(exist_ok=False);app=None
    report={'time':datetime.datetime.now().astimezone().isoformat(),'code_sha256':sha(__file__),'cases':[],
            'scope':'Diagnose only. No model parameters, drawing settings or original outputs changed.'}
    points=[(0.,0.)]+[(r*np.cos(t),r*np.sin(t)) for r in (.4,.8,.95) for t in np.arange(16)*2*np.pi/16]
    try:
        Z,c,app=connect();assert app.IsValidLicenseForAPI;s=app.PrimarySystem
        for label,path in [('actual_input',SOURCE),('coverage_view',OUT/'native_export_03/oap_coverage.zmx')]:
            before=sha(path);s.LoadFile(str(path),False)
            arrays={i:trace(Z,s,i,points) for i in (1,2,3,4,5)}
            incoming=arrays[2]['direction'];outgoing=arrays[3]['direction'];normal=arrays[3]['normal']
            normal=normal/np.linalg.norm(normal,axis=1)[:,None]
            expected=incoming-2*np.sum(incoming*normal,axis=1)[:,None]*normal
            cosine=np.sum(incoming*outgoing,axis=1)
            side_product=np.sum(incoming*normal,axis=1)*np.sum(outgoing*normal,axis=1)
            # Actual successive points, not directions alone: negative values
            # mean tracing to the next sequential surface is backward.
            segments={f'{a}_to_{b}':np.sum((arrays[b]['point']-arrays[a]['point'])*arrays[a]['direction'],axis=1)
                      for a,b in ((1,3),(3,4),(3,5),(4,5))}
            native={f's{i}_{k}':v for i,record in arrays.items() for k,v in record.items()}
            native['expected_reflected_direction']=expected;native['side_product']=side_product
            native.update({f'signed_{k}':v for k,v in segments.items()})
            np.savez_compressed(folder/(label+'.npz'),**native)
            row={'label':label,'input':str(path),'sha256':before,'surface3_material':str(s.LDE.GetSurfaceAt(3).Material),
                 'chief_global':{str(i):{k:arrays[i][k][0].tolist() for k in ('point','direction','normal')} for i in arrays},
                 'deflection_angle_deg_range':np.rad2deg(np.arccos(np.clip(cosine,-1,1)))[[np.argmin(cosine),np.argmax(cosine)]].tolist(),
                 'reflection_law_vector_error_max':float(np.linalg.norm(expected-outgoing,axis=1).max()),
                 'normal_dot_sign_product_range':[float(side_product.min()),float(side_product.max())],
                 'onward_signed_lengths_mm':{k:{'min':float(v.min()),'max':float(v.max()),'chief':float(v[0])} for k,v in segments.items()},
                 'mirror_hit_point_YZ_range_mm':[[float(arrays[3]['point'][:,i].min()),float(arrays[3]['point'][:,i].max())] for i in (1,2)],
                 'mirror_hit_YZ_correlation':float(np.corrcoef(arrays[3]['point'][:,1],arrays[3]['point'][:,2])[0,1]),
                 'source_unchanged':sha(path)==before}
            row['reflection_law_pass']=row['reflection_law_vector_error_max']<1e-10 and side_product.max()<0
            row['forward_3_to_5_pass']=segments['3_to_5'].min()>0
            report['cases'].append(row);print(json.dumps(row,ensure_ascii=True),flush=True)
        report['executed']=True
    except Exception:
        report['executed']=False;report['error']=traceback.format_exc();print(report['error'],flush=True)
    finally:
        if app is not None:app.CloseApplication()
        (folder/'reflection_diagnostic.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    return 0 if report.get('executed') else 1
if __name__=='__main__':raise SystemExit(main())
