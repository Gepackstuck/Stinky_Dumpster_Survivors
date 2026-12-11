const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/dashboard.html','utf8');
const block=(a,b)=>html.slice(html.indexOf(a),html.indexOf(b,html.indexOf(a)));
const live={innerHTML:''};let renders=0,lookups=0;
const state={version:'current',counts:{ready:0,running:1},archive_counts:{ready:18,invalid:3},
 mode:'Автоматически: один раз в 7 минут',scheduler:{note:'Gemma анализирует журнал'}};
const sandbox={analystState:{},analystError:'',ANALYST_STATUS:{ready:'Готово',running:'Анализируется',invalid:'Невалидный ответ'},
 esc:v=>String(v),num:String,timeOf:String,render:()=>renders++,
 document:{hidden:false,getElementById:id=>{lookups++;assert.equal(id,'analyst-live-status');return live}},
 dashboardActivity:{json:async()=>state}};
vm.createContext(sandbox);
vm.runInContext(block('function analystStatusHTML(){','function analystView(){'),sandbox);
vm.runInContext(block('async function refreshAnalyst(){',"document.addEventListener('change',e=>{if(e.target.id==='analysis-select')"),sandbox);
(async()=>{
 await vm.runInContext('refreshAnalyst()',sandbox);
 assert(live.innerHTML.includes('Текущий протокол: current'));
 assert(live.innerHTML.includes('Готово: 0'));assert(live.innerHTML.includes('Анализируется: 1'));
 assert(live.innerHTML.includes('Готово 18'));assert(live.innerHTML.includes('7 минут'));
 assert.equal(renders,0,'status refresh must not rebuild the focused selector');
 sandbox.document.hidden=true;await vm.runInContext('refreshAnalyst()',sandbox);assert.equal(lookups,1);
 console.log('analyst live status: current/archive, cadence, focused controls and hidden polling OK');
})().catch(e=>{console.error(e);process.exitCode=1});
