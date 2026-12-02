"use strict";
// Separate version extension. Existing known-film controls remain unchanged.
const knownDisplay=display;
display=async function(result,...rest){
  await knownDisplay(result,...rest);
  if(result.unknown_film_parameters){
    $("traceLabel").textContent="七参数 TMM-only 拟合预测（无完整空间修正）";
    $("inverseSummary").textContent=$("inverseSummary").textContent.replace("TMM搜索 + 完整空间修正","七参数未知膜厚 · TMM-only / GPU")+"\n"+
      ["hsq_nm","pss_nm","soc_nm","tio2_nm"].map(k=>k+" = "+result.unknown_film_parameters[k].toFixed(9)+" nm").join("\n");
    setStatus("七参数反演 · 数值验证通过，非实验精度认证",true);
  }
};
const knownInverse=inverse;
inverse=async function(upload=false){
  if($("inverseModel").value!=="invert_unknown")return knownInverse(upload);
  if(running)return;
  showError("");jobId=null;busy(true);setStatus("准备七参数GPU反演");
  try{
    let created;
    if(upload){
      const file=$("inverseFile").files[0];if(!file)throw new Error("请选择原始光谱NPZ");
      const body=new FormData();body.append("file",file);body.append("gpu_policy",$("gpuPolicy").value);body.append("kind","invert_unknown");
      created=await api("/api/gpu/upload-inverse",{method:"POST",body});
    }else{
      if(!current||current.roi_channels?.length!==5)throw new Error("七参数首版需要五ROI；可载入验证算例原始光谱");
      if(current.parameters.mode==="spatial"&&Math.max(Math.abs(current.parameters.beta_x_deg),Math.abs(current.parameters.beta_y_deg))>.005)throw new Error("七参数反演目前仅支持βx、βy各±0.005°；该大倾角光谱只可用于未验证正向探索");
      if(current.inverse_summary)throw new Error("当前是拟合预测，请载入原始观测，避免拟合自身预测");
      const parameters={...current.parameters,check_level:"spectral"};
      const observations={parameters,validation:current.validation,wavelength_nm:current.wavelength_nm,
        spectra:current.roi_channels.map(c=>c.spectrum),roi_ids:current.roi_channels.map(c=>c.id),
        roi_centers_um:current.roi_channels.map(c=>[c.x_um,c.y_um])};
      created=await api("/api/gpu/jobs",{method:"POST",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({kind:"invert_unknown",parameters,observations,gpu_policy:$("gpuPolicy").value})});
    }
    await watch(created,"/api/gpu/jobs/");
  }catch(error){showError(error.message);setStatus("七参数反演未完成",true);}finally{busy(false);}
};
$("verifiedUnknown").addEventListener("click",async()=>{try{await display(await api("/api/gpu/verified-unknown"));}catch(error){showError(error.message);}});
$("pilotObservations").addEventListener("click",async()=>{try{await display(await api("/api/gpu/pilot-observations"));}catch(error){showError(error.message);}});
