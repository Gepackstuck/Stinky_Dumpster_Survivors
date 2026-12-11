const fs=require('fs'),vm=require('vm'),assert=require('assert');
const polls=[],events={};let requests=0;
const sandbox={document:{hidden:true,addEventListener:(n,f)=>events[n]=f},
 dashboardActivity:{poll:f=>polls.push(f),json:async()=>{requests++;return {coverage:{},experiments:[]}}},
 esc:v=>String(v).replaceAll('<','&lt;').replaceAll('>','&gt;'),fmt:(v,n=1)=>Number(v).toFixed(n),num:v=>v==null?'—':String(v),
 N:{heroes:{}},detOpen:()=>'',card:(a,b)=>a+b,render:()=>{}};
vm.createContext(sandbox);vm.runInContext(fs.readFileSync(__dirname+'/balance_lab.js','utf8'),sandbox);
(async()=>{
 await vm.runInContext('refreshBalanceLab()',sandbox);assert.equal(requests,0);
 sandbox.document.hidden=false;await polls[0](true);assert.equal(requests,1);
 vm.runInContext(`balanceLabState={coverage:{heroes:{hobo:{n:0,win_rate:null},cat:{n:1,win_rate:0,ci95:[0,.8]}}},experiments:[],hypotheses:[{text:'<script>bad</script>',experiments:[]}]}`,sandbox);
 const html=vm.runInContext('balanceLabView()',sandbox);
 assert(html.includes('Нет наблюдений'));assert(html.includes('0.0%'));assert(html.includes('Малая выборка'));
 assert(!html.includes('<script>bad'));assert(html.includes('&lt;script&gt;bad'));
 assert(html.includes('Причина не проверена'));assert(html.includes('Принятых балансных изменений пока нет'));
 console.log('lab missing/zero, escaped hypotheses, no false approvals, hidden polling: OK');
})().catch(e=>{console.error(e);process.exitCode=1});
