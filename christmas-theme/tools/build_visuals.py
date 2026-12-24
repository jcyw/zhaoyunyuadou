#!/usr/bin/env python3
"""生成《平安夜护礼》第 1 期全部核心视觉资产（单图 + mainUI/map/battleUI 图集帧回填）。"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
THEME = ROOT / "christmas-theme"
WORK_GEN = THEME / "work" / "gen"
WORK_REP = THEME / "work" / "replacements"

FONT_TITLE = Path(r"C:\Windows\Fonts\STHUPO.TTF")
FONT_BOLD = Path(r"C:\Windows\Fonts\msyhbd.ttc")


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.truetype(str(FONT_BOLD), size)


def cover_crop(im: Image.Image, target_w: int, target_h: int, anchor_y: float = 0.5) -> Image.Image:
    src_w, src_h = im.size
    scale = max(target_w / src_w, target_h / src_h)
    nw, nh = int(round(src_w * scale)), int(round(src_h * scale))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - target_w) // 2
    y0 = int(round((nh - target_h) * anchor_y))
    y0 = max(0, min(nh - target_h, y0))
    return resized.crop((x0, y0, x0 + target_w, y0 + target_h))


def draw_festive_text(
    size: tuple[int, int],
    text: str,
    font_size: int,
    fill=(228, 42, 46, 255),
    stroke_outer=(74, 24, 18, 255),
    stroke_inner=(255, 236, 179, 255),
    snow_dots: bool = True,
) -> Image.Image:
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    font = load_font(FONT_TITLE, font_size)

    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=6)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    while (tw > w - 16 or th > h - 10) and font_size > 16:
        font_size -= 2
        font = load_font(FONT_TITLE, font_size)
        bbox = draw.textbbox((0, 0), text, font=font, stroke_width=5)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    x = (w - tw) // 2 - bbox[0]
    y = (h - th) // 2 - bbox[1]

    # Soft shadow
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.text((x, y + 4), text, font=font, fill=(20, 12, 18, 170), stroke_width=6, stroke_fill=(20, 12, 18, 170))
    shadow = shadow.filter(ImageFilter.GaussianBlur(2.5))
    im.alpha_composite(shadow)

    draw = ImageDraw.Draw(im)
    draw.text((x, y), text, font=font, fill=stroke_outer, stroke_width=6, stroke_fill=stroke_outer)
    draw.text((x, y), text, font=font, fill=stroke_inner, stroke_width=3, stroke_fill=stroke_inner)
    draw.text((x, y), text, font=font, fill=fill, stroke_width=0)

    if snow_dots:
        # Subtle festive golden sparkles & snow dots near title corners
        sparkles = [(18, 18, 5), (w - 22, 20, 5), (w // 2, 10, 4), (36, h - 16, 3), (w - 38, h - 18, 3)]
        for sx, sy, r in sparkles:
            if 0 < sx < w and 0 < sy < h:
                draw.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(255, 245, 205, 230))
    return im


def draw_christmas_button(size: tuple[int, int], red_tone: tuple[int, int, int] = (186, 34, 42)) -> Image.Image:
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    pad = 8
    # Drop shadow
    draw.rounded_rectangle((pad, pad + 5, w - pad, h - pad + 4), radius=20, fill=(32, 12, 14, 150))
    # Outer gold border
    draw.rounded_rectangle((pad, pad, w - pad, h - pad), radius=20, fill=(232, 186, 86, 255), outline=(74, 34, 18, 255), width=4)
    # Inner festive red body
    draw.rounded_rectangle((pad + 6, pad + 6, w - pad - 6, h - pad - 6), radius=15, fill=(*red_tone, 255))
    # Top glossy highlight
    draw.rounded_rectangle((pad + 14, pad + 10, w - pad - 14, pad + (h - 2 * pad) // 3), radius=10, fill=(255, 224, 210, 55))
    # Snow cap accents on top corners + holly berries
    draw.ellipse((pad + 8, pad - 2, pad + 54, pad + 18), fill=(248, 252, 255, 240))
    draw.ellipse((w - pad - 54, pad - 2, w - pad - 8, pad + 18), fill=(248, 252, 255, 240))
    # Holly leaves & berries at top-left
    cx, cy = pad + 26, pad + 14
    draw.ellipse((cx - 16, cy - 6, cx, cy + 8), fill=(36, 126, 72, 255), outline=(22, 68, 40, 255), width=2)
    draw.ellipse((cx, cy - 6, cx + 16, cy + 8), fill=(44, 146, 84, 255), outline=(22, 68, 40, 255), width=2)
    draw.ellipse((cx - 5, cy - 3, cx + 5, cy + 7), fill=(230, 38, 46, 255))
    return im


def draw_gingerbread_icon(size: tuple[int, int]) -> Image.Image:
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    brown = (194, 118, 56, 255)
    outline = (92, 46, 18, 255)
    # Head
    draw.ellipse((w * 0.28, h * 0.06, w * 0.72, h * 0.46), fill=brown, outline=outline, width=2)
    # Arms
    draw.rounded_rectangle((w * 0.10, h * 0.40, w * 0.90, h * 0.58), radius=6, fill=brown, outline=outline, width=2)
    # Body & legs
    draw.rounded_rectangle((w * 0.28, h * 0.42, w * 0.72, h * 0.88), radius=10, fill=brown, outline=outline, width=2)
    # Eyes & smile
    draw.ellipse((w * 0.39, h * 0.19, w * 0.46, h * 0.26), fill=(40, 24, 14, 255))
    draw.ellipse((w * 0.54, h * 0.19, w * 0.61, h * 0.26), fill=(40, 24, 14, 255))
    # Icing buttons (red & green)
    draw.ellipse((w * 0.44, h * 0.54, w * 0.56, h * 0.64), fill=(224, 48, 54, 255))
    draw.ellipse((w * 0.44, h * 0.68, w * 0.56, h * 0.78), fill=(42, 152, 82, 255))
    return im


def draw_gift_bag(size: tuple[int, int], variant: int = 0) -> Image.Image:
    w, h = size
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    red = (206, 38, 46, 255) if variant != 2 else (178, 30, 38, 255)
    gold = (244, 198, 76, 255)
    outline = (78, 22, 24, 255)
    # Sack body
    draw.rounded_rectangle((w * 0.12, h * 0.22, w * 0.88, h * 0.92), radius=14, fill=red, outline=outline, width=3)
    # Fluffy white snow trim at top
    draw.rounded_rectangle((w * 0.18, h * 0.14, w * 0.82, h * 0.34), radius=8, fill=(248, 250, 255, 255), outline=outline, width=2)
    # Gold ribbon tie
    draw.rectangle((w * 0.44, h * 0.24, w * 0.56, h * 0.90), fill=gold)
    draw.rectangle((w * 0.14, h * 0.52, w * 0.86, h * 0.64), fill=gold)
    draw.ellipse((w * 0.40, h * 0.48, w * 0.60, h * 0.68), fill=(255, 228, 128, 255), outline=outline, width=2)
    return im


def make_board_tile(size: tuple[int, int], kind: str, snow_tex: Image.Image) -> Image.Image:
    w, h = size
    if kind == "road":
        # Light snowy cobblestone path
        tile = snow_tex.resize((w, h), Image.Resampling.LANCZOS).convert("RGBA")
        tint = Image.new("RGBA", (w, h), (226, 238, 248, 90))
        tile = Image.alpha_composite(tile, tint)
        draw = ImageDraw.Draw(tile)
        draw.rectangle((0, 0, w - 1, h - 1), outline=(176, 198, 218, 180), width=2)
        return tile
    if kind == "space":
        # Bright frosty deployable slot with subtle golden-ice border
        tile = Image.new("RGBA", (w, h), (246, 251, 255, 255))
        draw = ImageDraw.Draw(tile)
        draw.rounded_rectangle((3, 3, w - 4, h - 4), radius=8, fill=(252, 254, 255, 255), outline=(146, 196, 232, 255), width=3)
        draw.ellipse((w // 2 - 4, h // 2 - 4, w // 2 + 4, h // 2 + 4), fill=(214, 236, 250, 200))
        return tile
    # grass -> cozy snowy pine-green Christmas tree tile
    tile = Image.new("RGBA", (w, h), (46, 102, 78, 255))
    draw = ImageDraw.Draw(tile)
    draw.rectangle((0, 0, w - 1, h - 1), outline=(32, 72, 54, 255), width=2)
    # Soft snow ground drift at bottom
    draw.ellipse((-8, h - 22, w + 8, h + 10), fill=(230, 243, 252, 220))
    # Layered pine tree (3 tiers)
    draw.rectangle((w // 2 - 4, h - 22, w // 2 + 4, h - 10), fill=(116, 72, 42, 255))
    draw.polygon([(w // 2, 28), (w // 2 - 22, h - 20), (w // 2 + 22, h - 20)], fill=(30, 82, 58, 255))
    draw.polygon([(w // 2, 18), (w // 2 - 17, 46), (w // 2 + 17, 46)], fill=(38, 104, 72, 255))
    draw.polygon([(w // 2, 10), (w // 2 - 11, 30), (w // 2 + 11, 30)], fill=(52, 124, 86, 255))
    # Snow cap & festive ornaments
    draw.polygon([(w // 2, 10), (w // 2 - 6, 20), (w // 2 + 6, 20)], fill=(242, 250, 255, 235))
    draw.ellipse((w // 2 - 4, 5, w // 2 + 4, 13), fill=(255, 218, 88, 255))
    draw.ellipse((w // 2 - 9, 34, w // 2 - 3, 40), fill=(228, 52, 58, 255))
    draw.ellipse((w // 2 + 4, 46, w // 2 + 10, 52), fill=(255, 214, 92, 255))
    return tile


def draw_unit_char_card(char: str, color: tuple[int, int, int, int]) -> Image.Image:
    im = Image.new("RGBA", (80, 80), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    # Subtle festive circular badge behind glyph
    draw.ellipse((8, 8, 72, 72), fill=(255, 250, 242, 210), outline=(*color[:3], 220), width=3)
    font = load_font(FONT_TITLE, 48)
    bbox = draw.textbbox((0, 0), char, font=font, stroke_width=3)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (80 - tw) // 2 - bbox[0]
    y = (80 - th) // 2 - bbox[1]
    draw.text((x, y), char, font=font, fill=(52, 24, 20, 255), stroke_width=3, stroke_fill=(52, 24, 20, 255))
    draw.text((x, y), char, font=font, fill=color, stroke_width=0)
    return im


def make_app_icon(size: int, bg_im: Image.Image) -> Image.Image:
    im = cover_crop(bg_im, size, size, anchor_y=0.72).convert("RGBA")
    draw = ImageDraw.Draw(im)
    # Festive red-gold frame
    bw = max(3, size // 24)
    draw.rounded_rectangle((bw, bw, size - bw, size - bw), radius=size // 6, outline=(244, 198, 88, 255), width=bw)
    # Center gift icon
    gift = draw_gift_bag((int(size * 0.62), int(size * 0.62)))
    im.alpha_composite(gift, (int(size * 0.19), int(size * 0.20)))
    return im


def main() -> None:
    WORK_GEN.mkdir(parents=True, exist_ok=True)
    bg_src = WORK_GEN / "loading_match_bg.jpg"
    kit_src = WORK_GEN / "battle_snow_kit.jpg"
    if not bg_src.exists() or not kit_src.exists():
        raise FileNotFoundError("Missing generated artwork in christmas-theme/work/gen/")

    bg_im = Image.open(bg_src).convert("RGBA")
    kit_im = Image.open(kit_src).convert("RGBA")
    kw, kh = kit_im.size
    # Upper banner (snow mountains + reindeer + pine trees)
    banner_crop = kit_im.crop((0, 0, kw, int(kh * 0.46)))
    # Lower courtyard snow stone texture
    snow_stone_crop = kit_im.crop((int(kw * 0.22), int(kh * 0.56), int(kw * 0.78), int(kh * 0.92)))

    # 1. Single full-screen / panel backgrounds
    def save_theme(rel: str, im: Image.Image) -> None:
        dst = THEME / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        im.save(dst, format="PNG")

    # Loading bg (brighter aurora)
    loading_bg = cover_crop(bg_im, 640, 1386, anchor_y=0.5)
    save_theme("resources/loading/bg.png", loading_bg)

    # Main UI bg (slightly calmer center contrast so spine/buttons pop)
    main_bg = ImageEnhance.Brightness(cover_crop(bg_im, 640, 1386, anchor_y=0.58)).enhance(0.95)
    save_theme("resources/img/mainUI/bg1.png", main_bg)

    # Match UI bg (cooler night tint)
    match_bg = ImageEnhance.Color(cover_crop(bg_im, 640, 1386, anchor_y=0.35)).enhance(1.12)
    match_bg = ImageEnhance.Brightness(match_bg).enhance(0.84)
    save_theme("resources/img/matchUI/matchBg.png", match_bg)

    # Loading title (384x102)
    save_theme("resources/loading/title.png", draw_festive_text((384, 102), "平安夜护礼", 64))

    # Battle bottom floor & props box
    floor = cover_crop(snow_stone_crop, 532, 298, anchor_y=0.5)
    floor = Image.alpha_composite(floor, Image.new("RGBA", (532, 298), (242, 246, 252, 85)))
    save_theme("resources/img/battleUI/floor1.png", floor)

    props_bg = cover_crop(snow_stone_crop, 640, 166, anchor_y=0.5)
    props_bg = Image.alpha_composite(props_bg, Image.new("RGBA", (640, 166), (22, 46, 74, 155)))
    pdraw = ImageDraw.Draw(props_bg)
    pdraw.rectangle((0, 0, 639, 4), fill=(230, 186, 86, 255))
    save_theme("resources/img/battleUI/propsBoxBg.png", props_bg)

    # App icons
    for sz in [48, 72, 96, 144, 192]:
        save_theme(f"resources/icon/logo_{sz}.png", make_app_icon(sz, bg_im))

    # 2. Atlas replacements -> mainUI
    rep_main = WORK_REP / "mainUI"
    rep_main.mkdir(parents=True, exist_ok=True)
    draw_festive_text((391, 104), "平安夜护礼", 66).save(rep_main / "title.png")
    draw_christmas_button((354, 145), red_tone=(188, 32, 42)).save(rep_main / "startGameBtn2.png")
    draw_gift_bag((64, 50), 0).save(rep_main / "bag1.png")
    draw_gift_bag((80, 85), 1).save(rep_main / "bag2.png")
    draw_gift_bag((74, 49), 2).save(rep_main / "bag3.png")

    # 3. Atlas replacements -> battleUI
    rep_battle = WORK_REP / "battleUI"
    rep_battle.mkdir(parents=True, exist_ok=True)
    draw_christmas_button((260, 131), red_tone=(196, 36, 44)).save(rep_battle / "btn2.png")
    draw_christmas_button((260, 131), red_tone=(128, 36, 42)).save(rep_battle / "btn3.png")
    draw_gingerbread_icon((60, 51)).save(rep_battle / "gold.png")

    # 3b. Atlas replacements -> gameObject (4 basic unit cards: 糖/雪/铃/鹿)
    rep_go = WORK_REP / "gameObject" / "soldier"
    rep_go.mkdir(parents=True, exist_ok=True)
    unit_specs = [
        ("soldier_0.png", "糖", (212, 42, 52, 255)),
        ("soldier_1.png", "雪", (42, 132, 206, 255)),
        ("soldier_2.png", "铃", (218, 148, 28, 255)),
        ("soldier_3.png", "鹿", (146, 82, 42, 255)),
    ]
    for fname, ch, col in unit_specs:
        draw_unit_char_card(ch, col).save(rep_go / fname)

    # 4. Atlas replacements -> map
    rep_map = WORK_REP / "map"
    rep_map.mkdir(parents=True, exist_ok=True)
    road_tile = make_board_tile((80, 80), "road", snow_stone_crop)
    space_tile = make_board_tile((80, 80), "space", snow_stone_crop)
    grass_tile = make_board_tile((80, 80), "grass", snow_stone_crop)
    for i in range(4):
        road_tile.save(rep_map / f"road_{i}.png")
        space_tile.save(rep_map / f"space_{i}.png")
        grass_tile.save(rep_map / f"grass_{i}_0.png")
        grass_tile.save(rep_map / f"grass_{i}_1.png")
        # Vertical background strip bg_0..3 (160x375)
        strip = cover_crop(banner_crop, 160, 375, anchor_y=0.35)
        strip = Image.alpha_composite(strip, Image.new("RGBA", (160, 375), (225, 238, 250, 95)))
        strip.save(rep_map / f"bg_{i}.png")

    # Map titles (4 Christmas locations)
    map_titles = [
        ("mapBg/mapBg0/title.png", (86, 58), "雪夜村", 26),
        ("mapBg/mapBg1/title.png", (128, 55), "糖果镇", 28),
        ("mapBg/mapBg2/title.png", (114, 51), "极光谷", 26),
        ("mapBg/mapBg3/title.png", (95, 53), "极星楼", 26),
    ]
    for rel, sz, label, fsz in map_titles:
        p = rep_map / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        draw_festive_text(
            sz,
            label,
            fsz,
            fill=(206, 36, 44, 255),
            stroke_outer=(42, 24, 22, 255),
            stroke_inner=(255, 246, 220, 255),
            snow_dots=False,
        ).save(p)

    # 5. Pack atlases & rebuild manifest
    for atlas_rel in [
        "resources/img/mainUI/AutoAtlas.atlas",
        "resources/img/battleUI/AutoAtlas.atlas",
        "resources/img/map/AutoAtlas.atlas",
        "resources/img/gameObject/AutoAtlas.atlas",
    ]:
        subprocess.run([sys.executable, str(THEME / "tools" / "atlas_tool.py"), "pack", atlas_rel], check=True)

    subprocess.run([sys.executable, str(ROOT / "original-logic-probe" / "build.py")], check=True)
    print("All M3 Christmas visuals built and packed successfully.")


if __name__ == "__main__":
    main()
