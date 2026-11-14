# APK 提取结果

来源：`com.mihuan.zyyad.mi_pjb.apk`

SHA256：`71fd4ee41ed91da427180e4925b0ef5da1061de82001b9e0cce17db365c9e3b8`

## 提取方法与范围

运行 `python apk-analysis/extract.py`。脚本读取ZIP内DCC2资源，解析24字节对象头，以头内8字节key循环XOR还原payload，然后遍历Git风格树对象。没有运行APK、修改APK或访问游戏服务器。

已导出314个文件，共15,152,079字节到 `decoded/`；路径、对象ID和大小见 `filemap.txt`。提取产物保留原始字节，浏览器适配在另一目录进行。

- PNG 93个；MP3 70个；WAV 1个。
- JS 15个，包括692,655字节的业务脚本 `decoded/js/bundle.js`。
- LH预制体54个、LS场景14个、atlas图集29个、SK动画5个。
- JSON 25个、文本7个、BAK 1个。
- 54条段位配置、44条武器配置、134条武器文字配置。

JSON数据中文UTF-8正常，未包含Unicode替换字符。部分atlas是Spine文本格式，不是JSON，不能用JSON解析器验证。

## 本地实现方向

优先复用已提取的Laya引擎、业务脚本和场景，比按截图重写更能保留玩法。独立目录 `original-local/` 承载浏览器适配；原始提取目录不做业务修改。

业务脚本存在本地体力、金币与LocalStorage存档，同时存在平台与云同步接口；本地适配必须禁用广告、统计和云请求，避免对外部游戏服务产生影响。

## 限制

完整导出资源不等于已验证完整游戏。原版玩法一致性、所有关卡可玩性和奖励流程还需要浏览器测试。APK重签名和Android运行不属于本地网页实现的验收范围。
