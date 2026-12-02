# 三维交互结构查看器：复现与验证

日期：2026-11-18。任务：TASK_OPTILAND_MAROONX_UNSLICED_20261116_01。

## 使用与文件

- `echelle-interactive-layout.html` 为内联交互图源：拖动旋转、滚轮缩放、右键或 Shift 拖动平移；可切换观察区域、视角、光纤、光臂、边界光线、不透明度及元件显隐。
- `extract_interactive_geometry_v1.py` 为实际 Optiland 曲面 / 既有光线读取代码；`compact_interactive_data_v1.py` 压缩显示网格；`build_interactive_viewer_v1.py` 为实际查看器生成代码；同目录 `viewer_runtime.js` 为实际页面交互脚本。
- `geometry_and_saved_rays.json` 保存读取的曲面和原有轨迹；`compact_geometry_and_saved_rays.json` 为嵌入图中的显示数据，150条轨迹保持一致。
- `export_manifest.json` 登记冻结输入及不追迹范围；`interaction_checks.json` 为实际交互逻辑检查；`delivery_checks.json` 为输入 / 既有图像 / 轨迹一致性及新文件哈希检查。

## 复现

工作目录为仓库根目录；Python使用 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8`。Optiland0.6.2，NumPy、SciPy、Matplotlib、VTK，使用现有环境，没有安装新依赖。显示端无需联网或第三方脚本。无随机操作，无随机种子。

按顺序对同目录运行：

1. `extract_interactive_geometry_v1.py`
2. `compact_interactive_data_v1.py`
3. `build_interactive_viewer_v1.py`
4. `node --check <本目录>/viewer_runtime.js`
5. `node <本目录>/verify_viewer_runtime_v1.js`

不直接执行上轮的完整布局脚本。提取器只执行该脚本中曲面构造 / 已存数据读取的前缀，在旧图片渲染与写入之前停止。保留对 Optiland trace / trace_* 的运行时阻断；未调用 source sampling、run_case 或 camera mapping。只在本独立目录写入新文件。

## 几何与显示范围

继承上轮被冻结曲面、全局坐标和6个已有条件的150条代表光线，所有原始文件经哈希复核不变。曲面显示网格由33×33改为17×17，仅用于显示，不改变处方或光线。理想相机圆孔面以同一原生边界顶点构成三角扇，删除旋转显示网格的冗余。坐标显示保留0.0001mm，悬浮 / 选中读数显示0.01mm；OAP编号锚点取口径中心处曲面点。

没有移动、分解或放大元件来消除重叠。三维坐标经交互旋转投影到Canvas；透明曲面采用深度排序显示。这是空间浏览工具，不是CAD碰撞检查器，也不计算新交点或光程。隐藏元件只影响显示；隐藏前端元件不会重新传播光线。默认为30条已存中心光线，可启用另外120条已有角度边界控制；不是完整光束包络。

入口中继无实体镜片处方；相机是理想角度成像参考，分色面为理想薄面。光学面不含镜架和外壳。

## 实际验证状态

- 代码已保存，Python提取 / 压缩 / 构建成功；Node语法检查通过。
- 实际运行页面同一交互脚本的最小DOM / Canvas适配器，初始绘制、旋转、缩放、五纤筛选、光臂筛选、边界控制开关、元件显隐、四种视角、局部观察和透明度共15项逻辑检查通过。
- 原始冻结输入、前轮图片哈希保持不变；压缩前后150条轨迹逐项完全相同；新增追迹0。
- 浏览器端目视检查未完成：IAB预览无法访问Windows本机服务；本机Chrome自动化接口报timeoutMs错误。临时本机预览服务已停止，没有开放外网。
- 本次为L1显示 / 交互逻辑检查，不增加L2数值或L3科研证据，不能由可视化宣称无碰撞、分辨率达标或真实仪器资格化。
