# 《平安夜护礼》圣诞换皮完成进度表

> 分支：`feat/christmas-reskin`（基于 `develop_Android`）  
> 详细设计方案见：[2026-12-24-christmas-reskin-plan.md](2026-12-24-christmas-reskin-plan.md)  
> 总体目标：保持原版 LayaAir 玩法逻辑与 `apk-analysis/decoded/` 只读不变，分两期完成《平安夜护礼》圣诞换皮。

## 当前进度总览

- **当前阶段**：**第 1 期（M1–M5 核心体验闭环）已全部完成，可立即试玩！** 后续按需推进第 2 期（M6 Spine 贴图 / M7 外围系统）
- **第 1 期完成度**：`9 / 9`
- **第 2 期完成度**：`0 / 4`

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
| M6 Spine 角色 | T2.1 | 核心 8 套 Spine 贴图按 UV 轮廓重绘（阿斗/赵云/Boss0-2/草/旗/体力） | 未开始 | — | 第 1 期验收后启动 |
| M6 Spine 角色 | T2.2 | 剩余 8 套 Spine 贴图重绘 | 未开始 | — | 补齐全部 16 套 Spine |
| M7 外围系统 | T2.3 | 替换装备/背包/商店/道具/排行/结算图集与背景 | 未开始 | — | — |
| M7 外围系统 | T2.4 | 替换 44 件装备圣诞文案与全量回归测试 | 未开始 | — | `weapon.json`、`weaponTxt.json` |

---

## 变更日志

- **2026-12-24**：完成 M2–M5（32 个圣诞增量覆写资产：54 关文案、13 个 UI 场景/弹窗、深冬圣诞侧边栏、AI 极光雪村/雪山原画、4 组图集精确回填含糖/雪/铃/鹿兵牌、3 首圣诞循环 BGM）；`run.py`、`gm-test.py`、`viewport.py` 全部 exit 0 通过，第 1 期 `9/9` 达成可试玩状态。
- **2026-12-24**：完成 M1（T1.1 增量覆写层与 `Laya.URL.formatURL` 重定向 + `?theme=original` 切换开关；T1.2 `atlas_tool.py` 资产盘点与 13 组图集无损回环校验）；`run.py` 冒烟测试通过。
- **2026-12-24**：确定《平安夜护礼》分阶段换皮方案；从 `develop_Android` 切出新分支 `feat/christmas-reskin`；完成工作计划与进度表建档。
