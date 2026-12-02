"""Explicit nominal RF-material variant; original CPU source never mutated.

Clone only constructor globals to inject the catalog RF index. Film TMM,
propagation, boundary admittances, paths and receiver retain their equations.
This is a NEW material model, not legacy numerical identity.
"""
import types
import numpy as np
from nominal_train_v2 import index

def cavity_class(formal):
    original=formal.__init__
    legacy=original.__globals__['indices']
    def new_indices(w):
        a=legacy(w).copy();a[0]=index(np.asarray(w));return a
    constructor=types.FunctionType(original.__code__,{**original.__globals__,'indices':new_indices},
                 original.__name__,original.__defaults__,original.__closure__)
    constructor.__kwdefaults__=original.__kwdefaults__
    return type('NominalCorningC79Cavity',(formal,),{'__init__':constructor})
