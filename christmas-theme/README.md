# 《平安夜护礼》圣诞主题覆写目录

本目录存放圣诞换皮版的增量覆写资产，内部相对路径与 `apk-analysis/decoded/` 保持一一对应。

- `apk-analysis/decoded/` 全程只读不动。
- 运行 `python original-logic-probe/build.py` 会自动扫描本目录（排除 `tools/`、`work/`、`README.md`），生成 `original-logic-probe/christmas-manifest.js` 与 `christmas-manifest.json`。
- 运行时由 `original-logic-probe/christmas-overlay.js` 拦截 `Laya.URL.formatURL`：命中清单的资源自动重定向到本目录，未替换的资源自动回落到原版 `decoded/`。
- 在页面 URL 后加 `?theme=original` 可随时临时切回原版画面进行对照。
