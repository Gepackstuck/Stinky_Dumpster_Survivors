// Regression tests for renderer/event logic; not a visual browser test.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const html=fs.readFileSync(__dirname+'/dashboard.html','utf8');
const main={innerHTML:'old'};
let focusCount=0,restored=0;
const focused={id:'analysis-select',closest:()=>({}),matches:()=>false,focus:options=>{assert.equal(options.preventScroll,true);focusCount++}};
const sandbox={D:{},loadedScope:'train',section:'home',anchor:'',pointerInChart:false,pointerPressed:false,pendingRender:false,
 CHARTS:[],SPECS:{},mounted:true,document:{activeElement:focused,body:{},getElementById:()=>focused},
 window:{getSelection:()=>null,scrollTo(){}},requestedScope:()=>'train',captureLayout:()=>({y:300}),
 hideTip(){},restoreLayout:saved=>{assert.equal(saved.y,300);restored++},headHTML:()=>'',
 VIEWS:{home:()=>({h:'updated'})},$:()=>main,notifyError:message=>{throw Error(message)},console};
vm.createContext(sandbox);
vm.runInContext(html.slice(html.indexOf('function busy(){'),html.indexOf('function captureLayout(){')),sandbox);
vm.runInContext(html.slice(html.indexOf('function render('),html.indexOf('async function load(')),sandbox);
vm.runInContext('render(false)',sandbox);
assert.equal(main.innerHTML,'old');
assert.equal(sandbox.pendingRender,true);
vm.runInContext('render(false,true)',sandbox);
assert.equal(main.innerHTML,'updated');
assert.equal(focusCount,1);
assert.equal(restored,1);
assert.equal(sandbox.pendingRender,false);
main.innerHTML='before click';sandbox.pointerPressed=true;focused.matches=()=>true;
vm.runInContext('render(false)',sandbox);
assert.equal(main.innerHTML,'before click','refresh must wait for pointerup/click even on a summary');
sandbox.pointerPressed=false;focused.matches=()=>false;

const handlers={};
const detailState=new Set();
const eventSandbox={ui:{det:detailState},document:{addEventListener:(name,fn)=>handlers[name]=fn},requestAnimationFrame(){}};
vm.createContext(eventSandbox);
vm.runInContext(html.slice(html.indexOf('// Save the intent'),html.indexOf('function detOpen(')),eventSandbox);
const detail={dataset:{det:'gemma-report'},open:false,isConnected:true,matches:()=>true};
handlers.click({target:{closest:()=>({parentElement:detail})}});
assert.equal(detailState.has('gemma-report'),true,'intent must be saved before asynchronous toggle');
detail.open=true;
handlers.click({target:{closest:()=>({parentElement:detail})}});
assert.equal(detailState.has('gemma-report'),false);
detailState.add('gemma-report');
handlers.toggle({target:{closest:()=>({...detail,open:false,isConnected:false})}});
assert.equal(detailState.has('gemma-report'),true,'detached old details must not erase the new state');

// Exercise the actual selection listener while focus remains on the select.
let selectedRender;
const selectSandbox={ui:{det:new Set()},render:(...args)=>selectedRender=args,document:{addEventListener:(name,fn)=>handlers['analysis-'+name]=fn}};
vm.createContext(selectSandbox);
const selectionLine=html.split('\n').find(line=>line.startsWith("document.addEventListener('change',e=>{if(e.target.id==='analysis-select')"));
vm.runInContext(selectionLine,selectSandbox);
handlers['analysis-change']({target:{id:'analysis-select',value:'report-2'}});
assert.deepEqual(selectedRender,[false,true]);
assert.equal(selectSandbox.ui.det.has('gemma-report'),true);

async function checkMap(){
 const mapHandlers={};let mapRender;
 const mapSandbox={document:{hidden:false,activeElement:{id:'movement-load'},getElementById:()=>({value:'arm1_on'}),addEventListener:(name,fn)=>mapHandlers[name]=fn},
 AbortController,fetch:()=>new Promise(()=>{}),setInterval(){},requestAnimationFrame(){},ui:{det:new Set()},render:(...args)=>mapRender=args};
 mapSandbox.dashboardActivity={poll(){},onVisibility(){},json:async(...args)=>(await mapSandbox.fetch(...args)).json()};
 vm.createContext(mapSandbox);
 vm.runInContext(fs.readFileSync(__dirname+'/movement.js','utf8'),mapSandbox);
 vm.runInContext('movementEnabled=true',mapSandbox);
 mapSandbox.fetch=async()=>({ok:true,json:async()=>({samples:[{t:0,pos:[1,2]}]})});
 await mapHandlers.click({target:{id:'movement-load',closest:()=>null}});
 assert.deepEqual(mapRender,[false,true]);
 assert.equal(mapSandbox.ui.det.has('movement-detail'),true);
 console.log('dashboard focus, immediate selection/map and details state: OK');
}
checkMap().catch(error=>{console.error(error);process.exitCode=1});
