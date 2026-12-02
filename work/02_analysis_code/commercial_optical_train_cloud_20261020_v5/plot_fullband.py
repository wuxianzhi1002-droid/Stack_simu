"""Plot verified saved arrays only; no optical simulation or parameter fitting."""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from collect_nodes import OUT,sha,save
if __name__=='__main__':
    run='fullband_20261020_2158_utf8'
    check=json.loads((OUT/(run+'_readback.json')).read_text());assert check['array_readback_pass']
    stage=OUT/(run+'_collection')/'output'/('fullband_job_'+run)
    source=stage/'fullband_GH5.npz'
    with np.load(source,allow_pickle=False) as d:w=d['wavelength_nm'].copy();r=d['roi_spectra'].copy()
    target=OUT/'fullband_figure_01';target.mkdir(exist_ok=False)
    fig,axes=plt.subplots(2,1,figsize=(10,6),constrained_layout=True)
    names=('Center','X-','X+','Y-','Y+')
    for axis,mask in zip(axes,(np.ones(len(w),dtype=bool),(w>=399)&(w<=401))):
        for i,name in enumerate(names):axis.plot(w[mask],r[i,mask],label=name,lw=.75)
        axis.set_xlabel('Wavelength (nm)');axis.set_ylabel('Sample / reference');axis.grid(alpha=.2)
    axes[0].set_title('200-600 nm, 5 ROI, 20,001 points per ROI (GH5 engineering reference)',fontsize=11)
    axes[0].legend(ncol=5,fontsize=8)
    axes[1].set_title('Local detail; source-mode convergence NOT passed',fontsize=10)
    image=target/'fullband_GH5_engineering_reference.png'
    fig.savefig(image,dpi=180);plt.close(fig)
    save(target/'plot_manifest.json',{'input_sha256':sha(source),'image_sha256':sha(image),
         'saved_array_postprocessing_only':True,'finite_source_convergence_pass':False,'actual_apparatus_qualified':False})
    print(str(image),flush=True)
