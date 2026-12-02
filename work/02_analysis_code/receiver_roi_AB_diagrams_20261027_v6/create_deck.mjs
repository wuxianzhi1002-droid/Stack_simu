import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";
import { pathToFileURL } from "node:url";
const root="D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu";
const codeDir=path.join(root,"work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v6");
const outDir=path.join(root,"work/04_results_and_datasets/receiver_roi_AB_diagrams_20261027_v6");
const build=path.join(codeDir,".build"), finalPath=path.join(outDir,"Receiver_ROI_AB_Diagrams_20261027_v6.pptx");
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
 const s=p.slides.add();
 head(s,"方案 B｜五个 ROI 对应五条空间通道","共用接收成像光路把样品上的五个 ROI 映到五个像面位置，再分别耦合和检测");
 txt(s,"struct-label","结构示意",66,158,160,28,20,C.plum,true);
 sample(s,58,248);
 arr(s,"b-field-to-optics",208,319,247,C.purple,2.4);
 txt(s,"b-field-label","返回复场",205,282,70,22,13,C.gray,true,"center");
 add(s,"roundRect","b-shared-optics",250,205,285,228,C.pale,C.pink,1.7,{borderRadius:8});
 txt(s,"b-shared-title","共用接收成像光路",263,211,258,28,18,C.plum,true,"center");
 arr(s,"b-shared-in",264,319,292,C.purple,1.8);add(s,"rect","b-common-m2",298,270,12,78,C.purple,C.purple,0);txt(s,"b-common-m2-label","M2 反射准直",263,352,86,24,12,C.plum,true,"center");
 arr(s,"b-shared-pupil-in",310,319,368,C.purple,1.8);add(s,"ellipse","b-common-pupil",370,285,34,68,C.pinkLight,C.pink,1.8);txt(s,"b-common-pupil-label","共轭瞳孔",355,352,64,24,12,C.plum,true,"center");
 arr(s,"b-shared-to-m3",404,319,432,C.purple,1.8);add(s,"rect","b-common-m3",438,270,12,78,C.purple,C.purple,0);txt(s,"b-common-m3-label","M3 反射成像",421,352,103,24,12,C.plum,true,"center");
 txt(s,"b-shared-note","不在准直段逐次抽取功率",269,393,248,24,14,C.gray,true,"center");
 arr(s,"b-to-channels",535,319,566,C.pink,2.2);
 const rowY=[218,262,306,350,394], rowColors=[C.plum,C.purple,C.pink,C.purple,C.plum];
 txt(s,"b-map-heading","空间像按 ROI 编号一一对应",574,168,620,26,17,C.plum,true,"center");
 for(let j=0;j<5;j++){
   const y=rowY[j], c=rowColors[j];
   txt(s,"b-lane-roi-"+j,"ROI "+(j+1),575,y-8,66,24,15,C.plum,true,"center");
   arr(s,"b-lane-a-"+j,642,y+4,668,c,1.4);
   txt(s,"b-lane-image-"+j,"像面位置 "+(j+1),672,y-8,105,24,14,C.gray,true,"center");
   arr(s,"b-lane-b-"+j,777,y+4,794,c,1.4);
   add(s,"roundRect","b-lane-fiber-"+j,797,y-12,105,31,C.pinkLight,C.pink,1,{borderRadius:4});
   txt(s,"b-lane-fiber-label-"+j,"独立光纤 "+(j+1),802,y-9,95,24,13,C.plum,true,"center");
   arr(s,"b-lane-c-"+j,902,y+4,922,c,1.4);
   add(s,"roundRect","b-lane-spec-"+j,925,y-12,142,31,C.lilac,C.purple,1,{borderRadius:4});
   txt(s,"b-lane-spec-label-"+j,"光谱仪 "+(j+1),929,y-9,134,24,14,C.plum,true,"center");
   arr(s,"b-lane-d-"+j,1067,y+4,1085,C.pink,1.3);
   txt(s,"b-lane-out-"+j,"通道 "+(j+1),1088,y-8,98,24,14,C.plum,true,"center");
 }
 txt(s,"b-top-note","五路来自五个不同空间位置的成像与耦合，不是同一束光连续反射取光。",575,425,620,23,14,C.gray,true,"center");
 hline(s,"b-divider",64,463,1216,C.line,1.2);
 txt(s,"method-label","方法示意",66,474,150,28,20,C.plum,true);
 step(s,1,"同一时段照明五个 ROI","返回场保留各位置的空间信息",xs[0],ww);
 step(s,2,"共用接收光学成像","M2准直，M3把五个位置映到像面",xs[1],ww);
 step(s,3,"像面分开耦合","五个芯端各对准一个 ROI 像",xs[2],ww);
 step(s,4,"五通道同步记录","各自处理样品和参考后比较",xs[3],ww);
 for(let i=0;i<3;i++)arr(s,"b-step-arrow-"+i,xs[i]+ww-7,536,xs[i+1]-8,C.pink,1.7);
 footer(s,"成像位置与耦合效率需用真实光学模型验证；衍射、像差、错位和有限芯径可能造成通道串扰。");
 s.speakerNotes.text="按用户澄清，B指同一返回光场中五个不同ROI的空间信息经共用接收成像光路映到五个像面位置，再用五个独立耦合/光谱通道采集；不使用级联楔片从同一光束连续抽取功率。图为结构概念示意，非比例光线追迹或已验证方案。";
}
{
 const s=p.slides.add();
 head(s,"方案 B｜样品位置到检测通道的对应关系","五个 ROI 在同一返回场中同时存在；共用成像把空间位置映到像面，五个独立芯端分别接收");
 txt(s,"detail-section","空间成像与通道映射",66,163,430,30,21,C.plum,true);
 txt(s,"object-plane-label","样品平面：五个 ROI",76,207,188,25,16,C.plum,true,"center");
 add(s,"rect","detail-object-plane",90,239,160,160,C.pale,C.line,1.3);
 const objCx=170,objCy=319, offsets=[[0,0],[0,-44],[44,0],[0,44],[-44,0]];
 offsets.forEach(([dx,dy],i)=>{circ(s,"detail-object-roi-"+i,objCx+dx,objCy+dy,9,C.pinkLight,C.purple,1.5);txt(s,"detail-object-num-"+i,""+(i+1),objCx+dx-7,objCy+dy-9,14,18,12,C.plum,true,"center");});
 txt(s,"detail-object-note","五处空间位置共同构成返回复场",70,406,202,24,13,C.gray,false,"center");
 arr(s,"detail-return-field",260,319,331,C.purple,2.3);
 txt(s,"detail-field-label","返回复场",265,284,68,22,12,C.gray,true,"center");
 add(s,"roundRect","detail-relay",337,222,300,196,C.pale,C.pink,1.5,{borderRadius:8});
 txt(s,"detail-relay-title","共用接收光学",352,231,270,26,18,C.plum,true,"center");
 arr(s,"detail-relay-in",350,319,374,C.purple,1.7);add(s,"rect","detail-m2",380,267,12,73,C.purple,C.purple,0);txt(s,"detail-m2-label","M2 准直",352,346,75,26,13,C.plum,true,"center");
 arr(s,"detail-relay-pupil-in",392,319,451,C.purple,1.7);add(s,"ellipse","detail-pupil",452,282,30,74,C.pinkLight,C.pink,1.6);txt(s,"detail-pupil-label","瞳孔",438,346,58,26,13,C.plum,true,"center");
 arr(s,"detail-relay-m3-in",482,319,500,C.purple,1.7);add(s,"rect","detail-m3",504,267,12,73,C.purple,C.purple,0);txt(s,"detail-m3-label","M3 成像",493,346,78,26,13,C.plum,true,"center");
 txt(s,"detail-relay-note","共用光路，不插入分光楔片",350,379,276,22,13,C.gray,true,"center");
 arr(s,"detail-image-arrow",637,319,671,C.pink,2.1);
 add(s,"line","detail-image-plane",680,231,2,178,"none",C.gray2,2);
 txt(s,"detail-image-title","共轭像面",656,207,110,23,16,C.plum,true,"center");
 const imgCx=718,imgCy=319;
 offsets.forEach(([dx,dy],i)=>{circ(s,"detail-image-core-"+i,imgCx+dx,imgCy+dy,10,C.pinkLight,C.pink,2);txt(s,"detail-image-num-"+i,""+(i+1),imgCx+dx-7,imgCy+dy-9,14,18,12,C.plum,true,"center");});
 txt(s,"detail-image-note","五个分开的像面位置\n各自放置一个纤芯",664,418,112,43,13,C.gray,true,"center");
 arr(s,"detail-to-channels",766,319,798,C.purple,2);
 txt(s,"detail-channel-heading","空间位置与光谱通道一一对应",803,168,409,28,18,C.plum,true,"center");
 const chY=[220,264,308,352,396];
 for(let j=0;j<5;j++){
   const y=chY[j];
   txt(s,"detail-ch-roi-"+j,"ROI "+(j+1),803,y-8,58,22,14,C.plum,true,"center");
   arr(s,"detail-ch-a-"+j,862,y+3,878,C.pink,1.3);
   add(s,"roundRect","detail-ch-fiber-"+j,880,y-12,106,30,C.pinkLight,C.pink,1,{borderRadius:4});
   txt(s,"detail-ch-fiber-label-"+j,"光纤 "+(j+1),884,y-8,98,22,13,C.plum,true,"center");
   arr(s,"detail-ch-b-"+j,986,y+3,1003,C.purple,1.3);
   add(s,"roundRect","detail-ch-spec-"+j,1005,y-12,132,30,C.lilac,C.purple,1,{borderRadius:4});
   txt(s,"detail-ch-spec-label-"+j,"光谱仪 "+(j+1),1008,y-8,126,22,13,C.plum,true,"center");
   txt(s,"detail-ch-end-"+j,"同步",1141,y-8,65,22,12,C.gray,true,"center");
 }
 txt(s,"detail-physics-note","五个通道接收的是不同像面位置的场重叠。点扩散、像差、有限芯径与对准误差会带来串扰和功率差，需后续用实际模型评估；图中没有假定等功率。",67,511,1148,53,16,C.ink,true,"center");
 add(s,"roundRect","detail-caveat",92,588,1096,52,C.lilac,C.line,1,{borderRadius:6});
 txt(s,"detail-caveat-text","几何位置映射和光纤耦合尚非光线追迹结果。原先的四楔片级联取光图与本方案设想不一致，已由此版替换。",106,597,1068,34,14,C.plum,true,"center");
 footer(s,"需验证：实际坐标与放大率、各 ROI 像面尺寸、光纤芯端位置、串扰、通光与五通道光谱响应。");
 s.speakerNotes.text="本页采用用户明确的空间分路设想：样品五个ROI在一个返回场内，各位置经共同M2/M3接收成像后落到像面五个不同位置；每个像面位置由单独光纤和光谱仪接收。图中横向器件和ROI间距均为概念表达，实际成像坐标、倍率、像差、通光、耦合、串扰尚待验证。不得把此图理解为同一主光束经过分光器连续取五份功率。";
}

await fs.mkdir(build,{recursive:true});await fs.mkdir(outDir,{recursive:true});
for(let i=0;i<p.slides.items.length;i++){let b=await p.export({slide:p.slides.items[i],format:"png",scale:1.5});await fs.writeFile(path.join(build,"slide-"+(i+1)+".png"),new Uint8Array(await b.arrayBuffer()));}
let insp=await p.inspect({kind:"slide,textbox,shape,notes",maxChars:30000});await fs.writeFile(path.join(build,"inspect.ndjson"),insp.ndjson,"utf8");
const {finalizePresentation}=await import(pathToFileURL("C:/Users/wuxianzhi/.codex/plugins/cache/openai-primary-runtime/presentations/26.1025.11240/skills/presentations/container_tools/artifact_tool_utils.mjs").href);
const candidate=path.join(build,"candidate.pptx");await(await PresentationFile.exportPptx(p)).save(candidate);
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath,pythonExecutable:"C:/Users/wuxianzhi/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe",integrityValidatorPath:"C:/Users/wuxianzhi/.codex/plugins/cache/openai-primary-runtime/presentations/26.1025.11240/skills/presentations/container_tools/inspect_presentation_package_integrity.py",layoutValidatorPath:"C:/Users/wuxianzhi/.codex/plugins/cache/openai-primary-runtime/presentations/26.1025.11240/skills/presentations/container_tools/inspect_presentation_layout_geometry.py",layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-heading-fit"],requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],fontPolicy:{basis:"design",families:[FONT]},verifyArtifactToolImport:true,receiptPath:path.join(build,"validation.json")});console.log(JSON.stringify({finalPath,result},null,2));