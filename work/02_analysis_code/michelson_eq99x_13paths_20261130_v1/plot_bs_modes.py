from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/corrected_v2';axiss=np.arange(1024)*.003125-1.6;sel=abs(axiss)<.8;x=axiss[sel];fig,axs=plt.subplots(2,3,figsize=(11,7));
for j,mid in enumerate(['0_0','2_2','4_4']):
 f=np.load(O/f'mode400_{mid}_0.npz')['field_bs'];f=np.roll(f[:,:,::-1],1,axis=-1);f[0]*=-1;f=f[:,sel,:][:,:,sel];I=np.sum(abs(f)**2,axis=0);z=f[0];phase=np.angle(z);phase[I<I.max()*1e-3]=np.nan;im=axs[0,j].imshow(I,origin='lower',extent=[x[0],x[-1],x[0],x[-1]]);axs[0,j].set_title(f'GH5 {mid}: intensity');fig.colorbar(im,ax=axs[0,j],fraction=.046);im=axs[1,j].imshow(phase,origin='lower',extent=[x[0],x[-1],x[0],x[-1]],cmap='twilight',vmin=-np.pi,vmax=np.pi);axs[1,j].set_title('Ex phase (rad)');fig.colorbar(im,ax=axs[1,j],fraction=.046)
for a in axs.flat:a.set_xlabel('BS input x (mm)');a.set_ylabel('BS input y (mm)')
fig.suptitle('400 nm saved OAP field, one stop and 30 mm propagation; x input polarization');fig.tight_layout();fig.savefig(O/'bs_mode_profiles_400.png',dpi=150)
