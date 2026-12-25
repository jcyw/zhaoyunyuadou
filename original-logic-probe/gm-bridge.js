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
  function isWantLeft(unit) {
    // Sm === true: player side (lower half & bench), monster entrance is bottom-left -> face LEFT
    // Sm === false: opponent side (upper half), monster entrance is top-right -> face RIGHT
    return typeof unit.Sm === 'boolean'
      ? unit.Sm
      : (unit.Sm === 0 || (unit.Sm == null && ((unit.Jc && unit.Jc.y) || 0) > 550));
  }
  function centerPikeFrame(bk) {
    if (!bk || bk.animId !== 'pike' || !bk.frameImg) return;
    const sw = (bk.frameImg.texture && bk.frameImg.texture.sourceWidth) || 56;
    bk.frameImg.x = Math.round((80 - sw) / 2);
  }
  if (typeof ys !== 'undefined' && ys.prototype && typeof ys.prototype.setFrame === 'function') {
    const origSetFrame = ys.prototype.setFrame;
    ys.prototype.setFrame = function () {
      const r = origSetFrame.apply(this, arguments);
      if (this.animId === 'pike') centerPikeFrame(this);
      return r;
    };
  }
  function faceSpawnEntrance(unit) {
    if (!unit || !unit.bk || !unit.Jc) return;
    const wantLeft = isWantLeft(unit);
    // soldier_0 (knife) base sprite natively faces LEFT; bow/pike/cavalry natively face RIGHT
    const nativeFacesLeft = unit.Xk === 'knife';
    const sign = wantLeft === nativeFacesLeft ? 1 : -1;
    const mag = Math.abs(unit.bk.scaleX) || 1;
    unit.bk.scaleX = sign * mag;
    if (unit.Xk === 'bow' && unit.bk.rotation !== 0) {
      unit.bk.rotation = 0;
    }
    if (unit.Xk === 'pike') {
      centerPikeFrame(unit.bk);
      if (unit.TS && unit.RS) {
        const rsX = wantLeft ? 16 : 64;
        if (unit.TS.x !== rsX) {
          unit.TS.x = rsX;
          if (unit.currentState !== 'UnitAttack') {
            unit.RS.x = rsX;
          }
        }
      }
    }
  }
  ['wk', 'Yk', 'Gk', 'Hk', 'update'].forEach(function (fn) {
    const orig = Hs.prototype[fn];
    if (typeof orig !== 'function') return;
    Hs.prototype[fn] = function () {
      const r = orig.apply(this, arguments);
      faceSpawnEntrance(this);
      return r;
    };
  });
  if (typeof Gs !== 'undefined' && Gs.prototype && typeof Gs.prototype._k === 'function') {
    const origJumpTick = Gs.prototype._k;
    Gs.prototype._k = function () {
      if (this instanceof Hs && this.bk) {
        this.bk.scaleX = Math.abs(this.bk.scaleX) || 1;
      }
      const r = origJumpTick.apply(this, arguments);
      if (this instanceof Hs) {
        faceSpawnEntrance(this);
      }
      return r;
    };
  }
  if (typeof oi !== 'undefined' && oi.prototype) {
    const origBowAttack = oi.prototype.attack;
    if (typeof origBowAttack === 'function') {
      oi.prototype.attack = function () {
        const r = origBowAttack.apply(this, arguments);
        if (this.bk) {
          Laya.Tween.killAll(this.bk);
          this.bk.rotation = 0;
        }
        faceSpawnEntrance(this);
        return r;
      };
    }
    const origBowExitAttack = oi.prototype.Wk;
    if (typeof origBowExitAttack === 'function') {
      oi.prototype.Wk = function () {
        if (this.bk) {
          Laya.Tween.killAll(this.bk);
          this.bk.rotation = 0;
        }
        faceSpawnEntrance(this);
      };
    }
  }
})();
