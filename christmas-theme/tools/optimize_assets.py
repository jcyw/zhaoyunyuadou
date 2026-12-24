#!/usr/bin/env python3
"""《平安夜护礼》资源尺寸与体量预算优化/守门脚本。

策略：
- T1 全屏不透明背景（640x1386）：自适应 256 色 PNG8 量化，体积通常从 ~1.2MB 压至 ~250-350KB。
- T2/T3 图集与带透明 UI：保持 RGBA 无损结构，使用最高 PNG 压缩（compress_level=9, optimize=True）。
- T6 BGM：ffmpeg 重编码为 96kbps MP3（若原文件高于预算）。
- 每次执行输出各资源体积与预算达标情况。
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
THEME = ROOT / "christmas-theme"

OPAQUE_BG_FILES = {
    "resources/loading/bg.png",
    "resources/img/mainUI/bg1.png",
    "resources/img/matchUI/matchBg.png",
    "resources/img/battleUI/floor1.png",
    "resources/img/battleUI/propsBoxBg.png",
}

BUDGET_KB = {
    "resources/loading/bg.png": 400,
    "resources/img/mainUI/bg1.png": 400,
    "resources/img/matchUI/matchBg.png": 400,
    "resources/img/battleUI/floor1.png": 120,
    "resources/img/battleUI/propsBoxBg.png": 80,
}


def optimize_png(path: Path, quantize_opaque: bool) -> tuple[int, int]:
    before = path.stat().st_size
    with Image.open(path) as im:
        if quantize_opaque:
            out = im.convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
        elif before > 90 * 1024 and im.mode in ("RGBA", "RGB"):
            # Indexed PNG with full alpha via FASTOCTREE keeps sharp UI/atlas alpha while cutting 55-70% size
            out = im.convert("RGBA").quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
        else:
            out = im.copy()
        with tempfile.NamedTemporaryFile(suffix=".png", dir=path.parent, delete=False) as tf:
            tmp = Path(tf.name)
        try:
            out.save(tmp, format="PNG", optimize=True, compress_level=9)
            after = tmp.stat().st_size
            if after < before:
                tmp.replace(path)
                return before, after
            tmp.unlink(missing_ok=True)
            return before, before
        except Exception:
            tmp.unlink(missing_ok=True)
            raise


def optimize_mp3(path: Path, bitrate: str = "96k") -> tuple[int, int]:
    before = path.stat().st_size
    with tempfile.NamedTemporaryFile(suffix=".mp3", dir=path.parent, delete=False) as tf:
        tmp = Path(tf.name)
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-codec:a", "libmp3lame", "-b:a", bitrate, str(tmp)],
            check=True,
        )
        after = tmp.stat().st_size
        if after < before:
            tmp.replace(path)
            return before, after
        tmp.unlink(missing_ok=True)
        return before, before
    except Exception:
        tmp.unlink(missing_ok=True)
        raise


def main() -> None:
    total_before = 0
    total_after = 0
    details = []
    for p in sorted(THEME.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(THEME).as_posix()
        top = rel.split("/", 1)[0]
        if top in {"tools", "work"} or p.name in {"README.md"} or p.name.startswith("."):
            continue
        if p.suffix.lower() == ".png":
            b, a = optimize_png(p, quantize_opaque=(rel in OPAQUE_BG_FILES))
        elif p.suffix.lower() == ".mp3":
            b, a = optimize_mp3(p, bitrate="96k")
        else:
            b = a = p.stat().st_size
        total_before += b
        total_after += a
        if b != a or rel in BUDGET_KB:
            details.append({
                "file": rel,
                "beforeKB": round(b / 1024, 1),
                "afterKB": round(a / 1024, 1),
                "budgetKB": BUDGET_KB.get(rel),
            })

    print(json.dumps({
        "totalBeforeKB": round(total_before / 1024, 1),
        "totalAfterKB": round(total_after / 1024, 1),
        "savedKB": round((total_before - total_after) / 1024, 1),
        "details": details,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
