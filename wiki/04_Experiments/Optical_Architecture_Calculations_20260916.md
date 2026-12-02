---
type: method
status: reviewed
created: 2026-09-16
updated: 2026-09-16
sources:
  - Optical_Architecture_Design_20260916.md
  - ../../work/02_analysis_code/tmm_joint_inversion_v10.py
tags:
  - optical-design-budget
  - reproducible-calculation
---

# 实验光学架构设计：可复核计算附录

## 范围与输入口径

本页保存 [设计报告](Optical_Architecture_Design_20260916.md) 的标量核算，不是 TMM 新仿真结果、光线追迹或样机性能验证。公式与参数假设如下；外部参数的来源、适用波段及限制见主报告。`reviewed` 仅指公式、数值与复算检查，不表示实验验证完成。

- 主腔 L=100 μm；气隙 n≈1；λ 取真空波长。
- 旧参考介质 n0=5.8284；旧角度 0.1°、角度标准不确定度 0.01°均在该介质内。
- 光源 FWHM 100×180 μm；仅角谱/通量核算假设 Gaussian，实际须测源像与尾部。
- reference-flat 名义厚度 5 mm；折射率量级 1.458–1.55，不是该平板全带校准值。
- ILS 示例为 Gaussian FWHM=0.02 nm；实际仪器不能默认使用此 ILS。
- ROI 几何直径/宽度 200 μm，返回物方 NA=0.0125；角谱、像差和空间相干的完整模型尚未执行。
- 表中高度单位 nm、长度单位另行标注；所有角度进入三角函数前转换为 rad。

## 1. 源尺寸、角度与空间权重

源面尺寸到角谱的一阶关系为 ΔθFWHM=d/f；σθ=ΔθFWHM/√(8 ln 2)。忽略角分布方差时，距离偏差幅值的近轴尺度为 L(σx²+σy²)/2。

| OAP f / mm | θx FWHM / ° | θy FWHM / ° | 二阶偏差尺度 / nm |
|---:|---:|---:|---:|
| 100 | 0.0572958 | 0.1031324 | 0.0382314 |
| 150 | 0.0381972 | 0.0687549 | 0.0169917 |
| 200 | 0.0286479 | 0.0515662 | 0.0095579 |
| 250 | 0.0229183 | 0.0412530 | 0.0061170 |

旧角度映射 θgap=asin(n0 sin α)：θgap=0.58284976°；线性传播 σθgap=0.05828693°；距离误差约 1.03489787 nm。真实腔内 0.1°、σ=0.01°时，约 0.03046177 nm。这是相位尺度预算，不是完整结构反演结果。

均匀线性楔形的第一谐波：ΔL=W tan β，V/V0=|sin(2πΔL/λ)/(2πΔL/λ)|。不是圆形 ROI 完整积分，不含其他腔谐波。

| β / ° | ΔL / nm | 1 μm 质心误差传播 / nm | V/V0，200 nm |
|---:|---:|---:|---:|
| 0.001 | 3.490659 | 0.0174533 | 0.9979969 |
| 0.003 | 10.471976 | 0.0523599 | 0.9820587 |
| 0.01 | 34.906585 | 0.1745329 | 0.8112821 |
| 0.1 | 349.066205 | 1.7453310 | 0.0911497 |

其他检查：

- 4 mm 照明圆孔在 600 nm 的第一衍射零点半角：0.010485°；不是 RMS。
- NAobj=0.0125，200/400/600 nm 的 Airy 第一零点半径：9.76/19.52/29.28 μm；不是实际复杂表面 ROI 的全部 PSF。
- 均匀圆形 ROI，a=100 μm、曲率半径 R=1 m，面积平均相对中心点偏差 a²/(4R)=2.5 nm。
- nominal gap=100 μm、θ=0.1°，每往返几何走离 2L tan θ=0.349066 μm。

## 2. ILS、平板寄生腔与反射腔

近似 FSR=λ²/OPD；Gaussian ILS 对局部正弦谐波的通过因子为 exp[−(2πσILS/FSR)²/2]。宽带上此式是局部线性化，不是全带直接卷积替代。玻璃数表取无色散 n=1.5；真实 FSR 由相位导数决定，基体项使用群折射率，不能用本表校准实际玻璃 etalon。

| λ / nm | 100 μm gap FSR / nm | gap 第一谐波通过 | 5 mm、n=1.5 玻璃 FSR / nm | 玻璃第一谐波通过 |
|---:|---:|---:|---:|---:|
| 200 | 0.200 | 0.9650291 | 0.0026667 | 1.10×10⁻⁸⁷ |
| 400 | 0.800 | 0.9977777 | 0.0106667 | 3.67×10⁻⁶ |
| 600 | 1.800 | 0.9995606 | 0.0240000 | 0.0844142 |

令 q=√(Rr Rw)，取无损参考界面、标量平行腔，

$$
R_{\min,\max}=\frac{(\sqrt{R_r}\mp\sqrt{R_w})^2}{(1\mp\sqrt{R_rR_w})^2},\qquad
V=\frac{R_{\max}-R_{\min}}{R_{\max}+R_{\min}}.
$$

这里把相位原点吸收进了 wafer 的复反射相位；Rw 为整片 wafer stack 的等效反射率，不是顶层 Fresnel 反射。

| Rr | Rw | q | 近似 finesse π√q/(1−q) | V |
|---:|---:|---:|---:|---:|
| 0.04 | 0.20 | 0.089443 | 1.03185 | 0.654459 |
| 0.04 | 0.50 | 0.141421 | 1.37603 | 0.288370 |
| 0.04 | 0.90 | 0.189737 | 1.68888 | 0.043899 |
| 0.10 | 0.50 | 0.223607 | 1.91342 | 0.468014 |
| 0.50 | 0.50 | 0.500000 | 4.44288 | 1.000000 |
| 0.50 | 0.90 | 0.670820 | 7.81664 | 0.291661 |

低 q 时不能把传统 finesse 近似当作精确 FWHM 定义。Rw→1 时 Rmin=Rmax=1；理想单端、全反射、全功率接收情况下，强度谱无腔长调制。这一极限用于检查能量守恒，不排除相位或模式选择测量含有距离信息。

平板上表面 ghost 的近轴角分离约 2nγ；γ=0.5° 时 n=1.458/1.55 对应 1.458/1.55°，f=100 mm 的瞳坐标分离约 2.55/2.71 mm。与 NAobj=0.0125 的半角 0.716°比较后，仍须实际追迹光阑中心、尺寸和不同波长主束位置。

## 3. 光纤裸端面 Gaussian 预算

设 MFD=2w0，θ=λ/(πw0)，zR=πw0²/λ，w(L)=w0√[1+(L/zR)²]。理想无限平面镜、同一 Gaussian 模式往返重叠的效率为 η=[1+(L/zR)²]⁻¹；不含端面透射、wafer 吸收、倾斜、偏振和高阶腔反射。重叠还有复相位，正式 forward 不能只取 η。

| λ / nm | MFD / μm | 发散 1/e² 半角 / ° | zR / μm | D(100 μm) / μm | η |
|---:|---:|---:|---:|---:|---:|
| 350 | 2.2 | 5.80294 | 10.86093 | 20.37520 | 0.0116585 |
| 400 | 4 | 3.64756 | 31.41593 | 13.34593 | 0.0898302 |
| 400 | 10 | 1.45903 | 196.34954 | 11.22222 | 0.7940401 |
| 600 | 10 | 2.18854 | 130.89969 | 12.58416 | 0.6314686 |

600 nm 下若要求该半角≤0.1°，MFD≥218.85 μm。NA=0.22 的多模出射外锥半角约 12.71°；100 μm 自由传播的几何直径增加约 45.11 μm。后者不证明均匀填锥，不能当作实际光纤模式分布。

## 4. 环境、通量与目标预算

### 4.1 近真空和机械

气体残余示例使用常压 n−1=3.25×10⁻⁴，室温、同气体成分、线性密度缩放。p=10/100/1000/101325 Pa，对应 100 μm 上未校正气体光程约 0.0032075/0.032075/0.32075/32.5 nm。该数不是任意残余气体在 200 nm 的认证上界。

圆板固支小挠度公式 wmax=3(1−ν²)Δpa⁴/(16Et³)：a=12.5 mm、t=5 mm、E=72 GPa、ν=0.17、Δp=101325 Pa，约 50.047 nm。真实夹持、厚板修正、自重、膜应力和局部变形需另外分析。

10 mm 差分结构长度，CTE=0.5/1/23 ppm/K 时为 5/10/230 nm/K。不是整机统一温度引起的所有漂移。

### 4.2 500 nm 单谱元计数示例

假设 Bλ=25 mW/(mm²·sr·nm)、f=200 mm、Gaussian 源、200 μm 圆形 ROI、Δλ=0.02 nm：Ωeff=2πσxσy=5.098905×10⁻⁷ sr，ROI 面积=0.0314159 mm²。

Pbin≈8.009342 pW；500 nm 光子数约 2.015998×10⁷/s。假设电子总效率 5%、曝光 0.1 s，得 100799.9 electrons，单帧纯 shot noise 相对标准差约 0.003150，尚未包含 reference 帧噪声。

厂家典型辐亮度并非已测 Gaussian 峰值；效率 5% 未经实际系统测量；不能将该结果用于 UV 计数、绝对高度精度或胶的安全剂量保证。

### 4.3 多项预算的纯算术检查

主报告两档十项 u 输入（nm）分别为：

- [0.18, 0.15, 0.12, 0.15, 0.03, 0.05, 0.15, 0.10, 0.10, 0.20]；2√Σu²=0.84308956 nm。
- [0.50, 0.45, 0.35, 0.50, 0.10, 0.10, 0.45, 0.25, 0.30, 0.55]；2√Σu²=2.45153013 nm。

这些只是设计目标的分配。存在未知系统误差、退化或未经检查的相关性时，不成立为 95% 高度区间。

## 5. 可独立复算的 Python 片段

以下仅用 Python 标准库，无文件写入或 GPU 依赖。输出和断言覆盖正文主要数值、量纲与能量守恒极限；不能由断言通过推断实际光学模型准确。

```python
import math as m

L_nm = 100_000.0
k_fwhm = m.sqrt(8 * m.log(2))
rad = m.pi / 180
def close(x, y):
    assert m.isclose(x, y, rel_tol=2e-6, abs_tol=1e-15), (x, y)
def sinc(x):
    return 1.0 if x == 0 else m.sin(x) / x

for f_mm in (100, 150, 200, 250):
    tx, ty = 0.100 / f_mm, 0.180 / f_mm
    bias = L_nm * ((tx/k_fwhm)**2 + (ty/k_fwhm)**2) / 2
    print('source', f_mm, tx/rad, ty/rad, bias)

a, ua, n0 = 0.1*rad, 0.01*rad, 5.8284
theta = m.asin(n0*m.sin(a))
utheta = n0*m.cos(a)/m.cos(theta)*ua
old_angle = L_nm*m.tan(theta)*utheta
real_angle = L_nm*m.tan(a)*ua
print('angle', theta/rad, utheta/rad, old_angle, real_angle)
close(old_angle, 1.0348978746)
close(real_angle, 0.03046177291)

for beta_deg in (0.001, 0.003, 0.01, 0.1):
    gap = 200_000*m.tan(beta_deg*rad)
    print('wedge', beta_deg, gap, 1000*m.tan(beta_deg*rad),
          abs(sinc(2*m.pi*gap/200)))
close(100_000**2/(4*1e9), 2.5)
print('diffraction_deg', (1.22*0.0006/4)/rad)
print('walkoff_um', 2*100*m.tan(a))

sigma_ils = 0.02/k_fwhm
for wave in (200, 400, 600):
    fsr, fsr_glass = wave**2/(2*L_nm), wave**2/(2*1.5*5e6)
    transfer = lambda period: m.exp(-0.5*(2*m.pi*sigma_ils/period)**2)
    print('ILS', wave, fsr, transfer(fsr), fsr_glass, transfer(fsr_glass))
    print('PSF_radius_um', wave, 0.61*(wave/1000)/0.0125)

def cavity(rr, rw):
    q = m.sqrt(rr*rw)
    low = ((m.sqrt(rr)-m.sqrt(rw))/(1-q))**2
    high = ((m.sqrt(rr)+m.sqrt(rw))/(1+q))**2
    return q, m.pi*m.sqrt(q)/(1-q), low, high, (high-low)/(high+low)
for rr, rw in ((.04,.2),(.04,.5),(.04,.9),(.1,.5),(.5,.5),(.5,.9)):
    print('cavity', rr, rw, cavity(rr, rw))
for rr in (.04, .1, .5):
    _, _, low, high, vis = cavity(rr, 1.)
    close(low, 1.); close(high, 1.); close(vis, 0.)

for n in (1.458, 1.55):
    R = ((n-1)/(n+1))**2
    i = 45*rad
    t = m.asin(m.sin(i)/n)
    Rs = ((m.cos(i)-n*m.cos(t))/(m.cos(i)+n*m.cos(t)))**2
    Rp = ((n*m.cos(i)-m.cos(t))/(n*m.cos(i)+m.cos(t)))**2
    split = 2*n*0.5*rad
    print('flat', n, R, Rs, Rp, split/rad, 100*m.tan(split))

for wave_nm, mfd in ((350,2.2),(400,4),(400,10),(600,10)):
    wave, w0, L = wave_nm/1000, mfd/2, 100
    zr = m.pi*w0*w0/wave
    div = wave/(m.pi*w0)
    diameter = 2*w0*m.sqrt(1+(L/zr)**2)
    eta = 1/(1+(L/zr)**2)
    print('fiber', wave_nm, mfd, div/rad, zr, diameter, eta)
print('required_MFD_um', 2*.6/(m.pi*.1*rad))
print('MM', m.asin(.22)/rad, 200*m.tan(m.asin(.22)))

for p in (10,100,1000,101325):
    print('gas_nm', p, L_nm*3.25e-4*p/101325)
sag_nm = 3*(1-.17**2)*101325*.0125**4/(16*72e9*.005**3)*1e9
print('plate_sag_nm', sag_nm)
close(sag_nm, 50.04715347)
for cte_ppm in (.5, 1, 23):
    print('thermal_nm_per_K', cte_ppm, .010*cte_ppm*1e-6*1e9)

sx, sy = .100/200/k_fwhm, .180/200/k_fwhm
omega, area = 2*m.pi*sx*sy, m.pi*.100**2
power_W = .025*area*omega*.02
photons = power_W/(6.62607015e-34*299792458/(500e-9))
electrons = photons*.05*.1
print('counts', omega, area, power_W, photons, electrons, 1/m.sqrt(electrons))
close(power_W, 8.00934180e-12)
close(electrons, 100799.9006)

budgets = ([.18,.15,.12,.15,.03,.05,.15,.10,.10,.20],
           [.50,.45,.35,.50,.10,.10,.45,.25,.30,.55])
for budget, expected in zip(budgets, (.8430895563, 2.4515301344)):
    U = 2*m.sqrt(sum(x*x for x in budget))
    print('target_RSS_nm', U)
    close(U, expected)
print('PASS: scalar arithmetic and ideal energy-conservation checks only')
```

计算中的近轴/均匀 ROI/理想 Gaussian/圆板边界等假设均有明确适用限制。下一阶段仍需将实测角谱、空间权重和仪器响应送回原 TMM/ILS 比较平台，并执行全 bounds 的非局部反例排除。

## 6. 本轮执行审计

2026-09-16 已从本页提取上述代码块并实际执行，主要数值与能量守恒极限断言通过。所有结果为标量计算；没有运行新的 TMM 反演、GPU、光线追迹或实验采集。

以下受保护文件的本轮读前/读后 SHA256 一致：

| 文件 | SHA256 |
|---|---|
| `wiki/CURRENT_SIMULATION_TASK.md` | `CFC5C1DD5C46770AA49A5A746F8A389AB4E4A54A174D0F6138A8A4901C7B09DE` |
| `work/02_analysis_code/tmm_joint_inversion_v10.py` | `D0C5076DEEF971A3CCE169220E37072FA8DD61A24F6A21401707F6150474B321` |
| `work/02_analysis_code/height_identifiability_20260915/model.py` | `BDEE4550CD397C8241AD05C1C2B1BE0A584A0B7357F36A8E59493A44C7703628` |

本轮研究产物为 wiki 中的设计主报告、本附录及来源/日志追加，没有改写原模型、CURRENT 基线或历史数据。
