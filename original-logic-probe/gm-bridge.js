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
  restore(){const data=localStorage.getItem('localGM.backup');if(!data)throw Error('没有GM操作前备份');JSON.parse(data);localStorage.setItem('playerData',data);location.reload();}
};
(function(){
  if (typeof Hs === 'undefined' || !Hs.prototype) return;
  if (new URLSearchParams(location.search).get('theme') === 'original') return;
  function faceSpawnEntrance(unit) {
    if (!unit || !unit.bk || !unit.Jc) return;
    // Lower half (player side, Sm===0 or y > 550): enemy spawns from bottom-left -> face LEFT (-1)
    // Upper half (opponent side, Sm===1 or y <= 550): enemy spawns from top-right -> face RIGHT (+1)
    const faceLeft = (unit.Sm === 0) || (unit.Sm == null && (unit.Jc.y || 0) > 550);
    const mag = Math.abs(unit.bk.scaleX) || 1;
    unit.bk.scaleX = faceLeft ? -mag : mag;
  }
  const origYk = Hs.prototype.Yk;
  if (origYk) {
    Hs.prototype.Yk = function () {
      const r = origYk.apply(this, arguments);
      faceSpawnEntrance(this);
      return r;
    };
  }
  const origHk = Hs.prototype.Hk;
  if (origHk) {
    Hs.prototype.Hk = function () {
      faceSpawnEntrance(this);
      return origHk.apply(this, arguments);
    };
  }
})();
