from __future__ import annotations

import csv
import json
import warnings
import importlib.metadata
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import numpy as np
import optiland
import plotly
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from optiland import optic
from optiland.rays import RealRays
from optiland.physical_apertures import RectangularAperture

OUT = Path(__file__).resolve().parent
# Baseline values inherited from the saved COMSOL/Optiland prototype.
BEAM_DIAMETER_MM = 1.5
GRATING_PERIOD_UM = 20.0              # d = 20 um = 50 grooves/mm
INCIDENCE_ANGLE_DEG = 64.93          # magnitude: theta_B 63.43 + offset 1.50 deg
GRATING_TILT_DEG = -INCIDENCE_ANGLE_DEG  # Optiland local-frame sign for +z incident beam
GROOVE_ORIENTATION_DEG = 90.0        # put primary dispersion in the global X-Z plane
DEMO_ORDER = 68                       # fixed order for the Optiland native trace only
DEMO_WAVELENGTHS_NM = np.array([523.0, 526.0, 529.0])
GRID_WAVELENGTHS_NM = np.arange(200.0, 601.0, 1.0)


def make_optic() -> optic.Optic:
    system = optic.Optic(name="Step 1: collimated beam to reflective echelle")
    system.surfaces.add(index=0, surface_type="standard", z=-20.0,
                        comment="准直平行光束起始参考面")
    system.surfaces.add(
        index=1, surface_type="grating", z=0.0,
        ry=np.deg2rad(GRATING_TILT_DEG),
        grating_order=DEMO_ORDER,
        grating_period=GRATING_PERIOD_UM,
        groove_orientation_angle=np.deg2rad(GROOVE_ORIENTATION_DEG),
        material="mirror",
        aperture=RectangularAperture(-25.0,25.0,-12.5,12.5),
        comment="反射式阶梯光栅：Optiland 原生理想衍射面",
    )
    # This is a zero-power air reference surface, not a detector or optical element.
    system.surfaces.add(index=2, surface_type="standard", z=30.0, material="air",
                        comment="光栅出射参考面（非探测器）")
    return system


def make_rays() -> RealRays:
    radius = BEAM_DIAMETER_MM / 2
    theta = np.arange(6) * 2 * np.pi / 6
    pupil = np.vstack(([0.0,0.0],np.column_stack([radius*np.cos(theta),radius*np.sin(theta)])))
    x = np.tile(pupil[:,0], len(DEMO_WAVELENGTHS_NM))
    y = np.tile(pupil[:,1], len(DEMO_WAVELENGTHS_NM))
    wavelength_um = np.repeat(DEMO_WAVELENGTHS_NM / 1000.0, pupil.shape[0])
    n = x.size
    return RealRays(x=x,y=y,z=np.full(n,-20.0),L=np.zeros(n),M=np.zeros(n),N=np.ones(n),
                    intensity=np.ones(n),wavelength=wavelength_um)


def record_trace(system: optic.Optic, rays: RealRays) -> list[dict]:
    records=[]
    for index,surface in enumerate(system.surfaces):
        surface.trace(rays)
        records.append({
            "surface_index":index,"stage":surface.comment,
            "x_mm":np.asarray(rays.x,dtype=float).tolist(),
            "y_mm":np.asarray(rays.y,dtype=float).tolist(),
            "z_mm":np.asarray(rays.z,dtype=float).tolist(),
            "L":np.asarray(rays.L,dtype=float).tolist(),
            "M":np.asarray(rays.M,dtype=float).tolist(),
            "N":np.asarray(rays.N,dtype=float).tolist(),
            "intensity":np.asarray(rays.i,dtype=float).tolist(),
        })
    return records


def build_order_grid() -> tuple[np.ndarray,np.ndarray,np.ndarray,np.ndarray]:
    """Analytical in-plane reflection grating equation, angles in degrees."""
    lam_um=GRID_WAVELENGTHS_NM/1000.0
    sin_alpha=np.sin(np.deg2rad(INCIDENCE_ANGLE_DEG))
    m_max=int(np.floor(GRATING_PERIOD_UM*(1.0+sin_alpha)/lam_um.min()))
    orders=np.arange(1,m_max+1,dtype=int)
    sin_beta=orders[:,None]*lam_um[None,:]/GRATING_PERIOD_UM-sin_alpha
    propagating=np.abs(sin_beta)<=1.0
    beta_deg=np.full(sin_beta.shape,np.nan)
    beta_deg[propagating]=np.rad2deg(np.arcsin(sin_beta[propagating]))
    littrow_order=2.0*GRATING_PERIOD_UM*sin_alpha/lam_um
    return orders,sin_beta,propagating,beta_deg


def main() -> None:
    warnings.filterwarnings("ignore",category=RuntimeWarning)
    system=make_optic()
    rays=make_rays()
    records=record_trace(system,rays)
    wavelengths_nm=np.asarray(rays.w,dtype=float)*1000.0
    valid=(np.asarray(rays.i,dtype=float)>0)
    for rec in records:
        xyz=np.stack([rec["x_mm"],rec["y_mm"],rec["z_mm"]],axis=1)
        if not np.all(np.isfinite(xyz)):
            raise RuntimeError("Non-finite ray positions")
    if not np.all(valid):
        raise RuntimeError("One or more rays were clipped or invalid")

    orders,sin_beta,propagating,beta_deg=build_order_grid()
    alpha=np.deg2rad(INCIDENCE_ANGLE_DEG)
    wavelengths_um=GRID_WAVELENGTHS_NM/1000.0
    littrow=2*GRATING_PERIOD_UM*np.sin(alpha)/wavelengths_um
    with (OUT/"order_wavelength_grid.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["wavelength_nm","order_m","sin_beta_argument","beta_deg","propagating","littrow_order_continuous"])
        for i,m in enumerate(orders):
            for j,lam in enumerate(GRID_WAVELENGTHS_NM):
                arg=float(sin_beta[i,j])
                writer.writerow([f"{lam:.1f}",int(m),f"{arg:.10f}",
                                 f"{beta_deg[i,j]:.8f}" if propagating[i,j] else "",
                                 int(propagating[i,j]),f"{littrow[j]:.8f}"])

    path_rows=[]
    for ray_id in range(len(wavelengths_nm)):
        for rec in records:
            path_rows.append({
                "ray_id":ray_id,"wavelength_nm":float(wavelengths_nm[ray_id]),"stage":rec["stage"],
                "x_mm":rec["x_mm"][ray_id],"y_mm":rec["y_mm"][ray_id],"z_mm":rec["z_mm"][ray_id],
                "L":rec["L"][ray_id],"M":rec["M"][ray_id],"N":rec["N"][ray_id],
                "valid":bool(valid[ray_id]),
            })
    with (OUT/"echelle_only_ray_paths.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=path_rows[0].keys());writer.writeheader();writer.writerows(path_rows)

    native_model=system.to_dict()
    (OUT/"optiland_echelle_only_model.json").write_text(json.dumps(native_model,indent=2,ensure_ascii=False),encoding="utf-8")
    grid_result={
        "equation":"d (sin(alpha) + sin(beta)) = m lambda",
        "parameters":{"period_um":GRATING_PERIOD_UM,"incidence_angle_deg":INCIDENCE_ANGLE_DEG,
                      "wavelength_range_nm":[200.0,600.0],"wavelength_step_nm":1.0,
                      "order_set_positive_integer":[int(orders.min()),int(orders.max())]},
        "propagating_order_range_by_endpoint_nm":{
            str(lam):[int(orders[np.where(propagating[:,int((lam-GRID_WAVELENGTHS_NM[0])/(GRID_WAVELENGTHS_NM[1]-GRID_WAVELENGTHS_NM[0]))])[0][0]]),
                      int(orders[np.where(propagating[:,int((lam-GRID_WAVELENGTHS_NM[0])/(GRID_WAVELENGTHS_NM[1]-GRID_WAVELENGTHS_NM[0]))])[0][-1]])]
            for lam in [200.0,600.0]},
        "littrow_order_continuous_at_endpoint_nm":{
            str(lam):float(2*GRATING_PERIOD_UM*np.sin(alpha)/(lam/1000.0)) for lam in [200.0,600.0]},
        "grid_rows":int(len(orders)*len(GRID_WAVELENGTHS_NM)),
        "propagating_cells":int(np.sum(propagating)),
        "model_boundary":"Grid is analytical grating-equation output; Optiland native trace below uses only fixed order m=68 and 523/526/529 nm.",
    }
    (OUT/"order_grid_summary.json").write_text(json.dumps(grid_result,indent=2,ensure_ascii=False),encoding="utf-8")
    plot_interactive(records,wavelengths_nm,orders,beta_deg,propagating)

    # Native trace path-order and finite-output checks.
    z_grating=np.asarray(records[1]["z_mm"])
    z_reference=np.asarray(records[2]["z_mm"])
    checks={
        "native_model_has_only_source_grating_and_reference_plane":len(native_model["surface_group"]["surfaces"])==3,
        "no_prism_lens_or_detector_in_model":all(not any(k in str(s.get("comment"," ")).lower() for k in ["prism","lens","棱镜","透镜"]) for s in native_model["surface_group"]["surfaces"]) and len(native_model["surface_group"]["surfaces"])==3,
        "all_21_native_rays_reach_output_reference_plane":bool(np.sum(valid)==21),
        "all_directions_finite":bool(np.all(np.isfinite(np.stack([rays.L,rays.M,rays.N],axis=1)))),
        "outgoing_ray_path_advances_to_reference_plane":bool(np.all(z_reference>z_grating)),
        "order_grid_has_propagating_solutions_at_both_band_edges":bool(np.any(propagating[:,0]) and np.any(propagating[:,-1])),
    }
    if not all(checks.values()):raise RuntimeError(f"Step 1 validation failed: {checks}")
    report={
        "software":{"distribution_version":importlib.metadata.version("optiland"),"module_version":optiland.__version__},
        "scope":"Step 1 only: collimated beam -> reflective echelle grating -> reference plane; no prism/lens/detector",
        "native_model_parameters":{"beam_diameter_mm":BEAM_DIAMETER_MM,"demo_wavelengths_nm":DEMO_WAVELENGTHS_NM.tolist(),
                                    "period_um":GRATING_PERIOD_UM,"lines_per_mm":1000/GRATING_PERIOD_UM,
                                    "alpha_magnitude_deg":INCIDENCE_ANGLE_DEG,"grating_tilt_deg":GRATING_TILT_DEG,
                                    "groove_orientation_deg":GROOVE_ORIENTATION_DEG,"fixed_demo_order":DEMO_ORDER,
                                    "reference_plane_z_mm":30.0},
        "native_ray_count":int(len(wavelengths_nm)),"checks":checks,"order_grid":grid_result,
        "mean_diffracted_direction_by_wavelength":{
            f"{lam:.0f}nm":np.mean(np.stack([records[1]["L"],records[1]["M"],records[1]["N"]],axis=1)[np.isclose(wavelengths_nm,lam)],axis=0).tolist()
            for lam in DEMO_WAVELENGTHS_NM},
        "limitations":["Optiland surface is an ideal scalar-order grating, not a physical staircase-facet solid.",
                       "Native Optiland trace here uses one fixed order m=68; the 200-600 nm multi-order grid is calculated analytically by the grating equation.",
                       "The order grid assumes in-plane reflection geometry with a fixed incidence angle and does not include efficiency, polarization, prism, imaging optics, fibers, detector, or resolving-power acceptance."],
    }
    (OUT/"step1_summary.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({"checks":checks,"native_model_parameters":report["native_model_parameters"],"order_grid":grid_result},indent=2,ensure_ascii=False))


def plot_interactive(records,wavelengths_nm,orders,beta_deg,propagating):
    fig=make_subplots(rows=1,cols=2,specs=[[{"type":"scene"},{"type":"xy"}]],
                      column_widths=[0.42,0.58],horizontal_spacing=0.06,
                      subplot_titles=("Optiland 原生追迹（固定 m=68）","光栅方程波长—级次传播网格（解析计算）"))
    colors={523.0:"#1464c0",526.0:"#e28b12",529.0:"#c52a3a"}
    positions=[np.column_stack([r["x_mm"],r["y_mm"],r["z_mm"]]) for r in records]
    # Actual source -> grating -> transparent reference plane trajectory.
    for lam in DEMO_WAVELENGTHS_NM:
        idx=np.where(np.isclose(wavelengths_nm,lam))[0]
        for ray_id in idx:
            x=[positions[k][ray_id,0] for k in range(3)]
            y=[positions[k][ray_id,1] for k in range(3)]
            z=[positions[k][ray_id,2] for k in range(3)]
            fig.add_trace(go.Scatter3d(x=x,y=y,z=z,mode="lines+markers",
                line={"color":colors[float(lam)],"width":4},marker={"size":2,"color":colors[float(lam)]},
                name=f"{lam:.0f} nm",legendgroup=f"{lam:.0f} nm",showlegend=bool(ray_id==idx[0]),
                customdata=[[ray_id,f"{lam:.0f} nm",r["stage"]] for r in records],
                hovertemplate="光线 %{customdata[0]}<br>波长 %{customdata[1]}<br>%{customdata[2]}<br>X %{x:.4f} mm<br>Y %{y:.4f} mm<br>Z %{z:.4f} mm<extra></extra>"),row=1,col=1)
    theta=np.deg2rad(GRATING_TILT_DEG);u=np.array([np.cos(theta),0,-np.sin(theta)]);v=np.array([0,1,0])
    plate=np.array([sx*25*u+sy*12.5*v for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    fig.add_trace(go.Mesh3d(x=plate[:,0],y=plate[:,1],z=plate[:,2],i=[0,0],j=[1,2],k=[2,3],
       color="#747b83",opacity=.28,name="反射阶梯光栅",hovertemplate="光栅有效面 50 × 25 mm<extra></extra>"),row=1,col=1)
    zref=np.full(4,30.0)
    ref=np.array([[-3,-3,30],[3,-3,30],[3,3,30],[-3,3,30]])
    fig.add_trace(go.Mesh3d(x=ref[:,0],y=ref[:,1],z=ref[:,2],i=[0,0],j=[1,2],k=[2,3],
       color="#92a6b9",opacity=.08,name="出射参考面（非探测器）",hovertemplate="零光焦度参考面；不是探测器<extra></extra>"),row=1,col=1)

    # In-plane analytical order-wavelength propagation domain and beta-angle heatmap.
    fig.add_trace(go.Heatmap(x=GRID_WAVELENGTHS_NM,y=orders,z=np.where(propagating,beta_deg,np.nan),
        colorscale="Turbo",colorbar={"title":"β (deg)","x":1.02},
        customdata=np.broadcast_to(GRID_WAVELENGTHS_NM[None,:,None],(*beta_deg.shape,1)),
        hovertemplate="波长 %{x:.0f} nm<br>级次 m=%{y}<br>衍射角 β=%{z:.3f}°<extra></extra>",
        name="可传播衍射角 β"),row=1,col=2)
    littrow=2*GRATING_PERIOD_UM*np.sin(np.deg2rad(INCIDENCE_ANGLE_DEG))/(GRID_WAVELENGTHS_NM/1000)
    fig.add_trace(go.Scatter(x=GRID_WAVELENGTHS_NM,y=littrow,mode="lines",name="Littrow/闪耀级次（连续值）",
       line={"color":"white","width":2,"dash":"dash"},hovertemplate="λ %{x:.0f} nm<br>m_Littrow=%{y:.2f}<extra></extra>"),row=1,col=2)
    fig.update_xaxes(title_text="波长 λ (nm)",row=1,col=2)
    fig.update_yaxes(title_text="衍射级次 m",row=1,col=2)
    fig.update_layout(title="Step 1：准直光束直接入射阶梯光栅",height=760,
        scene=dict(xaxis_title="X (mm)",yaxis_title="Y (mm)",zaxis_title="Z (mm)",aspectmode="data",
                   camera=dict(eye=dict(x=1.5,y=-1.6,z=1.1))),
        legend=dict(title="原生追迹波长"),margin=dict(l=10,r=80,t=90,b=30),
        annotations=[dict(text="左图：Optiland 原生光栅追迹，仅显示 m=68 的代表波长。右图：光栅方程解析计算，显示 200–600 nm 内所有正整数传播级次。两部分是不同验证层次。",
          x=.5,y=-.05,xref="paper",yref="paper",showarrow=False,align="center",font=dict(size=12))])
    fig.write_html(OUT/"step1_echelle_interactive.html",include_plotlyjs=True,full_html=True,auto_open=False,
                   config={"responsive":True,"displaylogo":False,"scrollZoom":True})


if __name__=="__main__":main()
