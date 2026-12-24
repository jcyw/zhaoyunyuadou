#!/usr/bin/env python3
"""生成《平安夜护礼》圣诞版静态文案覆写文件（data/rank.json、scene/*.ls、dialog/*.lh）。"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DECODED = ROOT / "apk-analysis" / "decoded"
THEME = ROOT / "christmas-theme"

RANK_MAP = {
    "军士": "雪童",
    "校尉": "精灵",
    "少将": "姜饼兵",
    "中将": "糖果匠",
    "上将": "驯鹿卫",
    "大将": "铃铛使",
    "元帅": "星光骑",
    "诸侯": "雪橇长",
    "霸主": "极光官",
    "君主": "圣诞王",
    "皇帝": "极地尊",
}

MAP_NAME_MAP = {
    "巨鹿": "雪夜村",
    "虎牢关": "糖果镇",
    "云梦泽": "极光谷",
    "赤壁": "北极星钟楼",
}

SCENE_TEXT_MAP = {
    "开始游戏": "守护平安夜",
    "武器背包": "礼物背包",
    "武器装备": "圣诞装备",
    "我的武将": "圣诞英雄",
    "征兵": "召唤",
    "双倍金币": "双倍铃铛币",
    "获取体力": "补充热可可",
    "体力充沛": "热可可满杯",
    "死战不休": "继续守护",
    "耻辱下播": "放弃本局",
    "战利品：": "礼盒奖励：",
    "对手战利品：": "捣蛋鬼战利品：",
    "招募到武将的概率:": "召唤英雄的概率:",
    "招募到士兵的概率：": "召唤伙伴的概率：",
    "已合成武将": "已合成英雄",
    "俸禄": "每日礼盒",
    "昨日级别：": "昨日头衔：",
    "点击赵云与阿斗": "点击平安夜护礼",
    "神秘商人": "圣诞集市",
    "青龙偃月刀": "极光拐杖糖",
    "军士.五": "雪童.五",
    "大将·壹": "铃铛使·壹",
    "军士\n": "雪童\n",
    "枪 (Lv.1)": "铃 (Lv.1)",
}


def replace_json_texts(obj):
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k == "text" and isinstance(v, str) and v in SCENE_TEXT_MAP:
                out[k] = SCENE_TEXT_MAP[v]
            else:
                out[k] = replace_json_texts(v)
        return out
    if isinstance(obj, list):
        return [replace_json_texts(x) for x in obj]
    return obj


def main() -> None:
    # 1. rank.json
    rank_src = json.loads((DECODED / "data" / "rank.json").read_text(encoding="utf8"))
    for row in rank_src:
        if "rank" in row and isinstance(row["rank"], str):
            for old, new in RANK_MAP.items():
                if row["rank"].startswith(old):
                    row["rank"] = new + row["rank"][len(old):]
                    break
        if "map" in row and row["map"] in MAP_NAME_MAP:
            row["map"] = MAP_NAME_MAP[row["map"]]
    rank_dst = THEME / "data" / "rank.json"
    rank_dst.parent.mkdir(parents=True, exist_ok=True)
    rank_dst.write_text(json.dumps(rank_src, ensure_ascii=False, indent=2), encoding="utf8")

    # 2. scene/*.ls & dialog/*.lh (only write files that actually changed)
    changed_ui = []
    for folder in ["scene", "dialog"]:
        for src_file in sorted((DECODED / folder).glob("*")):
            if src_file.suffix not in {".ls", ".lh"}:
                continue
            raw = src_file.read_text(encoding="utf8")
            data = json.loads(raw)
            updated = replace_json_texts(data)
            if updated != data:
                dst = THEME / folder / src_file.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_text(json.dumps(updated, ensure_ascii=False), encoding="utf8")
                changed_ui.append(f"{folder}/{src_file.name}")

    print(json.dumps({"rankEntries": len(rank_src), "changedUIFiles": changed_ui}, ensure_ascii=False))


if __name__ == "__main__":
    main()
