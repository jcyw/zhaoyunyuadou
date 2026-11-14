# 规则参考（用于自有 JavaScript 重写）

> 本文只记录从 APK 解包数据与 `js/bundle.js` 静态检索得到的事实。未在代码中确认的部分标为推测；不把原版混淆业务脚本直接作为新实现依赖。

## 已确认的数据模型

- `data/rank.json` 共 54 条记录（`id` 0–53）。字段：`rank`、`level`、`reward`、`addHp`、`weapon0`–`weapon4`、`difficulty0`–`difficulty3`、`map`。例如 id=0 为“军士.一”、level=5、reward=10、map=“巨鹿”；id=10 起出现“云梦泽”；id=52/53 为“皇帝”，level=75/100、reward=250、addHp=0.2。证据：`apk-analysis/decoded/data/rank.json`。
- `rank.json` 的四个难度值被业务映射为 `Bi: [difficulty0, difficulty1, difficulty2, difficulty3]`。证据：`bundle.js` 中 `this.an.set(i.id,{...,Bi:[i.difficulty0,i.difficulty1,i.difficulty2,i.difficulty3],map:i.map})`。
- `data/weapon.json` 共 44 条装备。字段包括 `id`、`type`（0 弓、1 枪、2 刀、3 其他近战的类型编号，类型映射需由新实现自行命名）、`txt`、`rarity` 0–4、`addAttPower`、`scale`、`anchorY`、`intro`、`fragmentNum`，部分有 `rareTxt`/`exclusive`。证据：`apk-analysis/decoded/data/weapon.json`。
- `data/weaponTxt.json` 共 134 个单字记录，字段为 `id`、`txt`、`quality`；用于组成装备名称/显示文字。证据：`apk-analysis/decoded/data/weaponTxt.json`。
- 装备描述是可直接采用的设计规格，例如长弓“攻击距离+0.5”、铁弓“10%概率击退”、落日弓“攻击距离翻倍，且攻击距离越远，伤害越高”、龙胆亮银枪“每次攻击10%概率召唤飞枪”，但描述本身不等于已确认的实现公式。

## 体力与本地存档（代码确认）

- 玩家字段映射：`_stamina:"sm"`、`_lastRecoverStaminaTime:"lrt"`、`_staminaAdCountToday:"sac"`、`_lastShareStaminaTime:"lst"`、`_staminaShareCountToday:"ssc"`、`_gold:"gd"`、`_curStar:"cs"`、`_mergedGenerals:"mg"` 等。
- 新存档初始化逻辑：`this._data._registerTime||(this._data._registerTime=Date.now(),this._data._stamina=30)`。因此新玩家初始体力确认是 30。
- 体力恢复：`KW()` 先将体力限制到 `this.ZW.uy`；若未满，以 `Math.floor((Date.now()-lastRecoverTime)/this.ZW.py)` 计算恢复次数，并执行 `this.fp.stamina=Math.min(this.fp.stamina+s,this.ZW.uy)`。具体上限 `uy` 与间隔 `py` 由运行时配置提供，静态片段未给出常量值。
- 消耗体力：`JW(){return this.fp.stamina>=this.ZW.yy}` 检查是否足够；`tj(){const t=this.fp.stamina>=this.ZW.uy;this.fp.stamina-=this.ZW.yy,t&&(this.fp.lastRecoverTime=Date.now())}` 扣除 `yy`。具体消耗量未在当前检索中确认。
- 广告奖励分支（只作原版行为证据）：`this.fp.stamina=Math.min(this.fp.stamina+this.ZW.gy,this.ZW.uy)`，随后增加 `videoCountToday`。网页版重写应删除广告入口，若需要补给应设计成纯本地按钮/规则。
- 金币购买检查与扣除确认：`S0(t){return!(Ut.instance().player.gold<t)&&(Ut.instance().player.gold-=t,this.a0(),!0)}`。金币不足返回 false，足够则扣除并保存/刷新。
- 存档使用 `Laya.LocalStorage.getItem/setItem`。另有 `cloudPush`、`request` 和远程 API 地址；自有网页版应只使用浏览器 `localStorage`，不复用云同步。

## 兵种、合成、攻击、波次

- 当前静态证据确认了战斗对象和武器属性的字段，但没有在有限检索中确认“征兵按钮”的确切金币/体力费用，也没有确认完整合成算法、敌人生成公式、波次总数或伤害公式。重写时这些应作为可配置数据，不伪称原版数值。
- `bundle.js` 内存在单位基础属性计算：`get Yp(){const t=this.rk+this.addAttPower;return this.Sm?t:t*Ut.instance().vu.Si}`（攻击力由基础 `rk` 加装备攻击 `addAttPower`，再乘模式/地图修正 `Si`，但 `rk`、`Si` 的来源和完整语义需继续定位）。还存在 `get Op(){return this.lk+this.Tk*Ut.instance().map.ye}`（范围/距离类属性叠加地图参数）与 `get Uk(){...return this.ck/(1+this.Rk)}`（攻速/间隔受 `Rk` 修正）。这些表达式可作为新模块的参考接口，不能直接当作完整公式。
- 地图/敌人/兵种完整配置未从当前指定 JSON 中确认；`rank.json` 的 `map` 与 `difficulty0..3` 只确认关卡元数据。可先实现“布置→合成→攻击→波次→结算”的自有规则，并将地图、敌人、兵种、费用和波次写入独立配置文件。

## 推荐的新实现边界

1. `data/units.js`：自定义四类基础兵种，明确 `damage/range/cooldown/area`。
2. `data/levels.js`：读取/转换 rank 的关卡元数据；把 `difficulty` 映射为敌人强度，具体换算标为自定义。
3. `systems/merge.js`：同字符同等级合并；半字合成武将可作为自有扩展，原版完整条件尚未确认。
4. `systems/battle.js`：路径、敌人生成、攻击、漏怪扣血、胜负；所有公式配置化。
5. `systems/player-store.js`：localStorage 保存体力、金币、关卡、装备；不保存/发送云端数据。
6. `systems/reward.js`：本地结算奖励，不接入广告 SDK 或远程奖励校验。

## 证据与限制

- DCC2 已按 `layadcc2` 头、8 字节循环 XOR key 和 Git 风格 tree/blob 静态解码到 `apk-analysis/decoded/`；原 APK 未修改、未运行、未联网。
- bundle 经过压缩混淆，本文只引用可搜索的符号/表达式。未确认的细节必须在新实现中注明“自定义”，并用测试固定行为。
