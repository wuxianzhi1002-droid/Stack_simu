from pathlib import Path
import json,hashlib
O=Path(__file__).resolve().parent
TEMPLATE=r"""<div id="echelle-orbit-20261118">
  <h3>五光纤光谱仪 · 三维结构</h3>
  <div class="viz-controls">
    <label class="form-label">观察区域<select class="form-select" data-ui="focus"><option value="all">完整光路</option><option value="upstream">往返准直与中继</option><option value="blue">蓝臂局部</option><option value="red">红臂局部</option></select></label>
    <label class="form-label">视角<select class="form-select" data-ui="view"><option value="orbit">三维斜视</option><option value="top">俯视 X–Y</option><option value="side">侧视 Y–Z</option><option value="end">端视 X–Z</option></select></label>
    <label class="form-label">光纤<select class="form-select" data-ui="fiber"><option value="0">全部五纤</option><option value="1">光纤 1</option><option value="2">光纤 2</option><option value="3">光纤 3</option><option value="4">光纤 4</option><option value="5">光纤 5</option></select></label>
    <label class="form-label">光线<select class="form-select" data-ui="arm"><option value="all">双臂</option><option value="blue">仅蓝臂</option><option value="red">仅红臂</option><option value="none">隐藏光线</option></select></label>
  </div>
  <div class="viz-row">
    <label class="form-check"><input class="form-check-input" type="checkbox" data-ui="edges"><span class="form-check-label">显示角度边界光线</span></label>
    <label class="form-check"><input class="form-check-input" type="checkbox" checked data-ui="labels"><span class="form-check-label">元件编号</span></label>
    <label class="form-label">曲面不透明度 <span class="tabular-nums" data-ui="alpha-text">15%</span><input class="form-range" type="range" min="0" max="60" value="15" step="5" data-ui="alpha" aria-label="曲面不透明度"></label>
  </div>
  <canvas class="cursor-interaction" data-ui="canvas" role="img" aria-label="可旋转的真实三维光学曲面与已存光线，坐标单位毫米。拖动旋转，滚轮缩放，右键或按住 Shift 拖动平移。">当前浏览器需要支持 Canvas 才能显示三维布局。</canvas>
  <div class="viz-row text-small text-muted"><span>拖动旋转 · 滚轮缩放 · 右键 / Shift 拖动平移</span><span>等比例 · mm · 零新增追迹</span></div>
  <div class="text-small" data-ui="detail" aria-live="polite">点击编号查看元件名称与全局坐标。</div>
  <details><summary>元件显隐与名称</summary><div class="parts" data-ui="parts"></div></details>
  <span data-ui="palette" aria-hidden="true" hidden></span>
  <script type="application/json" data-ui="data">__SCENE_DATA__</script>
</div>
<style>
#echelle-orbit-20261118{color:var(--foreground)}
#echelle-orbit-20261118 canvas{display:block;width:100%;height:clamp(390px,72vw,580px);touch-action:none}
#echelle-orbit-20261118 .parts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:8px;margin-top:12px}
#echelle-orbit-20261118 details{margin-top:12px}
</style>
<script>
(()=>{
'use strict';
const root=document.getElementById('echelle-orbit-20261118');
const q=k=>root.querySelector('[data-ui="'+k+'"]');
const data=JSON.parse(q('data').textContent),canvas=q('canvas'),ctx=canvas.getContext('2d');
const names={1:'伪狭缝像面（理想入口中继）',2:'主准直镜（去程、回程共用）',3:'阶梯光栅',4:'折转镜 / 中间像面',5:'反射式瞳中继镜',6:'理想薄分色面',7:'蓝臂 CaF2 棱栅',8:'蓝臂理想相机参考口径',9:'蓝臂 CCD',10:'红臂 CaF2 棱栅',11:'红臂理想相机参考口径',12:'红臂 CCD'};
const center=data.centers;
let state={yaw:-.90,pitch:.48,zoom:1,pan:[0,0],focus:'all',view:'orbit',fiber:'0',arm:'all',edges:false,labels:true,alpha:.15,hidden:[]};
let W=0,H=0,base=1,pivot=[0,0,0],hover=0,selected=0,labels=[],revision=0,theme={},pending=false;
const unit=v=>{const n=Math.hypot(...v);return v.map(x=>x/n)},dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),sub=(a,b)=>a.map((x,i)=>x-b[i]);
let right,up,eye;
function basis(){const a=state.yaw,b=state.pitch;eye=[Math.cos(b)*Math.cos(a),Math.cos(b)*Math.sin(a),Math.sin(b)];right=[-Math.sin(a),Math.cos(a),0];up=[-Math.sin(b)*Math.cos(a),-Math.sin(b)*Math.sin(a),Math.cos(b)];}
function project(p){const v=sub(p,pivot),s=base*state.zoom;return [W/2+state.pan[0]+s*dot(v,right),H/2+state.pan[1]-s*dot(v,up),dot(v,eye)];}
function palette(){const el=q('palette');const get=n=>{el.style.color='var('+n+')';return getComputedStyle(el).color;};theme={fg:get('--foreground'),muted:get('--muted-foreground'),border:get('--border'),bg:get('--background'),blue:get('--viz-series-1'),red:get('--viz-series-2'),green:get('--viz-series-3')};}
function focusPoints(){let cs=data.components;if(state.focus==='upstream')cs=cs.filter(c=>c.id<=5);if(state.focus==='blue')cs=cs.filter(c=>c.id>=7&&c.id<=9);if(state.focus==='red')cs=cs.filter(c=>c.id>=10);return cs.flatMap(c=>c.b);}
function fit(){basis();const pts=focusPoints(),lo=[0,1,2].map(i=>Math.min(...pts.map(p=>p[i]))),hi=[0,1,2].map(i=>Math.max(...pts.map(p=>p[i])));pivot=lo.map((x,i)=>(x+hi[i])/2);const a=pts.map(p=>sub(p,pivot)),x=a.map(v=>dot(v,right)),y=a.map(v=>dot(v,up));base=Math.min((W-90)/Math.max(1,Math.max(...x)-Math.min(...x)),(H-90)/Math.max(1,Math.max(...y)-Math.min(...y)));state.zoom=1;state.pan=[0,0];}
function surfaceColor(c){return c.id>=7&&c.id<=9?theme.blue:c.id>=10?theme.red:c.id===6?theme.green:theme.muted;}
function line3(a,b,color,width=1,alpha=1,dash=false){const x=project(a),y=project(b);return {type:'line',p:[x,y],z:(x[2]+y[2])/2,color,width,alpha,dash};}
function save(){if(window.openai?.setWidgetState)window.openai.setWidgetState({modelContent:{focus:state.focus,fiber:state.fiber,arm:state.arm,hidden_elements:state.hidden},privateContent:{...state}}).catch(()=>{});}
function sync(){for(const k of ['focus','view','fiber','arm'])q(k).value=state[k];for(const k of ['edges','labels'])q(k).checked=state[k];q('alpha').value=Math.round(state.alpha*100);q('alpha-text').textContent=Math.round(state.alpha*100)+'%';for(const cb of q('parts').querySelectorAll('input'))cb.checked=!state.hidden.includes(Number(cb.value));}
function restore(s){if(!s?.privateContent)return;const p=s.privateContent;if(!['all','upstream','blue','red'].includes(p.focus))return;for(const k of Object.keys(state)){if(p[k]!==undefined)state[k]=p[k];}state.hidden=state.hidden.filter(x=>Number.isInteger(x)&&x>=1&&x<=12);sync();basis();const z=state.zoom,pan=state.pan;fit();state.zoom=z;state.pan=pan;request();}
function request(){if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;draw();});}}
function detail(n){if(n){q('detail').textContent=String(n).padStart(2,'0')+' '+names[n]+' · 中心 X '+center[n][0].toFixed(2)+' / Y '+center[n][1].toFixed(2)+' / Z '+center[n][2].toFixed(2)+' mm';}else{q('detail').textContent='点击编号查看元件名称与全局坐标。';}}
function draw(){
 basis();revision++;const scale=window.devicePixelRatio||1;ctx.setTransform(scale,0,0,scale,0,0);ctx.clearRect(0,0,W,H);let primitives=[];
 for(const c of data.components){if(state.hidden.includes(c.id))continue;const color=surfaceColor(c);if(state.alpha>0){const vv=c.v.map(project);for(const face of c.f){const p=face.map(i=>vv[i]);primitives.push({type:'face',p,z:p.reduce((s,p)=>s+p[2],0)/p.length,color,alpha:state.alpha});}}
  for(let j=1;j<c.b.length;j++)primitives.push(line3(c.b[j-1],c.b[j],color,c.kind==='detector'?1.8:1.2,1,c.kind==='ideal'));
  for(const edge of c.links)primitives.push(line3(edge[0],edge[1],color,1,.8));
 }
 const rays=data.rays.filter(r=>(state.edges||r.chief)&&(state.fiber==='0'||r.fiber===Number(state.fiber))&&(state.arm==='all'||state.arm===r.arm));
 for(const r of rays){const color=r.arm==='blue'?theme.blue:theme.red;const start=state.focus==='blue'||state.focus==='red'?5:0,end=state.focus==='upstream'?6:r.p.length;if((state.focus==='blue'||state.focus==='red')&&r.arm!==state.focus)continue;for(let i=start+1;i<end;i++)primitives.push(line3(r.p[i-1],r.p[i],color,r.chief?1.3:.65,r.chief?.68:.16));}
 primitives.sort((a,b)=>a.z-b.z);
 ctx.save();ctx.beginPath();ctx.rect(0,0,W,H);ctx.clip();
 for(const a of primitives){ctx.globalAlpha=a.alpha;ctx.beginPath();ctx.moveTo(a.p[0][0],a.p[0][1]);for(let j=1;j<a.p.length;j++)ctx.lineTo(a.p[j][0],a.p[j][1]);if(a.type==='face'){ctx.closePath();ctx.fillStyle=a.color;ctx.fill();}else{ctx.strokeStyle=a.color;ctx.lineWidth=a.width;ctx.setLineDash(a.dash?[4,4]:[]);ctx.stroke();}}
 ctx.restore();ctx.globalAlpha=1;ctx.setLineDash([]);ctx.font='12px '+getComputedStyle(root).fontFamily;labels=[];
 if(state.labels){
  const used=[];const ids=Object.keys(center).map(Number).filter(n=>!state.hidden.includes(n));
  for(const n of ids){const p=project(center[n]);if(p[0]<0||p[0]>W||p[1]<0||p[1]>H)continue;let best=[p[0]+18,p[1]-18],found=false;
   for(const rad of [23,43,63,83]){for(const [dx,dy] of [[1,-1],[-1,-1],[1,1],[-1,1],[0,-1],[0,1],[1,0],[-1,0]]){const x=p[0]+dx*rad,y=p[1]+dy*rad;if(x<19||x>W-19||y<19||y>H-28)continue;if(used.every(a=>Math.hypot(a[0]-x,a[1]-y)>32)){best=[x,y];found=true;break;}}if(found)break;}
   used.push(best);labels.push({id:n,x:best[0],y:best[1]});ctx.beginPath();ctx.moveTo(p[0],p[1]);ctx.lineTo(...best);ctx.strokeStyle=theme.border;ctx.lineWidth=1;ctx.stroke();ctx.beginPath();ctx.arc(...best,13,0,2*Math.PI);ctx.fillStyle=theme.bg;ctx.fill();ctx.strokeStyle=(hover===n||selected===n)?theme.fg:theme.border;ctx.stroke();ctx.fillStyle=theme.fg;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(n,...best);
  }
 }
 // Rotating orientation triad and true-length scale bar.
 const axisOrigin=[40,H-42],axes=[[1,0,0],[0,1,0],[0,0,1]];ctx.strokeStyle=theme.muted;ctx.fillStyle=theme.fg;ctx.lineWidth=1;
 for(let i=0;i<3;i++){const dx=dot(axes[i],right)*30,dy=-dot(axes[i],up)*30;ctx.beginPath();ctx.moveTo(...axisOrigin);ctx.lineTo(axisOrigin[0]+dx,axisOrigin[1]+dy);ctx.stroke();ctx.fillText('XYZ'[i],axisOrigin[0]+dx*1.35,axisOrigin[1]+dy*1.35);}
 const target=70/(base*state.zoom),power=Math.pow(10,Math.floor(Math.log10(target))),length=[1,2,5,10].map(x=>x*power).filter(x=>x<=target).pop()||power;const px=length*base*state.zoom;
 ctx.beginPath();ctx.moveTo(W-24-px,H-27);ctx.lineTo(W-24,H-27);ctx.stroke();ctx.textAlign='right';ctx.fillText(length.toLocaleString()+' mm',W-24,H-43);
 canvas.dataset.renderRevision=String(revision);canvas.dataset.visibleRays=String(rays.length);canvas.dataset.visibleComponents=String(data.components.filter(c=>!state.hidden.includes(c.id)).length);
}
for(const n of Object.keys(names).map(Number)){const label=document.createElement('label');label.className='form-check';const input=document.createElement('input');input.className='form-check-input';input.type='checkbox';input.checked=true;input.value=n;const span=document.createElement('span');span.className='form-check-label';span.textContent=String(n).padStart(2,'0')+' '+names[n];label.append(input,span);q('parts').append(label);input.addEventListener('change',()=>{state.hidden=input.checked?state.hidden.filter(x=>x!==n):[...state.hidden,n];request();save();});}
for(const k of ['fiber','arm'])q(k).addEventListener('change',()=>{state[k]=q(k).value;request();save();});
for(const k of ['edges','labels'])q(k).addEventListener('change',()=>{state[k]=q(k).checked;request();save();});
q('alpha').addEventListener('input',()=>{state.alpha=Number(q('alpha').value)/100;q('alpha-text').textContent=q('alpha').value+'%';request();});q('alpha').addEventListener('change',save);
q('focus').addEventListener('change',()=>{state.focus=q('focus').value;fit();request();save();});
q('view').addEventListener('change',()=>{state.view=q('view').value;const poses={orbit:[-.9,.48],top:[-Math.PI/2,Math.PI/2-.0001],side:[0,0],end:[-Math.PI/2,0]};[state.yaw,state.pitch]=poses[state.view];fit();request();save();});
const touches=new Map();let last=null,motion=0,press=null;
canvas.addEventListener('contextmenu',e=>e.preventDefault());
canvas.addEventListener('pointerdown',e=>{canvas.setPointerCapture(e.pointerId);touches.set(e.pointerId,{x:e.clientX,y:e.clientY});press={x:e.clientX,y:e.clientY};last={x:e.clientX,y:e.clientY,pan:e.button===2||e.shiftKey};motion=0;});
canvas.addEventListener('pointermove',e=>{
 if(!touches.has(e.pointerId)){const box=canvas.getBoundingClientRect(),x=e.clientX-box.left,y=e.clientY-box.top,n=labels.find(p=>Math.hypot(x-p.x,y-p.y)<18)?.id||0;if(n!==hover){hover=n;detail(n||selected);request();}return;}
 const before=[...touches.values()];touches.set(e.pointerId,{x:e.clientX,y:e.clientY});const after=[...touches.values()];
 if(after.length===2&&before.length===2){const dist=a=>Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y);const d=dist(before);if(d>1)state.zoom=Math.max(.15,Math.min(35,state.zoom*dist(after)/d));state.pan[0]+=(after[0].x+after[1].x-before[0].x-before[1].x)/2;state.pan[1]+=(after[0].y+after[1].y-before[0].y-before[1].y)/2;motion+=10;
 }else if(last){const dx=e.clientX-last.x,dy=e.clientY-last.y;motion+=Math.hypot(dx,dy);if(last.pan){state.pan[0]+=dx;state.pan[1]+=dy;}else{state.yaw-=dx*.007;state.pitch=Math.max(-Math.PI/2+.0001,Math.min(Math.PI/2-.0001,state.pitch+dy*.007));state.view='orbit';q('view').value='orbit';}}
 last={x:e.clientX,y:e.clientY,pan:last?.pan};request();
});
function release(e){touches.delete(e.pointerId);if(motion<5&&press){const b=canvas.getBoundingClientRect(),n=labels.find(p=>Math.hypot(e.clientX-b.left-p.x,e.clientY-b.top-p.y)<18)?.id||0;selected=n;detail(n);request();}last=null;press=null;save();}
canvas.addEventListener('pointerup',release);canvas.addEventListener('pointercancel',release);
let zoomTimer;canvas.addEventListener('wheel',e=>{e.preventDefault();state.zoom=Math.max(.15,Math.min(35,state.zoom*Math.exp(-e.deltaY*.0015)));request();clearTimeout(zoomTimer);zoomTimer=setTimeout(save,250);},{passive:false});
function resize(){const b=canvas.getBoundingClientRect(),ratio=window.devicePixelRatio||1;W=b.width;H=b.height;canvas.width=Math.round(W*ratio);canvas.height=Math.round(H*ratio);fit();request();}
new ResizeObserver(resize).observe(canvas);new MutationObserver(()=>{palette();request();}).observe(document.documentElement,{attributes:true,attributeFilter:['class','style','data-theme']});
palette();basis();resize();restore(window.openai?.widgetState);
window.addEventListener('openai:set_globals',e=>restore(e.detail?.globals?.widgetState));
})();
</script>
"""
data=(O/'compact_geometry_and_saved_rays.json').read_text(encoding='utf-8').strip()
fragment=TEMPLATE.replace('__SCENE_DATA__',data)
assert len(fragment.encode('utf-8'))<1_000_000
(O/'echelle-interactive-layout.html').write_text(fragment,encoding='utf-8')
(O/'viewer_runtime.js').write_text(fragment.rsplit('<script>',1)[1].split('</script>',1)[0],encoding='utf-8')
print('fragment_bytes',len(fragment.encode('utf-8')))
