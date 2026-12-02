from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
import plotly

HERE = Path(__file__).resolve().parent
SUMMARY = json.loads((HERE / "ray_summary.json").read_text(encoding="utf-8"))
with (HERE / "ray_paths.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

# Group saved native ray-trace positions by ray ID, retaining the stage order.
groups: dict[tuple[str, str], list[dict]] = {}
for row in rows:
    groups.setdefault((row["wavelength_nm"], row["ray_id"]), []).append(row)
for points in groups.values():
    points.sort(key=lambda item: ["准直平行光束起始参考面", "反射式阶梯光栅：Optiland原生衍射表面",
                                  "交叉色散棱镜 N-BK7 入射界面", "交叉色散棱镜出射界面"].index(item["stage"]))

colors = {"523.000": "#1464c0", "526.000": "#e28b12", "529.000": "#c52a3a"}
fig = go.Figure()
for wavelength in colors:
    matching = [(key, pts) for key, pts in groups.items() if key[0] == wavelength]
    for ray_idx, ((wave, ray_id), pts) in enumerate(matching):
        xyz = np.array([[float(p["x_mm"]), float(p["y_mm"]), float(p["z_mm"])] for p in pts])
        custom = [[f"{float(wave):.0f} nm", ray_id, p["stage"], p["valid"]] for p in pts]
        fig.add_trace(go.Scatter3d(
            x=xyz[:,0], y=xyz[:,1], z=xyz[:,2],
            mode="lines+markers", name=f"{float(wavelength):.0f} nm",
            legendgroup=f"{float(wavelength):.0f} nm", showlegend=ray_idx == 0,
            line={"color": colors[wavelength], "width": 5},
            marker={"color": colors[wavelength], "size": 3},
            customdata=custom,
            hovertemplate=("波长 %{customdata[0]}<br>光线 ID %{customdata[1]}"
                           "<br>阶段 %{customdata[2]}<br>X %{x:.4f} mm"
                           "<br>Y %{y:.4f} mm<br>Z %{z:.4f} mm"
                           "<br>有效 %{customdata[3]}<extra></extra>"),
        ))

# Reflective grating finite face, matching the model coordinate frame and 50 x 25 mm aperture.
theta = np.deg2rad(float(SUMMARY["parameters"]["grating_tilt_deg"]))
u = np.array([np.cos(theta), 0.0, -np.sin(theta)])
v = np.array([0.0, 1.0, 0.0])
center = np.zeros(3)
grating = np.array([center + sx*25*u + sy*12.5*v for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]])
fig.add_trace(go.Mesh3d(x=grating[:,0], y=grating[:,1], z=grating[:,2],
                        i=[0,0], j=[1,2], k=[2,3], color="#747b83", opacity=0.24,
                        name="反射阶梯光栅（理想衍射面）", showlegend=True,
                        hovertemplate="反射阶梯光栅<br>50 × 25 mm 有效面<extra></extra>"))

# Display-only polygon around the native entrance/exit interfaces; ray refraction itself
# comes from Optiland's native sequential refracting surfaces.
front_center = np.array(SUMMARY["parameters"]["prism_entrance_center_mm"], dtype=float)
back_center = np.array(SUMMARY["parameters"]["prism_exit_center_mm"], dtype=float)
rx = np.deg2rad(float(SUMMARY["parameters"]["prism_wedge_deg"]))
def prism_face(c, rotation_x):
    ex = np.array([1.0,0.0,0.0])
    ey = np.array([0.0,np.cos(rotation_x),np.sin(rotation_x)])
    return np.array([c + sx*3*ex + sy*3*ey for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]])
front = prism_face(front_center, 0.0)
back = prism_face(back_center, rx)
vertices = np.vstack([front,back])
faces = [(0,1,2),(0,2,3),(4,6,5),(4,7,6)]
for i in range(4):
    j=(i+1)%4
    faces.extend([(i,j,4+j),(i,4+j,4+i)])
fig.add_trace(go.Mesh3d(x=vertices[:,0], y=vertices[:,1], z=vertices[:,2],
                        i=[a for a,b,c in faces],j=[b for a,b,c in faces],k=[c for a,b,c in faces],
                        color="#55a8a1", opacity=0.18,
                        name="N-BK7 棱镜（外形示意）", showlegend=True,
                        hovertemplate="N-BK7 交叉色散棱镜<br>Optiland 用两界面建模；体块仅供显示<extra></extra>"))

# Add a dropdown that filters ray bundles; keep the grating and prism visible in each view.
trace_count = sum(1 for tr in fig.data if tr.type == "scatter3d")
base_visibility = [True] * len(fig.data)
buttons = []
buttons.append(dict(label="全部波长", method="update", args=[{"visible": base_visibility}, {"title": "Optiland 光路传播｜全部波长"}]))
for wavelength in colors:
    visible = [False] * trace_count + [True, True]
    for idx,tr in enumerate(fig.data[:trace_count]):
        visible[idx] = tr.legendgroup == f"{float(wavelength):.0f} nm"
    buttons.append(dict(label=f"{float(wavelength):.0f} nm", method="update",
                        args=[{"visible": visible}, {"title": f"Optiland 光路传播｜{float(wavelength):.0f} nm"}]))

fig.update_layout(
    title="Optiland 光路传播｜全部波长",
    scene=dict(xaxis_title="X (mm)",yaxis_title="Y (mm)",zaxis_title="Z (mm)",
               aspectmode="data", camera=dict(eye=dict(x=1.45,y=-1.65,z=1.15))),
    legend=dict(title="波长 / 元件",groupclick="togglegroup"),
    margin=dict(l=0,r=0,t=70,b=0),
    updatemenus=[dict(type="dropdown",direction="down",x=0.02,y=0.98,
                      buttons=buttons,showactive=True)],
    annotations=[dict(text="交互：拖动旋转 · 滚轮缩放 · 悬停查看射线阶段与坐标。\n"
                           "光线来自已保存的 Optiland 追迹数据；未显示后续成像元件或探测器。"
                           "棱镜体块仅为外形示意，实际折射由原生两界面模型计算。",
                      x=0.01,y=0.01,xref="paper",yref="paper",showarrow=False,
                      align="left",bgcolor="rgba(255,255,255,0.85)",bordercolor="#bbbbbb",
                      borderwidth=1,font=dict(size=12))]
)
output = HERE / "optiland_beam_grating_prism_interactive.html"
fig.write_html(output, include_plotlyjs=True, full_html=True, auto_open=False,
               config={"responsive": True, "displaylogo": False, "scrollZoom": True})
print(f"HTML_WRITTEN={output}")
print(f"PLOTLY_VERSION={plotly.__version__}")
print(f"TRACE_GROUPS={len(groups)} RAY_TRACES={trace_count} TOTAL_TRACES={len(fig.data)}")
