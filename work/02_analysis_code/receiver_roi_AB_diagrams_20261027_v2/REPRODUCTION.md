# 复现说明

## 内容

本包生成方案 A（单头顺序采集）和方案 B（五路同步采集）的两页可编辑 PowerPoint 示意图。所有光学元件、连线、ROI、流程标记和文字均为 PowerPoint 原生形状。图用于说明设计关系，不是 Zemax 光线追迹或已通过的接收端仿真结果。B1 的四楔片结构明确标为候选，分支在图中平行展开，不代表实际机械排布。

## 文件

- 入口：`create_deck.mjs`
- 成品：`work/04_results_and_datasets/receiver_roi_AB_diagrams_20261027_v2/Receiver_ROI_AB_Diagrams_20261027_v2.pptx`
- 生成预览和校验回执：本目录 `.build/`（非交付源文件）
- 依据：`wiki/04_Experiments/Receiver_ROI_Design_20261027.md`

## 环境与运行

使用 Codex bundled workspace runtime，Node.js v24.22.1、Python 3.12.14、bundle `26.1025.11240` 和 `@oai/artifact-tool`。不安装额外依赖。

PowerShell（仓库根目录）：

```powershell
$env:RUNTIME_NODE_MODULES = 'C:\Users\wuxianzhi\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\node_modules'
$env:RUNTIME_NODE = 'C:\Users\wuxianzhi\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe'
$env:RUNTIME_PYTHON = 'C:\Users\wuxianzhi\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
& $env:RUNTIME_NODE 'work\02_analysis_code\receiver_roi_AB_diagrams_20261027_v2\create_deck.mjs'
```

脚本导出两页 PNG 预览、候选 PPTX，调用 presentation finalizer 输出成品并执行包结构、版面、字体策略和 Artifact Tool 导入检查。当前成品 SHA256：`cde277c5795bbca694d0a14e19d08829c65ad56fd9734ecd7d506ea10b923a8a`。

## 验证边界

- 已执行：生成两页、渲染 PNG、人工逐页查看、finalizer 检查通过（2页、无结构/版面告警，Artifact Tool 导入通过）。
- 未执行：未在 PowerPoint 原生应用打开；未运行 Zemax、接收端物理模型、全谱或反演。图中参数来自方案文档的名义设计起点，不能当作实物确认。
