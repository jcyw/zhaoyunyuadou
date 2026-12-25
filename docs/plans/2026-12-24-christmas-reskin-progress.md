# 《平安夜护礼》圣诞换皮完成进度表

> 分支：`feat/christmas-reskin`（基于 `develop_Android`）  
> 详细设计方案见：[2026-12-24-christmas-reskin-plan.md](2026-12-24-christmas-reskin-plan.md)  
> 总体目标：保持原版 LayaAir 玩法逻辑与 `apk-analysis/decoded/` 只读不变，分两期完成《平安夜护礼》圣诞换皮。

## 当前进度总览

- **当前阶段**：**第 1 期（`9 / 9`）与第 2 期（`4 / 4`）均已完成，全部 66 个圣诞资产总体积仅 `5.19 MB`，可立即试玩！**
- **第 1 期完成度**：`9 / 9`
- **第 2 期完成度**：`4 / 4`

---

## 第 1 期进度明细（核心体验闭环）

| 阶段 | 任务 ID | 任务内容 | 状态 | 产物 / 证据 | 备注 |
|---|---|---|---|---|---|
| M1 架构与工具 | T1.1 | 搭建 `christmas-theme/` 增量覆写层与 `Laya.URL` 重定向 | 已完成 | `christmas-theme/README.md`、`original-logic-probe/christmas-overlay.js`、`christmas-manifest.{json,js}`、`build.py`、`index.html` | 实测命中覆写并返回 200，`?theme=original` 正常回退 |
| M1 架构与工具 | T1.2 | 编写 `AutoAtlas` 拆图与精确回填工具 + 导出资产清单 | 已完成 | `christmas-theme/tools/atlas_tool.py`、`christmas-theme/tools/asset-inventory.json` | 盘点 64 张单图、13 组图集（947 帧）、3 首 BGM；13 组图集无损回环校验全过 |
| M2 文案与配置 | T1.3 | 审计并替换核心文案、`data/rank.json`、场景 `.ls`/`.lh` 与四兵种字 | 已完成 | `christmas-theme/tools/generate_text_overrides.py`、`christmas-theme/data/rank.json`、13 个覆写 `.ls`/`.lh`、`christmas-overlay.js` 显示层映射 | 54 关段位与 4 地图全面圣诞化，渲染层无损映射不破坏原逻辑键 |
| M2 文案与配置 | T1.4 | 更新侧边栏《游戏说明》与 GM 调试台为圣诞版文案与配色 | 已完成 | `original-logic-probe/side-panels.js`、`side-panels.css` | 深冬夜蓝+圣诞红金配色，保留 GM 按钮断言兼容，`gm-test.py` 全过 |
| M3 核心视觉 | T1.5 | AI 生成并替换 Loading 页与图标资产 | 已完成 | `christmas-theme/resources/loading/{bg,title}.png`、`resources/icon/logo_*.png` | 极光雪村背景 + 《平安夜护礼》红金雪顶 Logo |
| M3 核心视觉 | T1.6 | AI 生成并替换主界面与匹配界面背景/核心 UI | 已完成 | `christmas-theme/resources/img/mainUI/{bg1,AutoAtlas}.png`、`matchUI/matchBg.png` | 主界面标题、守护平安夜按钮、礼物背包全部圣诞化 |
| M3 核心视觉 | T1.7 | AI 生成并替换战斗棋盘雪景、地图与核心兵牌/礼盒图集帧 | 已完成 | `battleUI/{floor1,propsBoxBg,AutoAtlas}.png`、`map/AutoAtlas.png`、`gameObject/AutoAtlas.png` | 雪地石砖路、圣诞松树格、雪夜村等 4 地图标题、姜饼图标、糖/雪/铃/鹿 4 兵牌 |
| M4 圣诞 BGM | T1.8 | 脚本合成圣诞八音盒/铃铛循环 BGM 替换原音乐 | 已完成 | `christmas-theme/tools/generate_bgm.py`、`resources/music/{bg_mainScene,bg_battleScene_0,bg_battleScene_3}.mp3` | 对应原版全部 3 首 MP3（Jingle Bells / We Wish You a Merry Christmas / Deck the Halls） |
| M5 回归验收 | T1.9 | Playwright 自动化脚本回归 + 三视口与画面截图核验 | 已完成 | `run.py` / `gm-test.py` / `viewport.py` 全通过（0 pageerror / 0 blocked / 0 httpFailure） | 已目视核验主界面、战斗、征兵、部署与三视口截图 |

---

## 第 2 期进度明细（深度全量换皮）

| 阶段 | 任务 ID | 任务内容 | 状态 | 产物 / 证据 | 备注 |
|---|---|---|---|---|---|
| M6 Spine 角色 | T2.1 | 核心 8 套 Spine 贴图按 UV 轮廓圣诞化重塑 | 已完成 | `christmas-theme/resources/anim/*/skeleton.png`（8 套核心） | 严格锁原尺寸与透明通道，0 错位；同时用 SeaGames 拼版替换 `loading/zhao0..2.png` 为 Q 版圣诞老人 |
| M6 Spine 角色 | T2.2 | 剩余 8 套 Spine 贴图圣诞化重塑 | 已完成 | `christmas-theme/resources/anim/*/skeleton.png`（补齐全部 16 套） | 全部 16 套 Spine 经优化后体积大幅低于原版 |
| M7 外围系统 | T2.3 | 替换装备/背包/商店/道具/结算图集与 11 张弹窗底图 | 已完成 | SeaGames `microsoft_gpt_image_2_5` 3 张 1024×1024 拼版（63 credits）→ 切分去底回填 `weapon`/`props`/`gameOverUI`/`mainUI`/`battleUI` + 11 张弹窗 | 经四边泛洪去底 + RGBA 量化压缩，总运行期体量压至 `5.19 MB`；已登记 `docs/ArtPrompt.md` |
| M7 外围系统 | T2.4 | 替换 44 件装备圣诞文案与回归验证 | 已完成 | `christmas-theme/data/weapon.json`、`docs/ArtPrompt.md`、`run.py` & `gm-test.py` 通过 | 保留 `exclusive`/`rareTxt` 内部键不破坏原版专属逻辑 |

---

## 变更日志

- **2026-12-25**：全面升级为**西方圣诞 2 字人物体系**（克劳/鲁道/诺尔/艾莎/艾德/艾米/奥丁/奥拉/奥斯/杰克/杰瑞/杰西、守护主角蒂姆、反派坎普/格林/斯诺/弗洛），同步更新专属武器描述并替换 `gameObject/AutoAtlas` 中全部 36 帧单字合成部件为西方圣诞艺术单字，棋盘彻底告别三国汉字。
- **2026-12-25**：完成第 3 期（战斗核心主体全换皮）：使用 SeaGames `volces_seedream_5_pro`（14 credits，累计 77 credits）生成 4 个 Q 版圣诞小兵拼版，替换 `gameObject/AutoAtlas` 全部 121 帧小兵站立/攻击序列帧；按 Spine UV 槽位将主营 `aDou` 换为发光红金大礼盒、路径敌人 `thief` 换为呆萌捣蛋雪怪；左下角牌库“营”换为圣诞礼盒屋；更新 `docs/ArtPrompt.md` 积分统计表。
- **2026-12-24**：完成第 2 期（M6–M7）：使用 SeaGames CLI（`microsoft_gpt_image_2_5`，3 张 1024×1024 拼版仅耗 63 credits，不消耗编程额度）+ `build_phase2_assets.py` 四边泛洪真透明去底与图集回填 + 44 件圣诞装备文案 + 16 套 UV 保持 Spine 重塑 + `optimize_assets.py` RGBA 量化（66 个覆写资产总计仅 `5.19 MB`）；登记 `docs/ArtPrompt.md`；`run.py` 与 `gm-test.py` 回归通过。

- **2026-12-24**：完成 M2–M5（32 个圣诞增量覆写资产：54 关文案、13 个 UI 场景/弹窗、深冬圣诞侧边栏、AI 极光雪村/雪山原画、4 组图集精确回填含糖/雪/铃/鹿兵牌、3 首圣诞循环 BGM）；`run.py`、`gm-test.py`、`viewport.py` 全部 exit 0 通过，第 1 期 `9/9` 达成可试玩状态。
- **2026-12-24**：完成 M1（T1.1 增量覆写层与 `Laya.URL.formatURL` 重定向 + `?theme=original` 切换开关；T1.2 `atlas_tool.py` 资产盘点与 13 组图集无损回环校验）；`run.py` 冒烟测试通过。
- **2026-12-24**：确定《平安夜护礼》分阶段换皮方案；从 `develop_Android` 切出新分支 `feat/christmas-reskin`；完成工作计划与进度表建档。
