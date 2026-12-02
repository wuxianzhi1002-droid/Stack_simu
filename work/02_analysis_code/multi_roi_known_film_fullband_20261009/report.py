"""Generate a result report only after a persisted fullband summary exists."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01'

def main():
    summary=json.loads((OUT/'summary.json').read_text(encoding='utf-8'))
    obs=np.load(OUT/'observations.npz'); wave=obs['wavelength_nm']
    joint=np.load(OUT/'joint_fullband_spectra.npz')
    fixed=np.load(OUT/'fixed_coarse_L_fullband_spectra.npz')
    fig,axes=plt.subplots(3,1,figsize=(12,9),sharex=True)
    for i,name in enumerate(obs['roi_ids']):
        axes[0].plot(wave,obs['spectra'][i],lw=.5,label=name)
        axes[1].plot(wave,joint['residual'][i],lw=.7)
        axes[2].plot(wave,fixed['residual'][i],lw=.7)
    for ax,title in zip(axes,['Full continuous 200-600 nm observation','Joint L + angles residual','Fixed coarse L residual']):
        ax.set_title(title); ax.set_ylabel('R'); ax.grid(alpha=.2)
    axes[0].legend(ncol=5); axes[2].set_xlabel('Wavelength (nm)')
    fig.tight_layout(); fig.savefig(OUT/'fullband_spectra_residuals.png',dpi=180); plt.close(fig)
    rows=[]
    for label,key in [('联合L与倾角','joint'),('固定粗测L','fixed_coarse_L'),('正确L的oracle对照','oracle_L_control')]:
        r=summary[key]; u=r['parameters']
        rows.append(f"| {label} | {u[0]:.12f} | {u[1]:.12g} | {u[2]:.12g} | {r['RMSE']:.6g} | {r['max_abs_R']:.6g} |")
    rivals=[]
    for r in summary['competing_basin_spatial_checks']:
        rivals.append(f"| {r['parameters'][0]:.12f} | {r['RMSE']:.6g} | {r['max_abs_R']:.6g} |")
    gate=summary['numerical_gate']
    text=f'''---
type: experiment
status: reviewed
created: 2026-10-09
updated: 2026-10-09
tags: [multi-roi, fullband, known-film-inversion]
sources:
  - ../../work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/summary.json
---

# 五ROI已知膜层：连续200–600 nm全波段反演结果

## 一句话结论

全波段试验实际执行完成；下表直接来自持久化summary，不预设反演必然成功。数值抽查通过状态：{gate['passed']}。本轮无随机噪声、单个已知膜层案例，不认证实际测角精度或全bounds唯一性。

## 参数口径

- 连续200–600 nm，每ROI20,001点，输出0.02 nm；内部0.002 nm，原source/QE及严格ILS FWHM0.02 nm。
- 膜层固定30/10/40/40 nm；L生成值100.173 μm，βx=0.0011°、βy=−0.0007°。五ROI直径200 μm，中心/±250 μm十字布局。
- L₀∈[95,105] μm，两个β各∈[−0.005°,0.005°]；非真值初值。β按间隙沿x/y方向的斜率定义，名义照明入射角0.1°固定。
- 空间N512/W1.6 mm，pupil128×512、ROI24×96、几何节点0.625 nm；prompt+12次返回，完整连续波段的场重建及仪器响应。
- 全波段近似搜索和拟合使用所有20,001点；解析近似仅供候选及近似Jacobian。候选空间场重新计算，最终残差来自全波段空间模型，而非三窗口或固定真值几何。

## 主要结果

| 方法 | L₀ / μm | βx / ° | βy / ° | 谱RMSE R | 最大残差R |
|---|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

数值恢复误差不是实验精度。联合反演是否闭合应检查上述残差，而不是优化器success。L已准确给定时的oracle对照与L未知的主反演分开报告；固定粗测L是条件局部拟合，不保证找到其全局最优角度。

## 竞争候选

| 候选L₀ / μm | 全谱RMSE R | 最大残差R |
|---|---:|---:|
{chr(10).join(rivals)}

这里只评估有限近似搜索选择的竞争候选点，并非精确空间模型所有盆地的穷尽优化或统计不可区分性检验。

## 数值检查

原始单色能流的谱插值、空间N512→1024和pupil/ROI加密检查最大差为{gate['maximum_difference_R']:.6g}，门槛2×10⁻⁵；详见numerical_gate.json。该门槛不是噪声σ。抽查通过不等于每个波长、W/边界、多程截断均已收敛。

## 图与完整数据

![全波段五ROI观测及残差](../../work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/fullband_spectra_residuals.png)

- [summary.json](../../work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/summary.json)
- [观测数据](../../work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/observations.npz)
- 结果目录内joint_fullband_spectra.npz、fixed_coarse_L_fullband_spectra.npz、oracle_L_fullband_spectra.npz和rival_*_spectra.npz保留五通道整段残差。
- manifest.json记录输入与保护代码哈希；run.log及progress.json记录实际执行，逐节点checkpoint支持恢复。

## 不能扩大解释的结论

本轮不包含Monte Carlo统计、未知膜层反演、实际源空间相干模式混合、共同波长误差、ROI标定误差、RF面形或实际测角精度认证。与旧统计比较时，波段及输出采样一致，但噪声/重复次数必须另行对齐。
'''
    target=ROOT/'wiki/04_Experiments/OpenSource_MultiROI_KnownFilm_FullBand_Results_20261009.md'
    if target.exists():
        print('Result report already exists; preserved:',target)
    else:
        target.write_text(text,encoding='utf-8')
        print('REPORT',target,flush=True)

if __name__=='__main__': main()
