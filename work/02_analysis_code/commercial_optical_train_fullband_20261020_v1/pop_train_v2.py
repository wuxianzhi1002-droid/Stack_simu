"""Retained smoke exporter with separately versioned API enum repair."""
import argparse,sys
from pathlib import Path
import pop_train
from nominal_train_v3 import build
pop_train.build=build
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--alignment',type=Path,required=True)
    p.add_argument('--waves-nm',type=float,nargs='+',default=[200.,400.,600.]);p.add_argument('--grid',type=int,default=512)
    a=p.parse_args();sys.exit(pop_train.main(a.output,a.alignment,a.waves_nm,a.grid))
