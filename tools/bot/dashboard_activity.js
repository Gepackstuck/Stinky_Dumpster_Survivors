/* One visibility lifecycle for dashboard polling and JSON requests. */
const dashboardActivity=(()=>{
 let started=false,generation=0;
 const requests=new Set(),polls=[],listeners=[];
 const aborted=()=>Object.assign(new Error('Вкладка скрыта или запрос отменён'),{name:'AbortError'});
 async function json(url,options={}){
  if(document.hidden)throw aborted();
  const epoch=generation,controller=new AbortController(),external=options.signal;
  if(external?.aborted)throw aborted();
  const cancel=()=>controller.abort();external?.addEventListener('abort',cancel,{once:true});requests.add(controller);
  try{
   const response=await fetch(url,{...options,signal:controller.signal});
   if(!response.ok)throw Error('HTTP '+response.status);
   const value=await response.json();
   if(controller.signal.aborted||document.hidden||epoch!==generation)throw aborted();
   return value;
  }finally{requests.delete(controller);external?.removeEventListener('abort',cancel)}
 }
 async function run(poll,immediate){
  if(document.hidden||poll.running===generation)return;
  const epoch=generation;poll.running=epoch;
  try{await poll.fn(immediate)}catch(error){if(error.name!=='AbortError')console.error('dashboard update',error)}
  finally{if(poll.running===epoch)poll.running=null}
 }
 function activate(poll){
  run(poll,true);
  poll.timer=setInterval(()=>run(poll,false),poll.interval);
 }
 function poll(fn,interval){
  const entry={fn,interval,timer:null,running:null};polls.push(entry);
  if(started&&!document.hidden)activate(entry);
 }
 function onVisibility(fn){listeners.push(fn)}
 function visibility(){
  generation++;
  for(const entry of polls){if(entry.timer!==null)clearInterval(entry.timer);entry.timer=null}
  if(document.hidden){for(const request of requests)request.abort();requests.clear()}
  for(const listener of listeners)listener(!document.hidden);
  if(!document.hidden)for(const entry of polls)activate(entry);
 }
 function start(){if(started)return;started=true;visibility()}
 document.addEventListener('visibilitychange',()=>{if(started)visibility()});
 return {json,poll,onVisibility,start};
})();
