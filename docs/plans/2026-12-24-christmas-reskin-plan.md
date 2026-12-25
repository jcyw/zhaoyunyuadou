# 《平安夜护礼》圣诞换皮设计方案与工作计划

- **日期**：2026-12-24
- **开发分支**：`feat/christmas-reskin`（基于 `develop_Android` 切出）
- **目标主题**：《平安夜护礼》（经典童话 · 合家欢圣诞风格）
- **核心策略**：保留原版 LayaAir 3.3.10 战斗逻辑与数值体系，`apk-analysis/decoded/` 保持只读，通过“增量资源覆写层 + 可复现文案补丁 + AI 生图与图集自动回填管线”分两期完成圣诞化换皮。

---

## 一、架构设计（零污染覆写方案）

### 1. 原版资源只读
- `apk-analysis/decoded/` 全程不修改、不覆盖，随时可与原版对照或回退。

### 2. 增量资源覆写层（`christmas-theme/`）
- 在仓库根新建 `christmas-theme/` 目录，内部相对路径与 `apk-analysis/decoded/` 严格镜像（例如 `christmas-theme/resources/loading/bg.png` 对应 `decoded/resources/loading/bg.png`）。
- 构建脚本扫描 `christmas-theme/` 自动生成 `original-logic-probe/christmas-manifest.json`（记录所有已覆写的相对路径与 SHA256）。
- 在 `original-logic-probe/index.html` 中注册 LayaAir 的 `Laya.URL.customFormat`（或等价路径映射钩子）：
  - 若目标资源在 `christmas-manifest.json` 中，重定向加载 `../christmas-theme/<relpath>`；
  - 若尚未替换（例如第 2 期资产），自动回落到 `../apk-analysis/decoded/<relpath>`，保证任意阶段都能完整运行、零缺图报错。

### 3. 可复现文案补丁
- 复用 `original-logic-probe/build.py` 的精确匹配补丁机制，新增圣诞文案补丁配置（记录在 `patches.json`）：
  - 仅替换面向玩家显示的文案与标识，**不改动**核心合成判断逻辑、数值公式或存档结构；
  - 针对四兵种单字（`刀/弓/枪/骑` → `糖/雪/铃/鹿`），需在改前审计 `bundle.js` 中这些字是“纯展示文本”还是“逻辑/配方键”，确保替换后合成与武将配方 100% 正常。

### 4. 美术与图集自动化管线
- **统一画风规范**：温暖 Q 版圣诞手绘风（深冬雪夜蓝底 + 圣诞红/松木绿/暖金配色，粗暖色描边，与原版 Q 版棋盘 UI 融合）。
- **单图替换**：AI 生成后按原图精确像素尺寸裁切/缩放并导出 PNG。
- **图集替换（`AutoAtlas.atlas` + `AutoAtlas.png`）**：
  - 编写工具脚本从原 `AutoAtlas` 按帧坐标拆出待替换子图并输出清单（名称、宽、高、九宫格/留白信息）；
  - AI 生成新素材 → 自动去底/规范尺寸 → 脚本按原 `.atlas` 坐标精确回填到新 `AutoAtlas.png`（不破坏 LayaAir UV 映射）。

---

## 二、世界观与核心映射表

### 1. 基础概念映射
| 原版（三国） | 圣诞版（《平安夜护礼》） | 说明 |
|---|---|---|
| 游戏名：赵云与阿斗 | 平安夜护礼 | 网页标题、Loading Logo、说明页 |
| 护主心（3 颗） | 守护礼盒 / 圣诞星（3 颗） | 漏怪扣礼盒，归零失败 |
| 粮食（单局征兵） | 姜饼 | 局内消耗资源 |
| 金币（局外货币） | 铃铛币 | 结算奖励、商店消费 |
| 体力（上限 30） | 热可可 | 每局消耗 5，恢复间隔不变 |
| 地图：巨鹿等 54 关 | 雪夜村、糖果镇、壁炉大厅、北极星钟楼等 | 对应 `data/rank.json` 54 条 |

### 2. 四大基础兵种
| 原字 | 圣诞字 | 单位名 | 视觉特征 |
|---|---|---|---|
| 刀 | **糖** | 姜饼糖兵 | 手持红白拐杖糖的姜饼卫兵（近战） |
| 弓 | **雪** | 雪球精灵 | 戴圣诞帽投掷雪球/冰星的精灵（远程） |
| 枪 | **铃** | 铃铛胡桃夹子 | 持金色铃铛长戟的胡桃夹子（穿刺） |
| 骑 | **鹿** | 驯鹿骑手 | 骑乘小驯鹿冲锋的圣诞骑士（高速） |

### 3. 12 名合成英雄与反派映射（严格 2 字西方圣诞文化体系，保留 3 大家族共享首字）
| 原武将 | 西方圣诞 2 字名 | 原武将 | 西方圣诞 2 字名 |
|---|---|---|---|
| 赵云（主角） | **克劳**（Claus） | 关平（艾系） | **艾德**（Edward） |
| 马超 | **鲁道**（Rudolph） | 关兴（艾系） | **艾米**（Amy） |
| 刘备 | **诺尔**（Noel） | 张苞（奥系） | **奥拉**（Olaf） |
| 关羽（艾系） | **艾莎**（Elsa） | 张翼（奥系） | **奥斯**（Oscar） |
| 张飞（奥系） | **奥丁**（Odin） | 黄盖（杰系） | **杰瑞**（Jerry） |
| 黄忠（杰系） | **杰克**（Jack Frost） | 黄祖（杰系） | **杰西**（Jesse） |
| 守护小主角（阿斗） | **蒂姆**（Tiny Tim） | 反派 Boss（吕布/董卓/华雄/张辽） | **坎普 / 格林 / 斯诺 / 弗洛** |

---

## 三、分期工作计划

### 第 1 期：核心体验闭环（当前重点）

| 阶段 | 任务 ID | 任务内容 | 产出物 | 验收标准 |
|---|---|---|---|---|
| **M1 架构与工具** | T1.1 | 搭建 `christmas-theme/` 目录与 `manifest.json` 自动扫描机制，在 `index.html` 接入 `Laya.URL.customFormat` 增量覆写 | `christmas-theme/`、`build.py` 更新、`index.html` 更新 | 放一张测试覆写图能生效，未覆写资源正常回落 `decoded/`，0 报错 |
| **M1 架构与工具** | T1.2 | 编写 `AutoAtlas` 拆图与精确回填工具脚本，导出第 1 期需替换图片与图集子图清单 | `christmas-theme/tools/atlas_tool.py`、资产清单 | 原图集拆解再无损回填后像素与原图一致 |
| **M2 文案与配置** | T1.3 | 审计 `bundle.js`、`data/rank.json`、`scene/*.ls`、`dialog/*.lh` 中的三国文案与四兵种键，编写圣诞文案覆写与补丁 | `christmas-theme/data/rank.json`、覆写 `.ls`/`.lh`、`build.py` 补丁 | 征兵/合成/武将配方功能完好，界面无核心三国残留文案 |
| **M2 文案与配置** | T1.4 | 更新网页侧边栏（《游戏说明》与 GM 调试台）文案与暖冬圣诞配色 | `side-panels.js`、`side-panels.css` | `gm-test.py` 通过，文案与主题一致 |
| **M3 核心视觉** | T1.5 | 替换 Loading 与图标资产（`loading/bg.png`、`title.png`、进度条、`icon/*`） | `christmas-theme/resources/loading/*`、`icon/*` | 加载页视觉完整、Logo 居中无裁切 |
| **M3 核心视觉** | T1.6 | 替换主界面与匹配界面背景及核心 UI（`mainUI/bg1.png`、`bg4.png`、`matchUI/matchBg.png` 等） | `christmas-theme/resources/mainUI/*`、`matchUI/*` | 三视口（640×1386 / 1432×909 / 390×844）布局无越界 |
| **M3 核心视觉** | T1.7 | 替换战斗棋盘与地图视觉（`battleUI/floor1.png`、`map/AutoAtlas`、`battleUI/AutoAtlas`、`gameObject/AutoAtlas` 核心帧） | 对应覆写单图与回填图集 | 棋盘雪景清晰、兵牌/礼盒/心形辨识度高、无透明边/错位 |
| **M4 圣诞 BGM** | T1.8 | 编写 Python 脚本合成 5 首圣诞八音盒/铃铛循环 BGM 替换 `resources/music/*.mp3` | `christmas-theme/resources/music/*` | 5 首音乐可正常解码播放且循环自然，原音效保留 |
| **M5 回归验收** | T1.9 | 跑通全部 5 套 Playwright 自动化验证脚本，人工核对关键界面截图 | 最新 `*-result.json` 与截图证据 | 5 套脚本全部 exit 0，0 pageerror，0 外部请求，截图无穿帮 |

### 第 2 期：深度全量换皮（第 1 期验收后启动）

| 阶段 | 任务 ID | 任务内容 | 说明 |
|---|---|---|---|
| **M6 Spine 角色** | T2.1 | 核心角色 Spine 贴图按 UV 轮廓重绘（`aDou`、`zhaoYun`、`boss0-2`、`grass`、`flag`、`stamina`） | 保持原骨骼动作流畅，先换出场频率最高的 8 套 |
| **M6 Spine 角色** | T2.2 | 其余武将与 NPC Spine 贴图重绘（`zhangFei`、`maChao`、`lvBu`、`dongZhuo`、`huaXiong`、`thief`、`dancer`、`mihuan`） | 补齐全部 16 套 Spine |
| **M7 外围系统** | T2.3 | 替换 `weapon`、`weaponBag`、`shop`、`props`、`rank`、`gameOverUI` 剩余图集与弹窗背景 | 背包、商店、结算全圣诞化 |
| **M7 外围系统** | T2.4 | 替换 `data/weapon.json`、`data/weaponTxt.json`（44 件圣诞装备文案）及全量回归 | 完整体验验收 |

---

## 四、主要风险与规避措施

1. **四兵种汉字被用作逻辑键的风险**：在 T1.3 先全局检索 `bundle.js` 中 `刀/弓/枪/骑` 的所有出现位置，若同时用于合成/配方匹配，则保持逻辑与展示同步替换，或仅替换渲染层文本，并用 `run.py` + 合成实测验证。
2. **图集回填错位 / 锯齿风险**：回填脚本严格遵循 `.atlas` 中 `frame` / `spriteSourceSize` / `rotated` 字段，且保留透明像素边界。
3. **测试脚本文案断言变更**：原版 Playwright 脚本（如 `run.py`、`lifecycle.py`）若依赖特定中文按钮/日志文案，在替换文案后需同步核对并保持验证脚本真实有效（不降低校验标准）。

---

## 五、UI 适配开发铁律（后续开发持续遵守）

1. **禁止跨比例硬拉伸弹窗底板**：横向弹窗框（如 `ui_4[1]`）只用于高宽比 ≤ 1.05 的横向/方形弹窗；竖长形底板（结算页、武器背包等）必须用均匀边框九宫格方式绘制，防止顶部装饰被拉尖或遮挡金币栏/标题。
2. **替换文案严格对齐原文字数上限**：原版 4 字按钮（如 `双倍金币`）替换后 ≤ 4 字（`双倍铃铛`）；原版 2 字武将名卡片替换后 ≤ 3 字（如 `圣诞翁`、`胡桃王`、`鲁道夫`），且注意 `PHRASE_MAP` 替换顺序，禁止短词二次误替换长词。
3. **每次改动必须目视检查对应实机界面**：改弹窗/文案后除跑通自动化脚本外，必须核验结算页、背包页与三视口截图。
