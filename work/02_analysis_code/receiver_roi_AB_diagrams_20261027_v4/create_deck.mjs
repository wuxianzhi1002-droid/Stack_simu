import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";
import { pathToFileURL } from "node:url";
const root="D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu";
const codeDir=path.join(root,"work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v4");
const outDir=path.join(root,"work/04_results_and_datasets/receiver_roi_AB_diagrams_20261027_v4");
const build=path.join(codeDir,".build"), finalPath=path.join(outDir,"Receiver_ROI_AB_Diagrams_20261027_v4.pptx");
const W=1280,H=720,FONT="Microsoft YaHei";
const C={plum:"#55145E",purple:"#6D3476",pink:"#D58DB8",pinkLight:"#F4E5EF",lilac:"#EAE1EE",ink:"#2D2630",gray:"#6F6871",gray2:"#A9A2AA",pale:"#F8F6F8",white:"#FFFFFF",line:"#CFC8D1"};
const p=Presentation.create({slideSize:{width:W,height:H}});
function add(slide,geometry,name,x,y,w,h,fill="none",stroke="none",sw=0,extra={}){return slide.shapes.add({geometry,name,position:{left:x,top:y,width:w,height:h,...(extra.position||{})},fill,line:{style:"solid",fill:stroke,width:sw},...Object.fromEntries(Object.entries(extra).filter(([k])=>k!=="position"))});}
function txt(slide,name,value,x,y,w,h,size=18,color=C.ink,bold=false,align="left"){let q=add(slide,"textbox",name,x,y,w,h);q.text=value;q.text.style={typeface:FONT,fontSize:size,color,bold,alignment:align,verticalAlignment:"middle",autoFit:"shrinkText",wrap:"square",insets:0};return q;}
function hline(slide,name,x1,y,x2,color=C.plum,width=2){return add(slide,"line",name,x1,y,x2-x1,1,"none",color,width);}
function arr(slide,name,x1,y,x2,color=C.plum,width=2){hline(slide,name+"-shaft",x1,y,x2-8,color,width);add(slide,"triangle",name+"-head",x2-12,y-6,12,12,color,color,0,{position:{rotation:90}});}
function circ(slide,name,cx,cy,r,fill,stroke=C.plum,sw=1.5){return add(slide,"ellipse",name,cx-r,cy-r,r*2,r*2,fill,stroke,sw);}
function mirror(slide,name,x,y,h,label){add(slide,"rect",name,x,y,12,h,C.purple,C.purple,0);txt(slide,name+"-label",label,x-42,y+h+3,96,28,16,C.plum,true,"center");}
function sample(slide,x,y){txt(slide,"sample-title","样品平面 / 五个 ROI",x-10,y-27,170,24,18,C.plum,true,"center");add(slide,"rect","sample-plane",x,y,150,142,C.pale,C.line,1.3);let cx=x+75,cy=y+71;[[0,0,"1"],[0,-36,"2"],[36,0,"3"],[0,36,"4"],[-36,0,"5"]].forEach(([dx,dy,n])=>{circ(slide,"roi-"+n,cx+dx,cy+dy,8,C.pinkLight,C.purple,1.5);txt(slide,"roi-num-"+n,n,cx+dx-7,cy+dy-9,14,18,12,C.plum,true,"center");});txt(slide,"roi-spacing","ROI中心距 250 μm",x-2,y+144,154,22,14,C.gray,false,"center");}
function head(slide,title,subtitle){slide.background.fill=C.white;txt(slide,"title",title,64,35,1152,58,44,C.plum,true);txt(slide,"subtitle",subtitle,66,98,1148,32,21,C.gray);hline(slide,"title-rule",64,143,1216,C.pink,3);}
function step(slide,n,title,detail,x,w){circ(slide,"step-circle-"+n,x+16,537,16,C.plum,C.plum,0);txt(slide,"step-number-"+n,""+n,x+6,526,20,21,15,C.white,true,"center");txt(slide,"step-title-"+n,title,x+42,516,w-44,32,20,C.plum,true);txt(slide,"step-detail-"+n,detail,x+42,550,w-46,57,16,C.ink);}
function footer(slide,s){hline(slide,"footer-rule",64,672,1216,C.pink,1.5);txt(slide,"footer-note",s,66,678,1148,25,14,C.gray);}
const xs=[72,356,640,924],ww=242;
{
 const s=p.slides.add();head(s,"方案 A｜单头顺序采集","固定样品与照明，只在像面移动一个耦合头；五个位置共用一台光谱仪");txt(s,"struct-label","结构示意",66,158,160,28,20,C.plum,true);sample(s,70,224);
 arr(s,"a-ret-1",220,295,270,C.purple,2);mirror(s,"a-m2",279,253,72,"M2 反射准直");arr(s,"a-ret-2",292,295,394,C.purple,2);add(s,"ellipse","a-pupil",398,268,42,56,C.pinkLight,C.pink,2);txt(s,"a-pupil-label","接收瞳孔\nØ5.08 mm",385,327,70,42,15,C.plum,true,"center");arr(s,"a-ret-3",440,295,502,C.purple,2);mirror(s,"a-m3",510,253,72,"M3 反射成像");arr(s,"a-ret-4",523,295,638,C.purple,2);add(s,"line","a-image-plane",648,221,1,143,"none",C.gray2,2);txt(s,"a-image-label","像面五位置",685,213,90,24,15,C.gray,true,"center");
 const ix=728,iy=288;hline(s,"a-image-cross-h",ix-28,iy,ix+28,C.line,1);add(s,"line","a-image-cross-v",ix,iy-28,1,56,"none",C.line,1);[[0,0],[0,-24],[24,0],[0,24],[-24,0]].forEach((v,i)=>circ(s,"a-image-spot-"+(i+1),ix+v[0],iy+v[1],5,C.pinkLight,C.purple,1.1));circ(s,"a-one-head",ix,iy,12,"none",C.pink,3);txt(s,"a-head-label","单一 50 μm 芯径头\n依次定位 k = 1…5",665,326,129,46,15,C.plum,true,"center");arr(s,"a-to-fiber",765,295,830,C.purple,2);add(s,"rect","a-fiber",838,277,76,36,C.pale,C.purple,1.5);txt(s,"a-fiber-label","同一根光纤",842,282,68,26,15,C.plum,true,"center");arr(s,"a-to-spec",914,295,974,C.purple,2);add(s,"rect","a-spectrometer",980,252,207,84,C.lilac,C.purple,1.8);txt(s,"a-spec-label","同一台光谱仪",991,260,185,65,23,C.plum,true,"center");txt(s,"a-note","M2 / M3 为反射元件；光路仅表示功能关系，非比例光线追迹",258,401,720,24,15,C.gray,false,"center");
 hline(s,"a-divider",64,453,1216,C.line,1.2);txt(s,"method-label","方法示意",66,464,150,28,20,C.plum,true);step(s,1,"固定样品与光路","照明、样品与 RF 腔不动",xs[0],ww);step(s,2,"耦合头依次定位","同一接收头覆盖五个 ROI",xs[1],ww);step(s,3,"分别采集样品与参考","五个位置分别保存原始光谱",xs[2],ww);step(s,4,"统一处理后反演","分别过冻结 ILS、求比；fresh start",xs[3],ww);for(let i=0;i<3;i++)arr(s,"a-step-arrow-"+i,xs[i]+ww-7,536,xs[i+1]-8,C.pink,1.7);footer(s,"适用于静态样品的顺序测量；时间漂移与定位重复性尚未纳入。设计图不代表接收光路已通过数值资格。");s.speakerNotes.text="来源：wiki/04_Experiments/Receiver_ROI_Design_20261027.md，A方案结构、共同尺寸起点、样品/参考处理。设计示意，非Zemax原生模型或已验证接收仿真。";
}
{
 const s=p.slides.add();head(s,"方案 B｜五路同步采集","共用接收前端后分成五条宏观分开的支路，每路独立耦合与检测");txt(s,"struct-label","结构示意",66,158,160,28,20,C.plum,true);sample(s,58,239);
 arr(s,"b-ret-in",208,310,260,C.purple,2);mirror(s,"b-common-m2",268,270,68,"共用 M2");arr(s,"b-to-pupil",280,310,348,C.purple,2);add(s,"ellipse","b-common-pupil",352,283,40,54,C.pinkLight,C.pink,2);txt(s,"b-pupil-label","共用瞳孔",339,341,66,22,14,C.plum,true,"center");arr(s,"b-to-split",392,310,446,C.purple,2);
 add(s,"rect","b-splitter",450,222,120,176,C.pale,C.pink,1.8);txt(s,"b-split-title","四级级联取光",457,226,106,24,15,C.plum,true,"center");for(let j=0;j<4;j++){add(s,"parallelogram","b-wedge-"+(j+1),463+j*22,263+j*24,28,15,C.lilac,C.purple,1);txt(s,"b-wedge-label-"+(j+1),"W"+(j+1),465+j*22,261+j*24,24,16,11,C.plum,true,"center");}txt(s,"b-split-note","四级依次反射取光\n末级透射余光为第5路",454,361,112,32,11,C.gray,false,"center");
 const ys=[194,237,280,323,366];for(let j=0;j<5;j++){let y=ys[j];arr(s,"b-port-ray-"+(j+1),570,y,625,j%2?C.purple:C.plum,1.8);txt(s,"b-roi-"+(j+1),"ROI "+(j+1),573,y-20,48,16,12,C.plum,true,"center");txt(s,"b-m3-label-"+(j+1),"M3",628,y-10,30,20,12,C.plum,true,"center");add(s,"rect","b-m3-"+(j+1),663,y-11,8,22,C.purple,C.purple,0);arr(s,"b-to-fiber-"+(j+1),671,y,699,C.purple,1.5);add(s,"rect","b-fiber-"+(j+1),703,y-12,68,24,C.pinkLight,C.pink,1.1);txt(s,"b-fiber-label-"+(j+1),"50 μm芯",706,y-10,62,20,13,C.plum,true,"center");arr(s,"b-to-spec-"+(j+1),771,y,798,C.purple,1.5);add(s,"rect","b-spec-"+(j+1),802,y-15,165,30,C.lilac,C.purple,1.1);txt(s,"b-spec-label-"+(j+1),"独立光谱仪 "+(j+1),809,y-13,151,25,15,C.plum,true,"center");arr(s,"b-to-data-"+(j+1),967,y,1002,C.pink,1.4);txt(s,"b-data-label-"+(j+1),"通道 "+(j+1),1006,y-13,90,25,15,C.plum,true,"center");}txt(s,"b-structure-note","B1 候选：前表面反射逐级取光，末级透射为第 5 路；后表面杂散与机械净空待验证",438,407,760,24,14,C.gray,false,"center");hline(s,"b-divider",64,453,1216,C.line,1.2);txt(s,"method-label","方法示意",66,464,150,28,20,C.plum,true);step(s,1,"共用前端与分光","逐路保留 R/T、偏振和功率",xs[0],ww);step(s,2,"五路同步曝光","五个独立检测通道同一时段采集",xs[1],ww);step(s,3,"分通道处理样品与参考","各自过冻结 ILS 与采样后求比",xs[2],ww);step(s,4,"相同口径反演比较","M0 / MR；每次使用 fresh bounds 初值",xs[3],ww);for(let i=0;i<3;i++)arr(s,"b-step-arrow-"+i,xs[i]+ww-7,536,xs[i+1]-8,C.pink,1.7);footer(s,"分路在图中平行展开，不代表真实空间排布。零时间差、楔片 R/T、s/p 色散、杂散与机械净空均待验证。");s.speakerNotes.text="来源：wiki/04_Experiments/Receiver_ROI_Design_20261027.md，B0/B1、分支功率路径、五台独立检测器及样品/参考处理。B1为候选条件设计，不是已通过的实物设计或Zemax模型。";
}

{
 const s=p.slides.add();
 head(s,"方案 B｜五路到底怎样分出来？","B1 候选结构：四片楔片沿同一准直光路依次取出反射光；透过第四片的余光构成第 5 路");
 txt(s,"splitter-section","级联分光路径",66,163,250,30,21,C.plum,true);
 const cy=252, centers=[168,405,642,879,1116];
 arr(s,"cascade-input",70,cy,centers[0]-22,C.purple,2.6);
 txt(s,"cascade-input-label","入射准直光",67,215,105,23,15,C.gray,true,"center");
 for(let j=0;j<4;j++){
   const x=centers[j];
   add(s,"parallelogram","cascade-wedge-"+(j+1),x-18,cy-28,36,56,C.lilac,C.purple,1.8);
   txt(s,"cascade-wedge-label-"+(j+1),"W"+(j+1),x-22,cy-11,44,22,16,C.plum,true,"center");
   if(j<3){
     arr(s,"cascade-through-"+(j+1),x+20,cy,centers[j+1]-20,C.purple,2.1);
     txt(s,"cascade-T-label-"+(j+1),"T"+(j+1)+" 余光继续",x+31,cy-32,168,20,14,C.purple,true,"center");
   } else {
     arr(s,"cascade-final-through",x+20,cy,centers[4]-20,C.purple,2.1);
     txt(s,"cascade-final-label","T4 余光成为第 5 路",x+35,cy-32,205,20,14,C.purple,true,"center");
   }
   add(s,"line","cascade-branch-"+(j+1),x,cy+29,1,73,"none",C.pink,2.3);
   add(s,"triangle","cascade-branch-head-"+(j+1),x-6,cy+96,12,12,C.pink,C.pink,0,{position:{rotation:180}});
   txt(s,"cascade-reflect-label-"+(j+1),"前表面反射",x-63,cy+49,126,20,13,C.gray,false,"center");
 }
 add(s,"line","cascade-branch-5",centers[4],cy+1,1,101,"none",C.pink,2.3);
 add(s,"triangle","cascade-branch-head-5",centers[4]-6,cy+96,12,12,C.pink,C.pink,0,{position:{rotation:180}});
 txt(s,"cascade-final-reflect-note","（无；透射余光）",centers[4]-85,cy+50,170,20,13,C.gray,false,"center");
 const cardX=[62,300,538,776,1014], cardY=363, cardW=204, cardH=121;
 const titles=["通道 1｜W1 反射","通道 2｜W2 反射","通道 3｜W3 反射","通道 4｜W4 反射","通道 5｜末级透射"];
 const formulas=["R₁","T₁ R₂","T₁ T₂ R₃","T₁ T₂ T₃ R₄","T₁ T₂ T₃ T₄"];
 for(let j=0;j<5;j++){
   add(s,"roundRect","power-card-"+(j+1),cardX[j],cardY,cardW,cardH,j===4?C.pinkLight:C.pale,j===4?C.pink:C.line,1.4,{borderRadius:8});
   txt(s,"power-card-title-"+(j+1),titles[j],cardX[j]+8,cardY+10,cardW-16,25,15,C.plum,true,"center");
   txt(s,"power-card-formula-"+(j+1),formulas[j],cardX[j]+8,cardY+43,cardW-16,36,24,C.purple,true,"center");
   txt(s,"power-card-desc-"+(j+1),"逐级剩余功率 × 本级取出",cardX[j]+7,cardY+85,cardW-14,21,12,C.gray,false,"center");
 }
 txt(s,"cascade-definition","Rⱼ、Tⱼ 随波长和 s/p 偏振变化；Tⱼ表示该楔片的净前向透射（含两表面及材料/表面损耗），不把五路设为等功率。",67,505,1148,36,16,C.ink,true,"center");
 txt(s,"cascade-warning","图示只表达主光路功率账目，不按比例表示空间折转。后表面反射鬼像、楔片姿态/间距、支路接收效率仍需逐项验证；B1 目前是候选，不是已验证实物。",67,552,1148,48,14,C.gray,false,"center");
 add(s,"roundRect","b0-separation",93,611,1094,38,C.lilac,C.line,1,{borderRadius:6});
 txt(s,"b0-separation-text","区别：B0 的 1/5 等功率只作理想上限对照；它不是 B1 四楔片结构的分光比例，也不是现成宽带五分光器。",105,616,1070,25,14,C.plum,true,"center");
 footer(s,"来源：Receiver_ROI_Design_20261027.md 的 B0/B1 定义与五路主光路公式；概念示意，非 Zemax 追迹结果。");
 s.speakerNotes.text="B1逻辑：第j片楔片以前表面反射取走第j路；剩余主光束继续透射到下一片。第五路是通过四片后的净透射余光。功率式按每个波长、偏振分别计算。不得假设等功率；B0理想1/5仅上限控制。后表面鬼像及真实布局待验证。";
}

await fs.mkdir(build,{recursive:true});await fs.mkdir(outDir,{recursive:true});
for(let i=0;i<p.slides.items.length;i++){let b=await p.export({slide:p.slides.items[i],format:"png",scale:1.5});await fs.writeFile(path.join(build,"slide-"+(i+1)+".png"),new Uint8Array(await b.arrayBuffer()));}
let insp=await p.inspect({kind:"slide,textbox,shape,notes",maxChars:30000});await fs.writeFile(path.join(build,"inspect.ndjson"),insp.ndjson,"utf8");
const {finalizePresentation}=await import(pathToFileURL("C:/Users/wuxianzhi/.codex/plugins/cache/openai-primary-runtime/presentations/26.1025.11240/skills/presentations/container_tools/artifact_tool_utils.mjs").href);
const candidate=path.join(build,"candidate.pptx");await(await PresentationFile.exportPptx(p)).save(candidate);
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath,pythonExecutable:"C:/Users/wuxianzhi/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe",integrityValidatorPath:"C:/Users/wuxianzhi/.codex/plugins/cache/openai-primary-runtime/presentations/26.1025.11240/skills/presentations/container_tools/inspect_presentation_package_integrity.py",layoutValidatorPath:"C:/Users/wuxianzhi/.codex/plugins/cache/openai-primary-runtime/presentations/26.1025.11240/skills/presentations/container_tools/inspect_presentation_layout_geometry.py",layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-heading-fit"],requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],fontPolicy:{basis:"design",families:[FONT]},verifyArtifactToolImport:true,receiptPath:path.join(build,"validation.json")});console.log(JSON.stringify({finalPath,result},null,2));