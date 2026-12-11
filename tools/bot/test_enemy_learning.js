const fs=require('fs'),vm=require('vm'),assert=require('assert');
const polls=[];let requests=0;
const sandbox={document:{hidden:true},dashboardActivity:{poll:fn=>polls.push(fn),json:async()=>{requests++;return {prepared:false}}},
 esc:v=>String(v).replaceAll('<','&lt;').replaceAll('>','&gt;'),fmt:(v,n=1)=>Number(v).toFixed(n),num:v=>v==null?'—':String(v),
 detOpen:()=>'',timeOf:v=>String(v),card:(a,b)=>a+b,render:()=>{}};
vm.createContext(sandbox);vm.runInContext(fs.readFileSync(__dirname+'/enemy_learning.js','utf8'),sandbox);
(async()=>{
 await vm.runInContext('refreshEnemyLearning()',sandbox);assert.equal(requests,0);
 sandbox.document.hidden=false;await polls[0](true);assert.equal(requests,1);
 const fixture={prepared:true,round:0,config:{max_rounds:4},state:{phase:'screen'},manifest:{opponent:'fixed'},
  candidates:[{id:'baseline',label:'<script>bad</script>',profile:{lead:.18},screen:{n:1,lunge_hit_rate:0,samples:20,hits:0,score:0,decision:'control'},confirm:{n:0},moments:[]}],
  human:{created:123,runs:[{hero:'clerk',danger:1,wave:7,kills:835,killer:'chaser',max_hp:33,last_hits:[]}]},suggestions:[],bot_guidance:{status:'waiting'}};
 vm.runInContext('enemyLearningState='+JSON.stringify(fixture),sandbox);
 let html=vm.runInContext('enemyLearningView()',sandbox);
 assert(!html.includes('<script>bad'));assert(html.includes('&lt;script&gt;bad'));assert(html.includes('0.0%'));
 assert(html.includes('835'));assert(html.includes('Ожидаем подходящие'));assert(html.includes('Игра: без автозамены'));
 assert(html.includes('1/6'));assert(html.includes('0/12'));
 console.log('enemy UI: escaping, zero vs missing, separate cohorts, no false promotion, hidden polling OK');
})().catch(e=>{console.error(e);process.exitCode=1});
