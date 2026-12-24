# 《平安夜护礼》圣诞换皮完成进度表

> 分支：`feat/christmas-reskin`（基于 `develop_Android`）  
> 详细设计方案见：[2026-12-24-christmas-reskin-plan.md](2026-12-24-christmas-reskin-plan.md)  
> 总体目标：保持原版 LayaAir 玩法逻辑与 `apk-analysis/decoded/` 只读不变，分两期完成《平安夜护礼》圣诞换皮。

## 当前进度总览

- **当前阶段**：**M1（架构与工具）已完成**，下一步进入 **M2（文案与配置：T1.3 / T1.4）**
- **第 1 期完成度**：`2 / 9`
- **第 2 期完成度**：`0 / 4`

---

## 第 1 期进度明细（核心体验闭环）

| 阶段 | 任务 ID | 任务内容 | 状态 | 产物 / 证据 | 备注 |
|---|---|---|---|---|---|
| M1 架构与工具 | T1.1 | 搭建 `christmas-theme/` 增量覆写层与 `Laya.URL` 重定向 | 已完成 | `christmas-theme/README.md`、`original-logic-probe/christmas-overlay.js`、`christmas-manifest.{json,js}`、`build.py`、`index.html` | 实测 `resources/loading/bg.png` 命中覆写并返回 200，`?theme=original` 正常回退；`run.py` 退出 0（0 error / 0 httpFailure） |
| M1 架构与工具 | T1.2 | 编写 `AutoAtlas` 拆图与精确回填工具 + 导出资产清单 | 已完成 | `christmas-theme/tools/atlas_tool.py`、`christmas-theme/tools/asset-inventory.json` | 盘点 64 张单图、13 组图集（947 帧）、5 首音乐；13 组图集无损拆图→回填逐像素校验全部通过 |
| M2 文案与配置 | T1.3 | 审计并替换核心文案、`data/rank.json`、场景 `.ls`/`.lh` 与四兵种字 | 未开始 | — | 需确认 `刀/弓/枪/骑` 逻辑依赖 |
| M2 文案与配置 | T1.4 | 更新侧边栏《游戏说明》与 GM 调试台为圣诞版文案与配色 | 未开始 | — | `side-panels.js` / `side-panels.css` |
| M3 核心视觉 | T1.5 | AI 生成并替换 Loading 页与图标资产 | 未开始 | — | `loading/*`、`icon/*` |
| M3 核心视觉 | T1.6 | AI 生成并替换主界面与匹配界面背景/核心 UI | 未开始 | — | `mainUI/*`、`matchUI/*` |
| M3 核心视觉 | T1.7 | AI 生成并替换战斗棋盘雪景、地图与核心兵牌/礼盒图集帧 | 未开始 | — | `floor1.png`、`map`、`battleUI`、`gameObject` |
| M4 圣诞 BGM | T1.8 | 脚本合成 5 首圣诞八音盒/铃铛循环 BGM 替换原音乐 | 未开始 | — | `resources/music/*.mp3` |
| M5 回归验收 | T1.9 | 5 套 Playwright 自动化脚本回归 + 三视口与画面截图核验 | 未开始 | — | 0 pageerror / 0 外部请求 |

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

- **2026-12-24**：完成 M1（T1.1 增量覆写层与 `Laya.URL.formatURL` 重定向 + `?theme=original` 切换开关；T1.2 `atlas_tool.py` 资产盘点与 13 组图集无损回环校验）；`run.py` 冒烟测试通过。
- **2026-12-24**：确定《平安夜护礼》分阶段换皮方案；从 `develop_Android` 切出新分支 `feat/christmas-reskin`；完成工作计划与进度表建档。
