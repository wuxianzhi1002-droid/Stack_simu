# 接收端五 ROI 结构示意图 v8 复现说明

## 内容

四页可编辑 PowerPoint：

1. 方案 A：单个光纤耦合头在同一像面依次测量五个位置。
2. 同步结构 B1：共用接收成像光路，在同一像面的五个位置分别耦合。
3. 同步结构 B2：四级分光形成五条完整视场支路，各支路用独立 M3 成像，并在本支路像面只取一个指定 ROI。
4. B2 名义物方/像面坐标、倍率与芯径换算。

B1 与 B2 是两种不同的同步结构。B1 的耦合头共处一个像面；B2 的五个耦合头分布在五条独立支路的各自像面。B2 的分光公式只标识反射/透射的主光路径，不代表五路等功率，也没有给出分光片的真实光谱、偏振和杂散参数。两种结构均为概念图，不是 Zemax 光线追迹或已验证的接收仿真。

## 文件

- 生成入口：`create_deck.mjs`
- 成品：`work/04_results_and_datasets/receiver_roi_AB_diagrams_20261027_v8/Receiver_ROI_AB_Diagrams_20261027_v8.pptx`
- 预览与验证收据：本代码目录 `.build/`，非交付数据。

## 复现环境与命令

环境：bundled Node.js 24.22.1、`@oai/artifact-tool`（随 Codex workspace runtime 提供）、bundled Python；字体 Microsoft YaHei。没有安装或修改全局依赖。

在项目根目录用 PowerShell 执行：

```powershell
$node = 'C:\Users\wuxianzhi\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe'
$modules = 'C:\Users\wuxianzhi\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules'
$code = 'work\02_analysis_code\receiver_roi_AB_diagrams_20261027_v8'
$build = Join-Path $code '.build'
New-Item -ItemType Directory -Force -Path $build | Out-Null
New-Item -ItemType Junction -Path (Join-Path $build 'node_modules') -Target $modules -ErrorAction SilentlyContinue | Out-Null
Copy-Item (Join-Path $code 'create_deck.mjs') (Join-Path $build 'create_deck.mjs') -Force
& $node (Join-Path $build 'create_deck.mjs')
```

入口将重新导出 PNG 预览、候选 PPTX，并通过本机 finalizer 写出新的 v8 文件。不要直接覆盖成品；修改内容时另建新版本目录和输出名。

## 输入与假设来源

- `wiki/04_Experiments/Receiver_ROI_Design_20261027.md` 的共同近轴尺寸起点与接收端背景。
- 本任务用户提供的 B2 结构与坐标表：四个依次取光分光元件、每支路含完整视场、每支路独立 M3/光纤、M = −0.25、五组坐标、50 μm 芯径。
- 图示仅表达用户给出的结构意图。坐标翻转、支路折转、真实器件外形、通光、串扰与同步精度尚待实际模型或器件资料确认。

## 验证状态

已执行：生成四页 PNG、PPTX finalizer 包完整性检查、版面检查、原生表格存在检查、Artifact Tool 导入检查；版面 finding=0，warning=0；输出图逐页人工检查。未执行：原生 PowerPoint 打开检查、Zemax/OpticStudio 光线追迹、器件可装配性或接收光学数值验证。
