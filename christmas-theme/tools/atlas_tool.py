#!/usr/bin/env python3
"""LayaAir AutoAtlas 拆图、精确坐标回填与资产清点工具。

用法：
  python christmas-theme/tools/atlas_tool.py inventory
  python christmas-theme/tools/atlas_tool.py unpack resources/img/battleUI/AutoAtlas.atlas
  python christmas-theme/tools/atlas_tool.py pack resources/img/battleUI/AutoAtlas.atlas
  python christmas-theme/tools/atlas_tool.py verify-roundtrip
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
DECODED = ROOT / "apk-analysis" / "decoded"
THEME = ROOT / "christmas-theme"
WORK = THEME / "work"
TOOLS = THEME / "tools"


def load_atlas(atlas_rel: str) -> tuple[Path, dict, list[Path]]:
    atlas_path = DECODED / atlas_rel
    if not atlas_path.exists():
        raise FileNotFoundError(f"Atlas not found: {atlas_path}")
    data = json.loads(atlas_path.read_text(encoding="utf8"))
    images = [atlas_path.parent / name.strip() for name in data["meta"]["image"].split(",")]
    return atlas_path, data, images


def cmd_inventory(_args: argparse.Namespace) -> None:
    single_images = []
    atlases = []

    atlas_pngs: set[Path] = set()
    for atlas_path in sorted((DECODED / "resources" / "img").rglob("*.atlas")):
        rel = atlas_path.relative_to(DECODED).as_posix()
        data = json.loads(atlas_path.read_text(encoding="utf8"))
        img_names = [n.strip() for n in data["meta"]["image"].split(",")]
        for n in img_names:
            atlas_pngs.add((atlas_path.parent / n).resolve())
        frames_summary = []
        for fname, finfo in data.get("frames", {}).items():
            fr = finfo["frame"]
            ss = finfo.get("sourceSize", {"w": fr["w"], "h": fr["h"]})
            sss = finfo.get("spriteSourceSize", {"x": 0, "y": 0})
            frames_summary.append({
                "name": fname,
                "idx": fr.get("idx", 0),
                "frame": {"x": fr["x"], "y": fr["y"], "w": fr["w"], "h": fr["h"]},
                "sourceSize": ss,
                "spriteSourceSize": sss,
                "hasSizeGrid": "sizeGrid" in finfo,
            })
        atlases.append({
            "atlas": rel,
            "images": [(atlas_path.parent / n).relative_to(DECODED).as_posix() for n in img_names],
            "frameCount": len(frames_summary),
            "frames": frames_summary,
        })

    for folder in ["loading", "icon", "img"]:
        base = DECODED / "resources" / folder
        if not base.exists():
            continue
        for png in sorted(base.rglob("*.png")):
            if png.resolve() in atlas_pngs:
                continue
            with Image.open(png) as im:
                w, h = im.size
                mode = im.mode
            single_images.append({
                "path": png.relative_to(DECODED).as_posix(),
                "width": w,
                "height": h,
                "mode": mode,
            })

    music = [
        {
            "path": p.relative_to(DECODED).as_posix(),
            "bytes": p.stat().st_size,
        }
        for p in sorted((DECODED / "resources" / "music").glob("*"))
        if p.is_file()
    ]

    inventory = {
        "singleImageCount": len(single_images),
        "atlasCount": len(atlases),
        "totalAtlasFrames": sum(a["frameCount"] for a in atlases),
        "musicCount": len(music),
        "singleImages": single_images,
        "atlases": atlases,
        "music": music,
    }
    out_path = TOOLS / "asset-inventory.json"
    out_path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf8")
    print(json.dumps({
        "output": out_path.relative_to(ROOT).as_posix(),
        "singleImageCount": inventory["singleImageCount"],
        "atlasCount": inventory["atlasCount"],
        "totalAtlasFrames": inventory["totalAtlasFrames"],
        "musicCount": inventory["musicCount"],
    }, ensure_ascii=False))


def unpack_atlas(atlas_rel: str, dest_dir: Path | None = None) -> Path:
    atlas_path, data, image_paths = load_atlas(atlas_rel)
    sheets = [Image.open(p).convert("RGBA") for p in image_paths]
    group_key = atlas_path.parent.relative_to(DECODED / "resources" / "img").as_posix()
    out_dir = dest_dir or (WORK / "unpacked" / group_key)
    out_dir.mkdir(parents=True, exist_ok=True)

    for fname, finfo in data.get("frames", {}).items():
        fr = finfo["frame"]
        idx = fr.get("idx", 0)
        x, y, w, h = fr["x"], fr["y"], fr["w"], fr["h"]
        ss = finfo.get("sourceSize", {"w": w, "h": h})
        sss = finfo.get("spriteSourceSize", {"x": 0, "y": 0})
        crop = sheets[idx].crop((x, y, x + w, y + h))
        canvas = Image.new("RGBA", (ss["w"], ss["h"]), (0, 0, 0, 0))
        canvas.paste(crop, (sss.get("x", 0), sss.get("y", 0)))
        target = out_dir / fname
        target.parent.mkdir(parents=True, exist_ok=True)
        canvas.save(target, format="PNG")
    return out_dir


def pack_atlas(
    atlas_rel: str,
    replacements_dir: Path | None = None,
    output_base: Path | None = None,
    quiet: bool = False,
) -> list[Path]:
    atlas_path, data, image_paths = load_atlas(atlas_rel)
    sheets = [Image.open(p).convert("RGBA") for p in image_paths]
    group_key = atlas_path.parent.relative_to(DECODED / "resources" / "img").as_posix()
    rep_dir = replacements_dir or (WORK / "replacements" / group_key)
    out_root = output_base or THEME

    replaced = 0
    for fname, finfo in data.get("frames", {}).items():
        rep_file = rep_dir / fname
        if not rep_file.exists():
            continue
        fr = finfo["frame"]
        idx = fr.get("idx", 0)
        x, y, w, h = fr["x"], fr["y"], fr["w"], fr["h"]
        ss = finfo.get("sourceSize", {"w": w, "h": h})
        sss = finfo.get("spriteSourceSize", {"x": 0, "y": 0})

        with Image.open(rep_file) as im:
            src = im.convert("RGBA")
            if src.size == (w, h):
                patch = src
            else:
                if src.size != (ss["w"], ss["h"]):
                    src = src.resize((ss["w"], ss["h"]), Image.Resampling.LANCZOS)
                sx, sy = sss.get("x", 0), sss.get("y", 0)
                patch = src.crop((sx, sy, sx + w, sy + h))

        # Clear target region before pasting so alpha does not bleed from old pixels.
        sheets[idx].paste((0, 0, 0, 0), (x, y, x + w, y + h))
        sheets[idx].paste(patch, (x, y))
        replaced += 1

    written = []
    for src_img_path, sheet in zip(image_paths, sheets):
        rel_img = src_img_path.relative_to(DECODED)
        dst = out_root / rel_img
        dst.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(dst)
        written.append(dst)
    if not quiet:
        print(json.dumps({
            "atlas": atlas_rel,
            "replacedFrames": replaced,
            "written": [p.relative_to(out_root).as_posix() for p in written],
        }, ensure_ascii=False))
    return written


def cmd_unpack(args: argparse.Namespace) -> None:
    out_dir = unpack_atlas(args.atlas)
    print(json.dumps({"atlas": args.atlas, "unpackedTo": out_dir.relative_to(ROOT).as_posix()}, ensure_ascii=False))


def cmd_pack(args: argparse.Namespace) -> None:
    pack_atlas(args.atlas)


def cmd_verify_roundtrip(_args: argparse.Namespace) -> None:
    import tempfile

    atlases = sorted((DECODED / "resources" / "img").rglob("*.atlas"))
    checked = 0
    for atlas_path in atlases:
        rel = atlas_path.relative_to(DECODED).as_posix()
        _, data, image_paths = load_atlas(rel)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            unpacked = unpack_atlas(rel, dest_dir=tmp_path / "unpacked")
            out_sheets = pack_atlas(rel, replacements_dir=unpacked, output_base=tmp_path / "out", quiet=True)
            for orig_p, new_p in zip(image_paths, out_sheets):
                orig_im = Image.open(orig_p).convert("RGBA")
                new_im = Image.open(new_p).convert("RGBA")
                if orig_im.size != new_im.size:
                    raise AssertionError(f"Size mismatch for {rel}: {orig_im.size} != {new_im.size}")
                # Verify every frame region is pixel-identical.
                for fname, finfo in data.get("frames", {}).items():
                    fr = finfo["frame"]
                    if fr.get("idx", 0) != image_paths.index(orig_p):
                        continue
                    box = (fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"])
                    if orig_im.crop(box).tobytes() != new_im.crop(box).tobytes():
                        raise AssertionError(f"Pixel mismatch in {rel} frame {fname}")
        checked += 1
    print(json.dumps({"roundtripVerifiedAtlases": checked}, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="LayaAir AutoAtlas unpack/pack tool")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("inventory", help="Generate asset inventory JSON")
    p_u = sub.add_parser("unpack", help="Unpack an AutoAtlas into work/unpacked/")
    p_u.add_argument("atlas", help="Relative path under apk-analysis/decoded/")
    p_p = sub.add_parser("pack", help="Pack replacements from work/replacements/ into christmas-theme/")
    p_p.add_argument("atlas", help="Relative path under apk-analysis/decoded/")
    sub.add_parser("verify-roundtrip", help="Verify lossless unpack->pack roundtrip across all 13 atlases")

    args = parser.parse_args()
    if args.cmd == "inventory":
        cmd_inventory(args)
    elif args.cmd == "unpack":
        cmd_unpack(args)
    elif args.cmd == "pack":
        cmd_pack(args)
    elif args.cmd == "verify-roundtrip":
        cmd_verify_roundtrip(args)


if __name__ == "__main__":
    main()
