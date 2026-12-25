#!/usr/bin/env python3
"""《平安夜护礼》4 兵种序列帧编舞渲染器。

坐标约定（与 gm-bridge.js 中 CHRISTMAS_SOLDIER_CANVAS 保持一致）：
- 每帧画布 CANVAS×CANVAS（160×160），画布 (40,40) 对应棋盘格 (0,0)，即画布 = 格子坐标 + 40；
  身体始终落在中间 80×80 格子内，挥砍/冲锋特效可外溢到相邻格子 40px。
- 角色统一朝右绘制，运行时通过 scaleX=±1 翻转朝向目标。
- 脚底基线固定在格子 y=FOOT_Y（与原版阴影 shadow 的中心 y≈65 对齐、略低），所有缩放/倾斜以脚底为支点，
  待机与攻击切换不跳位。
"""

from __future__ import annotations

import math
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

CANVAS = 160
ORIGIN = 40          # canvas coord of cell (0,0)
CELL = 80
FOOT_Y = 70          # cell y of feet baseline
CENTER_X = 40        # cell x of body center
SS = 2               # supersampling for FX

# Body fitting box per soldier (cell px): (max_w, max_h)
BODY_BOX = {
    0: (60, 62),   # 姜饼糖兵（近战拐杖糖）
    1: (62, 62),   # 雪球精灵弓手
    2: (62, 62),   # 胡桃夹子铃铛枪兵
    3: (72, 60),   # 驯鹿骑手
}

# Original clip lengths (frames) — must match bundle es(...) registrations
CLIPS = {
    0: {"zhan": 7, "attack": 19},
    1: {"zhan": 7, "attack": 30},
    2: {"zhan": 8, "attack": 21},
    3: {"zhan": 6, "attack": 19},
}


def _ease_out(p: float) -> float:
    return 1 - (1 - p) ** 3


def _ease_in(p: float) -> float:
    return p ** 2


def _seg(t: float, a: float, b: float) -> float:
    """Normalised progress of t inside [a,b], clamped."""
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    return (t - a) / (b - a)


def fit_body(sprite: Image.Image, s_idx: int) -> Image.Image:
    mw, mh = BODY_BOX[s_idx]
    sw, sh = sprite.size
    k = min(mw / sw, mh / sh)
    return sprite.resize((max(1, round(sw * k)), max(1, round(sh * k))), Image.Resampling.LANCZOS)


def _place_body(canvas: Image.Image, body: Image.Image, *, dx=0.0, dy=0.0, rot=0.0, sx=1.0, sy=1.0,
                bright=1.0, pivot_x_frac=0.5) -> None:
    """Paste body with feet-anchored transform. rot>0 = lean forward (toward +x)."""
    w, h = body.size
    nw, nh = max(1, round(w * sx)), max(1, round(h * sy))
    work = body.resize((nw, nh), Image.Resampling.LANCZOS) if (nw, nh) != (w, h) else body.copy()
    if bright != 1.0:
        rgb = ImageEnhance.Brightness(work.convert("RGB")).enhance(bright)
        rgb.putalpha(work.getchannel("A"))
        work = rgb
    # feet pivot in work coords
    pvx, pvy = nw * pivot_x_frac, nh
    if abs(rot) > 0.05:
        pad = max(nw, nh)
        big = Image.new("RGBA", (nw + 2 * pad, nh + 2 * pad), (0, 0, 0, 0))
        big.paste(work, (pad, pad), work)
        # PIL rotates CCW for positive angles around given center; lean forward (+x) = clockwise
        big = big.rotate(-rot, resample=Image.Resampling.BICUBIC, center=(pad + pvx, pad + pvy))
        work = big
        pvx += pad
        pvy += pad
    fx = ORIGIN + CENTER_X + dx
    fy = ORIGIN + FOOT_Y + dy
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    layer.paste(work, (round(fx - pvx), round(fy - pvy)), work)
    canvas.alpha_composite(layer)


# ---------------------------------------------------------------- FX helpers (drawn at SS× then downsampled)

def _fx_layer() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGBA", (CANVAS * SS, CANVAS * SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _c(x: float, y: float) -> tuple[float, float]:
    """cell coords -> supersampled canvas coords"""
    return ((x + ORIGIN) * SS, (y + ORIGIN) * SS)


def _merge_fx(canvas: Image.Image, fx: Image.Image, blur: float = 0.0) -> None:
    small = fx.resize((CANVAS, CANVAS), Image.Resampling.LANCZOS)
    if blur > 0:
        glow = small.filter(ImageFilter.GaussianBlur(blur))
        canvas.alpha_composite(glow)
    canvas.alpha_composite(small)


def _arc_band(draw: ImageDraw.ImageDraw, cx, cy, r_out, r_in, a0, a1, color, steps=28, taper=True):
    """Crescent swoosh between angles a0->a1 (deg, 0=right, CW positive since y down)."""
    pts_o, pts_i = [], []
    for i in range(steps + 1):
        p = i / steps
        a = math.radians(a0 + (a1 - a0) * p)
        thick = (math.sin(p * math.pi) if taper else 1.0)
        ri = r_out - (r_out - r_in) * thick
        pts_o.append((cx + math.cos(a) * r_out, cy + math.sin(a) * r_out))
        pts_i.append((cx + math.cos(a) * ri, cy + math.sin(a) * ri))
    draw.polygon(pts_o + pts_i[::-1], fill=color)


def _star(draw, cx, cy, r, color, points=4, inner=0.32, rot=0.0):
    pts = []
    for i in range(points * 2):
        a = math.radians(rot + i * 180 / points)
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    draw.polygon(pts, fill=color)


def fx_candy_slash(canvas, p: float):
    """拐杖糖红白斜劈弧光；p 0..1 生命周期。"""
    if p <= 0 or p >= 1:
        return
    fx, d = _fx_layer()
    alpha = int(255 * (1 - _ease_in(p)))
    cx, cy = _c(46, 44)
    sweep_end = -70 + 170 * _ease_out(min(1, p * 1.6))
    a0 = -100
    _arc_band(d, cx, cy, 40 * SS, 30 * SS, a0, sweep_end, (255, 255, 255, alpha))
    _arc_band(d, cx, cy, 37 * SS, 32 * SS, a0 + 10, sweep_end - 6, (226, 38, 52, alpha))
    # candy stripes
    n = 5
    for i in range(n):
        q0 = a0 + (sweep_end - a0) * (i + 0.15) / n
        q1 = q0 + (sweep_end - a0) / n * 0.35
        _arc_band(d, cx, cy, 39 * SS, 31 * SS, q0, q1, (255, 245, 245, alpha), steps=6, taper=False)
    _merge_fx(canvas, fx, blur=1.2)


def fx_impact(canvas, p: float, x: float, y: float, color=(255, 238, 150), size=14):
    if p <= 0 or p >= 1:
        return
    fx, d = _fx_layer()
    a = int(255 * (1 - p))
    r = (0.5 + 0.8 * _ease_out(p)) * size * SS
    cx, cy = _c(x, y)
    _star(d, cx, cy, r, (*color, a), points=4, rot=45 * p)
    _star(d, cx, cy, r * 0.55, (255, 255, 255, a), points=4, rot=45 * p + 45)
    for k in range(6):
        ang = math.radians(k * 60 + 15)
        r0, r1 = r * 0.9, r * (1.25 + 0.3 * p)
        d.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)],
               fill=(*color, a), width=max(1, round(2 * SS * (1 - p))))
    _merge_fx(canvas, fx, blur=1.5)


def fx_charge_orb(canvas, p: float, x: float, y: float):
    """弓弦蓄力冰晶光球。"""
    if p <= 0:
        return
    fx, d = _fx_layer()
    cx, cy = _c(x, y)
    r = (2 + 6 * p) * SS
    d.ellipse((cx - r * 1.8, cy - r * 1.8, cx + r * 1.8, cy + r * 1.8), fill=(140, 210, 255, int(70 * p)))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 240, 255, int(220 * p)))
    _star(d, cx, cy, r * 1.6, (255, 255, 255, int(230 * p)), points=4, rot=30 * p)
    # converging sparkles
    for k in range(4):
        ang = math.radians(k * 90 + 45 + 90 * p)
        rr = (18 - 14 * p) * SS
        _star(d, cx + math.cos(ang) * rr, cy + math.sin(ang) * rr, 2.6 * SS, (220, 245, 255, int(255 * p)), points=4)
    _merge_fx(canvas, fx, blur=2.0)


def fx_release(canvas, p: float, x: float, y: float):
    """放箭瞬间的冰蓝闪光 + 前向速度线。"""
    if p <= 0 or p >= 1:
        return
    fx, d = _fx_layer()
    a = int(255 * (1 - p))
    cx, cy = _c(x, y)
    for k, dy in enumerate((-5, 0, 5)):
        x0 = cx + (4 + 30 * p) * SS
        x1 = x0 + (16 - 4 * abs(dy) / 5) * SS
        d.line([(x0, cy + dy * SS), (x1, cy + dy * SS)], fill=(210, 240, 255, a), width=2 * SS if dy == 0 else SS)
    _merge_fx(canvas, fx, blur=0.8)
    fx_impact(canvas, p, x + 2, y, color=(170, 225, 255), size=10)


def fx_frost_burst(canvas, p: float, x: float, y: float):
    """枪尖冰霜爆裂环。"""
    if p <= 0 or p >= 1:
        return
    fx, d = _fx_layer()
    a = int(255 * (1 - p))
    cx, cy = _c(x, y)
    r = (6 + 18 * _ease_out(p)) * SS
    d.ellipse((cx - r, cy - r * 0.6, cx + r, cy + r * 0.6), outline=(190, 235, 255, a), width=max(1, round(3 * SS * (1 - p))))
    for k in range(6):
        ang = math.radians(k * 60)
        _star(d, cx + math.cos(ang) * r, cy + math.sin(ang) * r * 0.6, 3 * SS * (1 - p * 0.5), (240, 250, 255, a), points=6, inner=0.45)
    _merge_fx(canvas, fx, blur=1.5)


def fx_thrust_lines(canvas, p: float, y: float):
    if p <= 0 or p >= 1:
        return
    fx, d = _fx_layer()
    a = int(200 * (1 - p))
    for k, dy in enumerate((-10, -3, 4, 11)):
        x1 = (CENTER_X - 18 - 6 * k % 3) + ORIGIN
        x0 = x1 - (14 + 6 * (k % 2))
        d.line([(x0 * SS, (y + dy + ORIGIN) * SS), (x1 * SS, (y + dy + ORIGIN) * SS)], fill=(255, 255, 255, a), width=SS)
    _merge_fx(canvas, fx)


def fx_dust(canvas, p: float, x: float, y: float, n=3):
    if p <= 0 or p >= 1:
        return
    fx, d = _fx_layer()
    a = int(200 * (1 - p))
    for k in range(n):
        ox = x - k * 9 - 12 * p
        oy = y - 3 * p * (k + 1)
        r = (3 + 4 * p + k) * SS
        cx, cy = _c(ox, oy)
        d.ellipse((cx - r, cy - r * 0.75, cx + r, cy + r * 0.75), fill=(245, 250, 255, a))
    _merge_fx(canvas, fx, blur=1.0)


def fx_sweep_ring(canvas, p: float):
    """驯鹿冲锋横扫：环绕金色弧光（对应原版 cavalrySweep 扇形判定）。"""
    if p <= 0 or p >= 1:
        return
    fx, d = _fx_layer()
    a = int(240 * (1 - _ease_in(p)))
    cx, cy = _c(CENTER_X, FOOT_Y - 22)
    end = -150 + 300 * _ease_out(min(1, p * 1.4))
    _arc_band(d, cx, cy, 44 * SS, 34 * SS, -150, end, (255, 214, 92, a))
    _arc_band(d, cx, cy, 41 * SS, 37 * SS, -140, end - 8, (255, 252, 220, a))
    _merge_fx(canvas, fx, blur=1.8)


def fx_bell_ring(canvas, p: float, x: float, y: float):
    """待机小铃铛光点（胡桃夹子）。"""
    if p <= 0 or p >= 1:
        return
    fx, d = _fx_layer()
    a = int(200 * math.sin(p * math.pi))
    cx, cy = _c(x, y)
    _star(d, cx, cy, 3 * SS, (255, 236, 140, a), points=4, rot=40 * p)
    _merge_fx(canvas, fx, blur=0.8)


# ---------------------------------------------------------------- choreography

def render_frame(body: Image.Image, s_idx: int, act: str, i: int, n: int) -> Image.Image:
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    bw, bh = body.size
    t = i / n  # loop-safe for idle; attack ends just before 1.0
    if act == "zhan" or act == "static":
        if act == "static":
            _place_body(canvas, body)
            return canvas
        w = math.sin(2 * math.pi * t)
        if s_idx == 3:
            # rocking-horse idle: hooves planted at rear, gentle bob & pitch
            _place_body(canvas, body, dy=-1.5 * max(0.0, w), rot=2.5 * w, sy=1 + 0.015 * w, pivot_x_frac=0.35)
        else:
            _place_body(canvas, body, rot=1.2 * math.sin(2 * math.pi * t + 0.6), sy=1 + 0.03 * w, sx=1 - 0.02 * w)
            if s_idx == 2:
                fx_bell_ring(canvas, _seg(t, 0.15, 0.75), CENTER_X + bw * 0.42, FOOT_Y - bh * 0.55)
        return canvas

    # ------------------------------------------------ attack
    t = i / max(1, n - 1)  # include an exact rest pose on the final frame
    if s_idx == 0:  # 姜饼糖兵：蓄力后仰 -> 劈砍 -> 收势；原版伤害判定约 500ms/600ms 时生效
        a = _seg(t, 0.0, 0.32)
        s = _seg(t, 0.32, 0.46)
        r = _seg(t, 0.46, 1.0)
        if t < 0.32:
            e = _ease_out(a)
            _place_body(canvas, body, dx=-4 * e, rot=-11 * e, sx=1 + 0.05 * e, sy=1 - 0.05 * e)
        elif t < 0.46:
            e = _ease_in(s)
            _place_body(canvas, body, dx=-4 + 14 * e, rot=-11 + 25 * e, sx=1.05 + 0.05 * e, sy=0.95, bright=1 + 0.18 * e)
        else:
            e = _ease_out(r)
            _place_body(canvas, body, dx=10 * (1 - e), rot=14 * (1 - e), sx=1 + 0.1 * (1 - e), sy=1 - 0.05 * (1 - e),
                        bright=1 + 0.18 * (1 - e) ** 2)
        fx_candy_slash(canvas, _seg(t, 0.34, 0.72))
        fx_impact(canvas, _seg(t, 0.42, 0.66), 80, 46, size=13)
        return canvas

    if s_idx == 1:  # 雪球精灵：0-650ms 拉弓蓄力（原逻辑分两段播放），650ms 放箭，后坐 -> 收势
        rel = 0.65
        if t < rel:
            e = _ease_out(_seg(t, 0.0, 0.5))
            _place_body(canvas, body, dx=-3 * e, rot=-5 * e, sx=1 - 0.03 * e, sy=1 + 0.03 * e)
            fx_charge_orb(canvas, _seg(t, 0.1, rel), CENTER_X + bw * 0.46 - 3 * e, FOOT_Y - bh * 0.6)
        else:
            k = _seg(t, rel, rel + 0.08)
            r = _seg(t, rel + 0.08, 1.0)
            if k < 1:
                _place_body(canvas, body, dx=-3 - 4 * k, rot=-5 - 3 * k, bright=1 + 0.15 * k)
            else:
                e = _ease_out(r)
                _place_body(canvas, body, dx=-7 * (1 - e), rot=-8 * (1 - e), bright=1 + 0.15 * (1 - e) ** 2)
            fx_release(canvas, _seg(t, rel, rel + 0.25), CENTER_X + bw * 0.46, FOOT_Y - bh * 0.6)
        return canvas

    if s_idx == 2:  # 胡桃夹子：瞄准 90ms -> 后撤蓄力 270ms -> 突刺 120ms -> 回位 90ms（与冰晶长矛 RS 缓动同步）
        aim, pull, thrust, back = 0.135, 0.54, 0.72, 0.855
        if t < aim:
            e = _ease_out(_seg(t, 0, aim))
            _place_body(canvas, body, rot=-2 * e)
        elif t < pull:
            e = _ease_out(_seg(t, aim, pull))
            _place_body(canvas, body, dx=-5 * e, rot=-2 - 7 * e, sx=1 + 0.04 * e, sy=1 - 0.04 * e)
        elif t < thrust:
            e = _ease_in(_seg(t, pull, thrust))
            _place_body(canvas, body, dx=-5 + 14 * e, rot=-9 + 20 * e, sx=1.04 + 0.06 * e, sy=0.96, bright=1 + 0.15 * e)
            fx_thrust_lines(canvas, _seg(t, pull, thrust + 0.1), FOOT_Y - bh * 0.45)
        else:
            e = _ease_out(_seg(t, thrust, 1.0))
            _place_body(canvas, body, dx=9 * (1 - e), rot=11 * (1 - e), sx=1 + 0.1 * (1 - e), sy=1 - 0.04 * (1 - e),
                        bright=1 + 0.15 * (1 - e) ** 2)
        fx_frost_burst(canvas, _seg(t, thrust - 0.05, 1.0), CENTER_X + bw * 0.5 + 6, FOOT_Y - bh * 0.45)
        return canvas

    # s_idx == 3 驯鹿骑手：扬蹄 -> 冲锋横扫（原逻辑 150ms 判定）-> 回位
    rear, charge = 0.22, 0.55
    if t < rear:
        e = _ease_out(_seg(t, 0, rear))
        _place_body(canvas, body, dx=-3 * e, rot=-14 * e, pivot_x_frac=0.25)
    elif t < charge:
        e = _ease_out(_seg(t, rear, charge))
        _place_body(canvas, body, dx=-3 + 15 * e, rot=-14 + 20 * e, sx=1 + 0.06 * e, pivot_x_frac=0.25, bright=1 + 0.12 * e)
        fx_dust(canvas, _seg(t, rear, charge + 0.2), CENTER_X - bw * 0.3, FOOT_Y - 2)
        fx_thrust_lines(canvas, _seg(t, rear, charge + 0.15), FOOT_Y - bh * 0.5)
    else:
        e = _ease_out(_seg(t, charge, 1.0))
        _place_body(canvas, body, dx=12 * (1 - e), rot=6 * (1 - e), sx=1 + 0.06 * (1 - e), pivot_x_frac=0.25,
                    bright=1 + 0.12 * (1 - e) ** 2)
        fx_dust(canvas, _seg(t, rear, charge + 0.2), CENTER_X - bw * 0.3, FOOT_Y - 2)
    fx_sweep_ring(canvas, _seg(t, 0.2, 0.7))
    return canvas


def render_static_card(body: Image.Image, size: int = 80) -> Image.Image:
    """手牌/卡槽静态图：80×80，身体 ~60px，底部留出等级数字位置。"""
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    k = min(58 / body.width, 58 / body.height)
    b = body.resize((max(1, round(body.width * k)), max(1, round(body.height * k))), Image.Resampling.LANCZOS)
    canvas.paste(b, ((size - b.width) // 2, size - 8 - b.height), b)
    return canvas
