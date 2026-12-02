# 复现说明

## 内容与用途

本包在 v2 两页 A/B 示意图基础上新增第三页，专门解释 B1 的五路级联关系，并把第二页分光器标注改为“四级级联取光”。四片楔片沿主光路依次工作：每片前表面反射取出一路；未取出的主光束继续透射到下一片；经过第四片后的净前向透射作为第五路。图内逐路列出 R1、T1 R2、T1 T2 R3、T1 T2 T3 R4、T1 T2 T3 T4。

Rj/Tj 随波长与 s/p 偏振而变；Tj 是楔片净前向透射的功率记账符号，包含两表面及材料/表面损耗。图不表示五路等功率。B0 的理想 1/5 仅是上限对照，不是 B1 的分光比例。B1 仍为候选结构；后表面鬼像、楔片摆放、支路接收效率等未验证。全部图形和文字均为可编辑 PowerPoint 原生形状。

## 文件

- 入口：create_deck.mjs
- 成品：work/04_results_and_datasets/receiver_roi_AB_diagrams_20261027_v4/Receiver_ROI_AB_Diagrams_20261027_v4.pptx
- 依据：wiki/04_Experiments/Receiver_ROI_Design_20261027.md
- 预览与校验回执：本目录 .build/（生成物，不是代码索引源文件）

## 复现环境与命令

使用 Codex bundled runtime：Node.js v24.22.1、Python 3.12.14、@oai/artifact-tool（bundle 26.1025.11240），不安装额外依赖。PowerShell 从仓库根目录运行：

    $env:RUNTIME_NODE_MODULES = 'C:\Users\wuxianzhi\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules'
    $env:RUNTIME_NODE = 'C:\Users\wuxianzhi\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe'
    $env:RUNTIME_PYTHON = 'C:\Users\wuxianzhi\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
    & $env:RUNTIME_NODE 'work\02_analysis_code\receiver_roi_AB_diagrams_20261027_v4\create_deck.mjs'

脚本渲染三页 PNG、导出候选 PPTX，并调用 finalizer 生成成品及进行包结构、版面、字体策略和 Artifact Tool 导入检查。当前成品 SHA256：77bfa69af290eebace114ec32182c489d9af8ce1095f96cb59562fae888e44fe。

## 验证边界

- 已执行：三页生成、PNG 预览人工检查；finalizer 包完整性、版面、Artifact Tool 导入检查通过，0 版面告警。
- 未执行：未用原生 PowerPoint 打开；未运行 Zemax、接收端光学仿真、全谱或反演。此图是方案说明，不是光学验证证据。
