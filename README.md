# 赵云与阿斗 · 本地迁移工程

[English](README.en.md) | **简体中文**

把安卓游戏《赵云与阿斗》的**原客户端逻辑整体搬到浏览器离线运行**的迁移工程。不重写玩法：保留原 **LayaAir 3.3.10** 引擎、原资源、原混淆业务 bundle，只用可复现的文本补丁替换环境边界（HTTP 请求、平台 SDK、广告回调），让原版代码在隔离的本地环境里完整跑起来。

引擎 `LayaAir 3.3.10` · 解包资源 `314` 文件 / `15.1 MB` · 业务补丁 `3` 处 · 浏览器验证脚本 `5` 个

<p align="center">
  <img src="original-logic-probe/battle.png" alt="巨鹿第 1 波：征兵前的棋盘" width="280">
  <img src="original-logic-probe/recruit.png" alt="征兵后，手牌出现铲子与兵字" width="280">
  <img src="original-logic-probe/deployed.png" alt="把兵字拖上棋盘部署" width="280">
</p>

---

## 目录

- [这是什么](#这是什么)
- [快速开始](#快速开始)
- [目录结构](#目录结构)
- [工作原理](#工作原理)
- [构建与验证](#构建与验证)
- [当前验证状态](#当前验证状态)
- [已确认的原版数值](#已确认的原版数值)
- [常见问题](#常见问题)
- [文档索引](#文档索引)
- [许可与边界](#许可与边界)

---

## 这是什么

《赵云与阿斗》是一款三国题材的**卡牌合成塔防**：花粮征兵抽兵牌 → 把兵牌拖到棋盘格部署 → 同字符同级合成升级 → 敌人沿路线推进，漏怪扣“心”（双方各 3 心）→ 结算给金币。每局消耗 5 点体力，体力上限 30。

原包 `com.mihuan.zyyad.mi_pjb.apk`（156 MB，发行方“北京蜜獾工坊”）是 LayaAir 的 **Conch 原生壳**：`libconch.so` + `assets/scripts/apploader.js` + DCC2 资源缓存 + 爱加密加固。本工程不解壳、不重签名，而是把 DCC2 里的**游戏资源与业务脚本**静态解出来，套一层浏览器适配。

因此本仓库产出的是一个**能玩的网页版**，用来在本地验证原版玩法与持久化行为；它不等于原版完整功能，也不包含账号、支付、广告、云存档和排行榜。

**路线选择的原因**：早期曾用手写 Canvas 重写（`rebuild-1to1/`），结论是画面、数值、战斗规则难以还原——简化场景解释器漏掉布局约束、九宫格、脚本动态布局和动画，敌人公式、征兵费用、装备特效都缺证据。改用“原 bundle 副本 + 最小补丁”后，玩法由原业务脚本驱动，还原度与可维护性都更好。详见 [重建偏差与纠正计划](docs/rebuild-problems-and-recovery.md)。

## 快速开始

### 环境要求

| 用途 | 要求 |
|---|---|
| 启动游戏 | Python 3.8+（只用标准库 `http.server`） |
| 重新构建补丁 | Python 3.8+ |
| 跑验证脚本 | Python + `playwright`（含 chromium，脚本用 headless + swiftshader 软渲染） |

### 一键启动（Windows）

双击 [重启游戏.vbs](重启游戏.vbs)：结束占用 4178 的旧服务 → 后台静默起静态服务 → 服务就绪后自动打开浏览器打开游戏，**全程无窗口**。

- 访问地址：<http://127.0.0.1:4178/original-logic-probe/>
- 服务日志：`.server.log`；进程号：`.server.pid`（都是运行期产物，可随时删）
- 停止服务：在项目根执行 `重启游戏.bat stop`（这个模式会显示窗口并打印结果）

### 手动启动

```sh
python -m http.server 4178 --bind 127.0.0.1
```

已打开过旧页面时按 **Ctrl+F5** 强制刷新，否则会用到缓存里的旧 bundle。

### 第一次进入

同意隐私弹窗 → 开始游戏（扣 5 体力）→ 征兵 → 把兵牌拖到下方白格部署。右侧“游戏说明”面板提供玩法与存档说明，左侧“GM 调试台”可以加金币、补体力、解锁第 3 天背包、发碎片、配置道具槽、清档和回滚（所有操作先自动备份上一份存档）。

## 目录结构

| 路径 | 说明 |
|---|---|
| [com.mihuan.zyyad.mi_pjb.apk](com.mihuan.zyyad.mi_pjb.apk) | 保留的原 APK（`.gitignore` 排除，不随仓库分发） |
| [apk-analysis/](apk-analysis/README.md) | 解包产物与工具。[extract.py](apk-analysis/extract.py) 解 DCC2 → `decoded/`（314 文件）；另有 `unit-analysis/`、`recruit-analysis/`、`layout-analysis/`、`readable/` 与 `filemap.txt`（路径 + Git 对象 ID + 大小） |
| [original-logic-probe/](original-logic-probe/README.md) | **当前唯一最新版、可运行工程**：构建脚本、离线 bundle、页面、验证脚本、截图与结果 JSON |
| [rebuild-1to1/](rebuild-1to1/index.html) | 早期手写 Canvas 原型，已废弃，仅留页面作历史记录 |
| [docs/](docs/apk-local-migration-playbook.md) | 逆向证据、玩法规则、错题与进度记录；含可复用的[通用迁移指南](docs/apk-local-migration-playbook.md) |
| [破解相关文档/](破解相关文档/README.md) | 上述文档的集中阅读副本（纯文档，不含代码与资源） |
| [apk-migration-kit/](apk-migration-kit/HANDOFF.md) | 给下一个 APK 的资料包与交接说明 |
| [重启游戏.vbs](重启游戏.vbs) / [重启游戏.bat](重启游戏.bat) | 无窗口启动器与停止脚本（GBK 编码） |

## 工作原理

### 1. 静态解包（`apk-analysis/extract.py`）

读取 APK 内 DCC2 资源块，解析 24 字节对象头，用头内 8 字节 key 循环 XOR 还原 payload，再遍历 Git 风格 tree 对象，导出 314 个原始字节文件。**不运行 APK、不修改 APK、不访问游戏服务器。**

### 2. 打补丁（`original-logic-probe/build.py`）

对 `decoded/js/bundle.js` 做三处**精确文本替换**，每处必须唯一匹配、否则直接报错终止；替换内容与输入/输出 SHA256 全部写入 `patches.json`：

| 补丁 | 作用 | 为什么 |
|---|---|---|
| `local-ad-completion` | 奖励广告 `Dn`、插屏广告 `Tn` 都直接调用完成回调 | 本地不播放广告，奖励次数/库存/体力上限仍按原业务规则 |
| `offline-request` | `Laya.HttpRequest` 封装 → 记录到 `window.offlineRequests` 并调用**真实失败回调** | 不伪造登录、云存档、排行榜成功；让原代码走自己的失败分支 |
| `desktop-platform` | 平台选择三元表达式固定为原桌面默认分支 `new j` | Android 分支要过 `demo.JSBridge` 的 login/callAd；桌面分支初始化立即完成，云同步发现未登录会自行跳过 |

另外两件事：

- 生成 `startup.offline.js`，把启动配置 `fixedwidth,top/left` → `showall,middle/center`，保留 640×1386 逻辑舞台。原因：桌面宽窗口下 `fixedwidth` 会把逻辑舞台压矮，业务场景按高度缩放 box，体力弹窗被裁切。
- 在 bundle 末尾追加 [gm-bridge.js](original-logic-probe/gm-bridge.js)（`window.localGM`），供 GM 面板调用原对象读写存档。

原 `decoded/` 与 APK 全程只读，所有适配都在副本上完成。

### 3. 页面加载（`original-logic-probe/index.html`）

```
laya.core → libs/laya.webgl_2D.js → laya.ui → trailCommon → trail2D
→ spine-core-3.7 → laya.spine → bundle.offline.js → Laya.URL.basePath → startup.offline.js
```

CSP 为 `default-src 'self'`、`connect-src 'self'`，只允许同源；验证脚本再叠一层仅放行 `http://127.0.0.1:4178/` 的请求拦截。

## 构建与验证

```sh
python original-logic-probe/build.py     # 重建 bundle.offline.js / startup.offline.js / patches.json
python original-logic-probe/run.py       # 启动 → 主页 → 战斗 → 征兵 → 拖放部署
python original-logic-probe/lifecycle.py # 自然失败 → 领取 → 刷新 → 再开 → 暂停/继续 → 认输 → 回主页
python original-logic-probe/ad-reward.py # 失败后点“双倍金币”，验证广告奖励路径
python original-logic-probe/viewport.py  # 640×1386 / 1432×909 / 390×844 三尺寸布局
python original-logic-probe/gm-test.py   # GM 面板各操作
```

脚本会在项目根找已运行的 4178 服务，每次新建干净的浏览器 context（不预置存档），结束时把结果写入对应 JSON 与截图：

| 脚本 | 结果文件 | 截图 |
|---|---|---|
| `run.py` | `run-log.json`、`latest-run.json`、`startup-state.json` | `startup.png`、`battle.png`、`recruit.png`、`deployed.png` |
| `lifecycle.py` | `lifecycle-result.json` | `lifecycle-*.png` |
| `ad-reward.py` | `ad-result.json` | `ad-*.png` |
| `viewport.py` | `viewport-result.json` | `viewport-*.png` |
| `gm-test.py` | `gm-result.json` | `gm-*.png` |

`latest-run.json` 会记录每一轮成功与否，避免旧的成功结果被误当成当前状态。

## 当前验证状态

### 已验证（有 JSON + 截图证据）

- **启动与核心交互**：原加载页 → 主页 → 巨鹿关卡 → 征兵（粮食 20→10，五张兵牌，下次费用显示 12）→ 拖放部署（部署阶段 570 节点，日志“放置指引结束，开始出怪”），`run.py` 退出 0，0 pageerror / 0 HTTP 失败 / 0 被拦截外部请求。
- **真实生命周期**：自然失败（lose 0→1）→ 普通领取（金币 0→5）→ 刷新逐字段恢复（gold 5 / lose 1 / stamina 25）→ 再开扣 5 体力且重置 20 粮食与第 1 波 → 暂停/继续 → 主动认输（lose 1→2，不发奖励）→ 关闭回主页。主会话独立复跑 122.47 秒、退出 0。
- **本地广告**：奖励广告双倍金币实测 0→10，刷新仍为 10；插屏补丁以生成代码片段验证恰好调用一次完成回调。
- **窗口适配**：640×1386、1432×909、390×844 三尺寸下画布与体力弹窗关键按钮无越界；横屏设置/开始/征兵/部署与战斗中实时 resize 通过。
- **GM 面板**：加金币、补体力、解锁第 3 天背包、发碎片、道具槽配置、清档与回滚。
- **可复现性**：`build.py` 重跑输出与仓库内 `patches.json` 的 `sourceSHA256`/`outputSHA256` 一致。

### 未验证（不要当成已完成）

- 完整**胜利**通关与后续关卡推进（现有证据停在失败与主动认输）。
- **真机触摸**：手机尺寸用例目前用鼠标坐标模拟，不等于触屏验收。
- 装备/武将/商店的**全量**回归；各族兵器特殊效果公式与武将技能（技能公式尚无证据）。
- 7 个奖励入口中除双倍金币外的其余 6 个。
- 关闭浏览器后**跨新 context** 的存档恢复（同 context 刷新已通过）。
- 跨设备存档与服务端排行——属于本工程**不实现**的范围。

## 已确认的原版数值

均来自 `decoded/js/bundle.js` 与 `decoded/data/*.json` 的字面量，不是推测：

| 项 | 值 |
|---|---|
| 体力 | 上限 30；恢复间隔 300000 ms；进关消耗 5 |
| 单局资源 | 双方护主心数 3；`ui/yi=20`；`fi/gi=10` |
| 兵种 | `["刀","弓","枪","骑"]` |
| 等级倍率 | `[1, 1.5, 2.1, 2.73, 3.4125]`（普通兵 1–5 级） |
| 合成条件 | 同字符、同等级、不同 ID、双方未锁定、目标等级 < 5 |
| 关卡 | `rank.json` 54 条（id 0–53），如 id=0 军士·一 / level 5 / 地图巨鹿 |
| 装备 | `weapon.json` 44 件、`weaponTxt.json` 134 字 |
| 武将配方名 | 黄忠、张飞、赵云、关羽、黄盖、忠平、张辽、马超、华雄、吕布、董卓、关平 |

**征兵费用在原 bundle 里没有找到扣费调用点**。20 粮、10→12 成本是实测值，不是配置值，不要当作固定规则到处引用（详见 [征兵费用结论](docs/unit-config-evidence.md)）。

## 常见问题

**背包（武器/装备）为什么锁着？**
原规则：注册日期到今天的本地自然日差 + 1 ≥ 3 才开放，不是连续签到，也不要求满 72 小时。GM 面板“解锁第 3 天背包”会把注册日期提前到前天。

**金币为什么是 0？**
新号就是 0。自然失败领取给 5，双倍广告给 10（本地不播广告，直接给）。GM 可以 +1000。

**存档在哪？**
浏览器 `localStorage` 的 `playerData` 键，按**站点 origin** 隔离。换端口、换浏览器、换设备都不会自动迁移；清站点数据等于清档。

**页面白屏 / 卡在加载？**
多半是浏览器 WebGL 问题（部分国产壳浏览器如 SLBrowser 不支持）。用 Edge 或 Chrome 打开；启动脚本会优先找 Edge/Chrome。也可能是拿到了缓存里的旧 bundle，按 Ctrl+F5。

**4178 被占用？**
`重启游戏.bat stop` 先停，或直接用 `重启游戏.vbs`（它会先杀掉占用端口的进程）。手动起服务时不要重复启动。

**能打成安卓包吗？**
可以，但不是“一键打”：把站点资产打成 WebView 壳（需用 `WebViewAssetLoader` 映射成 https 源，`file://` 下 Laya 的 XHR 会失败），改 `Laya.URL.basePath` 与 CSP，去掉桌面 GM 侧栏。直接改原 APK 重打包不可取——原包有爱加密加固与穿山甲 SDK，重签名必然过不了校验。局域网内手机直接访问 `http://<PC 内网 IP>:4178/original-logic-probe/` 是零成本方案。

## 文档索引

- [通用迁移指南](docs/apk-local-migration-playbook.md)：以后分析其他 APK 的执行顺序与避坑经验
- [逆向分析方法](docs/apk-reverse-engineering-method.md)
- [重建偏差与纠正计划](docs/rebuild-problems-and-recovery.md)：手写原型为何放弃、各阶段修复记录
- [规则参考](docs/rules-reference.md) / [单位配置证据](docs/unit-config-evidence.md) / [征兵流程证据](docs/recruit-flow-evidence.md) / [地图布局证据](docs/map-layout-evidence.md) / [合并证据](docs/merge-recruit-evidence.md)
- [还原可行性报告](docs/还原可行性报告.md)
- [进度表](docs/plans/2026-11-12-apk-rebuild-progress.md)
- 最新版工程说明：[original-logic-probe/README.md](original-logic-probe/README.md)
- 清理记录：[cleanup-record.json](docs/cleanup-record.json)

## 许可与边界

- 本仓库的脚本与文档以 **木兰宽松许可证，第 2 版（MulanPSL-2.0）** 授权，见 [LICENSE](LICENSE)。
- 原游戏《赵云与阿斗》的**引擎、资源、业务代码与美术资产版权归原厂商所有**，不在上述许可范围内。仓库内 `apk-analysis/decoded/` 等产物仅用于本地逆向研究与迁移验证，不构成再分发授权；原 APK 已被 `.gitignore` 排除，不在仓库中。
- 本工程**不**接入或伪造真实登录、支付、广告观看、云存档、排行榜与反作弊；不修改、不上传原 APK；网络访问被限制为同源。持有 APK 不等于获得修改或分发授权，使用前请自行确认授权范围。
- 不要整体移动工程后只复制 `original-logic-probe/`：它仍依赖相邻的 `apk-analysis/decoded/`。
