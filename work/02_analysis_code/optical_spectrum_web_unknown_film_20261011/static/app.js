"use strict";
const form=document.getElementById("parameters");
const $=id=>document.getElementById(id);
let defaults=null, current=null, previous=null, jobId=null, running=false, currentJob=null;
let hasPlot=false;
let gpuBaseline=null, jobPrefix="/api/jobs/", currentPrefix="/api/jobs/";

async function api(url,options){
  const response=await fetch(url,options);
  const data=await response.json();
  if(!response.ok)throw new Error(data.error||("请求失败："+response.status));
  return data;
}
function fill(parameters){
  Object.entries(parameters).forEach(([key,value])=>{if(form.elements.namedItem(key))form.elements.namedItem(key).value=value;});
  updateModel();
}
function values(){
  const p={};
  for(const [key,value] of new FormData(form))p[key]=["mode","profile","check_level","roi_layout"].includes(key)?value:Number(value);
  return p;
}
function setStatus(text,dirty=false){$("dataStatus").textContent=text;$("dataStatus").classList.toggle("dirty",dirty);}
function updateModel(){
  const plane=form.elements.mode.value==="plane";
  document.querySelectorAll(".spatial-only").forEach(element=>element.classList.toggle("spatial-disabled",plane));
  $("modelHint").textContent=plane?"快速计算平行层光谱；几何与接收及谱节点参数不参与此模式。":"连续 pupil 接收；细节点全波段可能需要数十分钟，建议先计算窄波段。";
  const p=values();
  $("numericalEstimate").textContent="Δx ≈ "+(p.window_mm*1000/p.grid).toFixed(3)+" μm；pupil "+(p.pupil_radial*p.pupil_azimuthal).toLocaleString()+" 点；ROI "+(p.roi_radial*p.roi_azimuthal).toLocaleString()+" 点；几何节点约 "+Math.ceil((p.stop_nm-p.start_nm+2)/p.node_step_nm+1)+" 个（含边界余量）。";
  drawRois(p,null);
}
const roiColors=["#225dc4","#d95840","#16846b","#8b5cc4","#c58c16"];
function layoutRois(p){
  const d=p.roi_baseline_um/2;
  const offsets=p.roi_layout==="cross5"&&p.mode==="spatial"?[["C",0,0],["X-",-d,0],["X+",d,0],["Y-",0,-d],["Y+",0,d]]:[["C",0,0]];
  return offsets.map(([id,x,y])=>{x+=p.roi_x_um;y+=p.roi_y_um;return {id,x_um:x,y_um:y,diameter_um:p.roi_um,center_gap_um:p.gap_um+(x*Math.tan(p.beta_x_deg*Math.PI/180)+y*Math.tan(p.beta_y_deg*Math.PI/180)),geometric_delta_gap_nm:1000*(x*Math.tan(p.beta_x_deg*Math.PI/180)+y*Math.tan(p.beta_y_deg*Math.PI/180))};});
}
function drawRois(p,channels){
  const rois=channels||layoutRois(p),scale=220/(p.beam_mm*1000),svg=$("roiMap");
  svg.replaceChildren();
  function shape(tag,attrs,text){const el=document.createElementNS("http://www.w3.org/2000/svg",tag);Object.entries(attrs).forEach(([key,value])=>el.setAttribute(key,value));if(text)el.textContent=text;svg.append(el);}
  shape("circle",{cx:140,cy:140,r:110,fill:"#f3f5f8",stroke:"#b5c2d5","stroke-width":2});
  shape("line",{x1:15,y1:140,x2:265,y2:140,stroke:"#d9e0ea"});shape("line",{x1:140,y1:15,x2:140,y2:265,stroke:"#d9e0ea"});
  rois.forEach((r,j)=>{const cx=140+r.x_um*scale,cy=140-r.y_um*scale;shape("circle",{cx,cy,r:r.diameter_um*scale/2,fill:roiColors[j],"fill-opacity":.15,stroke:roiColors[j],"stroke-width":2});shape("text",{x:cx,y:cy+4,"text-anchor":"middle",fill:roiColors[j],"font-size":12},r.id);});
  shape("text",{x:250,y:155,fill:"#68758b","font-size":11},"+X");shape("text",{x:150,y:23,fill:"#68758b","font-size":11},"+Y");
  $("roiTable").textContent="ROI     x / μm   y / μm    几何间隙 / μm\n"+rois.map(r=>r.id.padEnd(5)+r.x_um.toFixed(1).padStart(9)+r.y_um.toFixed(1).padStart(9)+r.center_gap_um.toFixed(6).padStart(17)).join("\n");
  const airy=.61*p.stop_nm*.001/p.na;
  $("roiLayoutStatus").textContent=(channels?"当前光谱对应布局 · 输入几何":"表单布局预览 · 未计算")+(rois.length>1&&airy>=p.roi_baseline_um/2?" · 注意：小NA可能使ROI严重混合":"");
}
function showError(message){$("error").textContent=message;$("error").hidden=!message;}
function busy(value){
  $("verifiedUnknown").disabled=false;$("pilotObservations").disabled=value;
  running=value;$("run").disabled=value;$("reset").disabled=value;$("cancel").hidden=!value;
  if(value)$("progressCard").hidden=false;
  for(const id of ["inverseCurrent","inverseUpload","verifiedInverse","verifiedTmm","gpuBaseline","backend","inverseModel","gpuMode","gpuPolicy"])$(id).disabled=value;
}
async function plot(result,resetView=true){
  const channels=result.roi_channels||[{id:"C",spectrum:result.spectrum}];
  const traces=channels.map((c,j)=>({x:result.wavelength_nm,y:c.spectrum,type:"scatter",mode:"lines",
    name:result.parameters.mode==="plane"?"平行层TMM":"ROI "+c.id,
    line:{color:roiColors[j],width:1.4},hovertemplate:"%{x:.3f} nm<br>R=%{y:.6f}<extra>%{fullData.name}</extra>"}));
  if($("comparePlane").checked&&result.plane_spectrum&&result.parameters.mode==="spatial")
    traces.push({x:result.wavelength_nm,y:result.plane_spectrum,type:"scatter",mode:"lines",name:"同结构平行层",
      line:{color:"#c68626",width:1,dash:"dot"},hovertemplate:"%{x:.3f} nm<br>R=%{y:.6f}<extra>平行层</extra>"});
  if($("comparePrevious").checked&&previous)
    traces.push({x:previous.wavelength_nm,y:previous.spectrum,type:"scatter",mode:"lines",name:"上次结果",
      line:{color:"#8b6aaa",width:1},hovertemplate:"%{x:.3f} nm<br>R=%{y:.6f}<extra>上次结果</extra>"});
  const layout={margin:{l:65,r:22,t:38,b:55},paper_bgcolor:"#fff",plot_bgcolor:"#fff",
    font:{family:"Segoe UI, Microsoft YaHei, sans-serif",color:"#68758b",size:12},
    xaxis:{title:"波长 / nm",gridcolor:"#edf0f4",zeroline:false},
    yaxis:{title:"归一化反射观测量",gridcolor:"#edf0f4",zeroline:false},
    showlegend:traces.length>1,legend:{orientation:"h",x:0,y:1.1,font:{size:11}},
    hovermode:"closest",dragmode:"zoom",uirevision:resetView?Date.now():"keep"};
  if(!resetView&&hasPlot)layout.xaxis.range=$("chart").layout.xaxis.range;
  await Plotly.react("chart",traces,layout,{responsive:true,displaylogo:false,scrollZoom:true,
    modeBarButtonsToRemove:["lasso2d","select2d"],toImageButtonOptions:{format:"png",filename:"reflection_spectrum",scale:2}});
  hasPlot=true;
}
async function display(result,id=null){
  if(current)previous=current;
  current=result;currentJob=id;
  const p=result.parameters;
  $("roiMeaning").textContent=result.inverse_summary?.angle_assumption?"单ROI仅拟合L；此处βx、βy是假设的零值，不是测角结果。真实倾斜可能造成L偏差。":result.inverse_summary?"这里的局部间隙由共同L₀与二维倾角的反演结果计算；不是五个独立腔长分别拟合。":"这里的间隙是输入几何计算值，不是反演结果。多ROI需要空间分辨光谱通道，单条混合光谱不能事后拆分。";
  drawRois(p,result.roi_channels||layoutRois(p));
  $("gapMetric").textContent=p.gap_um.toFixed(3)+" μm";
  $("bandMetric").textContent=result.wavelength_nm[0].toFixed(0)+"–"+result.wavelength_nm.at(-1).toFixed(0)+" nm";
  $("pointMetric").textContent=result.wavelength_nm.length.toLocaleString()+" 个输出点 / ROI · "+(result.roi_count||1)+" 个ROI · "+p.output_step_nm+" nm";
  $("timeMetric").textContent=result.elapsed_seconds===null?"历史结果":result.elapsed_seconds.toFixed(1)+" s";
  $("timeCaption").textContent=result.elapsed_seconds===null?"2026-10-08 存档配置":result.task_kind==="invert_tmm"?"仅解算阶段 · 初始化见下方":"本次实际计算耗时";
  $("traceLabel").textContent=result.task_kind?.startsWith("invert_tmm")?"TMM-only 拟合预测":result.inverse_summary?"完整空间修正拟合预测":result.checks.status==="archived"?"历史名义二维光谱":p.mode==="plane"?"平行层 TMM 光谱":"新计算二维光谱";
  const c=result.checks;
  $("checks").classList.toggle("failed",["sampled_fail","partial_check","unverified","unverified_high_tilt_tmm"].includes(c.status));
  const fmt=v=>v==null?"未检查":v.toExponential(2);
  $("checks").textContent=["sampled_pass","sampled_fail","partial_check"].includes(c.status)?
    ({sampled_pass:"抽样检查通过（有限点）",sampled_fail:"抽样检查未通过",partial_check:"仅谱检查通过 · 空间未认证"}[c.status])+" · 谱差 "+fmt(c.interpolation_max_abs_R)+" · 空间差 "+fmt(c.spatial_max_abs_R)+" · pupil 差 "+fmt(c.pupil_max_abs_R)+" · ROI 差 "+fmt(c.roi_max_abs_R)+" · 门槛 "+c.criterion.toExponential(1):c.description;
  $("warnings").replaceChildren(...result.warnings.map(text=>{const li=document.createElement("li");li.textContent=text;return li;}));
  $("resultParameters").textContent=JSON.stringify(p,null,2);
  $("chartCaption").textContent=c.status==="archived"?"存档硬边光斑 · N512 / pupil64×256 / ROI12×48；与表单默认值不同":
    (result.task_kind?.startsWith("invert_tmm")?"TMM局部楔形/ROI平均拟合 · "+result.roi_count+" ROI":p.mode==="plane"?"平行层":"二维共享传播 · "+result.roi_count+" ROI")+" · 原点gap "+p.gap_um+" μm · θ "+p.theta_deg+"° · 无随机噪声";
  $("comparePlane").disabled=!result.plane_spectrum||p.mode==="plane";
  $("comparePrevious").disabled=!previous;
  for(const id of ["downloadCsv","downloadJson","downloadNpz"])$(id).disabled=!currentJob;
  setStatus(c.status==="archived"?"存档结果 · 非表单配置":["sampled_fail","partial_check"].includes(c.status)?"结果仅供探索":"当前参数结果",["sampled_fail","partial_check","archived"].includes(c.status));
  if(c.status==="unverified"||c.status==="unverified_high_tilt_tmm")setStatus(result.inverse_summary?"探索TMM反演结果 · 未验证":"GPU探索结果 · 未验证",true);
  await plot(result);
  $("inverseCard").hidden=!result.inverse_summary;
  if(result.inverse_summary){
    const s=result.inverse_summary, u=s.joint.parameters;
    $("gapMetric").textContent=u[0].toFixed(9)+" μm";
    $("roiLayoutStatus").textContent="反演几何推导的局部间隙 · 非独立ROI拟合";
    $("inverseSummary").textContent=(result.task_kind?.startsWith("invert_tmm")?"TMM-only · 无空间修正":"TMM搜索 + 完整空间修正")+"\nL₀ = "+u[0].toFixed(12)+" μm\nβx = "+u[1].toPrecision(12)+" °\nβy = "+u[2].toPrecision(12)+" °\n"+(s.angle_assumption?"单ROI：βx/βy假设为零，非估计结果\n":"")+result.roi_count+"通道RMSE = "+s.joint.RMSE.toExponential(6)+"\n最大绝对残差 = "+s.joint.max_abs_R.toExponential(6)+"\n"+(s.scope||"")+"\n解算阶段耗时 = "+s.elapsed_seconds.toFixed(1)+" s"+(s.setup_seconds!==undefined?"\n初始化 = "+s.setup_seconds.toFixed(1)+" s；总入口 = "+s.total_seconds.toFixed(1)+" s":"");
    const traces=result.roi_channels.map((c,i)=>({x:result.wavelength_nm,y:result.residual_spectra[i],name:c.id,type:"scatter",mode:"lines",line:{color:roiColors[i],width:1}}));
    await Plotly.react("residualChart",traces,{margin:{l:65,r:20,t:25,b:45},xaxis:{title:"波长 / nm"},yaxis:{title:"预测 − 观测"},legend:{orientation:"h"}},{responsive:true});
    setStatus(c.status==="unverified_high_tilt_tmm"?"高倾角 TMM 探索反演 · 未验证":id?"GPU联合反演完成":"已验证反演存档 · 非新计算",c.status==="unverified_high_tilt_tmm");
  }
}
async function watch(created,prefix){
  jobId=created.id;jobPrefix=prefix;
  while(true){
    const job=await api(prefix+jobId);
    $("progressMessage").textContent=(job.slurm_id?"GPU任务 "+job.slurm_id+" · ":"")+job.message;
    $("progressPercent").textContent=job.progress+"%";$("progressBar").value=job.progress;
    if(job.state==="done"){currentPrefix=prefix;await display(await api(prefix+jobId+"/result"),jobId);break;}
    if(job.state==="error")throw new Error(job.message);
    if(job.state==="cancelled"){setStatus("计算已停止",true);break;}
    await new Promise(resolve=>setTimeout(resolve,prefix.includes("gpu")?3000:700));
  }
}
form.addEventListener("input",()=>{updateModel();if(current&&!running)setStatus("参数已修改 · 等待计算",true);});
form.addEventListener("submit",async event=>{
  event.preventDefault();if(running||!form.reportValidity())return;
  showError("");jobId=null;busy(true);setStatus("计算中");
  try{
    const p=values(), gpuRequested=$("backend").value==="gpu";
    const highTilt=p.mode==="spatial"&&Math.max(Math.abs(p.beta_x_deg),Math.abs(p.beta_y_deg))>.005;
    const gpu=gpuRequested;
    const explore=gpu&&($("gpuMode").value==="explore"||highTilt);
    if(highTilt)setStatus(gpu?"大倾角使用远程 GPU 探索；结果未验证，反演仍限±0.005°":"大倾角本地 CPU 探索；结果未验证，反演仍限±0.005°",true);
    const url=gpu?"/api/gpu/jobs":"/api/jobs";
    const created=await api(url,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(gpu?{kind:explore?"simulate_explore":"simulate",parameters:p,gpu_policy:$("gpuPolicy").value}:p)});
    await watch(created,url+"/");
  }catch(error){showError(error.message);setStatus("计算未完成",true);}
  finally{busy(false);}
});
$("cancel").addEventListener("click",async()=>{if(jobId){await api(jobPrefix+jobId+"/cancel",{method:"POST"});$("progressMessage").textContent="正在停止，等待取消请求生效…";}});
$("gpuBaseline").addEventListener("click",()=>{fill(gpuBaseline.parameters);$("backend").value="gpu";$("gpuMode").value="qualified";setStatus("已载入GPU基线 · 等待计算",true);});
$("gpuMode").addEventListener("change",()=>{$("backend").value="gpu";setStatus($("gpuMode").value==="explore"?"GPU探索模式 · 新结果将标未验证":"GPU已验证基线模式 · 等待计算",true);});
async function inverse(upload=false){
  if(running)return;showError("");jobId=null;busy(true);setStatus("准备联合反演");
  try{
    let created;
    if(upload){
      const file=$("inverseFile").files[0];if(!file)throw new Error("请先选择NPZ文件");
      const body=new FormData();body.append("file",file);body.append("gpu_policy",$("gpuPolicy").value);body.append("kind",$("inverseModel").value);
      created=await api("/api/gpu/upload-inverse",{method:"POST",body});
    }else{
      if(!current||![1,5].includes(current.roi_channels?.length))throw new Error("请先计算单ROI或五ROI光谱，或导入原始观测");
      const inverseModel=$("inverseModel").value;
      const highTilt=Math.max(Math.abs(current.parameters.beta_x_deg),Math.abs(current.parameters.beta_y_deg))>.005;
      if(highTilt&&inverseModel!=="invert_tmm_high_tilt")throw new Error("该光谱倾角超过标准±0.005°；请选择“高倾角 TMM 探索”，其结果未验证");
      if(inverseModel==="invert_tmm_high_tilt"&&(current.roi_channels.length!==5||current.parameters.mode!=="spatial"))throw new Error("高倾角探索反演首版要求空间模型五ROI光谱");
      if(current?.validation?.status==="unverified"&&! ["invert_tmm","invert_tmm_high_tilt"].includes(inverseModel))throw new Error("探索配置请选择 TMM-only 反演；完整空间修正和未知膜厚仍限已验证基线");
      const parameters={...current.parameters,check_level:"spectral"};
      const observations={parameters,validation:current.validation,wavelength_nm:current.wavelength_nm,spectra:current.roi_channels.map(c=>c.spectrum),roi_ids:current.roi_channels.map(c=>c.id),roi_centers_um:current.roi_channels.map(c=>[c.x_um,c.y_um])};
      if(current.inverse_summary)throw new Error("当前显示的是拟合预测，不是原始观测；请导入原始光谱或重新生成，避免拟合自身预测");
      created=await api("/api/gpu/jobs",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({kind:inverseModel,parameters,observations,gpu_policy:$("gpuPolicy").value})});
    }
    await watch(created,"/api/gpu/jobs/");
  }catch(error){showError(error.message);setStatus("反演未完成",true);}finally{busy(false);}
}
$("inverseCurrent").addEventListener("click",()=>inverse());
$("inverseUpload").addEventListener("click",()=>inverse(true));
$("verifiedInverse").addEventListener("click",async()=>{try{await display(await api("/api/gpu/verified-inverse"));}catch(error){showError(error.message);}});
$("verifiedTmm").addEventListener("click",async()=>{try{await display(await api("/api/gpu/verified-tmm"));}catch(error){showError(error.message);}});
$("reset").addEventListener("click",()=>{fill(defaults);setStatus("已恢复参数 · 等待计算",true);});
for(const id of ["comparePlane","comparePrevious"])$(id).addEventListener("change",()=>{if(current)plot(current,false);});
$("zoomDetail").addEventListener("click",()=>{if(current){const lo=current.wavelength_nm[0],hi=current.wavelength_nm.at(-1);const center=Math.min(Math.max(400,lo+1),hi-1);Plotly.relayout("chart",{"xaxis.range":[Math.max(lo,center-2),Math.min(hi,center+2)]});}});
$("zoomFull").addEventListener("click",()=>Plotly.relayout("chart",{"xaxis.autorange":true,"yaxis.autorange":true}));
for(const [id,kind] of [["downloadCsv","csv"],["downloadJson","json"],["downloadNpz","npz"]])
  $(id).addEventListener("click",()=>{if(currentJob)location.href=currentPrefix+currentJob+"/download/"+kind;});
(async()=>{
  try{
    gpuBaseline=await api("/api/gpu/baseline");defaults=await api("/api/defaults");fill(defaults);await display(await api("/api/reference"));
    const active=await api("/api/gpu/active");
    if(active.jobs.length){busy(true);try{await watch({id:active.jobs[0].id},"/api/gpu/jobs/");}finally{busy(false);}}
  }
  catch(error){showError(error.message);setStatus("载入失败",true);}
})();
