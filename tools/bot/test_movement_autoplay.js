// Logic tests only; this does not claim visual/browser validation.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const sandbox={document:{hidden:false,addEventListener(){},getElementById(){return null}},window:{innerHeight:900},fetch:()=>new Promise(()=>{}),setInterval(){},requestAnimationFrame(){},D:{progress:{workers:Array(10).fill({})}},esc:String,attr:String,num:String,fmt:String,card:(title,body)=>body};
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(__dirname+'/movement.js','utf8'),sandbox);
vm.runInContext(`
 const rows=[{t:0},{t:1},{t:2}];
 if(movementSampleIndex(rows,-1)!==0||movementSampleIndex(rows,1.5)!==1||movementSampleIndex(rows,99)!==2)throw Error('timeline');
 if(movementSpeed!==4)throw Error('default speed');
 movementIndex={runs:[{id:'one',source_label:'Диагностическая запись'}]};
 const html=movementGalleryHTML();
 if(!html.includes('до 10 карт')||!html.includes('×4')||html.includes('replay-one'))throw Error('do not invent missing data');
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
