# 《平安夜护礼》美术资产清单（ArtPrompt）

> 本清单记录通过 SeaGames CLI 生成、经视觉与程序验收并集成至 `christmas-theme/` 的正式美术资产，**持续维护每次出图的提示词、用途、模型参数与积分消耗**。中间拼版原图存放在 `art_output/`（已加入 `.gitignore`），正式运行期资产经裁切、尺寸预算适配与压缩后落盘于 `christmas-theme/`。

## SeaGames 积分消耗汇总（持续更新）

| 编号 | 日期 | 模型 | 尺寸 / 质量 | 消耗积分 | 资产用途 | 状态 |
|---|---|---|---|---:|---|---|
| `ART-001` | 2026-12-24 | `microsoft_gpt_image_2_5` | 1024×1024 / medium | 21 credits | 4×4 圣诞武器与道具 16 图标拼版 | 已采用 |
| `ART-002` | 2026-12-24 | `microsoft_gpt_image_2_5` | 1024×1024 / medium | 21 credits | 2×2 圣诞 UI 横幅/弹窗框/星章/礼盒宝箱 | 已采用 |
| `ART-003` | 2026-12-24 | `microsoft_gpt_image_2_5` | 1024×1024 / medium | 21 credits | 2×2 圣诞老人/礼盒主营/捣蛋雪怪/圣诞树 | 已采用 |
| `ART-005` | 2026-12-25 | `volces_seedream_5_pro` | 1024×1024 | 14 credits | 2×2 棋盘 4 兵种 Q 版圣诞小人（姜饼/雪精灵/胡桃夹子/驯鹿） | 已采用 |
| **合计** | — | — | **共 4 张 1024×1024 拼版图** | **77 credits** | 覆盖全部武器/弹窗/UI/角色/棋盘小兵/主营/敌人 | — |

> 注：失败并自动退回积分的请求不计入总消耗，也不作为正式资产登记。

---

## ART-001 · 圣诞武器与道具 4×4 拼版图标组
- **资产**：`ART-001` · 圣诞武器与道具 16 图标拼版（2D 透明 PNG）
- **用途**：切分缩放后回填 `weapon/AutoAtlas.png`（55 个武器帧）、`props/AutoAtlas.png`（宝箱/道具）、`mainUI/AutoAtlas.png`（热可可体力图标）、`battleUI/AutoAtlas.png`（雪地铲）
- **模型**：`microsoft_gpt_image_2_5`（SG Image 2.5）
- **参数**：`--size 1024x1024 --quality medium --background transparent --no-attach`（21 credits）；最终输出按各图集帧原尺寸（48–160px）等比缩放回填
- **参考素材**：无（纯文生图，锚定第 1 期温暖 Q 版手绘圣诞风格）
- **提示词**：`A clean 4x4 grid sprite sheet of 16 distinct cozy Christmas 2D game weapon and item icons on a completely transparent background, evenly spaced with generous padding between each icon, NO grid lines, NO borders, NO text, NO letters. Style: warm hand-drawn Q-version 2D storybook game art with thick warm dark-brown outlines, festive red, pine-green, ice-blue, and warm gold palette. Row 1: candy-cane sword, holly-decorated wooden bow, golden sleigh-bell halberd, frost-crystal spear. Row 2: gingerbread battle axe, starry ice wand, red ribbon gift bomb, steaming hot cocoa mug. Row 3: reindeer antler shield, golden jingle bell charm, snow-globe orb, candy-cane crossbow. Row 4: festive snow shovel, Santa red gift sack, holly wreath crown, glowing North Star amulet. Every icon centered in its cell, crisp silhouettes, game-ready.`
- **文件**：
  - `christmas-theme/resources/img/weapon/AutoAtlas.png`
  - `christmas-theme/resources/img/props/AutoAtlas.png`
  - `christmas-theme/resources/img/mainUI/AutoAtlas.png`
  - `christmas-theme/resources/img/battleUI/AutoAtlas.png`
- **环境**：`dev`
- **更新与验收**：2026-12-24 · v1 · 已通过透明通道、4×4 切分完整性、`atlas_tool.py` 精确坐标回填与游戏运行时加载验收

---

## ART-002 · 圣诞 UI 横幅、弹窗框、星章与礼物宝箱 2×2 拼版
- **资产**：`ART-002` · 圣诞外围 UI 装饰 4 组件拼版（2D 透明 PNG）
- **用途**：切分适配外围 11 张弹窗底图（体力、设置、认输、商店、背包、结算）以及 `gameOverUI/AutoAtlas.png`（横幅与金星徽章）、`props/AutoAtlas.png`（礼盒宝箱）
- **模型**：`microsoft_gpt_image_2_5`（SG Image 2.5）
- **参数**：`--size 1024x1024 --quality medium --background transparent --no-attach`（21 credits）；弹窗严格按原图尺寸输出并经 PNG 优化压缩
- **参考素材**：无（与 `ART-001` 同批次统一画风）
- **提示词**：`A clean 2x2 grid sprite sheet of 4 cozy Christmas 2D mobile game UI elements on a completely transparent background, evenly spaced with wide transparent margins, NO grid lines, NO text, NO letters. Style: warm hand-drawn Q-version 2D storybook game UI art with thick warm outlines, festive red, pine-green, warm gold, and snowy white. Top-left: festive red and gold ribbon victory banner with snow caps and holly leaves. Top-right: cozy warm-wood rectangular dialog panel frame topped with soft snow drifts, pine needles, and golden corner ornaments, clean lighter interior. Bottom-left: shiny golden Christmas star trophy medal with red ribbon bow. Bottom-right: chunky red and gold wrapped Christmas treasure gift chest overflowing with golden sparkles.`
- **文件**：
  - `christmas-theme/resources/img/gameOverUI/AutoAtlas.png`
  - `christmas-theme/resources/img/gameOverUI/{bg2,bg3}.png`
  - `christmas-theme/resources/img/mainUI/{stamina/bg,setting/settingWnd,setting/avatarSettingWnd}.png`
  - `christmas-theme/resources/img/battleUI/giveUpDialog/bg.png`
  - `christmas-theme/resources/img/shop/dialogBg.png`
  - `christmas-theme/resources/img/weaponBag/{bg1,bg2,newWeaponBg,recycleBg}.png`
- **环境**：`dev`
- **更新与验收**：2026-12-24 · v1 · 已通过透明通道、弹窗尺寸一致性及三视口（640×1386 / 1432×909 / 390×844）布局验收

---

## ART-003 · 圣诞角色与装饰 2×2 拼版
- **资产**：`ART-003` · 圣诞老人骑士、礼盒吉祥物、雪怪 Boss 与圣诞树 4 元素拼版（2D 透明 PNG）
- **用途**：替换加载页奔跑角色帧 `resources/loading/zhao0..2.png`（166×144）及后续精细角色迭代参考
- **模型**：`microsoft_gpt_image_2_5`（SG Image 2.5）
- **参数**：`--size 1024x1024 --quality medium --background transparent --no-attach`（21 credits）；裁切适配为 `166×144` 透明 PNG
- **参考素材**：无（与 `ART-001` / `ART-002` 同批次统一画风）
- **提示词**：`A clean 2x2 grid sprite sheet of 4 cute cozy Christmas 2D tower-defense characters and props on a completely transparent background, evenly spaced with generous transparent margins, NO grid lines, NO text, NO letters. Style: warm hand-drawn Q-version chibi 2D game art with bold dark-brown outlines, vibrant Christmas red, pine-green, snow-white, and warm gold. Top-left: cute chibi Santa Claus knight holding a candy-cane lance, front-three-quarter view. Top-right: adorable round red-and-gold Christmas gift box mascot with a glowing star ribbon on top. Bottom-left: mischievous fluffy blue-white Yeti snow monster boss wearing a tiny crooked elf hat. Bottom-right: cute miniature snow-covered Christmas pine tree decorated with red ornaments and a golden top star.`
- **文件**：
  - `christmas-theme/resources/loading/zhao0.png`
  - `christmas-theme/resources/loading/zhao1.png`
  - `christmas-theme/resources/loading/zhao2.png`
- **环境**：`dev`
- **更新与验收**：2026-12-24 · v1 · 已通过透明通道、加载页尺寸匹配验收

---

## ART-004 · 16 套 Spine 角色与物件贴图圣诞化重塑（程序化 UV 保持处理）
- **资产**：`ART-004` · 全量 16 套 Spine `skeleton.png` 贴图圣诞色域重塑
- **用途**：在不破坏原 `skeleton.atlas` 骨骼 UV 框的前提下，使全部 16 套骨骼动画贴合圣诞雪夜红/金/冰蓝/松绿配色
- **模型**：非生成处理（Python / Pillow `christmas-theme/tools/build_phase2_assets.py`）
- **参数**：严格保持每套原 `skeleton.png` 像素尺寸（`256×64`–`1024×256`）与透明通道，`compress_level=9` 优化
- **参考素材**：`apk-analysis/decoded/resources/anim/*/skeleton.png`（只读源）
- **提示词**：不适用（程序化像素色域映射，保留深色墨线轮廓与 Alpha 通道）
- **文件**：`christmas-theme/resources/anim/*/skeleton.png`（全部 16 套）
- **环境**：本地脚本
- **更新与验收**：2026-12-24 · v1 · 已通过 `run.py` / `viewport.py` / `gm-test.py` 实机渲染验证，0 报错、骨骼零错位；2026-12-25 · v2 · 其中 `aDou`（主营）与 `thief`（路径敌人）已进一步替换为 `ART-003` 发光红金礼盒与捣蛋雪怪实体贴图（清除旧黑字与零散笔画）

---

## ART-005 · 棋盘 4 兵种 Q 版圣诞小人 2×2 拼版
- **资产**：`ART-005` · 姜饼糖兵（刀）、雪球精灵弓手（弓）、铃铛胡桃夹子（枪）、红鼻驯鹿骑手（骑）2×2 拼版（2D PNG）
- **用途**：经四边泛洪真透明抠图与杂点清理后，生成全部 **121 帧**站立待机呼吸与攻击挥击序列帧，回填至 `gameObject/AutoAtlas.png`（`soldier_0..3.png` 与 `soldier/anim/soldier_0..3/skeleton-{zhan,attack}_*.png`），彻底替换棋盘与卡槽中的原版毛笔字小兵
- **模型**：`volces_seedream_5_pro`（Seedream 5.0 Pro；因当日 `microsoft_gpt_image_2_5` 上游网关临时 403，经用户确认切换）
- **参数**：`--size 1024x1024 --no-attach`（消耗 **14 credits**）；最终输出按 `gameObject/AutoAtlas.atlas` 原帧尺寸（80×80 / 120×129 / 74×95 / 41×68 / 263×294）缩放回填并经 `FASTOCTREE` 量化压缩
- **参考素材**：无（纯文生图，与 `ART-001`–`ART-003` 保持温暖 Q 版手绘粗描边画风统一）
- **提示词**：`A clean 2x2 grid sprite sheet of 4 cute Q-version chibi Christmas tower-defense soldiers on a completely solid pure white background (#FFFFFF), evenly spaced with wide white margins between each character, NO grid lines, NO borders, NO text, NO letters, NO ground shadows. Style: warm hand-drawn 2D storybook chibi game art with thick dark-brown outlines, vibrant festive red, pine-green, ice-blue, and warm gold. Top-left: cute chibi gingerbread knight holding a red-white candy cane sword. Top-right: cute chibi snow elf archer in a green-red Santa hat aiming a snowy holly bow. Bottom-left: cute chibi wooden Nutcracker lancer holding a golden sleigh-bell spear. Bottom-right: cute chibi reindeer cavalry rider mounted on a tiny smiling red-nosed reindeer charging forward.`
- **文件**：
  - `christmas-theme/resources/img/gameObject/AutoAtlas.png`（121 帧序列帧 + 静态预览）
- **环境**：`dev`
- **更新与验收**：2026-12-25 · v1 · 已通过纯白底真透明抠图、121 帧图集回填、`run.py` 实机战斗与截图目视验收
