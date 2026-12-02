"""Plot the newly rendered uniform-source CCD, calibrated spectrum and diagnostics."""
import csv,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
OUT=Path(__file__).resolve().parent;S0=1.2018309886183793e-12;N=2048;PITCH=.0135

def readcsv(name):
 with (OUT/name).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def main():
 frame=np.load(OUT/"science_ccd_uniform_step0025.npz");img=frame["pixel_power_W"];h=img[img>0];vmax=float(np.percentile(h,99.9));extent=[-N*PITCH/2,N*PITCH/2,-N*PITCH/2,N*PITCH/2]
 fig,ax=plt.subplots(1,2,figsize=(13,5.4),constrained_layout=True);im=ax[0].imshow(img,origin="lower",cmap="magma",vmin=0,vmax=vmax,extent=extent);ax[0].set_title("Linear power per CCD pixel");ax[1].imshow(np.ma.masked_less_equal(img,0),origin="lower",cmap="magma",norm=LogNorm(vmin=max(float(h.min()),1e-24),vmax=float(h.max())),extent=extent);ax[1].set_title("Log power per CCD pixel")
 for a in ax:a.set_xlabel("Detector main axis u (mm)");a.set_ylabel("Detector cross axis v (mm)")
 fig.colorbar(im,ax=ax[0],label="Expected optical power (W/pixel)");fig.colorbar(ax[1].images[0],ax=ax[1],label="Expected optical power (W/pixel)");fig.suptitle("Uniform input: synthetic, noiseless expected CCD; fine science grid 0.0025 nm\nCached geometric Optiland kernels; not camera data, not a resolution test");fig.savefig(OUT/"science_ccd_uniform_step0025.png",dpi=170);plt.close(fig)
 rows=readcsv("recovered_uniform_step0025.csv");x=np.array([float(r["lambda_nm"]) for r in rows]);y=np.array([float(r["power_W_per_nm"]) for r in rows]);rel=(y/S0-1)*100
 fig,ax=plt.subplots(2,1,figsize=(13,7),sharex=True,gridspec_kw={"height_ratios":[2,1]},constrained_layout=True);ax[0].plot(x,y,color="#155e9a",lw=.55,label="Recovered from 0.0025 nm science CCD");ax[0].axhline(S0,color="#c2410c",lw=1.2,ls="--",label="Known uniform input S0");ax[0].set_ylabel("Input-equivalent spectral density (W/nm)");ax[0].legend(loc="upper right");ax[1].plot(x,rel,color="#7c3aed",lw=.55);ax[1].axhline(0,color="black",lw=.8);ax[1].axhline(2,color="gray",lw=.7,ls=":");ax[1].axhline(-2,color="gray",lw=.7,ls=":");ax[1].set_ylabel("Relative residual (%)");ax[1].set_xlabel("Wavelength (nm)");ax[1].set_xlim(200,600);ax[1].grid(alpha=.2);fig.suptitle("200–600 nm constant-power-density recovery; residuals shown unsmoothed\nScience grid 0.0025 nm vs frozen flat grid 0.005 nm; residual spikes retained (grid/remapping differences)");fig.savefig(OUT/"uniform_recovered_fullband.png",dpi=170);plt.close(fig)
 fig,ax=plt.subplots(2,1,figsize=(13,7),sharex=True,constrained_layout=True);raw=np.array([float(r["science_electrons"]) for r in rows]);flate=np.array([float(r["flat_electrons"]) for r in rows]);response=np.array([float(r["response_e_per_J"]) for r in rows]);ax[0].plot(x,raw,color="#0f766e",lw=.6,label="Uniform science: raw electrons / 0.01 nm bin");ax[0].plot(x,flate*(S0/1e-12),color="#ea580c",lw=.6,label="Saved 0.005 nm flat × S0/Sflat (display reference only)");ax[0].set_ylabel("Expected electrons / 0.01 nm bin");ax[0].legend();ax[0].grid(alpha=.2);ax[1].plot(x,response,color="#4338ca",lw=.65);ax[1].set_ylabel("Flat response (e/J)");ax[1].set_xlabel("Wavelength (nm)");ax[1].set_xlim(200,600);ax[1].grid(alpha=.2);fig.suptitle("Raw detector counts vary with photon energy and synthetic throughput\nScaled flat shown only as a comparison curve; not used as science image");fig.savefig(OUT/"uniform_raw_electrons_and_flat.png",dpi=170);plt.close(fig)
 joins=readcsv("uniform_fsr_edge_metrics.csv");worst=max(joins,key=lambda r:float(r["max_abs_relative_error"]));selected=[]
 for r in joins:
  lam=float(r["join_nm"])
  if any(abs(lam-target)<.01 for target in [200.5881774159183,325.1771074879172,588.2417337702772]):selected.append(r)
 if not selected:selected=[worst]
 if all(abs(float(r["join_nm"])-float(worst["join_nm"]))>.01 for r in selected):selected.append(worst)
 fig,axs=plt.subplots(len(selected),1,figsize=(10,3.2*len(selected)),squeeze=False,constrained_layout=True)
 for a,r in zip(axs[:,0],selected):
  lam=float(r["join_nm"]);q=np.abs(x-lam)<=.1;a.plot(x[q],(y[q]/S0-1)*100,marker=".",ms=3,lw=.6);a.axvline(lam,color="#b91c1c",ls="--",lw=.9);a.axhline(0,color="black",lw=.7);a.set_title(f"FSR join {r['orders']} at {lam:.6f} nm; +/- 0.1 nm window");a.set_ylabel("Relative residual (%)");a.grid(alpha=.2)
 axs[-1,0].set_xlabel("Wavelength (nm)");fig.suptitle("Uniform-source behavior around order joins; no line-resolution inference");fig.savefig(OUT/"uniform_fsr_joins.png",dpi=170);plt.close(fig)
 print(json.dumps({"status":"FIGURES_WRITTEN","figures":["science_ccd_uniform_step0025.png","uniform_recovered_fullband.png","uniform_raw_electrons_and_flat.png","uniform_fsr_joins.png"],"worst_join_nm":float(worst["join_nm"]),"worst_join_orders":worst["orders"]},indent=2))
if __name__=="__main__":main()
