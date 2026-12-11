const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const source=fs.readFileSync(__dirname+'/movement.js','utf8'),storage=new Map();
function context(saved=storage){
 const handlers={},visibility=[];let requests=0,frames=0;
 const sandbox={document:{hidden:false,addEventListener:(name,fn)=>handlers[name]=fn,getElementById:()=>null},AbortController,
 localStorage:{getItem:key=>saved.get(key)??null,setItem:(key,value)=>saved.set(key,value)},render(){},
 requestAnimationFrame:()=>++frames,cancelAnimationFrame(){},
 dashboardActivity:{poll(){},onVisibility:fn=>visibility.push(fn),json:async()=>{requests++;return {runs:[]}}}};
 vm.createContext(sandbox);vm.runInContext(source,sandbox);
 return {sandbox,handlers,visibility,requests:()=>requests,frames:()=>frames};
}
const first=context();
assert.equal(vm.runInContext('movementEnabled',first.sandbox),true);
assert.equal(vm.runInContext('movementGallerySpeed',first.sandbox),8);
assert.equal(vm.runInContext('movementSpeed',first.sandbox),8);
first.handlers.change({target:{id:'movement-gallery-speed',value:'32'}});
first.handlers.change({target:{id:'movement-speed',value:'16'}});
first.handlers.change({target:{id:'movement-enabled',checked:false}});
const reloaded=context();
assert.equal(vm.runInContext('movementEnabled',reloaded.sandbox),false);
assert.equal(vm.runInContext('movementGallerySpeed',reloaded.sandbox),32);
assert.equal(vm.runInContext('movementSpeed',reloaded.sandbox),16);
// Visibility must pause without clearing the user's buffers or position.
vm.runInContext("movementEnabled=true;movementReplays.set('run',{time:17,data:{samples:[]}})",reloaded.sandbox);
reloaded.sandbox.document.hidden=true;reloaded.visibility[0](false);
assert.equal(vm.runInContext("movementReplays.get('run').time",reloaded.sandbox),17);
assert.equal(vm.runInContext('movementAnimationFrame',reloaded.sandbox),null);
const frames=reloaded.frames();vm.runInContext('movementAnimate(1000)',reloaded.sandbox);
assert.equal(reloaded.frames(),frames,'hidden animation must not schedule RAF');
reloaded.sandbox.document.hidden=false;reloaded.visibility[0](true);
assert.ok(reloaded.frames()>frames);
assert.equal(vm.runInContext('movementLast',reloaded.sandbox),0,'resume must not fast-forward hidden time');
const invalid=context(new Map([['pomoyka.replay.preferences.v1','{broken']]));
assert.equal(vm.runInContext('movementEnabled&&movementGallerySpeed===8',invalid.sandbox),true);
console.log('replay defaults, persistence/reload, invalid storage and visibility pause: OK');
