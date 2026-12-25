#!/usr/bin/env python3
"""《平安夜护礼》第 3 期：战斗核心主体全面圣诞化
1. 切分并真透明抠图 art_output/sheet_soldiers_4.png -> 替换 gameObject/AutoAtlas 中 4 兵种全部站立/攻击序列帧与静态帧。
2. 按 aDou/skeleton.atlas 精确 UV 槽位将主营“斗”替换为发光红金圣诞大礼盒（清除旧帽）。
3. 按 thief/skeleton.atlas 精确 UV 槽位将路径敌人“贼”替换为呆萌捣蛋雪怪（清除零散笔画）。
4. 替换 battleUI/AutoAtlas 中左下角“营”字牌库按钮为圣诞礼盒屋图标。
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = Path(__file__).resolve().parents[2]
DECODED = ROOT / "apk-analysis" / "decoded"
THEME = ROOT / "christmas-theme"
ART_OUT = ROOT / "art_output"
WORK_REP = THEME / "work" / "replacements"

FONT_TITLE = Path(r"C:\Windows\Fonts\STHUPO.TTF")
FONT_BOLD = Path(r"C:\Windows\Fonts\msyhbd.ttc")

# Exact 20-char mapping for Ut.instance().Jc.Mp (generalParts_0..19)
WESTERN_HERO_PARTS = [
    "克", "劳",  # 0-1: 克劳 (赵云)
    "奥", "丁",  # 2-3: 奥丁 (张飞)
    "鲁", "道",  # 4-5: 鲁道 (马超)
    "艾", "莎",  # 6-7: 艾莎 (关羽)
    "德", "米",  # 8-9: 艾德/艾米 (关平/关兴)
    "杰", "克",  # 10-11: 杰克 (黄忠)
    "拉", "斯",  # 12-13: 奥拉/奥斯 (张苞/张翼)
    "瑞", "西",  # 14-15: 杰瑞/杰西 (黄盖/黄祖)
    "莉", "丝",  # 16-17: 莉丝 (甄宓)
    "诺", "尔",  # 18-19: 诺尔 (刘备)
]


def draw_hero_part_glyph(char: str, w: int, h: int, tier: int = 0) -> Image.Image:
    """绘制圣诞单字英雄部件（纯白高对比字形，游戏内自动叠加 #cd8831 暖金或高阶染色）。"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    fsize = max(18, int(min(w, h) * 0.68))
    font = ImageFont.truetype(str(FONT_TITLE if FONT_TITLE.exists() else FONT_BOLD), fsize)
    bbox = draw.textbbox((0, 0), char, font=font, stroke_width=3)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    while (tw > w - 6 or th > h - 6) and fsize > 14:
        fsize -= 2
        font = ImageFont.truetype(str(FONT_TITLE if FONT_TITLE.exists() else FONT_BOLD), fsize)
        bbox = draw.textbbox((0, 0), char, font=font, stroke_width=3)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (w - tw) // 2 - bbox[0]
    y = (h - th) // 2 - bbox[1]
    # Crisp dark outline + bright white body (multiplies cleanly with Laya's #cd8831 tint)
    fill = (255, 255, 255, 255) if tier == 0 else ((255, 244, 190, 255) if tier == 4 else (255, 224, 128, 255))
    stroke = (72, 42, 18, 255) if tier == 0 else (142, 32, 26, 255)
    draw.text((x, y), char, font=font, fill=stroke, stroke_width=3, stroke_fill=stroke)
    draw.text((x, y), char, font=font, fill=fill, stroke_width=0)
    if tier >= 4:
        # Small festive star sparkle at top corner for tier 4/5 hero parts
        draw.ellipse((w - 11, 3, w - 3, 11), fill=(255, 248, 200, 255))
    return im


def remove_outer_bg(cell: Image.Image) -> Image.Image:
    im = cell.convert("RGBA")
    w, h = im.size
    px = im.load()
    visited = bytearray(w * h)
    q = deque()

    def is_bg(r: int, g: int, b: int, a: int) -> bool:
        if a < 20:
            return True
        mx, mn = max(r, g, b), min(r, g, b)
        return (mx - mn) <= 22 and mn >= 182

    for x in range(w):
        for y in (0, h - 1):
            idx = y * w + x
            if not visited[idx] and is_bg(*px[x, y]):
                visited[idx] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            idx = y * w + x
            if not visited[idx] and is_bg(*px[x, y]):
                visited[idx] = 1
                q.append((x, y))

    while q:
        x, y = q.popleft()
        px[x, y] = (0, 0, 0, 0)
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                nidx = ny * w + nx
                if not visited[nidx] and is_bg(*px[nx, ny]):
                    visited[nidx] = 1
                    q.append((nx, ny))
    return im


def keep_main_subject(im: Image.Image) -> Image.Image:
    """剔除离主体较远的微小杂点（如脚边小草屑），保留主体人物。"""
    w, h = im.size
    px = im.load()
    visited = bytearray(w * h)
    comps: list[list[tuple[int, int]]] = []
    for y in range(h):
        for x in range(w):
            idx = y * w + x
            if not visited[idx] and px[x, y][3] > 20:
                comp = []
                q = deque([(x, y)])
                visited[idx] = 1
                while q:
                    cx, cy = q.popleft()
                    comp.append((cx, cy))
                    for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                        if 0 <= nx < w and 0 <= ny < h:
                            nidx = ny * w + nx
                            if not visited[nidx] and px[nx, ny][3] > 20:
                                visited[nidx] = 1
                                q.append((nx, ny))
                comps.append(comp)
    if len(comps) <= 1:
        return im
    max_len = max(len(c) for c in comps)
    # Remove tiny disconnected debris (< 4% of main component)
    for c in comps:
        if len(c) < max_len * 0.04:
            for cx, cy in c:
                px[cx, cy] = (0, 0, 0, 0)
    bbox = im.getbbox()
    return im.crop(bbox) if bbox else im


def slice_grid(sheet_path: Path, cols: int, rows: int) -> list[Image.Image]:
    im = Image.open(sheet_path).convert("RGBA")
    w, h = im.size
    cw, ch = w // cols, h // rows
    out = []
    for r in range(rows):
        for c in range(cols):
            cell = im.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
            cell = remove_outer_bg(cell)
            cell = keep_main_subject(cell)
            bbox = cell.getbbox()
            if bbox:
                cell = cell.crop(bbox)
            out.append(cell)
    return out


def render_animated_frame(
    sprite: Image.Image,
    target_w: int,
    target_h: int,
    mode: str,
    idx: int,
    total: int,
    max_visual_px: int | None = None,
) -> Image.Image:
    """将单个 Q 版角色渲染为带柔和待机呼吸或攻击前冲挥击的序列帧。"""
    t = idx / max(1, total)
    scale_x = 1.0
    scale_y = 1.0
    shift_x = 0.0
    shift_y = 0.0
    rot_deg = 0.0
    bright = 1.0

    ref_size = min(target_w, target_h) if max_visual_px is None else min(target_w, target_h, max_visual_px)

    if mode == "idle":
        # Gentle breathing bounce
        wave = math.sin(2.0 * math.pi * t)
        scale_y = 1.0 + 0.035 * wave
        scale_x = 1.0 - 0.02 * wave
        shift_y = -0.025 * ref_size * wave
    elif mode == "attack":
        # Wind-up (0..0.3) -> Strike forward (0.3..0.6) -> Recover (0.6..1.0)
        if t < 0.3:
            p = t / 0.3
            rot_deg = 8.0 * p
            shift_x = -0.08 * ref_size * p
            scale_x = 1.0 - 0.04 * p
        elif t < 0.6:
            p = (t - 0.3) / 0.3
            rot_deg = 8.0 - 20.0 * math.sin(p * math.pi * 0.5)
            shift_x = (-0.08 + 0.18 * p) * ref_size
            scale_x = 1.0 + 0.06 * math.sin(p * math.pi)
            bright = 1.0 + 0.14 * math.sin(p * math.pi)
        else:
            p = (t - 0.6) / 0.4
            rot_deg = -12.0 * (1.0 - p)
            shift_x = 0.10 * ref_size * (1.0 - p)

    # Fit sprite cleanly inside ref_size so large attack canvases (e.g. 263x294) don't crop the unit inside 80x80 tiles
    aw = max(1, int(round(ref_size * 0.88)))
    ah = max(1, int(round(ref_size * 0.88)))
    sw, sh = sprite.size
    base_scale = min(aw / sw, ah / sh)
    nw = max(1, int(round(sw * base_scale * scale_x)))
    nh = max(1, int(round(sh * base_scale * scale_y)))
    work = sprite.resize((nw, nh), Image.Resampling.LANCZOS)
    if bright != 1.0:
        work = ImageEnhance.Brightness(work).enhance(bright)
    if abs(rot_deg) > 0.2:
        work = work.rotate(rot_deg, resample=Image.Resampling.BICUBIC, expand=True)

    canvas = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    px = int(round((target_w - work.width) / 2 + shift_x))
    py = int(round((target_h - work.height) / 2 + shift_y))
    canvas.paste(work, (px, py), work)
    return canvas


def render_proportional_soldier(
    sprite: Image.Image,
    box_size: int,
    visual_px: int,
    mode: str,
    idx: int,
    total: int,
) -> Image.Image:
    """按统一视觉比例渲染 Q 版小兵：
    - idle / static：固定占 80px 格子的 3/5（约 48px），4 个兵种体量完全统一。
    - attack：平滑蓄力 -> 前冲挥击放大至最多 ~72px（<= 1 格 80px），绝不暴涨糊脸。
    """
    t = idx / max(1, total)
    scale_x = 1.0
    scale_y = 1.0
    shift_x = 0.0
    shift_y = 0.0
    rot_deg = 0.0
    bright = 1.0

    cur_visual = float(visual_px)
    if mode == "idle":
        wave = math.sin(2.0 * math.pi * t)
        scale_y = 1.0 + 0.04 * wave
        scale_x = 1.0 - 0.025 * wave
        shift_y = -1.5 * wave
    elif mode == "attack":
        # Smooth scale curve from idle (48px) up to peak attack (72px = 0.9 tile) and back
        if t < 0.28:
            p = t / 0.28
            rot_deg = 7.0 * p
            shift_x = -3.0 * p
            cur_visual = 48.0 + 6.0 * p
        elif t < 0.62:
            p = (t - 0.28) / 0.34
            pulse = math.sin(p * math.pi)
            rot_deg = 7.0 - 18.0 * math.sin(p * math.pi * 0.5)
            shift_x = -3.0 + 8.0 * p
            cur_visual = 54.0 + 18.0 * pulse  # peak 72px (<= 1 tile)
            bright = 1.0 + 0.14 * pulse
        else:
            p = (t - 0.62) / 0.38
            rot_deg = -11.0 * (1.0 - p)
            shift_x = 5.0 * (1.0 - p)
            cur_visual = 48.0 + 6.0 * (1.0 - p)

    sw, sh = sprite.size
    base_scale = cur_visual / max(sw, sh)
    nw = max(1, int(round(sw * base_scale * scale_x)))
    nh = max(1, int(round(sh * base_scale * scale_y)))
    work = sprite.resize((nw, nh), Image.Resampling.LANCZOS)
    if bright != 1.0:
        work = ImageEnhance.Brightness(work).enhance(bright)
    if abs(rot_deg) > 0.2:
        work = work.rotate(rot_deg, resample=Image.Resampling.BICUBIC, expand=True)

    canvas = Image.new("RGBA", (box_size, box_size), (0, 0, 0, 0))
    px = int(round((box_size - work.width) / 2 + shift_x))
    py = int(round((box_size - work.height) / 2 + shift_y))
    canvas.paste(work, (px, py), work)
    return canvas


def paste_into_spine_region(
    sheet: Image.Image,
    sprite: Image.Image,
    xy: tuple[int, int],
    size: tuple[int, int],
    rotate: bool,
) -> None:
    """按 Spine atlas 区域规范（含 rotate: true 时 90° 逆时针旋转）精确写入贴图。"""
    x, y = xy
    w, h = size
    # Clear slot first
    if rotate:
        # On texture, rotated region occupies (h wide, w tall)
        sheet.paste((0, 0, 0, 0), (x, y, x + h, y + w))
        fitted = render_animated_frame(sprite, w, h, "static", 0, 1)
        rotated = fitted.rotate(90, expand=True)
        sheet.paste(rotated, (x, y), rotated)
    else:
        sheet.paste((0, 0, 0, 0), (x, y, x + w, y + h))
        fitted = render_animated_frame(sprite, w, h, "static", 0, 1)
        sheet.paste(fitted, (x, y), fitted)


def clear_spine_region(sheet: Image.Image, xy: tuple[int, int], size: tuple[int, int], rotate: bool) -> None:
    x, y = xy
    w, h = size
    if rotate:
        sheet.paste((0, 0, 0, 0), (x, y, x + h, y + w))
    else:
        sheet.paste((0, 0, 0, 0), (x, y, x + w, y + h))


def draw_christmas_deck_house(size: tuple[int, int], gift_sprite: Image.Image) -> Image.Image:
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    # Cozy snowy red-roof workshop cottage
    draw.rounded_rectangle((w * 0.14, h * 0.36, w * 0.86, h * 0.94), radius=8, fill=(176, 36, 42, 255), outline=(74, 24, 20, 255), width=3)
    # Snow-topped triangular roof
    draw.polygon([(w * 0.5, h * 0.05), (w * 0.04, h * 0.44), (w * 0.96, h * 0.44)], fill=(246, 251, 255, 255), outline=(64, 34, 24, 255))
    # Mini gift icon in center
    gw, gh = int(w * 0.46), int(h * 0.46)
    g = gift_sprite.resize((gw, gh), Image.Resampling.LANCZOS)
    im.paste(g, ((w - gw) // 2, int(h * 0.44)), g)
    return im


def main() -> None:
    soldiers_4 = slice_grid(ART_OUT / "sheet_soldiers_4.png", 2, 2)
    # 0: gingerbread knight (刀), 1: snow elf archer (弓), 2: nutcracker lancer (枪), 3: reindeer rider (骑)
    chars_4 = slice_grid(ART_OUT / "sheet_christmas_chars.png", 2, 2)
    gift_box = chars_4[1]
    yeti_monster = chars_4[2]

    # 1. Replace all 4 soldiers (static + all idle & attack animation frames) in extended gameObject/AutoAtlas
    #    - Idle / Static: unified 48px visual size (3/5 of 80px tile) in 56x56 slot
    #    - Attack: smoothly scales up to peak 72px (<= 1 tile) in 78x78 slot
    #    - Non-soldier frames stay untouched in original 1001x1029 top region; soldier frames pack cleanly below.
    go_atlas = json.loads((DECODED / "resources/img/gameObject/AutoAtlas.atlas").read_text(encoding="utf8"))
    orig_sheet = Image.open(DECODED / "resources/img/gameObject/AutoAtlas.png").convert("RGBA")
    orig_w, orig_h = orig_sheet.size

    # Pre-replace enemy frames & soldier_2's flying pike spear directly onto orig_sheet at their original coords
    weapons_16 = slice_grid(ART_OUT / "sheet_weapons_props.png", 4, 4)
    frost_spear = weapons_16[3].rotate(-45, resample=Image.Resampling.BICUBIC, expand=True)
    bb_sp = frost_spear.getbbox()
    if bb_sp:
        frost_spear = frost_spear.crop(bb_sp)

    for pike_key in ["soldier/pike.png", "soldier/pikeEff1.png", "soldier/pikeEff2.png"]:
        if pike_key in go_atlas["frames"]:
            finfo = go_atlas["frames"][pike_key]
            fr = finfo["frame"]
            fitted = render_animated_frame(frost_spear, fr["w"], fr["h"], "static", 0, 1)
            orig_sheet.paste((0, 0, 0, 0), (fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"]))
            orig_sheet.paste(fitted, (fr["x"], fr["y"]), fitted)

    enemy_keys = ["enemy/mob_0.png", "enemy/mob_1.png", "enemy/mob_2.png", "enemy/mob_3.png", "enemy/zombie.png"]
    for e_idx, ek in enumerate(enemy_keys):
        if ek in go_atlas["frames"]:
            finfo = go_atlas["frames"][ek]
            fr = finfo["frame"]
            yeti_var = ImageEnhance.Color(yeti_monster).enhance(1.0 + 0.12 * (e_idx % 3))
            fitted = render_animated_frame(yeti_var, fr["w"], fr["h"], "static", 0, 1)
            orig_sheet.paste((0, 0, 0, 0), (fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"]))
            orig_sheet.paste(fitted, (fr["x"], fr["y"]), fitted)

    # Pre-replace all 36 hero synthesis part glyphs (soldier/generalParts_*.png) with Western Christmas 2-char parts
    replaced_part_frames = 0
    for gk, finfo in go_atlas["frames"].items():
        if not (gk.startswith("soldier/generalParts_") and gk.endswith(".png")):
            continue
        stem = gk[len("soldier/generalParts_") : -4]
        parts = stem.split("_")
        if not parts[0].isdigit():
            continue
        p_idx = int(parts[0])
        tier = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        if 0 <= p_idx < len(WESTERN_HERO_PARTS):
            fr = finfo["frame"]
            glyph = draw_hero_part_glyph(WESTERN_HERO_PARTS[p_idx], fr["w"], fr["h"], tier=tier)
            orig_sheet.paste((0, 0, 0, 0), (fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"]))
            orig_sheet.paste(glyph, (fr["x"], fr["y"]), glyph)
            replaced_part_frames += 1

    # Collect soldier frame jobs: (key, box_size, rendered_image, orig_anchor_cx, orig_anchor_cy)
    soldier_jobs: list[tuple[str, int, Image.Image, float, float]] = []
    for s_idx in range(4):
        sprite = soldiers_4[s_idx]
        # Measure original idle ink center for this soldier so idle & attack stay locked on the same ground shadow
        zhan0_key = f"soldier/anim/soldier_{s_idx}/skeleton-zhan_0.png"
        z0 = go_atlas["frames"][zhan0_key]
        z0_cx = z0.get("spriteSourceSize", {"x": 0})["x"] + z0["frame"]["w"] / 2.0
        z0_cy = z0.get("spriteSourceSize", {"y": 0})["y"] + z0["frame"]["h"] / 2.0

        static_key = f"soldier/soldier_{s_idx}.png"
        if static_key in go_atlas["frames"]:
            st = go_atlas["frames"][static_key]
            st_cx = st.get("spriteSourceSize", {"x": 0})["x"] + st["frame"]["w"] / 2.0
            st_cy = st.get("spriteSourceSize", {"y": 0})["y"] + st["frame"]["h"] / 2.0
            img = render_proportional_soldier(sprite, 56, 48, "static", 0, 1)
            soldier_jobs.append((static_key, 56, img, st_cx, st_cy))

        prefix = f"soldier/anim/soldier_{s_idx}/"
        idle_keys = sorted(k for k in go_atlas["frames"] if k.startswith(prefix + "skeleton-zhan_"))
        atk_keys = sorted(k for k in go_atlas["frames"] if k.startswith(prefix + "skeleton-attack_"))

        for i, k in enumerate(idle_keys):
            img = render_proportional_soldier(sprite, 56, 48, "idle", i, len(idle_keys))
            soldier_jobs.append((k, 56, img, z0_cx, z0_cy))

        for i, k in enumerate(atk_keys):
            img = render_proportional_soldier(sprite, 78, 48, "attack", i, len(atk_keys))
            soldier_jobs.append((k, 78, img, z0_cx, z0_cy))

    # Lay out soldier_jobs cleanly below orig_h in rows (padding 2px)
    cur_x = 2
    cur_y = orig_h + 2
    row_h = 0
    placements: list[tuple[str, int, int, int, Image.Image, float, float]] = []
    for k, box, img, cx, cy in soldier_jobs:
        if cur_x + box + 2 > orig_w:
            cur_x = 2
            cur_y += row_h + 2
            row_h = 0
        placements.append((k, cur_x, cur_y, box, img, cx, cy))
        cur_x += box + 2
        row_h = max(row_h, box)

    new_h = cur_y + row_h + 2
    ext_sheet = Image.new("RGBA", (orig_w, new_h), (0, 0, 0, 0))
    ext_sheet.paste(orig_sheet, (0, 0))

    for k, px, py, box, img, cx, cy in placements:
        ext_sheet.paste(img, (px, py), img)
        finfo = go_atlas["frames"][k]
        old_ss = finfo["sourceSize"]
        # Symmetrically expand sourceSize only if smaller than box so center anchor stays identical
        new_sw = max(old_ss["w"], box)
        new_sh = max(old_ss["h"], box)
        dx = (new_sw - old_ss["w"]) / 2.0
        dy = (new_sh - old_ss["h"]) / 2.0
        # Keep soldier_2 anchored near left (original 41x68 sits beside pike.png), avoiding rightward drift when expanded
        if "soldier_2" in k:
            sss_x = 0
            sss_y = int(round(cy + dy - box / 2.0))
        else:
            sss_x = int(round(cx + dx - box / 2.0))
            sss_y = int(round(cy + dy - box / 2.0))
        sss_x = max(0, min(new_sw - box, sss_x))
        sss_y = max(0, min(new_sh - box, sss_y))
        finfo["frame"] = {"idx": 0, "x": px, "y": py, "w": box, "h": box}
        finfo["sourceSize"] = {"w": new_sw, "h": new_sh}
        finfo["spriteSourceSize"] = {"x": sss_x, "y": sss_y}

    replaced_soldier_frames = len(placements)
    go_png_dst = THEME / "resources/img/gameObject/AutoAtlas.png"
    go_atlas_dst = THEME / "resources/img/gameObject/AutoAtlas.atlas"
    go_png_dst.parent.mkdir(parents=True, exist_ok=True)
    ext_sheet.save(go_png_dst, format="PNG")
    go_atlas_dst.write_text(json.dumps(go_atlas, ensure_ascii=False), encoding="utf8")

    # 2. Replace aDou Spine (主营“斗” -> 发光红金大礼盒，抵消 dou 骨骼 +88.38° 旋转并居中对齐 3 颗红心正下方)
    adou_src = DECODED / "resources/anim/aDou/skeleton.png"
    adou_im = Image.open(adou_src).convert("RGBA")
    paste_into_spine_region(adou_im, gift_box, xy=(1, 12), size=(48, 64), rotate=True)
    # Clear old emperor hat & dangling black tassel parts cleanly
    clear_spine_region(adou_im, xy=(104, 43), size=(36, 18), rotate=False)
    clear_spine_region(adou_im, xy=(104, 23), size=(18, 24), rotate=True)
    clear_spine_region(adou_im, xy=(201, 57), size=(13, 16), rotate=False)
    adou_dst = THEME / "resources/anim/aDou/skeleton.png"
    adou_dst.parent.mkdir(parents=True, exist_ok=True)
    adou_im.save(adou_dst, format="PNG", optimize=True, compress_level=9)

    adou_json = json.loads((DECODED / "resources/anim/aDou/skeleton.json").read_text(encoding="utf8"))
    if "skins" in adou_json and "default" in adou_json["skins"] and "dou" in adou_json["skins"]["default"]:
        # dou bone is rotated +88.38 deg (pointing straight up), so local +x is screen UP; rotation -88.38 keeps gift upright
        adou_json["skins"]["default"]["dou"]["dou"] = {
            "x": 28,
            "y": 0,
            "rotation": -88.38,
            "width": 56,
            "height": 56,
        }
    for anim_data in adou_json.get("animations", {}).values():
        deform = anim_data.get("deform", {})
        if "default" in deform and "dou" in deform["default"]:
            del deform["default"]["dou"]
    (THEME / "resources/anim/aDou/skeleton.json").write_text(json.dumps(adou_json, ensure_ascii=False), encoding="utf8")
    # Copy companion skeleton.atlas into same override folder so Laya Spine loader resolves it without 404
    (THEME / "resources/anim/aDou/skeleton.atlas").write_text(
        (DECODED / "resources/anim/aDou/skeleton.atlas").read_text(encoding="utf8"), encoding="utf8"
    )

    # 3. Replace thief Spine (备用敌兵 Spine -> 呆萌捣蛋雪怪)
    thief_im = Image.new("RGBA", (256, 64), (0, 0, 0, 0))
    paste_into_spine_region(thief_im, yeti_monster, xy=(1, 4), size=(47, 67), rotate=True)
    paste_into_spine_region(thief_im, yeti_monster, xy=(134, 13), size=(38, 53), rotate=True)
    thief_dst = THEME / "resources/anim/thief/skeleton.png"
    thief_dst.parent.mkdir(parents=True, exist_ok=True)
    thief_im.save(thief_dst, format="PNG", optimize=True, compress_level=9)

    # 4. Replace bottom-left deck house ("营") in battleUI/AutoAtlas (only draw deckBtn0 so roofs don't double-stack)
    battle_atlas = json.loads((DECODED / "resources/img/battleUI/AutoAtlas.atlas").read_text(encoding="utf8"))
    rep_battle = WORK_REP / "battleUI"
    if "deckBtn0.png" in battle_atlas["frames"]:
        ss = battle_atlas["frames"]["deckBtn0.png"]["sourceSize"]
        draw_christmas_deck_house((ss["w"], ss["h"]), gift_box).save(rep_battle / "deckBtn0.png")
    for dk in ["deckBtn1.png", "deckBtn2.png", "ying.png"]:
        if dk in battle_atlas["frames"]:
            ss = battle_atlas["frames"][dk]["sourceSize"]
            Image.new("RGBA", (ss["w"], ss["h"]), (0, 0, 0, 0)).save(rep_battle / dk)

    # 5. Pack battleUI atlas (gameObject extended atlas & png were already written directly above)
    subprocess.run([sys.executable, str(THEME / "tools" / "atlas_tool.py"), "pack", "resources/img/battleUI/AutoAtlas.atlas"], check=True)

    print(json.dumps({
        "phase3Complete": True,
        "replacedSoldierFrames": replaced_soldier_frames,
        "replacedSpines": ["aDou (gift box)", "thief (yeti monster)"],
        "replacedDeckHouse": True,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
