window.localGM = {
  ready(){return !!Ut.instance().player?.registerTime && !!Ut.instance().props?.ea?.length;},
  info(){const d=Ut.instance();return {gold:d.player.gold,stamina:d.player.stamina,unlocked:Pt.instance().cu(),day:O.instance().Da(),props:d.props.$e.map((p,id)=>({id,name:p.txt,intro:p.intro,levels:p.Ke,active:d.props.ea.includes(id),passive:d.props.aa.includes(id)})),slots:Vi.instance().nA()};},
  backup(){localStorage.setItem('localGM.backup',localStorage.getItem('playerData'));},
  gold(){this.backup();Ut.instance().player.gold+=1000;},
  stamina(){this.backup();Ut.instance().player.stamina=30;},
  unlock(){this.backup();const date=new Date();date.setDate(date.getDate()-2);Ut.instance().player.registerTime=Math.min(Ut.instance().player.registerTime||Date.now(),date.getTime());},
  fragments(){this.backup();Ut.instance().Xc.fu.forEach((w,id)=>{if(w.fragmentNum>=1)Pt.instance().setWeaponFragments(id,w.fragmentNum);});Pt.instance().refresh();},
  slots(active,passive){this.backup();Ut.instance().player.openProps=true;Vi.instance().rA(active,passive);},
  battle(){const walk=n=>n.constructor.name==='Kr'||Array.from({length:n.numChildren},(_,i)=>n.getChildAt(i)).some(walk);return !!Laya.stage&&walk(Laya.stage);},
  runtimeProps(){return Array.from(Vi.instance().TP.values()).filter(p=>p.Sm).map(p=>p.type);},
  addProp(id){const info=this.info(),p=info.props.find(p=>p.id===id);if(!p||(!p.active&&!p.passive))throw Error('请选择有效道具');const slots=info.slots,group=p.active?'active':'passive';if([...slots.active,...slots.passive].some(p=>p.type===id))throw Error('已经拥有该道具');const slot=slots[group].find(p=>p.type===null);if(!slot)throw Error('该类槽位已满，请先删除');slot.type=id;this.slots(slots.active,slots.passive);},
  removeProp(id){const slots=this.info().slots;for(const group of ['active','passive'])for(const p of slots[group])if(id===null||p.type===id){p.type=null;p.level=1;}this.slots(slots.active,slots.passive);},
  reset(){const data=localStorage.getItem('playerData');if(data)localStorage.setItem('localGM.resetBackup',data);localStorage.removeItem('playerData');location.reload();},
  restoreReset(){const data=localStorage.getItem('localGM.resetBackup');if(!data)throw Error('没有清档备份');JSON.parse(data);localStorage.setItem('playerData',data);location.reload();},
  restore(){const data=localStorage.getItem('localGM.backup');if(!data)throw Error('没有GM操作前备份');JSON.parse(data);localStorage.setItem('playerData',data);location.reload();},
  // 美术调试用：取出与战斗内完全相同的序列帧单位（knife/bow/pike/cavalry），供预览脚本逐帧截图
  unitAnim(id){return fs.instance().lL(id);}
};
(function(){
  if (typeof Hs === 'undefined' || !Hs.prototype) return;
  if (new URLSearchParams(location.search).get('theme') === 'original') return;
  const SOLDIER_ANIMS = ['knife', 'bow', 'pike', 'cavalry'];
  // 圣诞版 4 兵种序列帧统一画在 160×160 画布上，画布 (40,40) = 格子 (0,0)
  // （见 christmas-theme/tools/soldier_anim.py），这里把帧图偏移统一到 (-40,-40)。
  const CHRISTMAS_SOLDIER_CANVAS_OFFSET = -40;
  if (typeof ns === 'function') {
    for (const id of SOLDIER_ANIMS) {
      try {
        const cfg = ns(id).config;
        cfg.offsetX = CHRISTMAS_SOLDIER_CANVAS_OFFSET;
        cfg.offsetY = CHRISTMAS_SOLDIER_CANVAS_OFFSET;
      } catch (e) { console.warn('[christmas] soldier canvas offset skipped', id, e); }
    }
  }
  const isSoldierSprite = (unit) => unit && unit.bk && SOLDIER_ANIMS.includes(unit.Xk);
  function setFacing(unit, dir) {
    const mag = Math.abs(unit.bk.scaleX) || 1;
    unit.bk.scaleX = dir < 0 ? -mag : mag;
  }
  // 默认朝向：下半区敌人从左下进场 -> 朝左；上半区从右上进场 -> 朝右（角色素材统一朝右绘制）
  function faceSpawnEntrance(unit) {
    if (!unit || !unit.bk || !unit.Jc) return;
    const faceLeft = (unit.Sm === 0) || (unit.Sm == null && (unit.Jc.y || 0) > 550);
    setFacing(unit, faceLeft ? -1 : 1);
  }
  // 攻击时转向本次实际锁定的目标（Jx 由原逻辑在 attack/DS 中刷新），只翻转 scaleX、不旋转身体
  function faceCurrentTarget(unit) {
    if (!unit || !unit.bk || !unit.Jc || !unit.Jx || !unit.Jx.length) return;
    const half = (Ut.instance().map && Ut.instance().map.ye || 80) / 2;
    const ux = unit.Jc.x + (unit.Jc.width || 80) / 2;
    const uy = unit.Jc.y + (unit.Jc.height || 80) / 2;
    let best = null, bestD = Infinity;
    for (const e of unit.Jx) {
      if (!e) continue;
      const d = (unit.tS != null && e.id === unit.tS) ? -1 : Math.hypot(e.x + half - ux, e.y + half - uy);
      if (d < bestD) { bestD = d; best = e; }
    }
    if (!best) return;
    const dx = best.x + half - ux;
    if (Math.abs(dx) >= 6) setFacing(unit, dx);
  }
  const origYk = Hs.prototype.Yk;
  Hs.prototype.Yk = function () {
    const r = origYk.apply(this, arguments);
    faceSpawnEntrance(this);
    if (this.RS) this.RS.alpha = 0; // 胡桃夹子自带铃铛长杖，冰晶长矛只在突刺时出现
    return r;
  };
  // 回到待机时若攻击动作还在播放，等它完整播完再切待机，避免收势被掐断
  const origGk = Hs.prototype.Gk;
  Hs.prototype.Gk = function () {
    const bk = this.bk;
    if (isSoldierSprite(this) && bk.Kd === 'attack' && bk.playing) {
      const unit = this;
      Laya.timer.frameLoop(1, unit, function waitAttackEnd() {
        if (unit.bk !== bk || unit.currentState !== 'UnitIdle') { Laya.timer.clear(unit, waitAttackEnd); return; }
        if (bk.Kd === 'attack' && bk.playing) return;
        Laya.timer.clear(unit, waitAttackEnd);
        origGk.call(unit);
      });
      return;
    }
    return origGk.apply(this, arguments);
  };
  function hideLance() { if (this.RS) this.RS.alpha = 0; }
  const BS = (typeof fi !== 'undefined' && fi.BS) || {};
  [0, 1, 2, 3].forEach((type) => {
    const cls = BS[type];
    if (!cls || !cls.prototype || !cls.prototype.attack) return;
    const origAttack = cls.prototype.attack;
    cls.prototype.attack = function () {
      if (this.RS) {
        this.RS.alpha = 1;
        Laya.timer.once(600 / (this.Ck || 1), this, hideLance);
      }
      const r = origAttack.apply(this, arguments);
      if (type === 1 && this.bk) {
        // 原版弓兵把整只精灵旋转对准目标（实测 59°），人物会歪倒；箭矢轨迹由子弹自己计算，身体保持直立
        Laya.Tween.killAll(this.bk);
        this.bk.rotation = 0;
      }
      faceCurrentTarget(this);
      return r;
    };
    if (type === 1) {
      cls.prototype.Wk = function () { if (this.bk) { Laya.Tween.killAll(this.bk); this.bk.rotation = 0; } };
    }
  });
})();
