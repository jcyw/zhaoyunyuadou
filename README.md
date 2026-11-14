# 赵云与阿斗：本地迁移工程

项目已整理，仅保留原 APK、逆向分析材料、经验文档和最新版工程。

- `com.mihuan.zyyad.mi_pjb.apk`：保留的原 APK。
- [apk-analysis](apk-analysis/)：提取资源、原代码、分析产物与提取工具；最新版仍依赖其中 decoded 的引擎和资源，勿删除。
- [original-logic-probe](original-logic-probe/README.md)：当前最新版，包含本地适配、构建脚本、渲染库和浏览器验证证据。
- [docs](docs/)：逆向证据、方法总结、历史问题和清理记录。文档中提及的旧原型/旧探针路径属于历史记录，其代码已清理。
- [通用迁移指南](docs/apk-local-migration-playbook.md)：以后分析其他 APK 的执行顺序和避坑经验。

## 启动

Windows 下直接双击 [重启游戏.vbs](重启游戏.vbs)：它会结束占用 4178 的旧服务、在后台静默启动静态服务、等服务就绪后自动打开浏览器，**全程不出现任何窗口**。服务的访问日志写在项目根的 `.server.log`，进程号记录在 `.server.pid`（这两个文件是运行期产物，可以随时删）。

停止服务：在该目录打开命令行执行 `重启游戏.bat stop`（这个模式会显示一个窗口并打印结果）。

也可以手动启动（如果 4178 已运行，不要重复启动）：

```sh
python -m http.server 4178 --bind 127.0.0.1
```

访问 http://127.0.0.1:4178/original-logic-probe/ 。旧页面可按 Ctrl+F5 更新资源。浏览器存档保存在该站点的 localStorage，本次清理没有操作浏览器存档。

## 构建和验证

```sh
python original-logic-probe/build.py
python original-logic-probe/run.py
```

完整生命周期、广告奖励和窗口回归命令见最新版 README。不要把整个项目移动后仅复制最新版目录：它仍需要相邻的 `apk-analysis/decoded/`。

清理详情见 [cleanup-record.json](docs/cleanup-record.json)。WebGL 后端已从旧工程移入最新版 libs 并验证哈希一致；不再依赖已删除的 web-port。
