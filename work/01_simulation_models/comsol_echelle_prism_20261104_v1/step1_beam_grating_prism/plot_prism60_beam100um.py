from pathlib import Path
import csv
import numpy as np
import matplotlib.pyplot as plt
with Path("prism60_beam100um_plane_rays.csv").open(encoding="utf-8",newline="") as f:
 data=list(csv.DictReader(f))
for row in data:
 for key in row: row[key]=float(row[key])
colors={67:"#ce4b3a",68:"#22865d",69:"#3159ac"}
fig,axes=plt.subplots(1,2,figsize=(12,5),constrained_layout=True)
for order in (67,68,69):
 rows=[r for r in data if r["order"]==order]
 axes[0].scatter([r["main_mm"] for r in rows],[r["cross_mm"] for r in rows],s=8,alpha=.28,color=colors[order],label=f"m={order}")
 chief=sorted([r for r in rows if abs(r["source_x_mm"])<1e-7 and abs(r["source_y_mm"])<1e-7],key=lambda r:r["main_mm"])
 axes[1].plot([r["main_mm"] for r in chief],[r["cross_mm"]*1000 for r in chief],"o-",color=colors[order],label=f"m={order}")
 for r in chief: axes[1].annotate(f"{r['wavelength_nm']:.2f}",(r["main_mm"],r["cross_mm"]*1000),xytext=(3,5),textcoords="offset points",fontsize=7)
axes[0].set(title="All rays: common virtual plane",xlabel="Main dispersion (mm)",ylabel="Cross direction (mm)")
axes[0].set_aspect("equal",adjustable="box")
axes[1].set(title="Chief rays: expanded vertical scale",xlabel="Main dispersion (mm)",ylabel="Cross direction (µm)")
for ax in axes: ax.grid(alpha=.25);ax.legend()
fig.suptitle("Three adjacent orders after the prism — no imaging lens or detector")
fig.text(.5,-.035,"Labels: wavelength in nm. Line segments connect sampled wavelengths; vertical scales differ between panels.",ha="center",fontsize=8)
fig.savefig("prism60_beam100um_virtual_plane.png",dpi=180,bbox_inches="tight")
