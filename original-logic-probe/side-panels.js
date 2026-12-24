document.addEventListener('DOMContentLoaded',()=>{
 const panels=[];
 for(const [id,title] of [['gm','圣诞 GM · 调试台'],['help','平安夜护礼 · 守护手册']]){
 const panel=document.createElement('aside');panel.id=id+'-panel';panel.className='side-panel';panel.innerHTML='<header>'+title+'</header><div class="panel-body"></div>';document.body.append(panel);panels.push(panel);
 const tab=document.createElement('button');tab.className='panel-tab';tab.textContent=id==='gm'?'GM 调试':'游戏说明';tab.onclick=()=>{const open=panel.classList.contains('open');panels.forEach(p=>p.classList.remove('open'));panel.classList.toggle('open',!open);};document.body.append(tab);
 }
 const resize=()=>document.body.classList.toggle('compact',(innerWidth-Math.min(innerWidth,innerHeight*640/1386))/2<250);resize();addEventListener('resize',resize);
 const gm=panels[0].lastElementChild,help=panels[1].lastElementChild;
 gm.innerHTML='<p>仅修改本机离线存档。每次操作前自动保留上一份存档备份。网址加 <code>?theme=original</code> 可临时切回原版对照。</p><div class="gm-status" aria-live="polite">等待游戏初始化…</div><div id="gm-actions"></div><h3>圣诞道具 / 被动增益配置</h3><p>2 个主动槽、6 个被动槽。选择后必须点击保存。战斗中保存会提示刷新结束当前局，再开局生效；当天配置可能在跨日重置。</p><div id="gm-slots"></div>';
 const status=gm.querySelector('.gm-status');
 help.innerHTML='<h3>平安夜护礼 · 圣诞玩法</h3><p>抵御捣蛋军团抢走圣诞礼盒！花姜饼召唤伙伴牌（糖=姜饼糖兵、雪=雪球精灵、铃=胡桃夹子、鹿=驯鹿骑手），拖入雪地棋盘格部署，同字同级可合成升级，特定组合召唤圣诞老人等 12 位圣诞英雄。</p><h3>礼物背包为什么锁着？</h3><p>原规则：注册日期到今天的本地自然日差 + 1 ≥ 3 时开放。GM 可一键将注册日期提前到前天解锁第 3 天背包。</p><h3>装备与碎片</h3><p>碎片达到该装备配置的 fragmentNum 才能合成一件。GM 按每件装备的配置发放一套合成所需碎片，不自动穿戴；解锁背包后，在游戏内选择装备和英雄。</p><h3>开局与结算</h3><p>开始游戏消耗 5 热可可（体力上限 30）。拖放部署伙伴后开始出怪；漏怪会扣除守护礼盒（3 颗心）。结算可领取铃铛币（金币），双倍铃铛币在本地离线版直接发放。</p><h3>存档与离线模式</h3><p>铃铛币与热可可保存在当前浏览器本地存档，离线版不连接外部登录、广告或云端服务。GM 每次操作前会自动备份上一次存档。</p><div id="prop-guide"></div>';
 const action=(label,fn)=>{const b=document.createElement('button');b.textContent=label;b.onclick=()=>{try{fn();refresh();status.textContent+='\n操作成功';}catch(e){status.textContent='操作失败：'+e.message;}};gm.querySelector('#gm-actions').append(b);};
 function refresh(){const i=localGM.info();status.textContent=`铃铛币 ${i.gold} · 热可可 ${i.stamina}\n注册第 ${i.day} 天 · 礼物背包${i.unlocked?'已解锁':'未解锁'}`;}
 const timer=setInterval(()=>{try{if(!window.localGM?.ready())return;clearInterval(timer);refresh();
 action('金币 +1000',()=>localGM.gold());action('体力补至 30',()=>localGM.stamina());action('解锁第3天背包',()=>localGM.unlock());action('所有装备各一套碎片',()=>localGM.fragments());action('刷新状态',refresh);action('恢复上次GM前存档',()=>{if(confirm('恢复上一次 GM 操作前的存档并刷新？当前进度将被替换。'))localGM.restore();});
 const info=localGM.info(),selects=[];
 const applyChange=fn=>{const battle=localGM.battle();if(battle&&!confirm('修改道具需刷新并结束当前局，之后重新开始生效。继续？'))return;fn();const slots=localGM.info().slots;selects.forEach((s,i)=>s.sel.value=slots[s.group][s.index].type??'');if(battle)location.reload();};
 action('清档（重新开始）',()=>{if(confirm('清除本游戏进度并刷新？会单独保留清档前备份。'))localGM.reset();});
 action('恢复清档前存档',()=>{if(confirm('恢复清档前进度并刷新？'))localGM.restoreReset();});
 const picker=document.createElement('select');picker.id='gm-prop-picker';picker.setAttribute('aria-label','要添加或删除的道具');for(const p of info.props.filter(p=>p.active||p.passive)){const o=document.createElement('option');o.value=p.id;o.textContent=p.name;picker.append(o);}gm.querySelector('#gm-actions').append(picker);
 action('添加所选道具',()=>applyChange(()=>localGM.addProp(Number(picker.value))));
 action('删除所选道具',()=>applyChange(()=>localGM.removeProp(Number(picker.value))));
 action('清除全部道具',()=>{if(confirm('清除全部主动和被动道具配置？装备不受影响。'))applyChange(()=>localGM.removeProp(null));});
 for(const [group,count] of [['active',2],['passive',6]])for(let n=0;n<count;n++){
 const row=document.createElement('div'),label=document.createElement('label'),sel=document.createElement('select');label.textContent=(group==='active'?'主动':'被动')+(n+1)+' ';sel.innerHTML='<option value="">无</option>';for(const p of info.props.filter(p=>p[group])){const o=document.createElement('option');o.value=p.id;o.textContent=p.name;sel.append(o);}sel.value=info.slots[group][n].type??'';label.append(sel);row.append(label);gm.querySelector('#gm-slots').append(row);selects.push({group,sel,index:n});
 }
 action('保存道具配置（下局生效）',()=>{const slots=g=>selects.filter(s=>s.group===g).map(s=>({type:s.sel.value===''?null:Number(s.sel.value),level:1}));const ids=selects.map(s=>s.sel.value).filter(x=>x!=='');if(new Set(ids).size!==ids.length)throw Error('同一道具请勿重复选择');applyChange(()=>localGM.slots(slots('active'),slots('passive')));});
 const guide=help.querySelector('#prop-guide');for(const p of info.props.filter(p=>p.active||p.passive)){const h=document.createElement('h3');h.textContent=p.name+' · '+(p.active?'主动':'被动');const text=document.createElement('p');text.textContent=typeof p.intro==='string'?p.intro:JSON.stringify(p.intro);guide.append(h,text);}
 }catch(e){status.textContent='读取失败：'+e.message;}},1000);
});
