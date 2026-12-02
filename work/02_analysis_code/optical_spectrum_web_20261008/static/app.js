"use strict";
const form=document.getElementById("parameters");
const $=id=>document.getElementById(id);
let defaults=null, current=null, previous=null, jobId=null, running=false, currentJob=null;
let hasPlot=false;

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
  for(const [key,value] of new FormData(form))p[key]=["mode","profile"].includes(key)?value:Number(value);
  return p;
}
function setStatus(text,dirty=false){$("dataStatus").textContent=text;$("dataStatus").classList.toggle("dirty",dirty);}
function updateModel(){
  const plane=form.elements.mode.value==="plane";
  document.querySelectorAll(".spatial-only").forEach(element=>element.classList.toggle("spatial-disabled",plane));
  $("modelHint").textContent=plane?"快速计算平行层光谱；几何与接收参数不参与此模式。":"逐次重算空间传播；全波段通常需要数分钟。";
}
function showError(message){$("error").textContent=message;$("error").hidden=!message;}
function busy(value){
  running=value;$("run").disabled=value;$("reset").disabled=value;$("cancel").hidden=!value;
  if(value)$("progressCard").hidden=false;
}
async function plot(result,resetView=true){
  const traces=[{x:result.wavelength_nm,y:result.spectrum,type:"scatter",mode:"lines",
    name:result.parameters.mode==="plane"?"平行层TMM":"二维空间光谱",
    line:{color:"#225dc4",width:1.4},hovertemplate:"%{x:.3f} nm<br>R=%{y:.6f}<extra>%{fullData.name}</extra>"}];
  if($("comparePlane").checked&&result.plane_spectrum&&result.parameters.mode==="spatial")
    traces.push({x:result.wavelength_nm,y:result.plane_spectrum,type:"scatter",mode:"lines",name:"同结构平行层",
      line:{color:"#c68626",width:1,dash:"dot"},hovertemplate:"%{x:.3f} nm<br>R=%{y:.6f}<extra>平行层</extra>"});
  if($("comparePrevious").checked&&previous)
    traces.push({x:previous.wavelength_nm,y:previous.spectrum,type:"scatter",mode:"lines",name:"上次结果",
      line:{color:"#8b6aaa",width:1},hovertemplate:"%{x:.3f} nm<br>R=%{y:.6f}<extra>上次结果</extra>"});
  const layout={margin:{l:65,r:22,t:8,b:55},paper_bgcolor:"#fff",plot_bgcolor:"#fff",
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
  $("gapMetric").textContent=p.gap_um.toFixed(3)+" μm";
  $("bandMetric").textContent=result.wavelength_nm[0].toFixed(0)+"–"+result.wavelength_nm.at(-1).toFixed(0)+" nm";
  $("pointMetric").textContent=result.wavelength_nm.length.toLocaleString()+" 个输出点 · 0.02 nm";
  $("timeMetric").textContent=result.elapsed_seconds===null?"历史结果":result.elapsed_seconds.toFixed(1)+" s";
  $("timeCaption").textContent=result.elapsed_seconds===null?"2026-10-02 名义参数":"本次实际计算耗时";
  $("traceLabel").textContent=result.checks.status==="archived"?"历史名义二维光谱":p.mode==="plane"?"平行层 TMM 光谱":"新计算二维光谱";
  const c=result.checks;
  $("checks").classList.toggle("failed",c.status==="sampled_fail");
  $("checks").textContent=c.status==="sampled_pass"||c.status==="sampled_fail"?
    (c.status==="sampled_pass"?"抽样数值检查通过":"抽样数值检查未通过")+" · 波长插值最大差 "+c.interpolation_max_abs_R.toExponential(2)+" · 空间加密最大差 "+c.spatial_max_abs_R.toExponential(2)+" · 门槛 "+c.criterion.toExponential(1):c.description;
  $("warnings").replaceChildren(...result.warnings.map(text=>{const li=document.createElement("li");li.textContent=text;return li;}));
  $("resultParameters").textContent=JSON.stringify(p,null,2);
  $("chartCaption").textContent=c.status==="archived"?"已保存的平滑光斑 · ROI200 名义结果":
    (p.mode==="plane"?"平行层":"二维")+" · gap "+p.gap_um+" μm · θ "+p.theta_deg+"° · 无随机噪声";
  $("comparePlane").disabled=!result.plane_spectrum||p.mode==="plane";
  $("comparePrevious").disabled=!previous;
  for(const id of ["downloadCsv","downloadJson","downloadNpz"])$(id).disabled=!currentJob;
  setStatus(c.status==="archived"?"历史名义结果":c.status==="sampled_fail"?"结果仅供探索":"当前参数结果",c.status==="sampled_fail");
  await plot(result);
}
form.addEventListener("input",()=>{updateModel();if(current&&!running)setStatus("参数已修改 · 等待计算",true);});
form.addEventListener("submit",async event=>{
  event.preventDefault();if(running||!form.reportValidity())return;
  showError("");busy(true);setStatus("计算中");
  try{
    const created=await api("/api/jobs",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(values())});
    jobId=created.id;
    while(true){
      const job=await api("/api/jobs/"+jobId);
      $("progressMessage").textContent=job.message;$("progressPercent").textContent=job.progress+"%";$("progressBar").value=job.progress;
      if(job.state==="done"){
        const result=await api("/api/jobs/"+jobId+"/result");await display(result,jobId);
        const v=values();if(Object.keys(v).some(key=>v[key]!==result.parameters[key]))setStatus("参数已修改 · 图为刚完成结果",true);
        break;
      }
      if(job.state==="error")throw new Error(job.message);
      if(job.state==="cancelled"){setStatus("计算已停止",true);break;}
      await new Promise(resolve=>setTimeout(resolve,700));
    }
  }catch(error){showError(error.message);setStatus("计算未完成",true);}
  finally{busy(false);}
});
$("cancel").addEventListener("click",async()=>{if(jobId){await api("/api/jobs/"+jobId+"/cancel",{method:"POST"});$("progressMessage").textContent="正在停止，等待当前计算返回…";}});
$("reset").addEventListener("click",()=>{fill(defaults);setStatus("已恢复参数 · 等待计算",true);});
for(const id of ["comparePlane","comparePrevious"])$(id).addEventListener("change",()=>{if(current)plot(current,false);});
$("zoomDetail").addEventListener("click",()=>{if(current){const lo=current.wavelength_nm[0],hi=current.wavelength_nm.at(-1);const center=Math.min(Math.max(400,lo+1),hi-1);Plotly.relayout("chart",{"xaxis.range":[Math.max(lo,center-2),Math.min(hi,center+2)]});}});
$("zoomFull").addEventListener("click",()=>Plotly.relayout("chart",{"xaxis.autorange":true,"yaxis.autorange":true}));
for(const [id,kind] of [["downloadCsv","csv"],["downloadJson","json"],["downloadNpz","npz"]])
  $(id).addEventListener("click",()=>{if(currentJob)location.href="/api/jobs/"+currentJob+"/download/"+kind;});
(async()=>{
  try{defaults=await api("/api/defaults");fill(defaults);await display(await api("/api/reference"));}
  catch(error){showError(error.message);setStatus("载入失败",true);}
})();
