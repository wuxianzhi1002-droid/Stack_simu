# -*- coding: utf-8 -*-
"""一次性脚本：向 wiki/sources.md 与 wiki/log.md 追加 2026-10-20 对话导出记录。"""
import io
import os

base = r"D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu\wiki"

src_entry = (
    "\n"
    "- `01_Projects/chatgpt_review_20261020_开源系统设计.md`："
    "2026-10-20 从 ChatGPT 分享链接 "
    "https://chatgpt.com/s/cx_6ad73d14ebb881919c6043d3f86a1058 "
    "导出的完整对话原文（976条，约1.6MB；含大量自动化 heartbeat 消息）。"
    "覆盖项目技术审查（测角/波长标定误差瓶颈）、CadQuery 参数化 CAD、"
    "VirtualLab Fusion 试用、开源光学包(prysm/HCIPy)验证、多 ROI/2D 倾斜仿真、"
    "GPU 集群迁移(scxl838→scvk030→scxm685)及云主机 111.14.140.117 迁移交接。"
    "原始对话文本，未做事实核验。\n"
)

src_path = os.path.join(base, "sources.md")
with io.open(src_path, "a", encoding="utf-8") as f:
    f.write(src_entry)

log_entry = (
    "\n"
    "2026-10-20：应用户要求，经浏览器访问 ChatGPT 分享链接（web.fetch 被 robots.txt 拒绝），"
    "展开全部381处折叠后导出完整对话976条（用户595条含自动化 heartbeat、ChatGPT 381条），"
    "保存为 wiki/01_Projects/chatgpt_review_20261020_开源系统设计.md。"
    "对话结尾状态：旧账号阶段2累计106/150组、3530模式缓存；"
    "云主机111.14.140.117(RTX4090) SSH认证已解决，云端仿真尚未启动。"
    "另核实该主机配置：Ubuntu22.04.5/10 vCPU/52GB/24GB系统盘剩24G+"
    "独立20GB数据盘/mnt/stack_simu_data，未装Lumerical。\n"
)

log_path = os.path.join(base, "log.md")
with io.open(log_path, "a", encoding="utf-8") as f:
    f.write(log_entry)

print("sources.md and log.md updated")
