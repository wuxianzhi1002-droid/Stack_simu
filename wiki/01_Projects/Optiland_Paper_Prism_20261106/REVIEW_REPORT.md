# CaF2交叉色散棱镜：独立复核报告

任务：TASK_OPTILAND_PAPER_PRISM_20261106_01。
用户要求：由指定Optiland对话按本聊天系统参数加入棱镜，仿真级次分离，再由本聊天检查结果。
执行对话：local / 01a1a760-57c7-7fd3-9af7-a5c64904f62b；模型执行轮01a1aed0-03b1-7113-acf1-f8d8921dc411已完成。

## 结论

**在本次采样的理想几何模型中，交叉色散棱镜确实把原本重叠的相邻级次在角度上分开。**
**棱镜出口后的有限平行光束仍明显重叠；本阶段没有成像镜，尚不能据此认定探测器上的谱带完全分离。**

| 对照条件 | 87对相邻级次、每对5个相同mλ位置的交叉角差 |
|---|---|
| 无棱镜 | 零，最大仅约1.3e-14度数值误差 |
| 相同几何、常折射率棱镜 | 零，最大约4.5e-14度 |
| 四项Sellmeier色散CaF2 | 全部435例同号，0.0215409–0.0970118度 |

最难案例：44/45级，600.0000/586.6667nm；二者在棱镜前mλ相同且共向。加入棱镜后最小交叉角约0.376mrad，300mm焦距的角度等效中心间距约0.112788mm。该数值只给后续成像尺度参考，不是实际相机追迹。

在出口后100mm、垂直400nm参考出射方向的共同观察面，同一最难案例的中心横向间距仅0.041895mm，而两束完整光束的横向宽度约26.0488mm和26.0431mm。独立二维椭圆中心包含检验证明435/435例确实有面积重叠；并非只依据包围盒或一维区间作判断。

## 实际模型参数

- 200–600nm，工作级次44–131，25mm圆形准直束；54.49线/mm，d=18.351991191μm，α46度、γ7.5度，光栅口径50×40mm。
- CaF2 Corning Code9575，2014四项Sellmeier，材料系数相对20摄氏度氮气；外部n=1为本阶段边界近似。
- 顶角55度，400nm参考入射角41.7416851104度，光栅至入射面中心80mm，内部参考传播45mm，两棱镜面有效口径50×40mm。
- Optiland发行元数据0.6.2、模块字段0.6.1。光栅保留已披露的项目局部交互扩展；棱镜交点、坐标、折射、传播和孔径处理采用原生Optiland流程。

## 独立验收证据

共85050条原生追迹记录，3402束，每条件28350条、435个匹配案例。逐条重建源点到光栅、到两棱镜面的正向交点和矢量Snell折射，检查了真实局部主/交叉坐标及观察面投影。

- 两面Snell方向最大差约1.36e-15，交点差约6.18e-14mm；无非有限方向，所有记录的原生孔径强度有效。
- 在当前采样波长范围，各完整圆瞳的解析包络均通过光栅与棱镜面口径。光栅最小单边余量7.005543mm；棱镜最小单边余量1.358030mm。
- 原生瞳面点验证仿射包络的最大残差1.04e-13mm，因模型只含平面且单波长各光线平行，可由此得到完整圆瞳边界，不只检查离散瞳点。
- 检查25个入射瞳点到光栅的入射线段，未被后续棱镜面提前截获。
- 独立确认常折射率控制仍共向，分离来自材料随波长变化，而非公共偏折、坐标旋转或不同mλ的主色散。
- 最终PNG已实际目视检查；HTML只完成离线脚本/场景静态检查，未声称浏览器运行验收。

## 科学边界与已修正问题

验证等级为L2：理想平面光栅和双折射面的数值/几何一致性及采样级次角分离。未验证实体沟槽/棱镜侧壁、效率、偏振、有限狭缝成像、PSF/FWHM、像素串扰或全带0.04nm系统分辨率；不自动启动成像阶段。

执行中材料接口曾出现nm/μm单位错误，已校正至n(200/400/600nm)=1.4953587741/1.4418524938/1.4335781895。最终复核还发现光栅局部坐标导出漏乘H的问题；由执行端修正并重生成结果。原生物理轨迹和角分离未受该导出问题影响。初次独立复核遗漏了该字段的独立转换检查，现已保留并标为被替代，最终以v2复核为准。

## 文件与复现

- 模型：work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/
- 实际代码：上述目录build_prism_model.py；复现命令/环境/输入输出：REPRODUCE.md。
- 原生模型：optiland_model_dispersive_CaF2.json及两组对照JSON；几何：optical_geometry.json。
- 原始追迹：ray_traces_all_conditions.csv；相邻级次：matched_adjacent_order_separation.csv。
- 图形：step2_prism_model.png；step2_prism_interactive.html。
- 最终复核实际代码/输出/执行方法：wiki/01_Projects/Optiland_Paper_Prism_20261106/INDEPENDENT_NATIVE_REVIEW_v2.md。
- 初始方程参考：同目录L2_REFERENCE.md；不代替原生结果。

## 最终交付绑定

- 实际代码SHA256：007c9874c1e172b38f4fb9c4e05a92de151eb8359d8e6f343964bdb3e094c3f6
- 原生CSV SHA256：fd38ece616f8bf91845dcb49ac642a9f9922ff05bdca1fcb97af5f8dbc4fb36b
- 清单SHA256：fb0028a2ec73f399ae38fb8b8dc2bcba8406fcc839ce5882b314f7f6f2adc12c
- 本聊天已独立核对8项输入及17项输出大小/哈希。
- 25→73瞳点加密表共12个案例，最大解析边界变化5.684341886080802e-14mm。

## 对话结束后的最终绑定检查

模型执行轮及复核确认轮均已completed，目标thread idle（wait_threads revision130）。以下只读检查在目标结束后执行，没有重跑数值仿真。

```python
from pathlib import Path
import hashlib,json
base=Path('work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1')
expected={'build_prism_model.py':'007c9874c1e172b38f4fb9c4e05a92de151eb8359d8e6f343964bdb3e094c3f6','ray_traces_all_conditions.csv':'fd38ece616f8bf91845dcb49ac642a9f9922ff05bdca1fcb97af5f8dbc4fb36b'}
for name,value in expected.items():assert hashlib.sha256((base/name).read_bytes()).hexdigest()==value
m=json.loads((base/'manifest.json').read_text(encoding='utf-8'))
for entries,folder in [(m['inputs'],Path.cwd()),(m['outputs'],base)]:
    for e in entries:
        f=folder/e['path']
        assert f.stat().st_size==e['bytes'] and hashlib.sha256(f.read_bytes()).hexdigest()==e['sha256']
print('Final idle binding PASS: 8 inputs, 17 outputs, source and CSV unchanged.')
```

实际结果：Final idle binding PASS: 8 inputs, 17 outputs, source and CSV unchanged.
