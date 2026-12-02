// Execute the real viewer runtime against a minimal DOM/canvas adapter.
// Tests display logic only, not a substitute for full browser visual QA.
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path'),crypto=require('crypto');
const O=__dirname,data=JSON.parse(fs.readFileSync(path.join(O,'compact_geometry_and_saved_rays.json'),'utf8'));
let queued=[],ops=[];const handlers={};
const ctx=new Proxy({}, {get:(o,k)=>k in o?o[k]:(...a)=>{ops.push([k,...a]);},set:(o,k,v)=>{o[k]=v;return true;}});
function element(){return {value:'',checked:false,textContent:'',style:{},children:[],dataset:{},events:{},append(...a){this.children.push(...a)},addEventListener(k,fn){this.events[k]=fn},querySelectorAll(){return this.children.flatMap(c=>c.children.filter(x=>x.type==='checkbox'))}};}
const keys=['data','canvas','palette','focus','view','fiber','arm','edges','labels','alpha','alpha-text','parts','detail'],els=Object.fromEntries(keys.map(k=>[k,element()]));els.data.textContent=JSON.stringify(data);
els.canvas.getContext=()=>ctx;els.canvas.getBoundingClientRect=()=>({width:736,height:530,left:0,top:0});els.canvas.setPointerCapture=()=>{};
const root={querySelector:s=>els[s.match(/"([^"\]]+)"/)[1]]};
const colors={'--foreground':'rgb(20,30,40)','--muted-foreground':'rgb(95,110,120)','--border':'rgb(180,190,200)','--background':'rgb(255,255,255)','--viz-series-1':'rgb(40,110,200)','--viz-series-2':'rgb(195,70,70)','--viz-series-3':'rgb(50,140,110)'};
const env={document:{getElementById:()=>root,createElement:()=>element(),documentElement:{}},window:{devicePixelRatio:1,addEventListener(){}},getComputedStyle:e=>({color:colors[(e.style?.color||'').match(/var\((.*?)\)/)?.[1]]||colors['--foreground'],fontFamily:'sans-serif'}),ResizeObserver:class{observe(){}},MutationObserver:class{observe(){}},requestAnimationFrame:fn=>queued.push(fn),setTimeout:fn=>{return 1},clearTimeout(){},console};
vm.runInNewContext(fs.readFileSync(path.join(O,'viewer_runtime.js'),'utf8'),env);
const flush=()=>{while(queued.length)queued.shift()();};flush();
const tests={initial_draw:Number(els.canvas.dataset.renderRevision)>0,chief_count:els.canvas.dataset.visibleRays==='30',native_surface_records:els.canvas.dataset.visibleComponents==='13'};
const hash=()=>crypto.createHash('sha256').update(JSON.stringify(ops)).digest('hex');
const fire=(key,event,e={})=>els[key].events[event](e);
ops=[];fire('canvas','pointerdown',{pointerId:1,clientX:350,clientY:250,button:0});fire('canvas','pointermove',{pointerId:1,clientX:430,clientY:290});flush();const rotated=hash();ops=[];fire('canvas','pointermove',{pointerId:1,clientX:480,clientY:340});flush();tests.rotation_changes_coordinates=rotated!==hash();fire('canvas','pointerup',{pointerId:1,clientX:480,clientY:340});
els.fiber.value='3';fire('fiber','change');flush();tests.fiber_filter=els.canvas.dataset.visibleRays==='6';
els.edges.checked=true;fire('edges','change');flush();tests.angular_controls_toggle=els.canvas.dataset.visibleRays==='30';
els.arm.value='blue';fire('arm','change');flush();tests.arm_filter=els.canvas.dataset.visibleRays==='15';
const parts=els.parts.querySelectorAll('input'),first=parts.find(p=>Number(p.value)===2);first.checked=false;first.events.change();flush();tests.hide_native_surface=els.canvas.dataset.visibleComponents==='12';
ops=[];fire('canvas','wheel',{deltaY:-240,preventDefault(){}});flush();const zoomed=hash();ops=[];fire('canvas','wheel',{deltaY:400,preventDefault(){}});flush();tests.zoom_changes_coordinates=zoomed!==hash();
for(const key of ['top','side','end','orbit']){els.view.value=key;fire('view','change');flush();tests['view_'+key]=ops.length>0;}
els.focus.value='blue';fire('focus','change');flush();tests.local_focus=ops.length>0;
els.alpha.value='0';fire('alpha','input');flush();tests.opacity_toggle=els['alpha-text'].textContent==='0%';
const result={validation:'Display runtime logic with DOM/canvas adapter; browser visual inspection not implied',tests,passed:Object.values(tests).every(Boolean),render_revisions:Number(els.canvas.dataset.renderRevision)};
fs.writeFileSync(path.join(O,'interaction_checks.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));assert(result.passed);
