# 独立最差级次波长加密

使用已验证的解析重建方程，在同一处方下核查最差44/45级的波长采样；与Optiland原生新增输出严格区分。复现从仓库根目录使用项目Python环境执行代码块，需要同目录已绑定哈希的INDEPENDENT_PROFILE_REVIEW_v1.md。无随机数。

```python
from pathlib import Path
import re,json,csv,hashlib
import numpy as np
from scipy.spatial import ConvexHull
root=Path('wiki/01_Projects/Optiland_Paper_Camera_20261106');source=root/'INDEPENDENT_PROFILE_REVIEW_v1.md'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='3b645998ba8223c574588e509ed8284f654b6e947729f7bc5b706249ff62a3b3'
previous=re.search(r'```python\n(.*?)\n```',source.read_text(encoding='utf-8'),re.S).group(1)
definitions=previous.split("raw=folder/")[0].replace('44*lam','current_order*lam')
scope={};exec(compile(definitions,str(source),'exec'),scope);trace=scope['independently_trace']
intervals={int(r['order']):[float(r['lambda_min_nm']),float(r['lambda_max_nm'])] for r in csv.DictReader((scope['paper']/'results_v3/order_intervals_v3.csv').open(encoding='utf-8-sig'))}
fields=np.array([[0,0],[-.01,-.015],[-.01,.015],[.01,-.015],[.01,.015]])
n=145;nmid=48;nedge=96
pupil=np.vstack([[[0.,0.]],[[6.25*np.cos(2*np.pi*k/nmid),6.25*np.sin(2*np.pi*k/nmid)] for k in range(nmid)],[[12.5*np.cos(2*np.pi*k/nedge),12.5*np.sin(2*np.pi*k/nedge)] for k in range(nedge)]])
def polygon(p):return p[ConvexHull(p).vertices]
def polys(nodes,pixel):
 result=[];off=np.array([[-1,-1],[-1,1],[1,-1],[1,1]])*.0135/2
 for a,b in zip(nodes[:-1],nodes[1:]):
  p=polygon(np.vstack([a,b]));result.append(polygon((p[:,None,:]+off[None,:,:]).reshape(-1,2)) if pixel else p)
 return result
def support(pp,x):
 a=np.vstack(pp);b=np.vstack([np.roll(q,-1,axis=0) for q in pp]);dx=b[:,0]-a[:,0];t=np.divide(x[:,None]-a[None,:,0],dx[None,:],out=np.full((len(x),len(dx)),np.nan),where=np.abs(dx[None,:])>1e-14)
 mask=(t>=-1e-10)&(t<=1+1e-10);y=a[None,:,1]+t*(b-a)[None,:,1];lo=np.min(np.where(mask,y,np.inf),axis=1);hi=np.max(np.where(mask,y,-np.inf),axis=1)
 for aa,bb,dd in zip(a,b,dx):
  if abs(dd)<1e-14:
   at=np.abs(x-aa[0])<1e-10;lo[at]=np.minimum(lo[at],min(aa[1],bb[1]));hi[at]=np.maximum(hi[at],max(aa[1],bb[1]))
 return lo,hi
def gap(a,b,pixel):
 A=polys(a,pixel);B=polys(b,pixel);lo=max(np.vstack(A)[:,0].min(),np.vstack(B)[:,0].min());hi=min(np.vstack(A)[:,0].max(),np.vstack(B)[:,0].max());x=np.unique(np.r_[np.linspace(lo,hi,4001),np.vstack(A)[:,0],np.vstack(B)[:,0]]);x=x[(x>=lo)&(x<=hi)];la,ha=support(A,x);lb,hb=support(B,x);valid=np.isfinite(la)&np.isfinite(lb);gg=np.maximum(la,lb)-np.minimum(ha,hb);ii=np.where(valid)[0][np.argmin(gg[valid])];return {'gap_mm':float(gg[ii]),'worst_main_mm':float(x[ii]),'evaluated_columns':int(valid.sum())}
results=[]
for nl in [17,33,65]:
 nodes={}
 for m in [44,45]:
  scope['current_order']=m;nodes[m]=[trace(float(lam),fields,pupil) for lam in np.linspace(*intervals[m],nl)]
 results.append({'orders':[44,45],'lambda_nodes_per_order':nl,'pupil_points':145,'slit_fields':5,'independent_analytic_refinement_not_new_native_trace':True,'geometric':gap(nodes[44],nodes[45],False),'pixel_square_expanded':gap(nodes[44],nodes[45],True)})
reference=json.loads((scope['folder']/'camera_local_sweep_final.json').read_text(encoding='utf-8'))['pupil_convergence'][-1]
assert abs(results[0]['geometric']['gap_mm']-reference['finite_slit_gap_mm'])<2e-9
assert abs(results[0]['pixel_square_expanded']['gap_mm']-reference['pixel_square_expanded_gap_mm'])<2e-9
report={'status':'INDEPENDENT_WORST_PAIR_WAVELENGTH_REFINEMENT_PASS','results':results,'scope':'The analytic reconstruction was first verified against native baseline and dense profiles. These 33/65 wavelength results are independent analytic checks of the same frozen optical prescription, not additional native Optiland output or continuous interval proof.'}
print(json.dumps(report,indent=2))

```

## 实际执行输出

```json
{
  "status": "INDEPENDENT_WORST_PAIR_WAVELENGTH_REFINEMENT_PASS",
  "results": [
    {
      "orders": [
        44,
        45
      ],
      "lambda_nodes_per_order": 17,
      "pupil_points": 145,
      "slit_fields": 5,
      "independent_analytic_refinement_not_new_native_trace": true,
      "geometric": {
        "gap_mm": 0.03193984562258656,
        "worst_main_mm": 5.1685291967334415,
        "evaluated_columns": 6315
      },
      "pixel_square_expanded": {
        "gap_mm": 0.018272694450073956,
        "worst_main_mm": 5.175279196733442,
        "evaluated_columns": 6374
      }
    },
    {
      "orders": [
        44,
        45
      ],
      "lambda_nodes_per_order": 33,
      "pupil_points": 145,
      "slit_fields": 5,
      "independent_analytic_refinement_not_new_native_trace": true,
      "geometric": {
        "gap_mm": 0.03205550896999476,
        "worst_main_mm": 5.1685291967334415,
        "evaluated_columns": 8666
      },
      "pixel_square_expanded": {
        "gap_mm": 0.01837472821916819,
        "worst_main_mm": 5.175279196733442,
        "evaluated_columns": 8785
      }
    },
    {
      "orders": [
        44,
        45
      ],
      "lambda_nodes_per_order": 65,
      "pupil_points": 145,
      "slit_fields": 5,
      "independent_analytic_refinement_not_new_native_trace": true,
      "geometric": {
        "gap_mm": 0.03208974194122227,
        "worst_main_mm": 5.283092916469781,
        "evaluated_columns": 13365
      },
      "pixel_square_expanded": {
        "gap_mm": 0.018404927233461876,
        "worst_main_mm": 5.276342916469781,
        "evaluated_columns": 13605
      }
    }
  ],
  "scope": "The analytic reconstruction was first verified against native baseline and dense profiles. These 33/65 wavelength results are independent analytic checks of the same frozen optical prescription, not additional native Optiland output or continuous interval proof."
}
```
