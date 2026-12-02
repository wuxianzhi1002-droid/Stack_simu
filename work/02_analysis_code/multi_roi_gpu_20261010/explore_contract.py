"""Conservative exploration safety policy, NOT numerical qualification."""
import math

def resource_policy(p):
    if p['mode']!='spatial':
        raise ValueError('GPU探索当前支持二维空间模型；平行层模式请使用本地CPU')
    angles=(p['beta_x_deg'],p['beta_y_deg'])
    if any(not math.isfinite(float(v)) or abs(float(v))>.2 for v in angles):
        raise ValueError('GPU探索仅接受有限且位于 +/-0.2 度内的 wafer 倾角')
    if p['node_step_nm']>(p['stop_nm']-p['start_nm'])/2:
        raise ValueError('窄波段谱节点过少；节点间隔需不超过波段宽度的一半（不是收敛门槛）')
    dx=p['window_mm']*1e-3/p['grid']
    # Conservative wavelength allowance for the strict ILS calculation margin.
    limit=(p['start_nm']-2)*1e-9/(2*dx)
    # A reflective wafer tilt changes the outgoing direction by approximately
    # twice the surface-normal tilt. Include that angular support in the
    # conservative grid Nyquist check for exploratory forward calculations.
    beta_slope=math.hypot(math.tan(math.radians(p['beta_x_deg'])),
                          math.tan(math.radians(p['beta_y_deg'])))
    angular_support=math.sin(math.radians(p['theta_deg']))+p['na']+2*beta_slope
    if angular_support>=limit:
        raise ValueError('空间网格不足以覆盖接收角谱；增大N、减小W或NA（不代表收敛）')
    internal=math.ceil((p['stop_nm']-p['start_nm']+4)/.002)+1
    knots=math.ceil((p['stop_nm']-p['start_nm']+4)/p['node_step_nm'])+2
    rois=5 if p['roi_layout']=='cross5' else 1
    n=p['grid']; pupil=p['pupil_radial']*p['pupil_azimuthal']; roi=p['roi_radial']*p['roi_azimuthal']
    estimate=(n*n*13*16*12+pupil*13*16*16+roi*13*16*8+
        knots*knots*16*6+knots*rois*169*16*10+internal*(169*16*4+13*16*8))
    budget=16*1024**3
    if estimate>budget:
        raise ValueError('GPU探索保守显存估算超过16GiB；请减小网格/积分密度或缩窄波段')
    return dict(estimated_bytes=estimate,budget_bytes=budget,estimate_is_bound=False,
                numerical_convergence_verified=False)
