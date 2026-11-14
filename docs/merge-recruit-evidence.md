# 原版征兵与合成静态证据

来源：`apk-analysis/decoded/js/bundle.js`（Laya bundle，已格式化片段保存在 `apk-analysis/readable/`）。本报告只记录可直接定位的代码事实，不把自主重写公式当作原版规则。

## 初始资源与体力

- 玩家战斗状态类 `d` 的构造片段（bundle offset 约6500）：`this._gold=0`，`this.mi=3`、`this.wi=3`（两类初始计数/资源字段），`this.ui=20`、`this.yi=20`（状态上限相关字段）。这些字段的语义需结合场景调用确认，不能把它们直接叫“征兵费用”。
- 存档初始化（bundle offset 约22532）：`this._data._registerTime||(this._data._registerTime=Date.now(),this._data._stamina=30)`。首次存档初始体力为30；数据经 `Laya.LocalStorage` 保存。
- 体力配置类 `Tt`（bundle offset 85435）：`uy=30` 上限，`py=300000` 恢复间隔（5分钟），`yy=5` 单次关卡消耗，`gy=10` 广告补给量，`wy=5` 分享补给量，`vy=5` 分享次数上限，`ky=1800000` 分享冷却（30分钟）。广告入口已确认，但本地重写不接入广告。
- 体力扣除函数 `tj()`：`const t=this.fp.stamina>=this.ZW.uy;this.fp.stamina-=this.ZW.yy,t&&(this.fp.lastRecoverTime=Date.now())`。这是关卡体力消耗，不是营地征兵费用。

## 棋盘容量与单位创建

- 属性/战斗槽配置在 `C` 类构造中（bundle offset 32754）：`this.oa=6,this.la=2,this.ca=6`。结合 GM 初始化：`for(let s=0;s<h.la;s++)...` 与 `for(let t=0;t<h.ca;t++)...`，可确认两类组合槽容量分别为2和6；不是直接证明普通战斗棋盘尺寸。
- 普通兵类 `Hs`（offset 182365）：`objectType=1`，初始 `level=1`；`wk(t)` 通过 `Ut.instance().Jc.Cp.findIndex(s=>t===s)` 设置兵种类型并分配唯一 id；攻击/射程/速度取自 `Ut.instance().Jc.Fp[this.type]`。
- 半字部件类 `yi`（offset 195540）：`objectType=3`，初始 `level=1`，图片使用 `generalParts_*.png`。完整武将 `Ia`（offset 398500）由部件数组 `t` 初始化；`type=-1` 时将各部件 `mk` 字符拼成 `QR`，否则使用 `Ut.instance().Jc.tu[this.type]` 配方名；`zp` 决定最大等级5，否则最大等级3。
- 农民类 `wi`（offset 204760）：`objectType=4`，`mk="农"`，有独立的 level/gold/路径规则；其合成分支与普通兵相似但不能与普通兵混合。

## 拖拽布阵与合成条件（已确认）

核心处理函数 `dn.sX(t,s,i,h,e)`（offset 443217；参数 t=被拖单位，s=目标单位）明确写出：

1. 普通兵 `Hs` + `Hs`：`t.mk===s.mk && t.level===s.level && t.id!==s.id && s.level<5 && !t.yk && !s.yk` 才合成。
2. 半字部件 `yi`：仅当目标容器 `NY===1` 时调用 `this.UY.VA(t,s)`；返回完整武将/同配方目标且 `h.level<h.maxLevel` 才进入 `eX` 升级。`Qi.VA(t,s)` 先按目标 id 找所属武将，再检查不重复部件 id，并要求同 `mk`。
3. 农民 `wi` + `wi`：`t.mk===s.mk && t.level===s.level && t.id!==s.id && s.level<5 && !t.yk && !s.yk` 才合成。
4. 不满足上述条件时执行 `nX`，即交换两个位置；若农民拖向兵士等不同类型，按地图格类型拒绝。

升级执行：普通兵 `Hs.Dk(t=1)` 把等级限制到1..5，并从 `Ut.instance().Jc.Dp[level-1]` 更新攻击间隔/从 `Ip[level-1]` 更新攻击力倍率；完整武将 `Ia.Dk` 同样限制至 `maxLevel`（普通3，特殊5）。

布阵限制在 `dn.tX`（offset 441000附近）：普通兵只有 `containerType=1` 时允许放在己方可部署格（地图字符串 `1_0`），不能放路；农民对 `1_0/2_0` 等有独立限制；目标被占用/拖动锁定/非单位时分别拒绝或交换。

## 未确认项（不能猜）

- 普通兵“征兵/补充手牌”的具体按钮函数、军粮/金币消耗字段和初始金币。搜索到 `recruit` 只命中道具名 `name:"recruit"`，不能作为征兵费用证据。
- 完整武将配方表 `Ut.instance().Jc.tu` 的原始数据位置与所有字符组合；`Ia.init` 只证明使用该表，未证明具体配方。
- 普通兵种名称数组 `Ut.instance().Jc.Cp` 及各兵种 `Fp` 数值需要继续从 `Jc` 初始化片段解析；当前已证明调用路径但未完整恢复数据。
- 敌军生成、波次和战斗地图规则；rank.json 的难度字段不能直接等同敌军公式。

## 给自有重写的直接规则

可安全实现：普通兵/农民同字符同等级、不同ID、目标等级<5、非锁定状态才合成；半字部件走配方归属检查与目标最大等级；否则交换或按地图格拒绝。初始体力30、上限30、每关消耗5、每5分钟恢复1是代码确认事实。征兵费用、初始金币、完整武将配方和具体兵种数值保持待定，不能从当前证据填入。
