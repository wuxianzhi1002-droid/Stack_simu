"""Mechanical upgrade of the two web adapters, not frozen physical kernels."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def replace(text, old, new):
    if old not in text:
        raise RuntimeError('Missing expected source: ' + old[:100])
    return text.replace(old, new)


for name in ('optical_spectrum_web_gpu_20261011', 'optical_spectrum_web_unknown_film_20261011'):
    folder = ROOT/'work/02_analysis_code'/name
    path = folder/'remote_tasks.py'
    s = path.read_text(encoding='utf-8')
    s = replace(s, 'def script(kind,remote_folder):', '''GPU_POLICIES = {'available_first': 'gpu_5090,gpu_4090', 'only_5090': 'gpu_5090', 'only_4090': 'gpu_4090'}

def validate_gpu_policy(value):
    if value not in GPU_POLICIES: raise ValueError('未知GPU资源策略；仅允许优先可用、只用5090、只用4090')
    return value

def script(kind,remote_folder,gpu_policy='available_first'):
    partition=GPU_POLICIES[validate_gpu_policy(gpu_policy)]''')
    s = replace(s, "'--qualification',QUALIFICATION", "'--qualification',remote_folder+'/device_qualification.json'")
    s = replace(s, '#SBATCH --partition=gpu_5090', '#SBATCH --partition={partition}')
    s = replace(s, '"$PYTHON" {runner} {command}', '''"$PYTHON" {remote_folder}/web_device_gate.py --original {QUALIFICATION} --output {remote_folder}/device_qualification.json --code {CODE}
"$PYTHON" {runner} {command}''')
    s = replace(s, "(folder/'job.sbatch').write_text(script(job['kind'],remote_folder)", "put(ROOT/'work/02_analysis_code/multi_roi_gpu_20261010/web_device_gate.py',remote_folder+'/web_device_gate.py')\n            (folder/'job.sbatch').write_text(script(job['kind'],remote_folder,job.get('gpu_policy','available_first'))")
    s = replace(s, "for name in ['stdout.log','stderr.log']: get", "get(remote_folder+'/device_qualification.json',folder/'device_qualification.json')\n        for name in ['stdout.log','stderr.log']: get")
    s = replace(s, '    return result\n', '''    if (folder/'device_qualification.json').exists():
        device=json.loads((folder/'device_qualification.json').read_text())
        result['gpu_device']=device['runtime']
        result['device_transfer']=device.get('device_transfer',{})
        if device.get('device_transfer',{}).get('status')=='device_transfer_passed':
            result['warnings'].append('当前设备通过缩减波段迁移检查；不等于该设备全波段/当前配置收敛认证。')
    return result
''')
    path.write_text(s, encoding='utf-8', newline='\n')
    path = folder/'app.py'
    s = path.read_text(encoding='utf-8')
    s = replace(s, 'def create(kind,p,observations=None):', "def create(kind,p,observations=None,gpu_policy='available_first'):\n    validate_gpu_policy(gpu_policy)")
    # Keep policy separate from optical parameters and truth isolation.
    s = replace(s, 'from remote_tasks import BASELINE', 'from remote_tasks import validate_gpu_policy,BASELINE')
    s = replace(s, 'job=dict(id=jid,kind=kind,parameters=p,', 'job=dict(id=jid,kind=kind,gpu_policy=gpu_policy,parameters=p,')
    s = replace(s, "body=request.get_json(); p=legacy.validate", "body=request.get_json(); gpu_policy=validate_gpu_policy(body.get('gpu_policy','available_first')); p=legacy.validate")
    # All HTTP create call sites; do not touch definition or other code.
    lines=s.splitlines()
    in_upload=False
    for i,line in enumerate(lines):
        if line=='def upload():': in_upload=True
        if in_upload and line=='    try:':
            lines[i]=line+"\n        gpu_policy=validate_gpu_policy(request.form.get('gpu_policy','available_first'))"
            in_upload=False
        if 'return create(' in line:
            end=line.rfind(')')
            lines[i]=line[:end]+',gpu_policy=gpu_policy'+line[end:]
    path.write_text('\n'.join(lines)+'\n', encoding='utf-8', newline='\n')
    path=folder/'static/index.html'
    s=path.read_text(encoding='utf-8')
    s=replace(s, '远程 RTX5090 · 已验证基线', '远程 GPU · 按资源策略')
    marker='        <label class="field">GPU配置模式'
    s=replace(s, marker, '''        <label class="field">GPU资源策略<select id="gpuPolicy"><option value="available_first">优先可用 · 5090 / 4090</option><option value="only_5090">只用 RTX5090</option><option value="only_4090">只用 RTX4090</option></select></label>
        <p class="hint">优先可用：同一作业允许两个分区，由调度器分配；不保证5090优先。不会自动转CPU，运行中不换卡。新设备先通过迁移检查。</p>
'''+marker)
    s=s.replace('v=20261013-backend-choice','v=20261013-gpu-resource').replace('v=20261012-tilt02','v=20261013-gpu-resource')
    path.write_text(s,encoding='utf-8',newline='\n')
    for js in ['app.js']+(['unknown.js'] if (folder/'static/unknown.js').exists() else []):
        path=folder/'static'/js
        s=path.read_text(encoding='utf-8')
        s=s.replace('"inverseModel","gpuMode"','"inverseModel","gpuMode","gpuPolicy"')
        s=replace(s,'body.append("file",file);','body.append("file",file);body.append("gpu_policy",$("gpuPolicy").value);')
        s=s.replace('parameters:p}:p','parameters:p,gpu_policy:$("gpuPolicy").value}:p')
        s=s.replace('parameters,observations})','parameters,observations,gpu_policy:$("gpuPolicy").value})')
        path.write_text(s,encoding='utf-8',newline='\n')
    print('Updated',name)
