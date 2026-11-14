# 原客户端逻辑迁移探针

当前保留的最新版工程。以 decoded 原 bundle 生成副本，不修改原 APK 或 decoded。旧原型已经按用户要求清理；原先引用的 WebGL 库已复制至本目录 libs，复制前后 SHA256 一致。

## 实现与边界

- `build.py` 对三处精确文本各要求唯一匹配，生成 `bundle.offline.js` 和含 old/new、matches、输入/输出 SHA256 的 `patches.json`。
- 本地广告完成补丁：桌面奖励广告 `Dn` 原本直接成功；插屏 `Tn` 补齐完成回调，无广告播放。统一固定桌面平台，因此移动浏览器也不选择原 Android SDK。次数、库存、体力上限仍按业务规则。
- 补丁1：统一 HTTP request 记录请求路径并调用真实失败回调；不返回泛化成功，不伪造登录/云存档/榜单。
- 补丁2：强制原默认桌面平台 j。桌面平台自身登录任务立即完成，原云同步发现未登录会跳过。
- `index.html` 使用 decoded core/ui/trail/Spine 与本目录 libs 中保留的 WebGL 后端；原 js/index.js 生成本地启动副本，场景和资源只读引用。WebGL准确发行版本未独立确认。
- CSP connect-src self；runner额外只允许 http://127.0.0.1:4178/，拒绝其它请求。
- 每次 runner 创建干净浏览器 context，不注入 playerData。真实鼠标点击隐私同意，默认30体力由原逻辑初始化。

## 窗口适配

本地启动副本 `startup.offline.js` 保留640×1386设计尺寸，使用showall、middle/center，桌面两侧留边并完整显示竖屏内容。由build.py唯一替换原启动配置生成，原文件不变；不使用CSS拉伸，不清除存档。

`python original-logic-probe/viewport.py` 已退出0（81.64秒）：640×1386、1432×909、390×844三尺寸画布/体力弹窗关键按钮无越界；横屏实际设置开关、开始、征兵20→10、拖放部署和战斗中resize通过。结果在viewport-result.json，截图viewport-*。手机尺寸使用鼠标，真实触摸尚待验证。已打开旧页面需Ctrl+F5刷新。

## 已有运行证据

早一版 runner 完整退出0：原 LoadScene→MainScene→BattleScene→征兵→拖拽部署。

- `startup.png`：原首页、30/30体力、Spine角色。
- `battle.png`：原巨鹿第一波、20粮、空兵牌槽、征兵教程。
- `recruit.png`：点击征兵后10粮、五卡、下一次征兵成本12、教程进入拖拽。
- `deployed.png`：中间兵牌槽空出，下方落点出现单位，敌人出现，部署教程结束。
- `run-log.json`：0 pageerror、0 HTTP失败、0被拦截外部请求；原 game/start 调用被本地明确失败处理，战斗继续。保留原 console.error 诊断“新手对局强制预设 0”，不等同于运行异常。
- `startup-state.json`：最新成功运行 main/battle/recruit/deployed 四阶段节点快照；部署阶段570节点，历史文件名保留。

## 复现

从项目根目录，使用已有4178静态服务：

```sh
python original-logic-probe/build.py
python original-logic-probe/run.py
```

手动入口：http://127.0.0.1:4178/original-logic-probe/ 。同意隐私后点开始游戏、征兵、拖卡到下方白色格子。

## 最新验证状态（必须阅读）

主会话已修正 runner 的场景遍历（使用 numChildren/getChildAt 而非内部 _children）和教程断言（匹配真实日志“放置指引结束，开始出怪”），独立复跑最终脚本退出0。最新截图和 startup-state.json 已刷新，后者包含 main/battle/recruit/deployed 四阶段；latest-run.json 记录本次 ok:true，后续失败也会记录，避免旧成功结果被误用。最新部署阶段570节点，pageerror/HTTP失败/被拦截外部请求均为0。主会话另检查快照 goldNum 20→10，goldNumTxt 征兵成本10→12。当前脚本断言为场景类型、征兵节点增长、教程日志及异常/请求；未将全部玩法字段自动断言。固定屏幕640x1386，鼠标坐标只针对该布局；完整通关不在本次验收内。

第一阶段本身只验证启动和少量真实操作。第二阶段生命周期验证见下；仍不证明胜利通关、全部武器/广告/排行功能。按用户要求，本地广告统一直接完成，不播放广告；奖励广告沿用桌面成功回调，插屏补齐完成回调。`ad-reward.py` 实测自然失败后点击双倍金币：金币0→10，刷新仍10，退出0（78.15秒），浏览器异常/HTTP失败/外部请求为空。该测试期间生成了插屏补丁，奖励Dn未改变；新Tn另以生成代码片段验证恰好调用一次完成回调，未做插屏浏览器时序专项验证。静态核查7个奖励入口共用同一回调，但补体力、铲子、推土机、商店商品和抽奖尚未逐项实操。

## 第二阶段：真实生命周期（最终脚本已退出0）

命令：`python original-logic-probe/lifecycle.py`。沿用4178服务、干净context、exact-origin网络隔离；不新增bundle补丁，不写内存胜负或预置存档。

执行代理最终运行145.24秒通过，主会话独立复跑122.47秒、退出0；最新结果来自主会话复跑，`lifecycle-result.json` 为 `ok:true`，含每阶段节点树/localStorage、每15秒观察、console与错误。自然观察上限300秒（整段脚本还包含加载与操作时间）；失败也在finally写本轮结果。所有外部请求拒绝，pageerror、HTTP失败、被拦截请求和快照probeErrors均为空。

真实步骤：同意隐私→首页→开始→征兵→拖拽→不再防守→自然失败→普通领取→刷新→再开→暂停→死战不休（继续）→暂停→耻辱下播（主动认输）→关闭→首页。

机器断言及结果：
- 自然失败：lose0→1、win保持0，loseBg可见；执行代理75秒观察时进入结算，主会话复跑60秒观察时进入结算（随机兵种导致时间不同）。
- 普通领取：gold0→5；未点双倍广告奖励。
- 刷新：gold5/lose1/win0/stamina25/curStar1/registerTime逐字段相等。
- 再开：stamina25→20；新局goldNum20、round第1波。
- 暂停继续：按控件localToGlobal实际坐标点击noBtn，暂停文本消失。
- 主动认输：按yesBtn真实点击，lose1→2，结算按钮文本“关闭”；点击getBtn返回首页，gold仍5。

`lifecycle-settlement.png`、`lifecycle-claimed.png`、`lifecycle-refreshed.png`、`lifecycle-restarted.png`、`lifecycle-paused.png`、`lifecycle-resumed.png`、`lifecycle-surrendered.png`、`lifecycle-returned.png`对应证据。新局画面没有旧部署单位，但尚未建立基于业务单位集合的精确“无残留”断言；不要把场景显示和重置金币/波次等同于全部内存清理证明。同context刷新恢复已验证，关闭浏览器后跨新context恢复未验证。

