"""Retain the original form/layout/CSS, replace outdated backend instructions."""
from settings import *
import shutil
if __name__=='__main__':
    source=HERE.parent/'optical_spectrum_web_unknown_film_20261011/static';target=HERE/'static';target.mkdir(exist_ok=False)
    text=(source/'index.html').read_text(encoding='utf-8')
    form=text[text.index('      <form id="parameters">'):text.index('      <section class="parameter-section">\n        <h2>未知膜厚')]
    # Remove inherited explanatory hints that describe the old ideal source/kernel.
    import re
    form=re.sub(r'<p class="hint">.*?</p>','',form,flags=re.S)
    main=text[text.index('    <main>'):text.index('    </main>')+len('    </main>')]
    main=main.replace('扩展抽查包括6个谱留出点、2个空间加密点及1个pupil/ROI加密点；不含窗口和多程截断收敛。通过抽查不能宣称全波段误差上界、实际光源认证或实验高度精度。',
      '修正OAP原生场固定输入；GH3/GH5及原生谱留出检查随波段执行，GH7仅锚点。3%工程继续门不等于严格场/源积分收敛或实验精度。')
    header='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>修正OAP光谱 · 云GPU · 8769</title><link rel="stylesheet" href="/static/style.css">
<script defer src="/assets/plotly.js"></script><script defer src="/static/app.js?v=cloud-oap-20261021-v1"></script></head><body>
<header class="topbar"><div class="brand"><span class="brand-icon">∿</span><div><strong>修正OAP光场 · 云GPU光谱</strong><span>8769 · 独立云端内核</span></div></div><div class="header-tags"><span class="tag">RTX4090 · 云主机</span><span class="tag">无CPU/旧集群回退</span></div></header>
<div class="workspace"><aside><div class="panel-heading"><h1>光谱生成参数</h1><button id="reset" type="button">恢复名义值</button></div>
<section class="parameter-section"><h2>修正OAP原生光场 + Python空间模型</h2><p class="hint">EQ99X名义有限源；原生光场固定，腔长/倾角/四膜厚与波段可修改。灰色设置绑定当前光场，不会静默换回理想入射。</p>
<p class="hint">全谱通常需数十分钟；可先试400–402nm。单GPU任务含等待最多3500秒；状态未知不是排队，不会重复提交。完成结果自动保存在本地。</p></section>'''
    inverse='''<section class="parameter-section"><h2>七参数近似盲反演 · 云GPU</h2><p class="hint">下方是搜索候选范围，不是光谱生成参数。初始总体、501点腔长粗扫、DE和局部拟合统一使用本次范围；不读生成值或旧拟合初值。扩展范围不代表精度/唯一性认证。</p>
<div id="boundsFields"></div><button id="resetBounds" type="button">恢复默认候选范围</button><p id="boundsHint" class="hint"></p>
<button id="inverseCurrent" type="button">用当前原始光谱反演</button><label class="field">导入本内核的完整五ROI NPZ<input id="inverseFile" type="file" accept=".npz"></label><button id="inverseUpload" type="button">按当前候选范围反演文件</button>
<p class="hint">反演要求200–600nm完整五ROI；窄带不自动补齐。使用原13路径TMM/局部楔角/均匀ROI近似，不是完整空间候选反演。固定seed2026102101、56候选、40代DE、局部最多100次评估。</p></section>'''
    document=header+form+inverse+'</aside>'+main+'</div></body></html>'
    (target/'index.html').write_text(document,encoding='utf-8');shutil.copy2(source/'style.css',target/'style.css')
    shutil.copy2(HERE/'static_app.js',target/'app.js')
    print('Prepared original-layout cloud-only page')
