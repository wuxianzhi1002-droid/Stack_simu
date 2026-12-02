"use strict";
const $=id=>document.getElementById(id),form=$("parameters");
let defaults,current,currentId="reference",activeId=null,running=false,boundsDefault;
const colors=["#225dc4","#d95840","#16846b","#8b5cc4","#c58c16"];
async function api(path,options){const r=await fetch(path,options);const x=await r.json();if(!r.ok)throw Error(x.error||r.status);return x;}
function error(message){$("error").textContent=message||"";$("error").hidden=!message;}
function fill(p){for(const [k,v] of Object.entries(p))if(form.elements.namedItem(k))form.elements.namedItem(k).value=v;}
function params(){const p={...defaults};for(const [k,v] of new FormData(form))p[k]=["mode","profile","roi_layout","check_level"].includes(k)?v:Number(v);return p;}
function bounds(){const result={};for(const k of Object.keys(boundsDefault))result[k]=[Number($("lo_"+k).value),Number($("hi_"+k).value)];return result;}
function resetBounds(){for(const [k,v] of Object.entries(boundsDefault)){ $("lo_"+k).value=v[0];$("hi_"+k).value=v[1];}}
function busy(value){running=value;for(const id of ["run","reset","inverseCurrent","inverseUpload","resetBounds"])$(id).disabled=value;$("cancel").hidden=!value;$("progressCard").hidden=!value;for(const x of document.querySelectorAll("#boundsFields input"))x.disabled=value;}
async function display(r,id){
 current=r;currentId=id;const p=r.parameters,archived=r.checks.status==="archived";
 $("gapMetric").textContent=p.gap_um.toFixed(9)+" μm";$("bandMetric").textContent=r.wavelength_nm[0]+"–"+r.wavelength_nm.at(-1)+" nm";
 $("pointMetric").textContent=r.wavelength_nm.length+"点 / ROI · 五ROI · "+p.output_step_nm+" nm";
 $("timeMetric").textContent=r.elapsed_seconds==null?"历史参考":r.elapsed_seconds.toFixed(1)+" s";$("timeCaption").textContent=archived?"非当前表单新计算":"云GPU计算；任务排队/传输时间另见任务记录";
 $("dataStatus").textContent=archived?"历史参考谱 · 非新计算":r.inverse_summary?"近似反演完成 · 非精度认证":"云GPU新光谱 · 工程参考";
 $("dataStatus").classList.add("dirty");$("traceLabel").textContent="修正OAP光场 · "+(r.inverse_summary?"近似拟合预测":"五ROI光谱");
 $("checks").textContent=r.checks.description;$("warnings").replaceChildren(...r.warnings.map(t=>{const li=document.createElement("li");li.textContent=t;return li;}));
 $("resultParameters").textContent=JSON.stringify({parameters:p,inverse_bounds:r.inverse_summary?.inverse_bounds,kernel_version:r.kernel_version,validation:r.validation,provenance:r.provenance,numerical_report:r.numerical_report},null,2);
 $("chartCaption").textContent=archived?"2026-10-21修正OAP历史谱；修改参数后点击计算才会生成新谱":"云主机GPU · 修正OAP固定原生输入 · 无人为随机噪声";
 const traces=r.roi_channels.map((c,i)=>({x:r.wavelength_nm,y:c.spectrum,name:c.id,mode:"lines",type:"scatter",line:{color:colors[i],width:1}}));
 await Plotly.react("chart",traces,{margin:{l:65,r:20,t:35,b:50},xaxis:{title:"波长 / nm"},yaxis:{title:"归一化反射观测量"},legend:{orientation:"h"}},{responsive:true,displaylogo:false});
 $("roiTable").textContent="ROI  x / μm   y / μm   输入/拟合几何间隙 / μm\n"+r.roi_channels.map(c=>[c.id,c.x_um,c.y_um,c.center_gap_um.toFixed(7)].join("   ")).join("\n");
 $("roiLayoutStatus").textContent="固定五ROI · 非独立测量";$("roiMap").innerHTML='<circle cx="140" cy="140" r="110" fill="#f3f5f8" stroke="#b5c2d5"/>'+r.roi_channels.map((c,i)=>'<circle cx="'+(140+c.x_um*.22)+'" cy="'+(140-c.y_um*.22)+'" r="22" fill="'+colors[i]+'" fill-opacity=".2" stroke="'+colors[i]+'"/>').join("");
 $("inverseCard").hidden=!r.inverse_summary;
 if(r.inverse_summary){const s=r.inverse_summary;$("inverseSummary").textContent=JSON.stringify({best:s.best,search_bounds:s.inverse_bounds,rows:s.rows,seconds:s.total_seconds,limits:s.conclusions_limit},null,2);await Plotly.react("residualChart",r.roi_channels.map((c,i)=>({x:r.wavelength_nm,y:r.residual_spectra[i],name:c.id,mode:"lines",line:{color:colors[i],width:1}})),{margin:{l:65,r:20,t:25,b:45},xaxis:{title:"波长/nm"},yaxis:{title:"预测−观测"}},{responsive:true});}
 for(const id of ["downloadCsv","downloadJson","downloadNpz"])$(id).disabled=false;
}
async function watch(id){activeId=id;busy(true);try{while(true){const j=await api('/api/gpu/jobs/'+id);$("progressMessage").textContent=j.message;$("progressPercent").textContent=j.progress+"%";$("progressBar").value=j.progress;if(j.state==="done"){await display(await api('/api/gpu/jobs/'+id+'/result'),id);return;}if(j.state==="error")throw Error(j.message);if(j.state==="cancelled")return;await new Promise(r=>setTimeout(r,3000));}}finally{busy(false);activeId=null;}}
form.addEventListener('submit',async e=>{e.preventDefault();if(running||!form.reportValidity())return;error("");try{const j=await api('/api/gpu/jobs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({kind:'simulate',parameters:params()})});await watch(j.id);}catch(e){error(e.message);}});
async function invert(upload){if(running)return;error("");try{let j;if(upload){const file=$("inverseFile").files[0];if(!file)throw Error('请选择本内核完整五ROI原始光谱');const body=new FormData();body.append('file',file);body.append('inverse_bounds',JSON.stringify(bounds()));j=await api('/api/gpu/upload-inverse',{method:'POST',body});}else{if(!current||current.inverse_summary)throw Error('请选择原始光谱，不能拟合自身预测');const observed={validation:current.validation,wavelength_nm:current.wavelength_nm,spectra:current.roi_channels.map(c=>c.spectrum),roi_ids:current.roi_channels.map(c=>c.id),roi_centers_um:current.roi_channels.map(c=>[c.x_um,c.y_um])};j=await api('/api/gpu/jobs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({kind:'invert_unknown',observations:observed,inverse_bounds:bounds()})});}await watch(j.id);}catch(e){error(e.message);}}
$("inverseCurrent").onclick=()=>invert(false);$("inverseUpload").onclick=()=>invert(true);$("resetBounds").onclick=resetBounds;$("reset").onclick=()=>fill(defaults);
$("cancel").onclick=async()=>{if(activeId)try{await api('/api/gpu/jobs/'+activeId+'/cancel',{method:'POST'});}catch(e){error(e.message);}};
for(const [id,kind] of [["downloadCsv","csv"],["downloadJson","json"],["downloadNpz","npz"]])$(id).onclick=()=>{location.href='/api/gpu/jobs/'+currentId+'/download/'+kind;};
$("zoomFull").onclick=()=>Plotly.relayout('chart',{'xaxis.autorange':true,'yaxis.autorange':true});$("zoomDetail").onclick=()=>Plotly.relayout('chart',{'xaxis.range':[399,401]});
$("comparePlane").disabled=true;$("comparePrevious").disabled=true;
(async()=>{try{defaults=await api('/api/defaults');fill(defaults);const editable=new Set(['gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm','start_nm','stop_nm']);for(const e of form.elements)if(e.name){if(!editable.has(e.name)){e.disabled=true;e.title='绑定修正OAP原生光场/仪器';}else{e.step='any';if(e.name.startsWith('beta')){e.min=-.05;e.max=.05;}}}$("modelHint").textContent='固定原生光场、名义有限源、完整二维空间传播与严格ILS；不使用旧理想入射内核。';$("numericalEstimate").textContent='N512 / W1.6mm；pupil128×512；ROI24×96；实际原生响应节点5nm，并保留独立留出。';const c=await api('/api/inverse/contract');boundsDefault=c.default_bounds;$("boundsHint").textContent=c.limits;for(const k of c.parameter_names){const label=document.createElement('label');label.className='field';label.textContent=k+' 搜索下限 / 上限';for(const side of ['lo','hi']){const e=document.createElement('input');e.type='number';e.step='any';e.id=side+'_'+k;e.setAttribute('aria-label',k+(side==='lo'?'下限':'上限'));label.append(e);}$("boundsFields").append(label);}resetBounds();await display(await api('/api/reference'),'reference');const a=await api('/api/gpu/active');if(a.jobs.length)await watch(a.jobs[0].id);}catch(e){error(e.message);}})();
