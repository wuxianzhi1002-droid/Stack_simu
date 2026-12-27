"""Seal the follow-up separately and verify both generations with writes disabled."""
from __future__ import annotations

import os
from pathlib import Path
import sys

from replay import FOLLOWUP_CODE, FIRST, OLD_SEAL, OUT, REPLAY, SNAPSHOT, read, rt

MANIFEST=OUT/"followup_manifest_sha256.json"
SUMMARY=OUT/"PROVENANCE_REPORT.md"
NO_MUTATIONS={"os.mkdir","os.rmdir","os.remove","os.rename","os.link","os.symlink",
              "os.chmod","os.utime","os.truncate","subprocess.Popen","shutil.copyfile",
              "shutil.copytree","winreg.SetValue","winreg.CreateKey","winreg.DeleteValue"}
WRITE_FLAGS=os.O_WRONLY|os.O_RDWR|os.O_APPEND|os.O_CREAT|os.O_TRUNC|os.O_EXCL


def reject(event,args):
    if event in NO_MUTATIONS or (event=="open" and (args[2] or 0)&WRITE_FLAGS):
        raise PermissionError(f"verification is read-only: {event} {args!r}")


def file_set():
    return sorted(p for folder in (FOLLOWUP_CODE,OUT) for p in folder.rglob("*") if p.is_file())


def validate_stages(result):
    prior=read(FIRST/"manifest_sha256.json")
    assert rt.digest(FIRST/"manifest_sha256.json")==OLD_SEAL
    assert rt.inventory(rt.ROOT/name for name in prior["files"])==prior["files"]
    lock=read(FIRST/"runtime_environment_lock.json")
    assert lock["before"]==lock["after"]==rt.inventory(rt.FROZEN)
    assert rt.digest(SNAPSHOT)==result["primary_pre_sha256"]
    assert rt.digest(OUT/"windows_native_before.json")==result["supplementary_pre_sha256"]
    current_expected={p:d["after"] for p,d in result["actual"].items()}
    current_seen=rt.inventory(rt.ROOT/p for p in current_expected)
    assert current_expected==current_seen
    expected=result["target_unanchored_180_all_pre_and_after"]
    assert expected==rt.inventory(rt.ROOT/p for p in expected)
    old_lock=read(FIRST/"runtime_environment_lock.json")
    assert rt.digest(Path(old_lock["base_interpreter"]))==old_lock["base_interpreter_sha256"]
    return len(prior["files"]),len(current_seen)


def check_images():
    from PIL import Image,ImageStat
    results={}
    dirs=[FIRST]
    if (REPLAY/"figure_layout_checks.json").is_file():
        dirs.append(REPLAY)
    for folder in dirs:
        audit={row["file"]:row for row in read(folder/"figure_layout_checks.json")}
        result={}
        for p in sorted((folder/"figures").glob("*.png")):
            with Image.open(p) as im:
                im.verify()
            with Image.open(p) as im:
                im.load()
                assert max(abs(x-300) for x in im.info["dpi"])<.1
                assert max(ImageStat.Stat(im.convert("RGB")).stddev)>4
                assert not audit[p.name]["overlap"]
                result[p.name]={"size":list(im.size),"dpi":im.info["dpi"]}
        assert len(result)==5 and result.keys()==audit.keys()
        results["first" if folder==FIRST else "replay"]=result
    return results


def report(result):
    anchor=read(OUT/"historical_anchors.json")
    pre=read(SNAPSHOT)
    status=read(OUT/"replay_status.json")
    first=read(FIRST/"runtime_environment_lock.json")
    original_only=len(anchor["first_v2_without_known_historical_anchor"])
    matching=len(result["target_unanchored_180_seen"])
    exceptions=result["absent_from_pre_snapshot"]
    changed_inputs=result["differences"]
    phases=[f"| {k} | {v['record_count']} | {v['old_unanchored_seen']} | {v['status']} |"
            for k,v in result["phases"].items()]
    noteworthy=[(k,v) for k,v in result["replay_artifacts"].items() if v["status"]=="different"]
    differences=[f"| {k} | {v.get('differences_beyond_tolerance','逐数组或逐像素')} | {v.get('max_absolute_scalar_difference','见 JSON')} |"
                 for k,v in noteworthy]
    rows=[f"| {k} | {v['fts_frozen_inputs_sha256']} | 当前与首轮补录一致 |" for k,v in anchor["files"].items()]
    missing=[f"- {name}" for name in exceptions] or ["- 无"]
    runtime_counts=read(OUT/"windows_native_before.json")["file_count"]
    body=f"""# 405–905 nm 光机 v2 生产前取证补遗

三份晚补科研文件通过 2026-12-08 冻结清单建立历史锚点。首轮主清单和报告保持原字节。原包仍有 {original_only} 个 Python 环境文件缺首轮生产前封存证明。隔离复现把实际读到的其中 {matching} 项纳入新的生产前快照比对。

[四项阻断压缩核对表](BLOCKER_CHECKS.md) · [三种热机制的正负温差附表](thermal_gate_brackets.csv) · [逐文件复现比较](replay_after.json)

## 三类取证

| 证据 | 范围与时间 |
| --- | --- |
| 首轮直接快照 | {anchor['first_v2_direct_count']:,} 项。首轮运行锁的前、后和本次现盘哈希均一致。原清单自身 SHA-256 为 {OLD_SEAL}。 |
| 旧封存交叉锚定 | 首轮记录的 {anchor['first_v2_stage_b_historical_count']} 个历史匹配继续保留。另补 3 项 2026-12-08 FTS frozen_inputs 记录。Stage B 在 {anchor['stage_b_snapshot_utc']} 的前置快照独立登记同一 FTS 清单哈希。 |
| 本次直接前置取证 | {pre['utc_completed']} 完成当前复现前快照。主快照 {pre['file_count']:,} 个候选文件，另有独立完成的 System32 {runtime_counts:,} 个 DLL 预快照。两份快照在复现前均已封存。 |
| 首轮无已知历史记录 | {original_only} 项 Python 环境文件为 {178} 个 vtkmodules 文件、vtk.py 和 typing_extensions.py。保留原缺口。 |

| 旧封存晚补文件 | FTS SHA-256 | 交叉核对 |
| --- | --- | --- |
{chr(10).join(rows)}

FTS 清单 {anchor['fts_manifest_sha256']} 与旧交接及 Stage B 前置快照一致。Stage B 前置快照自身 SHA-256 为 {anchor['stage_b_pre_snapshot_sha256']}。

## 独立复现与比较

源码沿用原封存入口，内存仅重定向统一输出根。原指定解释器从戳记的归档路径加载 Optiland 0.6.1。源码树 SHA-256 为 {first['optiland_source_tree_sha256']}。每个子进程以 BLAS 单线程运行。第二层以原始封存的传递 NPZ 固定输入，同时独立重建第一层传递契约并逐数组核对。此安排保留原物理工况。

| 阶段 | 实际打开文件、导入模块和映射 DLL 联合集合 | 首轮 180 项中本阶段出现数 | 退出码 |
| --- | ---: | ---: | ---: |
{chr(10).join(phases)}

实际输入集合 {result['path_count']:,} 项，其中 {result['actual_match_count']:,} 项有本次前置快照，且读后与现盘相等。实际输入哈希差异 {len(changed_inputs)} 项。未进入预快照的实际路径见下列清单。初始冻结 {result['initial_frozen_match_count']:,} 项及原封存产物同时复核一致。

{chr(10).join(missing)}

预快照候选集合保留原始完整记录。后置核对针对实际读入及映射集合、首轮冻结和 180 项补证目标进行。工作站宿主内核状态、内存页和第三方未读取文件超出数值复现主张。

在可比较产物中，严格字节相同 {result['artifact_counts'].get('identical',0)} 项，非字节相同但按相对/绝对 $10^{{-9}}$ 规则等效 {result['artifact_counts'].get('equivalent',0)} 项。复现运行时间字段单独记录。阶段完整退出码见 replay_status.json，真实命令、UTC 和逐阶段依赖见 logs/ 与 reads/。

| 超出默认数值或类别比较容差的产物 | 超限标量或类别计数 | 标量最大绝对差 |
| --- | ---: | ---: |
{chr(10).join(differences) if differences else "| 无 | 0 | 0 |"}

第一层与第二层的工作区和判定范围见 [四项阻断复核](BLOCKER_CHECKS.md)。4b 空间串扰超过 5 nm 的敏感度结果继续保留。台架 L3 待验。

## 双代完整只读验真入口

因在代码与结果目录下新增 `provenance_followup/` 子目录，首轮根目录 `verify_readonly.py` 的全目录等集断言不再适用。双代完整只读验真入口为 `work/02_analysis_code/visnir_405_905_optiland_3d_20261225_v2/provenance_followup/seal_followup.py verify`（需使用指定解释器 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B` 及单线程环境变量），该入口在禁用写入的审计钩子下同时核验首轮 `manifest_sha256.json`（逐字节不变）与本补遗 `followup_manifest_sha256.json`、全部冻结与复现输入、零字节码/原生缓存以及双代 5 幅 300 dpi 图件。
"""
    SUMMARY.write_text(body,encoding="utf-8",newline="\n")


def seal():
    if MANIFEST.exists():
        raise FileExistsError(MANIFEST)
    result=read(OUT/"replay_after.json")
    validate_stages(result)
    check_images()
    report(result)
    files=rt.inventory(file_set())
    rt.write_json(MANIFEST,{"utc":rt.utc(),"command":sys.orig_argv,"algorithm":"SHA-256",
                            "old_manifest_sha256":OLD_SEAL,"files":files},mode="x")
    print("SEALED",len(files),rt.digest(MANIFEST),flush=True)


def verify():
    assert sys.flags.dont_write_bytecode and Path(sys.executable).resolve()==rt.PYTHON.resolve()
    sys.addaudithook(reject)
    before={p:(p.stat().st_size,p.stat().st_mtime_ns) for p in file_set()}
    manifest=read(MANIFEST)
    assert manifest["files"]==rt.inventory(p for p in file_set() if p!=MANIFEST)
    result=read(OUT/"replay_after.json")
    old_seen,current=validate_stages(result)
    images=check_images()
    after={p:(p.stat().st_size,p.stat().st_mtime_ns) for p in file_set()}
    assert before==after
    cache_files=[rt.key(p) for p in after.keys() if p.suffix in (".pyc",".pyo",".nbc",".nbi")]
    assert not cache_files,cache_files
    print(__import__("json").dumps({"verified_utc":rt.utc(),"command":sys.orig_argv,
          "new_manifest_items":len(manifest["files"]),"new_manifest_sha256":rt.digest(MANIFEST),
          "first_manifest_sha256":OLD_SEAL,"first_manifest_items":old_seen,"frozen":result["initial_frozen_match_count"],
          "replay_actual_inputs_match_before_after_now":result["actual_match_count"],"replay_actual_inputs":current,
          "missing_pre":result["absent_from_pre_snapshot"],"input_differences":len(result["differences"]),
          "mtime_and_size_equal_file_count":len(before),"writes_blocked":True,"bytecode_or_native_cache_files":len(cache_files),
          "images":images},ensure_ascii=False),flush=True)


if __name__=="__main__":
    {"seal":seal,"verify":verify}[sys.argv[1]]()
