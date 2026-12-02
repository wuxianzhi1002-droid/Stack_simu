import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";
import { pathToFileURL } from "node:url";
process.env.RUNTIME_NODE_MODULES="C:/Users/wuxianzhi/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules";
const root="D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu";
const codeDir=path.join(root,"work/02_analysis_code/receiver_roi_AB_diagrams_20261027_v7");
const outDir=path.join(root,"work/04_results_and_datasets/receiver_roi_AB_diagrams_20261027_v7");
const build=path.join(codeDir,".build"), finalPath=path.join(outDir,"Receiver_ROI_AB_Diagrams_20261027_v7.pptx");
const W=1280,H=720,FONT="Microsoft YaHei";
const C={plum:"#55145E",purple:"#6D3476",pink:"#D58DB8",pinkLight:"#F4E5EF",lilac:"#EAE1EE",ink:"#2D2630",gray:"#6F6871",gray2:"#A9A2AA",pale:"#F8F6F8",white:"#FFFFFF",line:"#CFC8D1"};
const p=Presentation.create({slideSize:{width:W,height:H}}); console.log("deck-created");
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
 const s=p.slides.add();console.log("slide1");head(s,"方案 A｜单头顺序采集","固定样品与照明，只在像面移动一个耦合头；五个位置共用一台光谱仪");txt(s,"struct-label","结构示意",66,158,160,28,20,C.plum,true);sample(s,70,224);
 arr(s,"a-ret-1",220,295,270,C.purple,2);mirror(s,"a-m2",279,253,72,"M2 反射准直");arr(s,"a-ret-2",292,295,394,C.purple,2);add(s,"ellipse","a-pupil",398,268,42,56,C.pinkLight,C.pink,2);txt(s,"a-pupil-label","接收瞳孔\nØ5.08 mm",385,327,70,42,15,C.plum,true,"center");arr(s,"a-ret-3",440,295,502,C.purple,2);mirror(s,"a-m3",510,253,72,"M3 反射成像");arr(s,"a-ret-4",523,295,638,C.purple,2);add(s,"line","a-image-plane",648,221,1,143,"none",C.gray2,2);txt(s,"a-image-label","像面五位置",685,213,90,24,15,C.gray,true,"center");
 const ix=728,iy=288;hline(s,"a-image-cross-h",ix-28,iy,ix+28,C.line,1);add(s,"line","a-image-cross-v",ix,iy-28,1,56,"none",C.line,1);[[0,0],[0,-24],[24,0],[0,24],[-24,0]].forEach((v,i)=>circ(s,"a-image-spot-"+(i+1),ix+v[0],iy+v[1],5,C.pinkLight,C.purple,1.1));circ(s,"a-one-head",ix,iy,12,"none",C.pink,3);txt(s,"a-head-label","单一 50 μm 芯径头\n依次定位 k = 1…5",665,326,129,46,15,C.plum,true,"center");arr(s,"a-to-fiber",765,295,830,C.purple,2);add(s,"rect","a-fiber",838,277,76,36,C.pale,C.purple,1.5);txt(s,"a-fiber-label","同一根光纤",842,282,68,26,15,C.plum,true,"center");arr(s,"a-to-spec",914,295,974,C.purple,2);add(s,"rect","a-spectrometer",980,252,207,84,C.lilac,C.purple,1.8);txt(s,"a-spec-label","同一台光谱仪",991,260,185,65,23,C.plum,true,"center");txt(s,"a-note","M2 / M3 为反射元件；光路仅表示功能关系，非比例光线追迹",258,401,720,24,15,C.gray,false,"center");
 hline(s,"a-divider",64,453,1216,C.line,1.2);txt(s,"method-label","方法示意",66,464,150,28,20,C.plum,true);step(s,1,"固定样品与光路","照明、样品与 RF 腔不动",xs[0],ww);step(s,2,"耦合头依次定位","同一接收头覆盖五个 ROI",xs[1],ww);step(s,3,"分别采集样品与参考","五个位置分别保存原始光谱",xs[2],ww);step(s,4,"统一处理后反演","分别过冻结 ILS、求比；fresh start",xs[3],ww);for(let i=0;i<3;i++)arr(s,"a-step-arrow-"+i,xs[i]+ww-7,536,xs[i+1]-8,C.pink,1.7);footer(s,"适用于静态样品的顺序测量；时间漂移与定位重复性尚未纳入。设计图不代表接收光路已通过数值资格。");s.speakerNotes.text="来源：wiki/04_Experiments/Receiver_ROI_Design_20261027.md，A方案结构、共同尺寸起点、样品/参考处理。设计示意，非Zemax原生模型或已验证接收仿真。";
}

{
 const s=p.slides.add(); console.log("slide2");
 head(s,"同步结构 B1｜共用像面直接取样","同一套接收成像光路把五个样品位置映到一个像面，再由五个位置固定的耦合端同步读取");
 txt(s,"struct-label","结构示意",66,158,160,28,20,C.plum,true);
 sample(s,58,248);
 arr(s,"b-field-to-optics",208,319,247,C.purple,2.4);
 txt(s,"b-field-label","复场",210,282,34,22,13,C.gray,true,"center");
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
 txt(s,"b-top-note","五个耦合端分别对准同一像面上的五个不同位置；不插入分光片复制整场。",575,425,620,23,14,C.gray,true,"center");
 hline(s,"b-divider",64,463,1216,C.line,1.2);
 txt(s,"method-label","方法示意",66,474,150,28,20,C.plum,true);
 step(s,1,"同一时段照明五个 ROI","返回场保留各位置的空间信息",xs[0],ww);
 step(s,2,"共用接收光学成像","M2准直，M3把五个位置映到像面",xs[1],ww);
 step(s,3,"像面分开耦合","五个芯端各对准一个 ROI 像",xs[2],ww);
 step(s,4,"五通道同步记录","各自处理样品和参考后比较",xs[3],ww);
 for(let i=0;i<3;i++)arr(s,"b-step-arrow-"+i,xs[i]+ww-7,536,xs[i+1]-8,C.pink,1.7);
 footer(s,"成像位置、耦合效率与同面装配空间需核查；衍射、像差、错位和有限芯径可能造成串扰。");
 s.speakerNotes.text="按用户澄清，B指同一返回光场中五个不同ROI的空间信息经共用接收成像光路映到五个像面位置，再用五个独立耦合/光谱通道采集；不使用级联楔片从同一光束连续抽取功率。图为结构概念示意，非比例光线追迹或已验证方案。";
}
{
 const s=p.slides.add(); console.log("slide3");
 head(s,"同步结构 B2｜复制完整视场后逐支路选点","四个依次取光的分光片形成五条支路；每条保留整个 ROI 视场，再在本支路像面选择一个位置");
 txt(s,"b2-label-structure","结构示意",66,158,150,26,20,C.plum,true);
 sample(s,58,250); console.log("s3-sample");
 arr(s,"b2-field-arrow",210,322,244,C.purple,2.1);
 add(s,"roundRect","b2-splitter-module",248,204,293,239,C.pale,C.pink,1.6,{borderRadius:8});
 console.log("s3-module");
 txt(s,"b2-splitter-title","四级依次取光",263,215,263,28,19,C.plum,true,"center");
 txt(s,"b2-input-label","整场输入",263,257,88,25,15,C.gray,true,"center");
 hline(s,"b2-trunk",356,270,512,C.purple,2.2);
 for(let i=0;i<4;i++){
   const x=375+i*32;
   add(s,"line","b2-splitter-plate-"+i,x,254,2,33,"none",C.pink,3,{position:{rotation:45}});
   txt(s,"b2-splitter-number-"+i,"S"+(i+1),x-6,288,18,20,12,C.plum,true,"center");
 }
 console.log("s3-plates");
 txt(s,"b2-splitter-principle","每片反射取出一路，透射余光进入下一级",263,318,263,38,14,C.ink,false,"center");
 txt(s,"b2-formula-head","五路主光功率路径",263,363,263,22,14,C.plum,true,"center");
 txt(s,"b2-formulas","R₁  |  T₁R₂  |  T₁T₂R₃\nT₁T₂T₃R₄  |  T₁T₂T₃T₄",266,385,258,40,13,C.gray,false,"center");
 arr(s,"b2-split-to-arms",541,322,571,C.pink,2.0);
 console.log("s3-formula");
 txt(s,"b2-arm-heading","每条支路都带有完整视场信息，再选择不同 ROI",578,163,626,28,18,C.plum,true,"center");
 const yRows=[211,258,305,352,399];
 const formulas=["R₁","T₁R₂","T₁T₂R₃","T₁T₂T₃R₄","T₁T₂T₃T₄"];
 const branchCols=[C.plum,C.purple,C.pink,C.purple,C.plum];
 for(let j=0;j<5;j++){
   const y=yRows[j], c=branchCols[j]; console.log("row",j);
   hline(s,"b2-row-rule-"+j,580,y+21,1212,C.line,0.8); console.log("rule",j);
   txt(s,"b2-formula-"+j,formulas[j],581,y-8,88,27,14,c,true,"center"); console.log("formula",j);
   arr(s,"b2-a-"+j,670,y+5,682,c,1.3); console.log("arrowa",j);
   txt(s,"b2-fullfield-"+j,"整场 ROI 1–5",684,y-8,112,27,13,C.ink,true,"center"); console.log("full",j);
   arr(s,"b2-b-"+j,796,y+5,807,c,1.3);
   add(s,"roundRect","b2-m3-"+j,809,y-8,59,27,C.lilac,C.purple,1,{borderRadius:4});
   txt(s,"b2-m3-label-"+j,"M3-"+(j+1),812,y-6,53,23,13,C.plum,true,"center");
   arr(s,"b2-c-"+j,868,y+5,879,c,1.3);
   txt(s,"b2-pick-"+j,"像面取 ROI "+(j+1),882,y-8,116,27,13,C.plum,true,"center");
   arr(s,"b2-d-"+j,999,y+5,1010,c,1.3);
   add(s,"roundRect","b2-fiber-"+j,1012,y-8,69,27,C.pinkLight,C.pink,1,{borderRadius:4});
   txt(s,"b2-fiber-label-"+j,"光纤 "+(j+1),1015,y-6,63,23,13,C.plum,true,"center");
   arr(s,"b2-e-"+j,1081,y+5,1092,c,1.3);
   txt(s,"b2-spec-"+j,"光谱仪 "+(j+1),1093,y-8,112,27,13,C.plum,true,"center");
 }
 console.log("s3-rows");
 txt(s,"b2-physics-note","各路功率、偏振和方向可能不同，不假定等分；分光片的波长响应、偏振作用、杂散光及通光仍需实物参数和模型验证。",68,461,1144,34,15,C.ink,true,"center");
 hline(s,"b2-divider",64,507,1216,C.line,1.2);
 
 step(s,1,"整场逐级分光","每片取一路，余光继续",xs[0],ww);
 step(s,2,"五路各自成像","每支路配置独立 M3",xs[1],ww);
 step(s,3,"不同位置耦合","每根光纤对准指定 ROI 像",xs[2],ww);
 step(s,4,"五通道同步记录","样品与参考分别处理",xs[3],ww);
 for(let i=0;i<3;i++)arr(s,"b2-step-arrow-"+i,xs[i]+ww-7,536,xs[i+1]-8,C.pink,1.7);
 console.log("s3-method");
 footer(s,"概念示意，不代表分光器件参数、通光、串扰或同步性能已经验证。" );
 console.log("s3-footer");
 s.speakerNotes.text="B2按用户本轮描述：四个依次取光的分光元件形成五条支路，理想情况下每条支路保留整个返回视场，随后各支路使用自己的M3成像，并在各自像面以光纤选择一个不同ROI。公式仅表示主光路径的反射/透射顺序，不给出实际光谱功率。分光器件类型、每片R/T的波长/偏振响应、支路损耗、杂散与实际光线位置未验证。图中支路结构不按比例。";
}
{
 const s=p.slides.add(); console.log("slide4");
 head(s,"B2｜支路像面坐标与采集步骤","以下坐标采用近轴倍率约定 M = −0.25；翻转、旋转或轴交换必须按实际反射光路逐支路标定");
 txt(s,"b2-map-title","物方 ROI 与各支路像面光纤中心",67,167,645,30,21,C.plum,true);
 const table=s.tables.add({rows:6,columns:3,left:66,top:208,width:700,height:285,columnWidths:[148,254,298],values:[
   ["检测通道","物方 ROI 中心 (μm)","本支路像面纤芯中心 (μm)"],
   ["中心","(0, 0)","(0, 0)"],
   ["左侧","(−250, 0)","(+62.5, 0)"],
   ["右侧","(+250, 0)","(−62.5, 0)"],
   ["下侧","(0, −250)","(0, +62.5)"],
   ["上侧","(0, +250)","(0, −62.5)"]
 ]});
 table.styleOptions={headerRow:true,bandedRows:true};
 table.borders.assign({style:"solid",fill:C.line,width:1});
 for(let r=0;r<6;r++)for(let c=0;c<3;c++){
   const cell=table.getCell(r,c);
   cell.fill=r===0?C.lilac:(r%2===0?C.pale:C.white); cell.text.style={typeface:FONT,fontSize:r===0?15:17,color:r===0?C.plum:C.ink,bold:r===0,alignment:"center"};
 }
 const bodyCells=table.cells.block({row:0,column:0,rowCount:6,columnCount:3});
 bodyCells.textStyle.fontSize=17; bodyCells.textStyle.color=C.ink; bodyCells.textStyle.alignment="center"; bodyCells.textStyle.typeface=FONT;
 const headerCells=table.cells.block({row:0,column:0,rowCount:1,columnCount:3});
 headerCells.textStyle.bold=true; headerCells.textStyle.color=C.plum; headerCells.textStyle.fontSize=15; headerCells.textStyle.typeface=FONT;
 txt(s,"b2-scale-title","名义尺寸",810,172,360,28,21,C.plum,true);
 txt(s,"b2-scale-main","倍率  M = −0.25\n50 μm 纤芯对应物方约 200 μm 直径\n物方 ROI 中心距 250 μm，对应像面偏移 62.5 μm",810,211,370,120,19,C.ink,false);
 hline(s,"b2-scale-rule",810,350,1208,C.pink,2);
 txt(s,"b2-warning-title","工程核对项",810,367,360,27,19,C.plum,true);
 txt(s,"b2-warning-text","每条支路都有自己的像面与光纤头，宏观分开安装。坐标符号只是近轴模型约定，需验证镜面折转后的坐标变换、像差、通光与串扰。",810,400,383,81,16,C.ink,false);
 hline(s,"b2-detail-divider",64,514,1216,C.line,1.2);
 
 step(s,1,"分光复制视场","五路均接收整幅 ROI 视场",xs[0],ww);
 step(s,2,"支路分别成像","M3-i 将物面映到本支路像面",xs[1],ww);
 step(s,3,"按坐标放置纤芯","每路只耦合一个指定 ROI 像",xs[2],ww);
 step(s,4,"同步采样光谱","同步触发为设计目标，待验证",xs[3],ww);
 for(let i=0;i<3;i++)arr(s,"b2-detail-step-arrow-"+i,xs[i]+ww-7,542,xs[i+1]-8,C.pink,1.7);
 footer(s,"50 μm芯径与−0.25倍率为名义起点；器件规格、公差和反射后的坐标均待验证。");
 s.speakerNotes.text="表中坐标与尺寸来自用户本轮给出的B2描述及wiki/04_Experiments/Receiver_ROI_Design_20261027.md第65行附近的共同尺寸起点。采用名义近轴倍率M=-0.25：物方±250μm映为像方∓62.5μm；50μm芯径对应物方约200μm直径。坐标未经过真实反射面追迹，须逐支路标定。图表不证明实际机械可装、光学无串扰或同步精度。";
}

await fs.mkdir(build,{recursive:true});await fs.mkdir(outDir,{recursive:true});
for(let i=0;i<p.slides.items.length;i++){console.log("render slide",i+1);let b=await p.export({slide:p.slides.items[i],format:"png",scale:1.5});await fs.writeFile(path.join(build,"slide-"+(i+1)+".png"),new Uint8Array(await b.arrayBuffer()));}
console.log("inspect deck");let insp=await p.inspect({kind:"slide,textbox,shape,notes",maxChars:30000});await fs.writeFile(path.join(build,"inspect.ndjson"),insp.ndjson,"utf8");
const {finalizePresentation}=await import(pathToFileURL("C:/Users/wuxianzhi/.codex/plugins/cache/openai-primary-runtime/presentations/26.1025.11240/skills/presentations/container_tools/artifact_tool_utils.mjs").href);
console.log("export pptx");const candidate=path.join(build,"candidate.pptx");await(await PresentationFile.exportPptx(p)).save(candidate);
console.log("finalize");const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath,pythonExecutable:"C:/Users/wuxianzhi/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe",integrityValidatorPath:"C:/Users/wuxianzhi/.codex/plugins/cache/openai-primary-runtime/presentations/26.1025.11240/skills/presentations/container_tools/inspect_presentation_package_integrity.py",layoutValidatorPath:"C:/Users/wuxianzhi/.codex/plugins/cache/openai-primary-runtime/presentations/26.1025.11240/skills/presentations/container_tools/inspect_presentation_layout_geometry.py",layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-heading-fit","--require-native-table-slide","4"],requiredNativeTableOwnerSlides:[4],requiredNativeChartOwnerSlides:[],fontPolicy:{basis:"design",families:[FONT]},verifyArtifactToolImport:true,receiptPath:path.join(build,"validation.json")});console.log(JSON.stringify({finalPath,result},null,2));