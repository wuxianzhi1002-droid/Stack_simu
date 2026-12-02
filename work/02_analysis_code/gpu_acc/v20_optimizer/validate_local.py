"""Pure-math and pool provenance gates for V20."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from v19_optimizer.marginalized import stable_weighted_logsumexp
from .runner import EXPECTED_POOL_HASH,load_pool

def main():
    p=argparse.ArgumentParser();p.add_argument("--pool",type=Path,required=True);p.add_argument("--npz",type=Path,required=True);a=p.parse_args()
    with np.load(a.npz,allow_pickle=False) as d:axis=np.asarray(d["reported_wavelengths_nm"],dtype=np.float64)
    curves,weights,audit=load_pool(a.pool,axis)
    values=np.asarray([1000.0,1001.0,1002.0]);nll=-stable_weighted_logsumexp(-values,weights[:3]/weights[:3].sum())
    expected=1000.0-np.log((1+np.exp(-1)+np.exp(-2))/3)
    if not np.isclose(nll,expected,rtol=0,atol=2e-13):raise RuntimeError("stable marginal NLL gate failed")
    means=np.mean(curves,axis=1);x=(axis-axis.mean())/np.ptp(axis);slopes=np.asarray([np.dot(q,x)/np.dot(x,x) for q in curves])
    if np.max(np.abs(means))>1e-12 or np.max(np.abs(slopes))>1e-10:raise RuntimeError("constant/linear removal gate failed")
    print(json.dumps({"overall":"PASS","pool_count":len(curves),"pool_hash":audit["bundle_sha256"],"weights_sum":float(weights.sum()),
        "peak_min_nm":float(np.max(np.abs(curves),axis=1).min()),"peak_max_nm":float(np.max(np.abs(curves),axis=1).max()),
        "max_abs_mean_nm":float(np.max(np.abs(means))),"max_abs_linear_projection":float(np.max(np.abs(slopes))),"stable_logsumexp":"PASS"},indent=2))
if __name__=="__main__":main()
