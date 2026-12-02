from pathlib import Path
import re
import matplotlib.pyplot as plt

pattern = re.compile(r"CASE=(\d) LAMBDA_NM=([0-9.]+).*FROZEN=([0-9]+).*FROZEN_MEAN_XYZ_MM=([-0-9.]+),([-0-9.]+),([-0-9.]+)")
rows = []
for line in Path("measure_spot_v6_stdout.log").read_text(encoding="utf-8", errors="replace").splitlines():
    match = pattern.search(line)
    if match:
        rows.append(tuple(float(value) for value in match.groups()))
if len(rows) != 15:
    raise RuntimeError(f"Expected 15 finite wavelength groups, got {len(rows)}")
fig, ax = plt.subplots(figsize=(8, 4.8), constrained_layout=True)
for case, color, label in [(1,"#3155a4","m = 75"),(2,"#16845d","m = 68"),(3,"#bd4932","m = 62")]:
    selected = [row for row in rows if row[0] == case]
    ax.plot([row[4] for row in selected], [(row[3]-61.75)*1000 for row in selected], "o-", color=color, label=label)
    for row in selected:
        ax.annotate(f"{row[1]:.1f}", (row[4],(row[3]-61.75)*1000), xytext=(3,4), textcoords="offset points", fontsize=7)
ax.set(xlabel="Global y coordinate at detector (mm)", ylabel="Global x - 61.75 mm (micrometres)", title="Detector centroids: selected orders and wavelengths")
ax.grid(alpha=.25)
ax.legend(title="Echelle order")
fig.text(.5, -.01, "Labels: wavelength in nm. Axes use different scales; geometric rays only.", ha="center", fontsize=8)
fig.savefig("prism_v6_centroids.png", dpi=170, bbox_inches="tight")
