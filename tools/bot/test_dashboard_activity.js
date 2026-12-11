// Visibility/network lifecycle tests using deterministic timers; no browser claims.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const listeners={},timers=new Map();let nextTimer=0,calls=[],signals=[];
const sandbox={document:{hidden:true,addEventListener:(name,fn)=>listeners[name]=fn},AbortController,console,
 setInterval:fn=>{timers.set(++nextTimer,fn);return nextTimer},clearInterval:id=>timers.delete(id),
 fetch:async(url,options)=>{calls.push(url);signals.push(options.signal);return {ok:true,json:async()=>({url})}}};
vm.createContext(sandbox);vm.runInContext(fs.readFileSync(__dirname+'/dashboard_activity.js','utf8'),sandbox);
vm.runInContext("dashboardActivity.poll(()=>dashboardActivity.json('/data'),5000);dashboardActivity.start()",sandbox);
const flush=()=>new Promise(resolve=>setImmediate(resolve));
(async()=>{
 await flush();assert.equal(calls.length,0);assert.equal(timers.size,0,'hidden boot must not start polling');
 sandbox.document.hidden=false;listeners.visibilitychange();await flush();
 assert.deepEqual(calls,['/data']);assert.equal(timers.size,1);
 for(const fn of timers.values())fn();await flush();assert.equal(calls.length,2);
 sandbox.document.hidden=true;listeners.visibilitychange();assert.equal(timers.size,0);
 await assert.rejects(vm.runInContext("dashboardActivity.json('/hidden')",sandbox),error=>error.name==='AbortError');
 assert.equal(calls.length,2);
 // A response which ignores AbortSignal must still not be committed after resume.
 sandbox.document.hidden=false;listeners.visibilitychange();await flush();
 let resolveBody;
 sandbox.fetch=async(url,options)=>{signals.push(options.signal);return {ok:true,json:()=>new Promise(resolve=>resolveBody=resolve)}};
 const pending=vm.runInContext("dashboardActivity.json('/slow')",sandbox);await flush();
 const signal=signals.at(-1);sandbox.document.hidden=true;listeners.visibilitychange();assert.equal(signal.aborted,true);
 sandbox.document.hidden=false;listeners.visibilitychange();
 resolveBody({stale:true});await assert.rejects(pending,error=>error.name==='AbortError');
 // The captured body is the latest poll body after resume; stop without waiting for it.
 console.log('dashboard hidden boot, polling suspension/resume, abort and stale body: OK');
})().catch(error=>{console.error(error);process.exitCode=1});
