# 原版单位配置与征兵资源证据

来源：`apk-analysis/decoded/js/bundle.js`，It 是 `Ut.instance().Jc` 的规则配置对象。原始片段保存在 `apk-analysis/unit-analysis/Jc-config.source.js`，状态字段使用点保存在 `apk-analysis/unit-analysis/state-usage.txt`。

## Jc 初始化的原始字面量

```js
this.Sp=["刀","弓","枪","骑"];
this.Ep=[0,.5,.4,.3,.25];
this.Bp=[0,.5,.4,.3,.25];
this.Cp=["刀","弓","枪","骑"];
this.tu=["黄忠","张飞","赵云","关羽","黄盖","忠平","张辽","马超","华雄","吕布","董卓","关平"];
this.Fp=[
 {Op:1.5,Yp:3,Xp:.8,Gp:"nearest",Hp:"nearest"},
 {Op:3.5,Yp:2,Xp:.8,Gp:"closest_end",Hp:"closest_end"},
 {Op:2.5,Yp:2,Xp:.8,Gp:"nearest",Hp:"nearest"},
 {Op:2,Yp:2,Xp:.8,Gp:"范围",Hp:"nearest"}
];
this.$p=[0,8,23];
this.Vp=[0,10,35,75,130];
this.Qp=[0,.3,.2,.15,.1];
this.Zp=[0,.5,.4,.3,.2];
```

`Fp` 的语义不能只按字段名猜：调用已确认普通兵 `Hs.Dk` 使用 `Fp[type].Xp / Dp[level-1]` 作为攻击间隔/速度类量，使用 `Fp[type].Yp * Ip[level-1]` 作为攻击力；单位对象的 `Op` 通过 getter `Op` 与地图参数 `ye` 参与距离计算。`Gp/Hp` 是目标选择策略字符串。建议可读实现保留字段名映射：`baseRange=Op`、`baseAttack=Yp`、`baseInterval=Xp`，但在运行对照前标记字段语义为“静态映射”。

## 等级倍率（代码确认）

初始化执行：

```js
for (let t=0;t<Ep.length;t++)
  t!==0 ? Dp.push(Dp[t-1]*(1+Ep[t])) : Dp.push(1);
for (let t=0;t<Bp.length;t++)
  t!==0 ? Ip.push(Ip[t-1]*(1+Bp[t])) : Ip.push(1);
```

所以 `Dp` 与 `Ip` 都是 `[1, 1.5, 2.1, 2.73, 3.4125]`。普通兵升级限制为 1–5；`Hs.Dk` 使用：

```js
this.ck = Jc.Fp[this.type].Xp / Jc.Dp[this.level-1];
this.rk = Jc.Fp[this.type].Yp * Jc.Ip[this.level-1];
```

## 普通兵与合成（代码确认）

普通兵字符顺序就是 `Cp`：刀、弓、枪、骑。合成条件在 `dn.sX`：同 `mk`、同 `level`、不同 `id`、目标等级小于5、双方未锁定 `!yk`，才升级目标并移除来源；不满足时执行交换或地图格类型拒绝。农民 `mk="农"` 有同样的同字符同级不同ID等级上限5规则，但属于独立单位类型。

半字部件与完整武将使用 `tu` 作为配方名；完整武将普通最大等级3，特殊 `zp` 最大等级5。`tu` 的实际列表已经记录，具体部件归属仍由 `iy/hy` 映射决定，不能只凭名称拼接猜。

## 战斗资源字段

战斗状态对象初始字面量（bundle offset约6800）：

```js
this.mi=3; this.wi=3; this.ui=20; this.yi=20;
this.fi=10; this.gi=10; this.bi=3; this.Mi=3; this._gold=0;
```

getter/setter 确认：`Zi` 读写 `mi`，`Ki` 读写 `bi`，`gold` 读写 `_gold`。`gameOver()` 重置 `mi=wi`、`bi=Mi`、`_gold=0`。敌人抵达时根据阵营执行 `vu.Zi-=1` 或 `vu.Ki-=1`。补给效果明确出现：`Sm ? vu.Zi += 5, vu.Ki += 3 : vu.Zi += 3, vu.Ki += 5`，另有单方 `Sm ? vu.Zi += 3 : vu.Ki += 3`。这表明 `Zi/Ki` 是两方护主资源/心数，不是征兵费用。

## 征兵费用结论

本次对 `Ut.instance().Jc`、`Cp/Fp/Dp/Ip/tu`、`vu.Zi/Ki/gold` 的赋值与使用点做了符号搜索。找到的是单位配置、护主心数和道具补给；没有找到营地“征兵/补充手牌”按钮的资源扣除调用。`recruit` 只命中道具名 `name:"recruit"`，不能作为按钮费用证据。因此征兵费用仍未确认，不能把自有原型的3粮写成原版值。

`Tt` 的体力配置是另一层资源：上限30、恢复间隔300000ms、关卡消耗5、广告补给10；它也不是征兵按钮费用。

## 对自有重写的直接行动

- 立即替换单位类型与等级倍率为 `Cp/Fp/Dp/Ip` 的已确认值；保留 `Op/Yp/Xp/Gp/Hp` 原字段。
- 普通单位等级上限改为5，合成条件保持不同ID、同字符、同等级、未锁定。
- `tu` 作为武将配方名数据源；部件映射待继续还原 `iy/hy`。
- 不修改征兵费用，直到找到按钮调用或运行对照证据。
- 本地版不接广告、账号或云同步，作为用户明确的产品例外。
