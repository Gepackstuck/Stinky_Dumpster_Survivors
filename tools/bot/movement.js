let behaviorData=null;
const MOVEMENT_PREFS_KEY='pomoyka.replay.preferences.v1';
function loadMovementPreferences(){
 try{const value=JSON.parse(localStorage.getItem(MOVEMENT_PREFS_KEY));return value&&typeof value==='object'&&!Array.isArray(value)?value:{}}catch{return {}}
}
const movementPreferences=loadMovementPreferences();
let movementEnabled=typeof movementPreferences.enabled==='boolean'?movementPreferences.enabled:true;
let movementGeneration=0,movementAnimationFrame=null,movementController=null,movementDetailController=null;
let movementGallerySpeed=[4,8,16,32].includes(movementPreferences.gallerySpeed)?movementPreferences.gallerySpeed:8;
const movementReplays=new Map();
let movementGalleryPlaying=true,movementFrameAt=0,movementRefreshing=false;
const MOVEMENT_FPS=20;
let movementData=null,movementIndex=null,movementError='',movementTime=0,movementPlaying=false;
let movementSpeed=[.5,1,2,4,8,16,32].includes(movementPreferences.detailSpeed)?movementPreferences.detailSpeed:8;
let movementLast=0,movementRequest=false;
function saveMovementPreferences(){
 try{localStorage.setItem(MOVEMENT_PREFS_KEY,JSON.stringify({enabled:movementEnabled,gallerySpeed:movementGallerySpeed,detailSpeed:movementSpeed}))}catch{}
}
function movementView(){
 const control=`<label class="replay-switch"><input id="movement-enabled" type="checkbox" role="switch"${movementEnabled?' checked':''}><span>Показывать повторы</span></label>`;
 if(!movementEnabled)return card('Повторы завершённых забегов',control+'<p class="hint mt10">Выключены. Включите, чтобы загрузить последние доступные записи. Координаты не загружаются, анимация остановлена.</p>',null,{id:'movement'});
 const recorded=!!movementIndex?.runs?.some(r=>r.run_path);
 const status=recorded?null:movementIndex?.measurement;
 const options=(movementIndex?.runs||[]).map(r=>`<option value="${attr(r.id)}"${movementData?.diagnostic_id===r.id?' selected':''}>${esc(r.id)} · ${num(Math.round(r.bytes/1024))} КБ gzip</option>`).join('');
 return card('Повторы завершённых забегов',`${control}<p class="hint">${recorded?'Последние завершённые забеги с записанными координатами.':'Пока доступны только две диагностические записи hobo d0, волны 1–4; это не свежие забеги текущей фермы.'} Интерполированные срезы, не видео и не точный повтор столкновений.</p>${status?`<p class="callout ${status.budget_passed?'':'warn'}">Накладное wall time: ${fmt(status.wall_overhead_pct)}%. Траектории ${status.identical_trace?'совпали':'расходятся; влияние записи не установлено'}. В живое обучение запись не включена.</p>`:''}${movementError?'<p class="callout warn">'+esc(movementError)+'</p>':''}${movementGalleryHTML()}<details class="det" data-det="movement-detail"${detOpen('movement-detail')}><summary>Подробный просмотр одной записи</summary><label>Диагностика <select id="movement-select">${options||'<option>Ещё нет записей</option>'}</select></label> <button class="btn" id="movement-load">Открыть карту</button>
 ${movementData?`<p class="hint">Герой — белый, след — зелёный, враги — красные, боссы — жёлтые. Область наведения — синяя. Препятствия и снаряды не записаны, карта их не выдумывает. ID — наблюдаемые жизни между срезами; повторное использование объекта внутри интервала может быть неразличимо.</p><canvas id="movement-canvas" width="720" height="500" style="width:100%;max-width:760px;aspect-ratio:720/500;background:#090e17;border:1px solid var(--line);border-radius:12px" aria-label="Карта координат героя и врагов"></canvas><div class="row"><button class="btn" id="movement-play">${movementPlaying?'Пауза':'Играть'}</button><label>Скорость <select id="movement-speed">${[.5,1,2,4,8,16,32].map(v=>`<option${v===movementSpeed?' selected':''}>${v}</option>`).join('')}</select>×</label><span id="movement-label" class="mini"></span></div><input id="movement-time" type="range" min="0" max="${movementData.samples.at(-1)?.t||0}" step="0.05" value="${movementTime}" style="width:100%" aria-label="Время диагностического забега"><div class="row">${['hit','dash','ult','death'].map(ev=>`<button class="btn" data-movement-event="${ev}">${({hit:'К попаданию',dash:'К рывку',ult:'К ульте',death:'К смерти'})[ev]}</button>`).join('')}</div><p class="hint" id="movement-stats"></p><p class="mini" id="movement-canvas-live"></p><div id="movement-canvas-loadout"></div>${movementRunSummaryHTML(movementData,'movement-run-summary')}`:''}</details>`, 'Повторы по запросу; текущая frozen1 не меняется.', {id:'movement'});
}
function movementResultName(result){return {win:'Победа',death:'Смерть',timeout:'Лимит времени',stuck:'Застревание',probe:'Диагностика'}[result]||result||'Завершена'}
function movementName(kind,id){return typeof nm==='function'?nm(kind,id):String(id)}
function movementValue(value,decimals=0){return typeof value==='number'&&Number.isFinite(value)?fmt(value,decimals):'—'}
function movementDamageName(id){return typeof damageName==='function'?damageName(id):movementName('weapon',id)}
function movementWeaponRows(weapons,dealt){
 const equipped=new Map();
 if(Array.isArray(weapons))for(const raw of weapons){
  const parts=typeof raw==='string'?raw.split(':'):null,id=parts?parts[0]:raw?.id,tier=parts?parts[1]:raw?.tier;
  if(typeof id!=='string')continue;
  if(!equipped.has(id))equipped.set(id,new Map());const tiers=equipped.get(id),key=tier==null?'?':String(tier);tiers.set(key,(tiers.get(key)||0)+1);
 }
 const amounts=dealt&&typeof dealt==='object'?dealt:{},ids=[...equipped.keys(),...Object.keys(amounts).filter(id=>!equipped.has(id)).sort((a,b)=>amounts[b]-amounts[a])];
 const maximum=Math.max(1,...Object.values(amounts).filter(v=>typeof v==='number'&&Number.isFinite(v)));
 const rows=ids.map(id=>{
  const tiers=equipped.get(id),known=typeof amounts[id]==='number'&&Number.isFinite(amounts[id]),value=known?amounts[id]:null;
  const icon=tiers&&typeof ic==='function'?ic('weapon',id):'';
  const tierText=tiers?[...tiers].map(([tier,n])=>(tier==='?'?'тир неизвестен':'T'+tier)+(n>1?' ×'+n:'')).join(', '):'другой источник';
  return `<div class="replay-weapon"><span class="replay-weapon-name">${icon}<span>${esc(movementDamageName(id))}<small>${esc(tierText)}</small></span></span><b>${movementValue(value,1)}</b><span class="replay-damage-bar"><i style="width:${known?Math.max(0,100*value/maximum):0}%"></i></span></div>`;
 }).join('');
 return `${!Array.isArray(weapons)?'<p class="mini">Состав оружия не записан.</p>':''}${rows||'<p class="mini">Оружие и урон не записаны.</p>'}`;
}
function movementWaveInfoHTML(data,waveNumber){
 const info=data.run_info;
 if(!info)return '<p class="mini">Журнал сборки и урона для этой записи недоступен.</p>';
 const wave=(info.waves||[]).find(w=>w.w===waveNumber);
 const purchases=Array.isArray(info.purchases)?info.purchases.filter(p=>p.wave<waveNumber&&p.kind==='weapon'):null;
 const recent=purchases?.slice(-3).map(p=>`${esc(movementName('weapon',p.id))} · после ${p.wave}-й · ${movementValue(p.price)}`).join('<br>');
 return `<h4 class="replay-info-title">Итоги волны ${esc(waveNumber)}</h4><p class="mini">Оружие на конец волны · нанесённый урон за всю волну, суммарно по типу. Это не счётчик на текущую секунду. «—» — нет данных.</p>${wave?movementWeaponRows(wave.weapons,wave.dealt):'<p class="mini">Итоги этой волны не записаны.</p>'}${wave?`<p class="mini">Получено HP-урона (журнал): ${movementValue(wave.dmg,1)} · заработано: ${movementValue(wave.earned)} · уровень к концу волны: ${movementValue(wave.level)}</p>`:''}<h4 class="replay-info-title">Куплено оружие до этой волны</h4><p class="mini">${recent|| (purchases===null?'Покупки не записаны.':'Покупок оружия до этой волны в журнале нет.')}${purchases?.length>3?'<br>Полный список — в итогах забега.':''}</p>`;
}
function movementRunSummaryHTML(data,key){
 const info=data.run_info;if(!info)return '';
 const f=info.final||{},identity=info.identity||{},source=info.source||{};
 const results={win:'Победа',death:'Смерть',timeout:'Лимит времени',stuck:'Застревание',probe:'Диагностический прогон'};
 const items=f.items&&typeof f.items==='object'?Object.entries(f.items).map(([id,count])=>`<span class="tag">${esc(movementName('item',id))} ×${movementValue(count)}</span>`).join(''):'<span class="mini">Предметы не записаны.</span>';
 const purchases=Array.isArray(info.purchases)?info.purchases.map(p=>`<li>После волны ${esc(p.wave)}: ${esc(movementName(p.kind==='weapon'?'weapon':p.kind==='item'?'item':'card',p.id))} · ${esc({weapon:'оружие',item:'предмет',perk:'карточка'}[p.kind]||p.kind)} · цена ${movementValue(p.price)}</li>`).join(''):null;
 return `<details class="det" data-det="${attr(key)}"${typeof detOpen==='function'?detOpen(key):''}><summary>Итоги забега · оружие, предметы и покупки</summary><p class="mini">${esc(results[f.result]||f.result||'Исход неизвестен')} · ${esc(movementName('hero',identity.hero||'—'))} · d${esc(identity.danger??'—')} · seed ${esc(identity.seed??'—')}</p><div class="replay-final-stats"><span>Уровень <b>${movementValue(f.level)}</b></span><span>Убийства <b>${movementValue(f.kills)}</b></span><span>Время игры <b>${movementValue(f.game_sec,1)} с</b></span><span>Рывки <b>${movementValue(f.dashes)}</b></span><span>Ульты <b>${movementValue(f.ults)}</b></span></div><h4 class="replay-info-title">Финальная сборка · урон за весь забег</h4><p class="mini">Включает проданное оружие и прочие источники. Покупки после последней боевой волны могли не участвовать в бою. Урон — по типу, не по отдельному экземпляру.</p>${movementWeaponRows(f.weapons,f.dealt)}<h4 class="replay-info-title">Предметы на финише</h4><div class="run-tags">${items||'<span class="mini">Предметов в финальной сборке нет.</span>'}</div><h4 class="replay-info-title">Журнал покупок</h4><div class="replay-purchases">${purchases===null?'<p class="mini">Не записан.</p>':purchases?'<ol>'+purchases+'</ol>':'<p class="mini">Записанных покупок нет.</p>'}</div><p class="mini">Источник: ${esc(source.run_path||'неизвестен')}. Итоги забега не являются состоянием на текущей секунде карты.</p></details>`;
}
function movementUpdateRunInfo(data,sample,canvasId){
 const live=document.getElementById(canvasId+'-live');
 if(live){const text=`На срезе: убийства ${movementValue(sample.kills)} · монеты ${movementValue(sample.coins)} · враги ${movementValue(sample.enemy_count)}`;if(live.textContent!==text)live.textContent=text}
 const target=document.getElementById(canvasId+'-loadout');
 if(target&&target.dataset.wave!==String(sample.w)){target.innerHTML=movementWaveInfoHTML(data,sample.w);target.dataset.wave=String(sample.w)}
}

function movementGalleryHTML(){
 const workers=D?.progress?.workers||[];
 const limit=Math.max(1,Math.min(16,workers.length||10));
 const entries=(movementIndex?.runs||[]).slice(0,limit);
 return `<p class="hint">Автоповторы завершённых записей · ×${movementGallerySpeed} · до ${limit} карт (по числу активных процессов, если они есть). Новые записи автоматически заменяют старые. Записей с координатами сейчас ${entries.length}; обычные логи frozen1 координат не содержат. Белый — герой, красные — враги, жёлтые — боссы, зелёный — след. Препятствия/снаряды не записаны.</p><button class="btn" id="movement-gallery-play">${movementGalleryPlaying?'Пауза повторов':'Продолжить ×'+movementGallerySpeed}</button> <label>Скорость <select id="movement-gallery-speed">${[4,8,16,32].map(speed=>`<option value="${speed}"${speed===movementGallerySpeed?' selected':''}>×${speed}</option>`).join('')}</select></label><div id="movement-gallery" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,270px),1fr));gap:12px;margin:12px 0">${entries.map(entry=>`<div style="padding:12px;border:1px solid var(--line);border-radius:12px;min-width:0"><b>${esc(entry.hero?movementName('hero',entry.hero):entry.id)}${entry.danger!=null?' · d'+esc(entry.danger):''}</b><p class="mini">${esc(entry.source_label||'Диагностическая запись')} · ${esc(movementResultName(entry.result))} · ×${movementGallerySpeed}</p>${movementReplays.get(entry.id)?.data.limited?'<p class="mini">Запись ограничена: показаны только сохранённые срезы.</p>':''}${movementReplays.has(entry.id)?`<canvas id="replay-${attr(entry.id)}" width="360" height="270" style="width:100%;aspect-ratio:4/3;background:#090e17" aria-label="Повтор ${attr(entry.id)}"></canvas><p class="mini" id="replay-${attr(entry.id)}-label"></p><p class="mini" id="replay-${attr(entry.id)}-live"></p><div id="replay-${attr(entry.id)}-loadout"></div>${movementRunSummaryHTML(movementReplays.get(entry.id).data,'replay-run-'+entry.id)}`:'<p class="mini">'+esc(entry.load_error||'Загружаем координаты…')+'</p>'}</div>`).join('')||'<p class="hint">Ожидаем завершённые записи с координатами.</p>'}</div>`;
}
async function movementRefresh(interactive=false){
 if(!movementEnabled||movementRefreshing||document.hidden||(typeof section!=='undefined'&&section!=='home'))return;
 movementRefreshing=true;
 const generation=movementGeneration,controller=new AbortController();movementController=controller;
 try{
  const index=await dashboardActivity.json('/api/movement/index',{cache:'no-store',signal:controller.signal});if(document.hidden||!movementEnabled||generation!==movementGeneration)return;movementIndex=index;
  const limit=Math.max(1,Math.min(16,(typeof D!=='undefined'&&D?.progress?.workers?.length)||10));
  const entries=(movementIndex.runs||[]).slice(0,limit),keep=new Set(entries.map(e=>e.id));
  for(const id of movementReplays.keys())if(!keep.has(id))movementReplays.delete(id);
  await Promise.all(entries.map(async entry=>{
   const version=String(entry.modified_at??entry.bytes);
   if(movementReplays.get(entry.id)?.version===version)return;
   try{const data=await dashboardActivity.json('/api/movement?arm='+encodeURIComponent(entry.id),{cache:'no-store',signal:controller.signal});if(document.hidden||!movementEnabled||generation!==movementGeneration)return;if(!Array.isArray(data.samples)||!data.samples.length)throw Error('Нет координатных срезов');movementReplays.set(entry.id,{data,time:data.samples[0].t,version})}catch(e){if(e.name!=='AbortError'&&!document.hidden&&generation===movementGeneration)entry.load_error=String(e)}
  }));
  if(document.hidden||!movementEnabled||generation!==movementGeneration)return;movementError='';if(typeof D!=='undefined'&&D)render(false,interactive||document.activeElement?.id==='movement-enabled');
 }catch(e){if(e.name!=='AbortError'&&!document.hidden&&generation===movementGeneration)movementError=String(e)}finally{if(generation===movementGeneration){movementRefreshing=false;movementController=null}}
}
function movementSampleIndex(rows,time){
 let lo=0,hi=rows.length-1;
 while(lo<hi){const mid=Math.ceil((lo+hi)/2);if(rows[mid].t<=time)lo=mid;else hi=mid-1}
 return lo;
}
function movementDraw(data=movementData,time=movementTime,canvasId='movement-canvas',compact=false){
 const canvas=document.getElementById(canvasId);if(document.hidden||!movementEnabled||!canvas||!data?.samples?.length)return;
 const rows=data.samples;
 const i=movementSampleIndex(rows,time);
 const a=rows[i],b=rows[Math.min(i+1,rows.length-1)],f=b.t>a.t?Math.max(0,Math.min(1,(time-a.t)/(b.t-a.t))):0;
 const pos=[a.pos[0]+(b.pos[0]-a.pos[0])*f,a.pos[1]+(b.pos[1]-a.pos[1])*f];
 const ctx=canvas.getContext('2d'),W=canvas.width,H=canvas.height,size=data.arena_size,scale=(H-50)/size,ox=(W-size*scale)/2,oy=25;
 ctx.clearRect(0,0,W,H);ctx.strokeStyle='#263444';ctx.strokeRect(ox,oy,size*scale,size*scale);
 const xy=p=>[ox+p[0]*scale,oy+p[1]*scale];
 ctx.lineWidth=1;ctx.strokeStyle='#294536';ctx.beginPath();rows.slice(Math.max(0,i-120),i+1).forEach((r,j)=>{const [x,y]=xy(r.pos);if(j)ctx.lineTo(x,y);else ctx.moveTo(x,y)});ctx.stroke();
 const [px,py]=xy(pos);
 if(a.target_range!=null){ctx.strokeStyle='#5eabdf66';ctx.beginPath();ctx.arc(px,py,a.target_range*scale,0,Math.PI*2);ctx.stroke()}
 ctx.strokeStyle='#db904b44';ctx.beginPath();ctx.arc(px,py,100*scale,0,Math.PI*2);ctx.stroke();
 const next=new Map((b.enemies||[]).map(e=>[e.id,e]));
 (a.enemies||[]).forEach(e=>{const n=next.get(e.id),ep=n?[e.pos[0]+(n.pos[0]-e.pos[0])*f,e.pos[1]+(n.pos[1]-e.pos[1])*f]:e.pos;const [x,y]=xy(ep);ctx.fillStyle=e.kind.startsWith('boss_')?'#ffd36a':'#f56672';ctx.beginPath();ctx.arc(x,y,e.kind.startsWith('boss_')?5:2.5,0,Math.PI*2);ctx.fill()});
 ctx.fillStyle='#f0f8ff';ctx.beginPath();ctx.arc(px,py,4,0,Math.PI*2);ctx.fill();
 ctx.font='11px sans-serif';ctx.fillStyle='#d8e6f4';ctx.fillText(`Волна ${a.w} · ХП ${movementValue(a.hp,1)}/${movementValue(a.max_hp,1)} · убийств ${movementValue(a.kills)}`,10,14);
 const label=document.getElementById(compact?canvasId+'-label':'movement-label');if(label)label.textContent=`${time.toFixed(1)} с · волна ${a.w} · ХП ${a.hp}/${a.max_hp}`;
 movementUpdateRunInfo(data,a,canvasId);
 if(compact)return;
 const stats=document.getElementById('movement-stats');if(stats)stats.textContent=`Врагов ${a.enemy_count} · в радиусе 100: ${a.density100} · ближайший ${a.nearest??'неизвестно'} · дальность наведения ${a.target_range??'неизвестно'} (${(a.target_range_ids||[]).join(', ')||'оружие не покрыто'}) · пропущено координат ${a.omitted}. Данные не доказывают чрезмерное бегство.`;
 const slider=document.getElementById('movement-time');if(slider&&document.activeElement!==slider)slider.value=movementTime;
}
function movementVisible(element){
 if(!element||document.hidden)return false;
 const box=element.getBoundingClientRect();return box.width>0&&box.height>0&&box.bottom>0&&box.top<window.innerHeight;
}
function movementAnimate(now){
 movementAnimationFrame=null;
 if(document.hidden||!movementEnabled)return;
 movementAnimationFrame=requestAnimationFrame(movementAnimate);
 if(now-movementFrameAt<1000/MOVEMENT_FPS)return;
 const delta=movementLast?Math.min(.2,(now-movementLast)/1000):0;movementLast=now;movementFrameAt=now;
 if(document.hidden)return;
 if(movementPlaying&&movementData&&movementVisible(document.getElementById('movement-canvas'))){movementTime+=delta*movementSpeed;const end=movementData.samples.at(-1)?.t||0;if(movementTime>=end){movementTime=end;movementPlaying=false}movementDraw()}
 for(const [id,replay] of movementReplays){
  const canvas=document.getElementById('replay-'+id);if(!movementVisible(canvas))continue;
  if(!movementGalleryPlaying&&replay.canvas===canvas)continue;replay.canvas=canvas;
  if(movementGalleryPlaying){const first=replay.data.samples[0].t,last=replay.data.samples.at(-1).t,duration=last-first;replay.time=duration>0?first+(replay.time-first+delta*movementGallerySpeed)%duration:first}
  movementDraw(replay.data,replay.time,'replay-'+id,true);
 }
}
document.addEventListener('click',async e=>{
 if(e.target.id==='movement-gallery-play'){movementGalleryPlaying=!movementGalleryPlaying;e.target.textContent=movementGalleryPlaying?'Пауза повторов':'Продолжить ×'+movementGallerySpeed}
 if(!movementEnabled)return;
 if(e.target.id==='movement-load'){
  const arm=document.getElementById('movement-select')?.value;if(!arm||movementRequest)return;movementRequest=true;
  const generation=movementGeneration,controller=new AbortController();movementDetailController=controller;
  try{const data=await dashboardActivity.json('/api/movement?arm='+encodeURIComponent(arm),{signal:controller.signal});if(document.hidden||!movementEnabled||generation!==movementGeneration)return;movementData=data;movementTime=0;movementPlaying=false;movementError='';ui.det.add('movement-detail');render(false,true)}catch(error){if(error.name!=='AbortError'&&!document.hidden&&generation===movementGeneration){movementError=String(error);ui.det.add('movement-detail');render(false,true)}}finally{if(generation===movementGeneration){movementRequest=false;movementDetailController=null}}
 }
 if(e.target.id==='movement-play'){movementPlaying=!movementPlaying;e.target.textContent=movementPlaying?'Пауза':'Играть'}
 const button=e.target.closest('[data-movement-event]');if(button&&movementData){const event=movementData.events.find(x=>x.ev===button.dataset.movementEvent&&x.t>movementTime+.05)||movementData.events.find(x=>x.ev===button.dataset.movementEvent);if(event){movementTime=event.t;movementDraw()}else{const label=document.getElementById('movement-label');if(label)label.textContent='Такое событие в записи отсутствует'}}
});
document.addEventListener('input',e=>{if(e.target.id==='movement-time'){movementTime=Number(e.target.value);movementDraw()}});
function stopMovementActivity(){
 movementGeneration++;
 movementController?.abort();movementDetailController?.abort();movementController=null;movementDetailController=null;
 movementRefreshing=false;movementRequest=false;movementLast=0;
 if(movementAnimationFrame!==null)cancelAnimationFrame(movementAnimationFrame);movementAnimationFrame=null;
}
function startMovementAnimation(){
 if(!document.hidden&&movementEnabled&&movementAnimationFrame===null){movementLast=0;movementAnimationFrame=requestAnimationFrame(movementAnimate)}
}
function setMovementEnabled(enabled){
 movementEnabled=enabled;saveMovementPreferences();stopMovementActivity();
 if(!enabled){movementReplays.clear();movementData=null;movementIndex=null;movementError='';movementPlaying=false}
 render(false,true);
 if(enabled&&!document.hidden){movementGalleryPlaying=true;movementRefresh(true);startMovementAnimation()}
}
document.addEventListener('change',e=>{
 if(e.target.id==='movement-enabled'){setMovementEnabled(e.target.checked);return}
 if(e.target.id==='movement-speed'&&[.5,1,2,4,8,16,32].includes(Number(e.target.value))){movementSpeed=Number(e.target.value);saveMovementPreferences()}
 if(e.target.id==='movement-gallery-speed'&&[4,8,16,32].includes(Number(e.target.value))){movementGallerySpeed=Number(e.target.value);saveMovementPreferences();render(false,true)}
});
dashboardActivity.poll(movementRefresh,15000);
dashboardActivity.onVisibility(visible=>{if(visible)startMovementAnimation();else stopMovementActivity()});
async function refreshBehavior(){
 if(document.hidden)return;
 try{const data=await dashboardActivity.json('/api/behavior');if(!document.hidden)behaviorData=data}catch(error){if(error.name!=='AbortError')console.error('behavior',error)}
}
dashboardActivity.poll(refreshBehavior,60000);

function behaviorView(){
 if(!behaviorData?.by_role_outcome)return '';
 const rows=behaviorData.by_role_outcome.filter(r=>r.kind==='train');
 const table=rows.map(r=>{const m=r.medians||{};return `<tr><td>${esc(r.result)}</td><td>${num(r.n)}</td><td>${fmt(m.damage_hp_samples)}</td><td>${fmt(m.damage_per_recorded_min)}</td><td>${fmt(m.kills_per_recorded_min)}</td><td>${fmt(m.net_earned_per_recorded_min)}</td><td>${num(r.first_wave_missing)}</td></tr>`}).join('');
 return card('Диагностика урона и бегства',`<p class="hint">Сохранённый снимок ${esc(behaviorData.epoch)} · ${timeOf(behaviorData.created)}. Только тренировочные кандидаты, исходы раздельно; это смесь ${num(behaviorData.train_policy_count)} политик, героев и сложностей, а не контроль одной политики. Показаны медианы по записанным волнам.</p><div class="scrollbox"><table><thead><tr><th>Исход</th><th>N</th><th>HP-урон</th><th>Урон/мин</th><th>Убийства/мин</th><th>Чистый доход/мин</th><th>Без волны 1</th></tr></thead><tbody>${table}</tbody></table></div><p class="callout warn">Низкий урон не доказывает чрезмерное бегство. Аудит выявил потерю первой волны при инициализации и отсутствие финального HP-среза при смерти. dmg считает падения HP (включая плату за проклятья), src — события входящих атак до списания здоровья. Лечение и защита полностью не записаны.</p><p class="hint">${(behaviorData.training_timeouts||[]).length?'Timeout: '+behaviorData.training_timeouts.map(r=>esc(r.hero)+' d'+esc(r.danger)+' · '+fmt(r.game_sec)+' игровых с · боссовые волны '+fmt(r.boss_recorded_sec)+' с').join('; ')+'. Это повод проверить затяжной бой, а не менять баланс.':'Тренировочных timeout в этом снимке нет.'} В двух ранних диагностических играх 21–31% покрытых срезов вне дальности WeaponBase — это частичный proxy без melee/aura/построек, не доля бесполезного бегства. Баланс и фитнес сохранены.</p>`, 'Сначала достоверность измерений, затем вывод о поведении.',{id:'behavior'});
}
