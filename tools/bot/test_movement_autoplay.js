// Logic tests only; this does not claim visual/browser validation.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const sandbox={document:{hidden:false,addEventListener(){},getElementById(){return null}},window:{innerHeight:900},fetch:()=>new Promise(()=>{}),setInterval(){},requestAnimationFrame(){return 1},cancelAnimationFrame(){},AbortController,render(){},detOpen:()=>'',D:{progress:{workers:Array(10).fill({})}},esc:String,attr:String,num:String,fmt:String,card:(title,body)=>body};
sandbox.dashboardActivity={poll(){},onVisibility(){},json:async(...args)=>(await sandbox.fetch(...args)).json()};
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(__dirname+'/movement.js','utf8'),sandbox);
vm.runInContext(`
 const rows=[{t:0},{t:1},{t:2}];
 if(movementSampleIndex(rows,-1)!==0||movementSampleIndex(rows,1.5)!==1||movementSampleIndex(rows,99)!==2)throw Error('timeline');
 if(movementEnabled!==true)throw Error('must start enabled');
 if(movementSpeed!==8||movementGallerySpeed!==8)throw Error('default speed');
 movementEnabled=false;
 const off=movementView();if(off.includes('<canvas')||!off.includes('Показывать повторы')||off.includes(' checked'))throw Error('off view');
 movementEnabled=true;
 movementIndex={runs:[{id:'one',source_label:'Диагностическая запись'}]};
 const html=movementGalleryHTML();
 if(!html.includes('до 10 карт')||!html.includes('×8')||html.includes('replay-one'))throw Error('do not invent missing data');
 movementReplays.set('one',{data:{samples:[{t:0},{t:1}]},time:0});
 if(!movementGalleryHTML().includes('replay-one'))throw Error('auto canvas');
`,sandbox);
assert.equal(vm.runInContext('movementVisible(null)',sandbox),false);
sandbox.document.hidden=true;
assert.equal(vm.runInContext('movementVisible({getBoundingClientRect:()=>({width:100,height:100,top:0,bottom:100})})',sandbox),false);
sandbox.document.hidden=false;
assert.equal(vm.runInContext('movementVisible({getBoundingClientRect:()=>({width:100,height:100,top:1000,bottom:1100})})',sandbox),false);
console.log('movement autoplay logic: OK');
const noop=()=>{};
const context=new Proxy({}, {get:(target,key)=>target[key]??noop});
const canvas={width:360,height:270,getContext:()=>context,getBoundingClientRect:()=>({width:360,height:270,top:0,bottom:270})};
sandbox.document.getElementById=id=>id==='replay-sample'?canvas:null;
vm.runInContext(`
 movementGallerySpeed=4;
 movementReplays.clear();movementReplays.set('sample',{time:0,data:{arena_size:1400,samples:[
 {t:0,pos:[1,2],enemies:[],hp:10,max_hp:10,w:1},
 {t:10,pos:[2,3],enemies:[],hp:10,max_hp:10,w:1}]}});
 movementLast=0;movementFrameAt=0;
 for(let tick=1;tick<=21;tick++)movementAnimate(tick*50);
 if(Math.abs(movementReplays.get('sample').time-4)>0.001)throw Error('playback is not x4');
 movementGalleryPlaying=false;movementAnimate(1100);
 if(Math.abs(movementReplays.get('sample').time-4)>0.001)throw Error('pause changes time');
`,sandbox);
console.log('movement x4 clock and pause: OK');

vm.runInContext(`
 movementGalleryPlaying=true;movementGallerySpeed=32;
 movementReplays.get('sample').time=0;movementLast=0;movementFrameAt=0;
 for(let tick=1;tick<=21;tick++)movementAnimate(tick*50);
 if(Math.abs(movementReplays.get('sample').time-2)>0.001)throw Error('x32 or looping broken');
 setMovementEnabled(false);
 if(movementReplays.size||movementData!==null||movementIndex!==null||movementAnimationFrame!==null)throw Error('disable must clear buffers and stop frames');
`,sandbox);
console.log('movement x32 looping and disabled cleanup: OK');
async function checkOptInRequests(){
 let calls=[],resolveIndex,firstSignal;
 sandbox.fetch=(route,options)=>{
  calls.push(route);firstSignal=options.signal;
  return new Promise(resolve=>{resolveIndex=resolve});
 };
 await vm.runInContext('movementRefresh()',sandbox);
 assert.equal(calls.length,0,'disabled refresh must not request the index');
 vm.runInContext('setMovementEnabled(true)',sandbox);
 assert.deepEqual(calls,['/api/movement/index']);
 vm.runInContext('setMovementEnabled(false)',sandbox);
 assert.equal(firstSignal.aborted,true);
 resolveIndex({ok:true,json:async()=>({runs:[{id:'late'}]})});
 await new Promise(resolve=>setImmediate(resolve));
 assert.equal(calls.length,1,'an index finishing after switch-off must not fetch coordinates');
 assert.equal(vm.runInContext('movementReplays.size',sandbox),0);
 assert.equal(vm.runInContext('movementIndex',sandbox),null);
 sandbox.fetch=async route=>{
  calls.push(route);
  return {ok:true,json:async()=>route==='/api/movement/index'?{runs:[{id:'new',bytes:10}]}:{samples:[{t:0,pos:[1,2]}]}};
 };
 vm.runInContext('setMovementEnabled(true)',sandbox);
 await new Promise(resolve=>setImmediate(resolve));
 assert.equal(vm.runInContext("movementReplays.has('new')",sandbox),true,'enable loads the latest recordings');
 vm.runInContext('setMovementEnabled(false)',sandbox);
 console.log('movement opt-in requests, cancellation and stale response protection: OK');
}
checkOptInRequests().catch(error=>{console.error(error);process.exitCode=1});
vm.runInContext(`
 const info={identity:{hero:'hobo',seed:1},source:{run_path:'test'},
 final:{result:'win',kills:999,weapons:[{id:'future_gun',tier:3}],dealt:{future_gun:20}},
 waves:[{w:1,weapons:['mop:1','mop:1'],dealt:{mop:12},dmg:0}],
 purchases:[{wave:1,id:'future_gun',kind:'weapon',price:0}]};
 const waveHtml=movementWaveInfoHTML({run_info:info},1);
 if(waveHtml.includes('future_gun')||!waveHtml.includes('Итоги волны 1')||!waveHtml.includes('всю волну'))throw Error('future equipment leaked into wave');
 const rowsHtml=movementWeaponRows(['mop:1','mop:1','gun:2'],{mop:12,gun:0});
 if((rowsHtml.match(/<b>12<\\/b>/g)||[]).length!==1||!rowsHtml.includes('×2')||!rowsHtml.includes('<b>0</b>'))throw Error('duplicate copies or zero damage');
 if(!movementWeaponRows(['unknown:1'],{}).includes('<b>—</b>'))throw Error('missing damage must stay unknown');
 if(!movementRunSummaryHTML({run_info:info},'summary').includes('future_gun'))throw Error('final build missing');
`,sandbox);
let waveWrites=0;
const loadout={dataset:{},set innerHTML(value){waveWrites++;}};
const live={textContent:''};
sandbox.document.getElementById=id=>id==='info-loadout'?loadout:id==='info-live'?live:null;
vm.runInContext(`
 movementUpdateRunInfo({run_info:null},{w:1,kills:0,coins:0,enemy_count:0},'info');
 movementUpdateRunInfo({run_info:null},{w:1,kills:2,coins:3,enemy_count:4},'info');
`,sandbox);
assert.equal(waveWrites,1,'wave table must not be rebuilt every animation frame');
assert.ok(live.textContent.includes('убийства 2')&&live.textContent.includes('монеты 3'));
console.log('movement run info scope, grouped damage, missing values and frame updates: OK');
