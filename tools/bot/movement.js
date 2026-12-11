let behaviorData=null;
/* Diagnostic slices, not video or a deterministic replay. */
let movementData=null,movementIndex=null,movementError='',movementTime=0,movementPlaying=false,movementSpeed=1,movementLast=0,movementRequest=false;
function movementView(){
 const status=movementIndex?.measurement;
 const options=(movementIndex?.runs||[]).map(r=>`<option value="${attr(r.id)}"${movementData?.diagnostic_id===r.id?' selected':''}>${esc(r.id)} · ${num(Math.round(r.bytes/1024))} КБ gzip</option>`).join('');
 return card('Карта диагностического движения',`<p class="hint">Отдельная копия игры, сохранённый чемпион · hobo, d0 · ограниченный прогон до 4-й волны. Интерполированные срезы 4 раза/с, не видео и не точный повтор столкновений. Старые журналы координат врагов не содержат.</p>${status?`<p class="callout ${status.budget_passed?'':'warn'}">Накладное wall time: ${fmt(status.wall_overhead_pct)}%. Траектории ${status.identical_trace?'совпали':'расходятся; влияние записи не установлено'}. В живое обучение запись не включена.</p>`:''}${movementError?'<p class="callout warn">'+esc(movementError)+'</p>':''}<label>Диагностика <select id="movement-select">${options||'<option>Ещё нет записей</option>'}</select></label> <button class="btn" id="movement-load">Открыть карту</button>
 ${movementData?`<p class="hint">Герой — белый, след — зелёный, враги — красные, боссы — жёлтые. Область наведения — синяя. Препятствия и снаряды не записаны, карта их не выдумывает. ID — наблюдаемые жизни между срезами; повторное использование объекта внутри интервала может быть неразличимо.</p><canvas id="movement-canvas" width="720" height="500" style="width:100%;max-width:760px;aspect-ratio:720/500;background:#090e17;border:1px solid var(--line);border-radius:12px" aria-label="Карта координат героя и врагов"></canvas><div class="row"><button class="btn" id="movement-play">${movementPlaying?'Пауза':'Играть'}</button><label>Скорость <select id="movement-speed">${[.5,1,2,4].map(v=>`<option${v===movementSpeed?' selected':''}>${v}</option>`).join('')}</select>×</label><span id="movement-label" class="mini"></span></div><input id="movement-time" type="range" min="0" max="${movementData.samples.at(-1)?.t||0}" step="0.05" value="${movementTime}" style="width:100%" aria-label="Время диагностического забега"><div class="row">${['hit','dash','ult','death'].map(ev=>`<button class="btn" data-movement-event="${ev}">${({hit:'К попаданию',dash:'К рывку',ult:'К ульте',death:'К смерти'})[ev]}</button>`).join('')}</div><p class="hint" id="movement-stats"></p>`:''}`, 'Наблюдение в изолированном окружении; frozen1 продолжает обучение.', {id:'movement'});
}
async function movementRefresh(){
 try{const response=await fetch('/api/movement/index');if(!response.ok)throw Error('Телеметрия недоступна');movementIndex=await response.json()}catch(e){movementError=String(e)}
}
function movementDraw(){
 const canvas=document.getElementById('movement-canvas');if(!canvas||!movementData?.samples?.length)return;
 const rows=movementData.samples;
 let i=0;while(i+1<rows.length&&rows[i+1].t<=movementTime)i++;
 const a=rows[i],b=rows[Math.min(i+1,rows.length-1)],f=b.t>a.t?Math.max(0,Math.min(1,(movementTime-a.t)/(b.t-a.t))):0;
 const pos=[a.pos[0]+(b.pos[0]-a.pos[0])*f,a.pos[1]+(b.pos[1]-a.pos[1])*f];
 const ctx=canvas.getContext('2d'),W=canvas.width,H=canvas.height,size=movementData.arena_size,scale=(H-50)/size,ox=(W-size*scale)/2,oy=25;
 ctx.clearRect(0,0,W,H);ctx.strokeStyle='#263444';ctx.strokeRect(ox,oy,size*scale,size*scale);
 const xy=p=>[ox+p[0]*scale,oy+p[1]*scale];
 ctx.lineWidth=1;ctx.strokeStyle='#294536';ctx.beginPath();rows.slice(Math.max(0,i-120),i+1).forEach((r,j)=>{const [x,y]=xy(r.pos);if(j)ctx.lineTo(x,y);else ctx.moveTo(x,y)});ctx.stroke();
 const [px,py]=xy(pos);
 if(a.target_range!=null){ctx.strokeStyle='#5eabdf66';ctx.beginPath();ctx.arc(px,py,a.target_range*scale,0,Math.PI*2);ctx.stroke()}
 ctx.strokeStyle='#db904b44';ctx.beginPath();ctx.arc(px,py,100*scale,0,Math.PI*2);ctx.stroke();
 const next=new Map((b.enemies||[]).map(e=>[e.id,e]));
 (a.enemies||[]).forEach(e=>{const n=next.get(e.id),ep=n?[e.pos[0]+(n.pos[0]-e.pos[0])*f,e.pos[1]+(n.pos[1]-e.pos[1])*f]:e.pos;const [x,y]=xy(ep);ctx.fillStyle=e.kind.startsWith('boss_')?'#ffd36a':'#f56672';ctx.beginPath();ctx.arc(x,y,e.kind.startsWith('boss_')?5:2.5,0,Math.PI*2);ctx.fill()});
 ctx.fillStyle='#f0f8ff';ctx.beginPath();ctx.arc(px,py,4,0,Math.PI*2);ctx.fill();
 const label=document.getElementById('movement-label');if(label)label.textContent=`${movementTime.toFixed(1)} с · волна ${a.w} · ХП ${a.hp}/${a.max_hp}`;
 const stats=document.getElementById('movement-stats');if(stats)stats.textContent=`Врагов ${a.enemy_count} · в радиусе 100: ${a.density100} · ближайший ${a.nearest??'неизвестно'} · дальность наведения ${a.target_range??'неизвестно'} (${a.target_range_ids.join(', ')||'оружие не покрыто'}) · пропущено координат ${a.omitted}. Данные не доказывают чрезмерное бегство.`;
 const slider=document.getElementById('movement-time');if(slider&&document.activeElement!==slider)slider.value=movementTime;
}
function movementAnimate(now){
 if(movementPlaying&&movementData){if(movementLast)movementTime+=Math.min(.2,(now-movementLast)/1000)*movementSpeed;const end=movementData.samples.at(-1)?.t||0;if(movementTime>=end){movementTime=end;movementPlaying=false}movementDraw()}
 movementLast=now;requestAnimationFrame(movementAnimate);
}
document.addEventListener('click',async e=>{
 if(e.target.id==='movement-load'){
  const arm=document.getElementById('movement-select')?.value;if(!arm||movementRequest)return;movementRequest=true;
  try{const response=await fetch('/api/movement?arm='+encodeURIComponent(arm));if(!response.ok)throw Error('Нет готовой ограниченной телеметрии');movementData=await response.json();movementTime=0;movementPlaying=false;movementError='';render(false)}catch(error){movementError=String(error);render(false)}finally{movementRequest=false}
 }
 if(e.target.id==='movement-play'){movementPlaying=!movementPlaying;e.target.textContent=movementPlaying?'Пауза':'Играть'}
 const button=e.target.closest('[data-movement-event]');if(button&&movementData){const event=movementData.events.find(x=>x.ev===button.dataset.movementEvent&&x.t>movementTime+.05)||movementData.events.find(x=>x.ev===button.dataset.movementEvent);if(event){movementTime=event.t;movementDraw()}else{const label=document.getElementById('movement-label');if(label)label.textContent='Такое событие в записи отсутствует'}}
});
document.addEventListener('input',e=>{if(e.target.id==='movement-time'){movementTime=Number(e.target.value);movementDraw()}});
document.addEventListener('change',e=>{if(e.target.id==='movement-speed')movementSpeed=Number(e.target.value)});
movementRefresh();requestAnimationFrame(movementAnimate);

function behaviorView(){
 if(!behaviorData?.by_role_outcome)return '';
 const rows=behaviorData.by_role_outcome.filter(r=>r.kind==='train');
 const table=rows.map(r=>{const m=r.medians||{};return `<tr><td>${esc(r.result)}</td><td>${num(r.n)}</td><td>${fmt(m.damage_hp_samples)}</td><td>${fmt(m.damage_per_recorded_min)}</td><td>${fmt(m.kills_per_recorded_min)}</td><td>${fmt(m.net_earned_per_recorded_min)}</td><td>${num(r.first_wave_missing)}</td></tr>`}).join('');
 return card('Диагностика урона и бегства',`<p class="hint">Сохранённый снимок ${esc(behaviorData.epoch)} · ${timeOf(behaviorData.created)}. Только тренировочные кандидаты, исходы раздельно; это смесь ${num(behaviorData.train_policy_count)} политик, героев и сложностей, а не контроль одной политики. Показаны медианы по записанным волнам.</p><div class="scrollbox"><table><thead><tr><th>Исход</th><th>N</th><th>HP-урон</th><th>Урон/мин</th><th>Убийства/мин</th><th>Чистый доход/мин</th><th>Без волны 1</th></tr></thead><tbody>${table}</tbody></table></div><p class="callout warn">Низкий урон не доказывает чрезмерное бегство. Аудит выявил потерю первой волны при инициализации и отсутствие финального HP-среза при смерти. dmg считает падения HP (включая плату за проклятья), src — события входящих атак до списания здоровья. Лечение и защита полностью не записаны.</p><p class="hint">${(behaviorData.training_timeouts||[]).length?'Timeout: '+behaviorData.training_timeouts.map(r=>esc(r.hero)+' d'+esc(r.danger)+' · '+fmt(r.game_sec)+' игровых с · боссовые волны '+fmt(r.boss_recorded_sec)+' с').join('; ')+'. Это повод проверить затяжной бой, а не менять баланс.':'Тренировочных timeout в этом снимке нет.'} В двух ранних диагностических играх 21–31% покрытых срезов вне дальности WeaponBase — это частичный proxy без melee/aura/построек, не доля бесполезного бегства. Баланс и фитнес сохранены.</p>`, 'Сначала достоверность измерений, затем вывод о поведении.',{id:'behavior'});
}
fetch('/api/behavior').then(r=>r.ok?r.json():null).then(d=>behaviorData=d).catch(()=>{});
