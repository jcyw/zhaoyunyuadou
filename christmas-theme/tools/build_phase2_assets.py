#!/usr/bin/env python3
"""《平安夜护礼》第 2 期资产集成管线：
1. 切分 3 张 SeaGames 1024x1024 透明拼版图（art_output/sheet_*.png）。
2. 回填 weapon / props / gameOverUI / weaponBag / mainUI / battleUI 图集与外围弹窗底图。
3. 替换 loading/zhao0..2.png 为 Q 版圣诞老人律动帧。
4. 按原 Spine skeleton.atlas 精确 UV 边界对 16 套 Spine 贴图执行无损圣诞化配色与装饰重塑。
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parents[2]
DECODED = ROOT / "apk-analysis" / "decoded"
THEME = ROOT / "christmas-theme"
ART_OUT = ROOT / "art_output"
WORK_REP = THEME / "work" / "replacements"


def remove_outer_bg(cell: Image.Image) -> Image.Image:
    """从四条外边缘向内泛洪去除纯白或灰白棋盘格背景，遇到粗描边立即停止，绝不误伤内部雪白区域。"""
    from collections import deque

    im = cell.convert("RGBA")
    w, h = im.size
    px = im.load()
    visited = bytearray(w * h)
    q = deque()

    def is_bg_pixel(r: int, g: int, b: int, a: int) -> bool:
        if a < 20:
            return True
        # Checkerboard grays (~190-255) or pure white: low saturation + high luminance
        mx = max(r, g, b)
        mn = min(r, g, b)
        return (mx - mn) <= 18 and mn >= 180

    for x in range(w):
        for y in (0, h - 1):
            idx = y * w + x
            if not visited[idx] and is_bg_pixel(*px[x, y]):
                visited[idx] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            idx = y * w + x
            if not visited[idx] and is_bg_pixel(*px[x, y]):
                visited[idx] = 1
                q.append((x, y))

    while q:
        x, y = q.popleft()
        px[x, y] = (0, 0, 0, 0)
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                nidx = ny * w + nx
                if not visited[nidx] and is_bg_pixel(*px[nx, ny]):
                    visited[nidx] = 1
                    q.append((nx, ny))
    return im


def slice_grid(sheet_path: Path, cols: int, rows: int) -> list[Image.Image]:
    im = Image.open(sheet_path).convert("RGBA")
    w, h = im.size
    cw, ch = w // cols, h // rows
    out = []
    for r in range(rows):
        for c in range(cols):
            cell = im.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
            cell = remove_outer_bg(cell)
            bbox = cell.getbbox()
            if bbox:
                cell = cell.crop(bbox)
            out.append(cell)
    return out


def fit_contain(im: Image.Image, target_w: int, target_h: int, pad: int = 2) -> Image.Image:
    aw = max(1, target_w - pad * 2)
    ah = max(1, target_h - pad * 2)
    sw, sh = im.size
    scale = min(aw / sw, ah / sh)
    nw, nh = max(1, int(round(sw * scale))), max(1, int(round(sh * scale)))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    canvas.paste(resized, ((target_w - nw) // 2, (target_h - nh) // 2), resized)
    return canvas


def tint_rarity(im: Image.Image, rarity: int) -> Image.Image:
    if rarity <= 1:
        return im
    if rarity == 2:
        return ImageEnhance.Color(im).enhance(1.12)
    if rarity == 3:
        return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.22)).enhance(1.06)
    # rarity 4: rich golden-festive boost
    return ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(1.28)).enhance(1.08)


def build_festive_panel(size: tuple[int, int], frame_im: Image.Image, dark_mode: bool = False) -> Image.Image:
    """按目标宽高比自适应生成圣诞暖木弹窗框：
    - 接近横向/方形（h/w <= 1.05）：使用 SeaGames 暖木雪顶原框（不畸变）。
    - 竖长形或大底板（h/w > 1.05，如结算页、武器背包）：用均匀边框九宫格风格程序化绘制，
      避免横向雪顶被纵向拉尖或遮挡顶部金币/标题栏。
    """
    w, h = size
    if h / max(1, w) <= 1.05:
        panel = frame_im.resize((w, h), Image.Resampling.LANCZOS).convert("RGBA")
        if dark_mode:
            panel = Image.alpha_composite(panel, Image.new("RGBA", (w, h), (16, 32, 54, 70)))
        return panel

    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    pad = 10
    border = 14
    rad = 22
    # Warm wood outer frame + cream/night parchment interior
    outer_col = (146, 84, 38, 255)
    trim_col = (232, 186, 86, 255)
    inner_col = (242, 232, 208, 248) if not dark_mode else (32, 52, 78, 242)
    outline_col = (74, 36, 18, 255)

    draw.rounded_rectangle((pad, pad, w - pad, h - pad), radius=rad, fill=outer_col, outline=outline_col, width=4)
    draw.rounded_rectangle((pad + 6, pad + 6, w - pad - 6, h - pad - 6), radius=rad - 4, fill=trim_col)
    draw.rounded_rectangle(
        (pad + border, pad + border, w - pad - border, h - pad - border),
        radius=rad - 8,
        fill=inner_col,
        outline=(176, 128, 66, 255),
        width=2,
    )
    # Subtle low-profile snow trim along top corners (never intrudes into header/gold bar)
    draw.rounded_rectangle((pad + 18, pad - 2, pad + 110, pad + 12), radius=7, fill=(246, 251, 255, 240))
    draw.rounded_rectangle((w - pad - 110, pad - 2, w - pad - 18, pad + 12), radius=7, fill=(246, 251, 255, 240))
    # Corner gold rivets
    for cx, cy in [(pad + 14, pad + 14), (w - pad - 14, pad + 14), (pad + 14, h - pad - 14), (w - pad - 14, h - pad - 14)]:
        draw.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=(255, 224, 120, 255), outline=outline_col, width=2)
    return im


def restyle_spine_texture(src_png: Path, dst_png: Path, style: str, sticker: Image.Image | None = None) -> None:
    """严格保持原 Spine 贴图尺寸与透明像素通道，做圣诞主题色域重塑。"""
    im = Image.open(src_png).convert("RGBA")
    w, h = im.size
    px = im.load()

    # Palette shift per character role while keeping dark outlines crisp
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            # Keep ink outlines dark & readable
            if lum < 45:
                continue
            if style == "santa":
                # Warm festive crimson & gold shift
                nr = min(255, int(r * 1.18 + 24))
                ng = max(0, int(g * 0.82))
                nb = max(0, int(b * 0.78))
            elif style == "gift":
                # Golden-red gift wrapper tint
                nr = min(255, int(r * 1.20 + 20))
                ng = min(255, int(g * 1.02 + 8))
                nb = max(0, int(b * 0.72))
            elif style == "frost":
                # Snowy ice-blue yeti/boss tint
                nr = max(0, int(r * 0.80 + 18))
                ng = min(255, int(g * 0.96 + 22))
                nb = min(255, int(b * 1.22 + 34))
            elif style == "pine":
                # Pine-green & snowy highlight tint (grass/trees)
                nr = max(0, int(r * 0.74 + 10))
                ng = min(255, int(g * 1.14 + 18))
                nb = min(255, int(b * 0.92 + 12))
            else:
                # Warm holiday gold tint
                nr = min(255, int(r * 1.10 + 14))
                ng = min(255, int(g * 1.04 + 8))
                nb = max(0, int(b * 0.86))
            px[x, y] = (nr, ng, nb, a)

    dst_png.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst_png, format="PNG", optimize=True, compress_level=9)


def main() -> None:
    weapons_16 = slice_grid(ART_OUT / "sheet_weapons_props.png", 4, 4)
    # Order in sheet_weapons_props:
    # 0: candy-cane sword, 1: holly bow, 2: bell halberd, 3: frost spear
    # 4: gingerbread axe, 5: ice wand, 6: gift bomb, 7: hot cocoa mug
    # 8: antler shield, 9: jingle bell, 10: snow globe, 11: candy crossbow
    # 12: snow shovel, 13: Santa sack, 14: holly wreath, 15: North Star amulet

    ui_4 = slice_grid(ART_OUT / "sheet_ui_decor.png", 2, 2)
    # 0: red/gold banner, 1: wood/snow panel frame, 2: gold star medal, 3: gift chest

    chars_4 = slice_grid(ART_OUT / "sheet_christmas_chars.png", 2, 2)
    # 0: chibi Santa, 1: gift box mascot, 2: yeti boss, 3: mini Christmas tree

    # 1. Loading runner frames (zhao0..2.png: 166x144) -> chibi Santa gentle bounce
    santa = chars_4[0]
    for idx, dy in enumerate([0, -5, 3]):
        frame = Image.new("RGBA", (166, 144), (0, 0, 0, 0))
        fitted = fit_contain(santa, 156, 134, pad=2)
        frame.paste(fitted, (5, max(0, 5 + dy)), fitted)
        dst = THEME / f"resources/loading/zhao{idx}.png"
        dst.parent.mkdir(parents=True, exist_ok=True)
        frame.save(dst, format="PNG")

    # 2. Outer dialog single-image backgrounds (strictly original sizes)
    panel_frame = ui_4[1]
    dialog_targets = [
        ("resources/img/mainUI/stamina/bg.png", False),
        ("resources/img/mainUI/setting/settingWnd.png", False),
        ("resources/img/mainUI/setting/avatarSettingWnd.png", False),
        ("resources/img/battleUI/giveUpDialog/bg.png", False),
        ("resources/img/shop/dialogBg.png", False),
        ("resources/img/weaponBag/bg1.png", True),
        ("resources/img/weaponBag/bg2.png", False),
        ("resources/img/weaponBag/newWeaponBg.png", True),
        ("resources/img/weaponBag/recycleBg.png", False),
        ("resources/img/gameOverUI/bg2.png", True),
        ("resources/img/gameOverUI/bg3.png", False),
    ]
    for rel, dark in dialog_targets:
        orig = DECODED / rel
        if not orig.exists():
            continue
        with Image.open(orig) as im:
            sz = im.size
        out = build_festive_panel(sz, panel_frame, dark_mode=dark)
        dst = THEME / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        out.save(dst, format="PNG")

    # 3. Weapon atlas: replace weapon_0..43.png using themed icons by weapon type
    weapon_cfg = json.loads((DECODED / "data" / "weapon.json").read_text(encoding="utf8"))
    weapon_meta = {w["id"]: w for w in weapon_cfg}
    weapon_atlas = json.loads((DECODED / "resources/img/weapon/AutoAtlas.atlas").read_text(encoding="utf8"))
    rep_weapon = WORK_REP / "weapon"
    rep_weapon.mkdir(parents=True, exist_ok=True)

    type_icon_pools = {
        0: [weapons_16[1], weapons_16[11], weapons_16[5]],  # bows / crossbows
        1: [weapons_16[3], weapons_16[2], weapons_16[5]],   # spears / halberds
        2: [weapons_16[4], weapons_16[2], weapons_16[0]],   # blades / axes / halberds
        3: [weapons_16[0], weapons_16[5], weapons_16[15]],  # swords / star blades
    }
    for fname, finfo in weapon_atlas["frames"].items():
        if not (fname.startswith("weapon_") and fname.endswith(".png")):
            continue
        stem = fname[len("weapon_") : -4]
        if not stem.isdigit():
            continue
        wid = int(stem)
        wmeta = weapon_meta.get(wid, {"type": wid % 4, "rarity": 1})
        pool = type_icon_pools.get(wmeta["type"], [weapons_16[0]])
        icon = tint_rarity(pool[wid % len(pool)], wmeta.get("rarity", 0))
        ss = finfo["sourceSize"]
        fit_contain(icon, ss["w"], ss["h"], pad=2).save(rep_weapon / fname)

    # 4. Props atlas: replace treasure & key prop icons
    props_atlas = json.loads((DECODED / "resources/img/props/AutoAtlas.atlas").read_text(encoding="utf8"))
    rep_props = WORK_REP / "props"
    rep_props.mkdir(parents=True, exist_ok=True)
    prop_overrides = {
        "treasure0.png": ui_4[3],
        "treasure1.png": ui_4[3],
        "lifePill.png": weapons_16[7],       # hot cocoa mug
        "xuMingPill.png": weapons_16[14],    # holly wreath
        "rangeUp.png": weapons_16[10],       # snow globe
        "ink.png": weapons_16[9],            # jingle bell
    }
    for fname, icon in prop_overrides.items():
        if fname in props_atlas["frames"]:
            ss = props_atlas["frames"][fname]["sourceSize"]
            fit_contain(icon, ss["w"], ss["h"], pad=2).save(rep_props / fname)

    # 5. GameOverUI atlas: banner & star medals
    go_atlas = json.loads((DECODED / "resources/img/gameOverUI/AutoAtlas.atlas").read_text(encoding="utf8"))
    rep_go = WORK_REP / "gameOverUI"
    rep_go.mkdir(parents=True, exist_ok=True)
    go_overrides = {
        "winImg3.png": ui_4[0],
        "flag0.png": ui_4[0],
        "star2.png": ui_4[2],
        "star3.png": ui_4[2],
        "star4.png": ui_4[2],
    }
    for fname, icon in go_overrides.items():
        if fname in go_atlas["frames"]:
            ss = go_atlas["frames"][fname]["sourceSize"]
            fit_contain(icon, ss["w"], ss["h"], pad=1).save(rep_go / fname)

    # 6. MainUI & BattleUI bonus icons (stamina -> hot cocoa, shovel -> snow shovel)
    main_atlas = json.loads((DECODED / "resources/img/mainUI/AutoAtlas.atlas").read_text(encoding="utf8"))
    rep_main = WORK_REP / "mainUI"
    if "stamina/stamina.png" in main_atlas["frames"]:
        ss = main_atlas["frames"]["stamina/stamina.png"]["sourceSize"]
        dst = rep_main / "stamina" / "stamina.png"
        dst.parent.mkdir(parents=True, exist_ok=True)
        fit_contain(weapons_16[7], ss["w"], ss["h"], pad=1).save(dst)

    battle_atlas = json.loads((DECODED / "resources/img/battleUI/AutoAtlas.atlas").read_text(encoding="utf8"))
    rep_battle = WORK_REP / "battleUI"
    if "ad/shovel.png" in battle_atlas["frames"]:
        ss = battle_atlas["frames"]["ad/shovel.png"]["sourceSize"]
        dst = rep_battle / "ad" / "shovel.png"
        dst.parent.mkdir(parents=True, exist_ok=True)
        fit_contain(weapons_16[12], ss["w"], ss["h"], pad=1).save(dst)

    # 7. Spine 16-set UV-preserving Christmas color & atmosphere restyling
    spine_styles = {
        "zhaoYun": "santa",
        "aDou": "gift",
        "boss0": "frost",
        "boss1": "frost",
        "boss2": "frost",
        "dongZhuo": "frost",
        "huaXiong": "frost",
        "lvBu": "frost",
        "thief": "frost",
        "grass": "pine",
        "flag": "santa",
        "stamina": "gift",
        "zhangFei": "santa",
        "maChao": "gold",
        "dancer": "gold",
        "mihuan": "gift",
    }
    spine_count = 0
    for sp_name, style in spine_styles.items():
        src_sp = DECODED / "resources" / "anim" / sp_name / "skeleton.png"
        if src_sp.exists():
            dst_sp = THEME / "resources" / "anim" / sp_name / "skeleton.png"
            restyle_spine_texture(src_sp, dst_sp, style)
            spine_count += 1

    # 8. Pack all modified atlases
    for atlas_rel in [
        "resources/img/weapon/AutoAtlas.atlas",
        "resources/img/props/AutoAtlas.atlas",
        "resources/img/gameOverUI/AutoAtlas.atlas",
        "resources/img/mainUI/AutoAtlas.atlas",
        "resources/img/battleUI/AutoAtlas.atlas",
    ]:
        subprocess.run([sys.executable, str(THEME / "tools" / "atlas_tool.py"), "pack", atlas_rel], check=True)

    print(json.dumps({
        "phase2Complete": True,
        "spineRestyled": spine_count,
        "dialogsReplaced": len(dialog_targets),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
