"""Distribution-agnostic marginalized nuisance interface for V19."""
from __future__ import annotations
from typing import Callable
import numpy as np

def stable_weighted_logsumexp(log_values,weights=None):
    values=np.asarray(log_values,dtype=np.float64)
    if values.ndim!=1 or values.size==0 or np.any(~np.isfinite(values)):
        raise ValueError("finite non-empty one-dimensional log values required")
    if weights is None:
        logw=np.full(values.size,-np.log(values.size),dtype=np.float64)
    else:
        w=np.asarray(weights,dtype=np.float64)
        if w.shape!=values.shape or np.any(~np.isfinite(w)) or np.any(w<0) or not np.any(w>0):
            raise ValueError("weights must be finite, nonnegative and contain a positive value")
        w=w/np.sum(w)
        logw=np.full_like(w,-np.inf)
        positive=w>0
        logw[positive]=np.log(w[positive])
    terms=values+logw
    anchor=float(np.max(terms))
    return anchor+float(np.log(np.sum(np.exp(terms-anchor))))

def marginalized_nuisance_log_likelihood(
    full_parameters,
    nuisance_samples,
    predictor:Callable,
    conditional_log_likelihood:Callable,
    weights=None,
):
    """Return log sum_m w_m p(y|p,a_m) without inventing a sample distribution.

    nuisance_samples are externally supplied a0/a1/a2 rows.  predictor receives
    repeated full parameters and those rows, and conditional_log_likelihood
    returns one log likelihood per row.  With weights=None this computes the
    arithmetic sample average; it does not generate or assume samples.
    """
    samples=np.asarray(nuisance_samples,dtype=np.float64)
    if samples.ndim!=2 or samples.shape[1]!=3 or len(samples)==0 or np.any(~np.isfinite(samples)):
        raise ValueError("nuisance_samples must have shape (M,3)")
    p=np.asarray(full_parameters,dtype=np.float64)
    if p.shape!=(6,) or np.any(~np.isfinite(p)): raise ValueError("six finite full parameters required")
    predictions=np.asarray(predictor(np.repeat(p[None,:],len(samples),axis=0),samples),dtype=np.float64)
    logs=np.asarray(conditional_log_likelihood(predictions),dtype=np.float64)
    if logs.shape!=(len(samples),): raise ValueError("conditional log likelihood must return shape (M,)")
    return stable_weighted_logsumexp(logs,weights)
