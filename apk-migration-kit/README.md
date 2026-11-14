# APK 逆向分析与本地迁移复用资料包

整个文件夹可以复制到其他工程。这里的“逆向”指已获授权 APK 的静态分析、资源提取、客户端逻辑理解和隔离本地迁移，不指绕过付费、广告、账号、反作弊或服务端安全控制。用稳定 key 查找文件，用 path 定位内容。

## 开始阅读

1. [交接说明](HANDOFF.md)：含用户指定的完整交接文字，可直接复制给 AI。
2. [迁移指南](docs/apk-local-migration-playbook.md)：通用方法和可复用任务模板。
3. [问题记录](docs/rebuild-problems-and-recovery.md)：本案例纠偏经验。
4. [工程说明](original-logic-probe/README.md)：实现与验证案例。

## KV 索引

机器入口为 [catalog.json](catalog.json)。entries 的 key 保持稳定；path 均相对本目录，purpose 表示用途，kind 区分方法、案例、示例和历史。

- `handoff` → [HANDOFF.md](HANDOFF.md)：复制给新项目或 AI 的交接说明。
- `method.playbook` → [docs/apk-local-migration-playbook.md](docs/apk-local-migration-playbook.md)：通用迁移流程、路线选择、避坑、验收与任务模板。
- `case.recovery` → [docs/rebuild-problems-and-recovery.md](docs/rebuild-problems-and-recovery.md)：本案例失败原因、路线纠正和证据边界。
- `case.readme` → [original-logic-probe/README.md](original-logic-probe/README.md)：本案例构建、运行与验证说明；运行需完整原项目。
- `example.patch` → [original-logic-probe/build.py](original-logic-probe/build.py)：唯一匹配补丁与哈希记录示例。
- `example.startup` → [original-logic-probe/run.py](original-logic-probe/run.py)：浏览器启动、征兵与部署验证示例。
- `example.lifecycle` → [original-logic-probe/lifecycle.py](original-logic-probe/lifecycle.py)：自然结算、领奖、刷新与重开验证示例。
- `example.ads` → [original-logic-probe/ad-reward.py](original-logic-probe/ad-reward.py)：广告回调与双倍奖励验证示例。
- `example.viewport` → [original-logic-probe/viewport.py](original-logic-probe/viewport.py)：横竖屏、窗口缩放与输入验证示例。
- `case.patch-record` → [original-logic-probe/patches.json](original-logic-probe/patches.json)：本案例精确补丁及输入输出哈希记录。
- `case.history` → [docs/plans/2026-11-12-apk-rebuild-progress.md](docs/plans/2026-11-12-apk-rebuild-progress.md)：原型到原逻辑迁移的历史进度。

## 安全与使用边界

默认先只读分析：识别引擎、启动链、资源、平台依赖和服务端边界，再核实具体授权范围，决定是否能在隔离环境中修改副本。不得修改或分发原 APK，不得伪造真实广告观看、支付、登录、云存档或排行榜成功结果。测试替代接口必须标注为本地测试模式，并保留原有库存、次数和上限语义；本案例的广告处理仅是案例，不是新项目的默认方案。

## 使用边界

这是文档与脚本参考包，不是可运行游戏，也不包含原 APK、原引擎、原资源及生成业务脚本。脚本内部路径、函数、平台适配、坐标和断言都需要在新项目重新取证后调整。当前游戏的可运行交付请复制完整原项目。

为保留主指南的相对链接，目录沿用 docs 与 original-logic-probe 名称。docs 额外保留本案例的逆向证据和历史材料；它们仅作背景，不是新 APK 的事实。历史资料中指向未收录资源或旧原型的路径不保证可用，读取不到时不可当作已验证证据。
