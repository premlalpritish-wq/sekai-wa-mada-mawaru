"""vfx_v6.py — Bespoke Stylized Anime Logo, Mincho Typography, Highlight-First White-Out & Matte Engine.

Restrained theatrical finishing for Sekai wa Mada Mawaru (世界はまだ回る):
  - Shippori Mincho OFL (SemiBold/Regular) for Japanese theatrical editorial contrast,
    paired with Segoe UI (tracked English) and Georgia Italic (subtitles).
  - Bespoke "Turning World" vector emblem: broken 285-degree orbital ring with subtle
    compass/clock hair ticks, pierced upper-right by a tapered gold contrail + 4-point star spark.
  - Two unified logo lockup modes:
      * light_card: Luminous warm porcelain (#F5F6FA) acetate card with subtle ~4% vignette
                    and nocturnal indigo ink (#182032) + muted warm gold (#B98D46) for Act I.
      * dark_sky:   Inverted pearl-white (#FBF9F5) + pale gold (#E6C285) compact lockup
                    with reinforced dual-pass drop shadow for Act V starry sky finale.
  - highlight_white_transition(): nonlinear highlight-first exposure & wide optical bloom
    so catchlights/streetlamps blow out first and materialize first (zero milky grey sludge).
  - optical_white_bloom(): chorus drop peak using the exact same highlight-first curve.
  - apply_letterbox(): pure #000000 top/bottom theatrical bars.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FRAME_W = 1920
FRAME_H = 1080

FONTS_DIR = Path(__file__).resolve().parent / "fonts"
FONT_JP = r"C:\Windows\Fonts\YuGothM.ttc"
FONT_SANS = r"C:\Windows\Fonts\segoeui.ttf"
FONT_SANS_LIGHT = r"C:\Windows\Fonts\segoeuil.ttf"
FONT_SERIF_IT = r"C:\Windows\Fonts\georgiai.ttf"

_MINCHO_REG = FONTS_DIR / "ShipporiMincho-Regular.ttf"
_MINCHO_SB = FONTS_DIR / "ShipporiMincho-SemiBold.ttf"
FONT_JP_MINCHO_REG = str(_MINCHO_REG) if _MINCHO_REG.exists() else FONT_JP
FONT_JP_MINCHO_SB = str(_MINCHO_SB) if _MINCHO_SB.exists() else FONT_JP
FONT_ROM = FONT_SANS_LIGHT if Path(FONT_SANS_LIGHT).exists() else FONT_SANS

# Light-card (Act I warm porcelain acetate) palette — RGB tuples.
PORCELAIN_RGB = (245, 246, 250)      # #F5F6FA
PORCELAIN_BGR = (250.0, 246.0, 245.0)
LIGHT_INK_MAIN = (24, 32, 50)        # #182032 deep nocturnal indigo-slate
LIGHT_INK_ROM = (42, 54, 74)         # #2A364A crisp tracked romaji
LIGHT_INK_ENG = (74, 86, 106)        # #4A566A editorial italic subtitle
LIGHT_GOLD = (182, 138, 66)          # #B68A42 muted antique warm gold

# Dark-sky (Act V starry finale & credits) palette — RGB tuples.
INK_WHITE = (251, 249, 245)          # #FBF9F5 luminous pearl white
INK_WARM_SUB = (234, 230, 224)       # #EAE6E0
ACCENT_GOLD_RGB = (230, 194, 133)    # #E6C285 pale gold

# Reinforced tight natural dual-pass drop shadow + subtle glyph-shaped feather halo.
SHADOW_TIGHT_STR = 0.88
SHADOW_TIGHT_SIGMA = 1.8
SHADOW_TIGHT_OFFSET = (1.5, 2.0)

SHADOW_SOFT_STR = 0.62
SHADOW_SOFT_SIGMA = 5.2
SHADOW_SOFT_OFFSET = (2.0, 4.0)

SHADOW_FEATHER_STR = 0.28
SHADOW_FEATHER_SIGMA = 10.5


@dataclass(frozen=True)
class CreditSpec:
    credit_id: int
    jp: str
    en: str
    x: int
    y: int
    align: str   # "left" | "right"
    anchor: str  # "top" | "bottom"
    en_is_jp: bool = False


@dataclass(frozen=True)
class LyricSpec:
    lyric_id: int
    jp: str
    en: str
    x: int
    y: int
    align: str  # "left" | "right"


CREDITS: Dict[int, CreditSpec] = {
    1: CreditSpec(1, "原作・企画", "SEKAI WA MADA MAWARU PROJECT", 96, 956, "left", "bottom"),
    2: CreditSpec(2, "オープニングテーマ", "「世界はまだ回る」", 1824, 122, "right", "top", en_is_jp=True),
    3: CreditSpec(3, "キャラクターデザイン", "CHARACTER DESIGN", 96, 956, "left", "bottom"),
    4: CreditSpec(4, "美術監督・色彩設計", "ART & COLOR DIRECTION", 96, 122, "left", "top"),
    5: CreditSpec(5, "撮影監督・編集", "CINEMATOGRAPHY & EDITING", 1824, 976, "right", "bottom"),
    6: CreditSpec(6, "監督・アニメーション制作", "STUDIO MAWARU", 96, 114, "left", "top"),
}

LYRICS: Dict[int, LyricSpec] = {
    1: LyricSpec(1, "改札の向こう側、揺れる影", "Beyond the ticket gate, a swaying shadow", 96, 110, "left"),
    2: LyricSpec(2, "なぜ世界はまだ回るのだろう", "Why does the world still turn?", 1824, 835, "right"),
    3: LyricSpec(3, "どうして風は吹き続けるの", "Why does the wind keep blowing?", 96, 880, "left"),
    4: LyricSpec(4, "私の世界は終わったのに", "Even though my world has ended", 96, 96, "left"),
}

MINI_TITLE_TEXT = "— 世界はまだ回る —"
MINI_TITLE_POS = (int(round(FRAME_W * 0.30)), int(round(FRAME_H * 0.22)))

# Compact dark-sky Grand Title Reveal lifted cleanly above the shooting-star contrail.
TITLE_CX = 960
TITLE_JP_CY = 96
TITLE_ROM_TEXT = "SEKAI WA MADA MAWARU"
TITLE_ENG_TEXT = "— The World Still Turns —"

# Editorial variable-size Japanese title segments: (text, font_role, size_ratio, gap_after_ratio)
_TITLE_SEGMENTS = (
    ("世", "sb", 1.00, 0.04),
    ("界", "sb", 1.00, 0.06),
    ("は", "reg", 0.72, 0.02),
    ("ま", "reg", 0.72, 0.02),
    ("だ", "reg", 0.72, 0.08),
    ("回", "sb", 1.08, 0.03),
    ("る", "sb", 1.02, 0.00),
)

_FONT_CACHE: Dict[Tuple[str, int], ImageFont.FreeTypeFont] = {}
_SPRITE_CACHE: Dict[str, Tuple[np.ndarray, np.ndarray, int, int]] = {}
_PORCELAIN_BG: np.ndarray | None = None
_LOGO_CANVAS_CACHE: Dict[str, Tuple[np.ndarray, np.ndarray, int, int]] = {}


def _clamp01(x: float) -> float:
    return 0.0 if x <= 0.0 else (1.0 if x >= 1.0 else float(x))


def _smoothstep(e0: float, e1: float, x: float) -> float:
    u = _clamp01((x - e0) / max(1e-6, e1 - e0))
    return u * u * (3.0 - 2.0 * u)


def _ease_out_cubic(x: float) -> float:
    inv = 1.0 - _clamp01(x)
    return 1.0 - inv * inv * inv


def _ease_in_out_cubic(x: float) -> float:
    u = _clamp01(x)
    return 4.0 * u * u * u if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 3) * 0.5


def _load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    key = (path, int(size))
    f = _FONT_CACHE.get(key)
    if f is None:
        f = ImageFont.truetype(path, int(size))
        _FONT_CACHE[key] = f
    return f


def _measure_tracked(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont,
                     tracking: float) -> Tuple[float, int, int]:
    if not text:
        return 0.0, 0, 0
    total = 0.0
    min_y = 10**9
    max_y = -10**9
    for i, ch in enumerate(text):
        bb = draw.textbbox((0, 0), ch, font=font)
        total += draw.textlength(ch, font=font)
        if i < len(text) - 1:
            total += tracking
        min_y = min(min_y, bb[1])
        max_y = max(max_y, bb[3])
    return total, int(min_y), int(max_y)


def _draw_tracked(draw: ImageDraw.ImageDraw, x: float, y: float, text: str,
                  font: ImageFont.FreeTypeFont, tracking: float,
                  fill: Tuple[int, int, int, int]) -> None:
    cur_x = float(x)
    for ch in text:
        draw.text((cur_x, y), ch, font=font, fill=fill)
        cur_x += draw.textlength(ch, font=font) + tracking


def _build_shadowed_layer(
    ink_rgba_2x: np.ndarray,
    tight_str: float = SHADOW_TIGHT_STR,
    soft_str: float = SHADOW_SOFT_STR,
    feather_str: float = SHADOW_FEATHER_STR,
    feather_sigma: float = SHADOW_FEATHER_SIGMA,
) -> Tuple[np.ndarray, np.ndarray]:
    """Downsample 2x RGBA ink via INTER_AREA and apply dual-pass shadow + feather halo."""
    h2, w2 = ink_rgba_2x.shape[:2]
    w1, h1 = max(1, w2 // 2), max(1, h2 // 2)
    ink_1x = cv2.resize(
        ink_rgba_2x.astype(np.float32), (w1, h1), interpolation=cv2.INTER_AREA
    )
    ink_a = np.clip(ink_1x[:, :, 3] * (1.0 / 255.0), 0.0, 1.0)
    ink_bgr = ink_1x[:, :, 2::-1]

    def _shift(arr: np.ndarray, dx: float, dy: float) -> np.ndarray:
        m = np.array([[1.0, 0.0, dx], [0.0, 1.0, dy]], dtype=np.float32)
        return cv2.warpAffine(
            arr, m, (w1, h1), flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT, borderValue=0.0,
        )

    s_feather = cv2.GaussianBlur(
        ink_a, (0, 0), sigmaX=feather_sigma, sigmaY=feather_sigma,
        borderType=cv2.BORDER_CONSTANT,
    ) * float(feather_str)
    s_soft = cv2.GaussianBlur(
        _shift(ink_a, *SHADOW_SOFT_OFFSET), (0, 0),
        sigmaX=SHADOW_SOFT_SIGMA, sigmaY=SHADOW_SOFT_SIGMA,
        borderType=cv2.BORDER_CONSTANT,
    ) * float(soft_str)
    s_tight = cv2.GaussianBlur(
        _shift(ink_a, *SHADOW_TIGHT_OFFSET), (0, 0),
        sigmaX=SHADOW_TIGHT_SIGMA, sigmaY=SHADOW_TIGHT_SIGMA,
        borderType=cv2.BORDER_CONSTANT,
    ) * float(tight_str)

    sh_a = 1.0 - (1.0 - np.clip(s_feather, 0.0, 1.0)) * (
        1.0 - np.clip(s_soft, 0.0, 1.0)
    ) * (1.0 - np.clip(s_tight, 0.0, 1.0))
    sh_bgr = np.array([10.0, 6.0, 5.0], dtype=np.float32)

    out_a = ink_a + sh_a * (1.0 - ink_a)
    premul_bgr = ink_bgr * ink_a[..., None] + sh_bgr[None, None, :] * (
        sh_a * (1.0 - ink_a)
    )[..., None]
    return premul_bgr.astype(np.float32), out_a.astype(np.float32)


def _downsample_premul(ink_rgba_2x: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Clean 2x -> 1x premultiplied BGR + alpha downsample (zero drop shadow, for light cards)."""
    h2, w2 = ink_rgba_2x.shape[:2]
    w1, h1 = max(1, w2 // 2), max(1, h2 // 2)
    ink_1x = cv2.resize(
        ink_rgba_2x.astype(np.float32), (w1, h1), interpolation=cv2.INTER_AREA
    )
    a = np.clip(ink_1x[:, :, 3] * (1.0 / 255.0), 0.0, 1.0)
    bgr = ink_1x[:, :, 2::-1]
    return (bgr * a[..., None]).astype(np.float32), a.astype(np.float32)


def _composite_premul(
    frame_f32: np.ndarray,
    premul_bgr: np.ndarray,
    alpha_01: np.ndarray,
    x0: int,
    y0: int,
    opacity: float = 1.0,
) -> np.ndarray:
    op = float(np.clip(opacity, 0.0, 1.0))
    if op <= 1e-4:
        return frame_f32
    fh, fw = frame_f32.shape[:2]
    sh, sw = premul_bgr.shape[:2]
    dx0, dy0 = max(0, x0), max(0, y0)
    dx1, dy1 = min(fw, x0 + sw), min(fh, y0 + sh)
    if dx1 <= dx0 or dy1 <= dy0:
        return frame_f32
    sx0, sy0 = dx0 - x0, dy0 - y0
    sx1, sy1 = sx0 + (dx1 - dx0), sy0 + (dy1 - dy0)
    roi = frame_f32[dy0:dy1, dx0:dx1]
    a = (alpha_01[sy0:sy1, sx0:sx1] * op)[..., None]
    p = premul_bgr[sy0:sy1, sx0:sx1] * op
    roi[:] = p + roi * (1.0 - a)
    return frame_f32


def _get_porcelain_bg() -> np.ndarray:
    """Cached warm porcelain (#F5F6FA) acetate canvas with whisper-soft ~4% radial edge vignette."""
    global _PORCELAIN_BG
    if _PORCELAIN_BG is not None:
        return _PORCELAIN_BG
    yy, xx = np.mgrid[0:FRAME_H, 0:FRAME_W].astype(np.float32)
    nx = (xx - FRAME_W * 0.5) / (FRAME_W * 0.5)
    ny = (yy - FRAME_H * 0.5) / (FRAME_H * 0.5)
    r = np.sqrt(nx * nx * 0.85 + ny * ny * 1.15)
    vig = np.clip((r - 0.35) / 1.05, 0.0, 1.0) ** 1.6
    # Subtle warm-cool center to delicate parchment corner (~4.5% darker corners).
    center = np.array([250.0, 246.0, 245.0], dtype=np.float32)  # BGR for #F5F6FA
    corner = np.array([237.0, 234.0, 232.0], dtype=np.float32)
    bg = center[None, None, :] * (1.0 - vig[..., None]) + corner[None, None, :] * vig[..., None]
    _PORCELAIN_BG = bg.astype(np.float32)
    return _PORCELAIN_BG


def _get_credit_sprite(credit_id: int) -> Tuple[np.ndarray, np.ndarray, int, int]:
    key = f"credit_{credit_id}"
    cached = _SPRITE_CACHE.get(key)
    if cached is not None:
        return cached
    spec = CREDITS[credit_id]
    pad = 40
    s = 2

    f_jp = _load_font(FONT_JP_MINCHO_SB, 20 * s)
    f_en = _load_font(FONT_JP_MINCHO_SB if spec.en_is_jp else FONT_SANS, (28 if spec.en_is_jp else 24) * s)
    tr_jp = 3.0 * s
    tr_en = (3.8 if spec.en_is_jp else 3.0) * s

    tmp_draw = ImageDraw.Draw(Image.new("RGBA", (8, 8), (0, 0, 0, 0)))
    w_jp, jp_t, jp_b = _measure_tracked(tmp_draw, spec.jp, f_jp, tr_jp)
    w_en, en_t, en_b = _measure_tracked(tmp_draw, spec.en, f_en, tr_en)

    content_w = int(np.ceil(max(w_jp, w_en)))
    gap_rule = 8 * s
    gap_en = 10 * s
    h_jp = jp_b - jp_t
    h_en = en_b - en_t
    rule_h = max(2, int(round(1.3 * s)))
    content_h = h_jp + gap_rule + rule_h + gap_en + h_en

    cw2 = content_w + 2 * pad * s
    ch2 = content_h + 2 * pad * s
    cw2 += cw2 % 2
    ch2 += ch2 % 2

    canvas = Image.new("RGBA", (cw2, ch2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    base_x_left = pad * s
    base_x_right = base_x_left + content_w
    jp_x = base_x_left if spec.align == "left" else (base_x_right - w_jp)
    en_x = base_x_left if spec.align == "left" else (base_x_right - w_en)

    cur_y = pad * s
    _draw_tracked(draw, jp_x, cur_y - jp_t, spec.jp, f_jp, tr_jp, (*INK_WARM_SUB, 246))
    cur_y += h_jp + gap_rule

    rule_w = int(round(min(content_w, 58 * s)))
    rx0 = base_x_left if spec.align == "left" else (base_x_right - rule_w)
    draw.rectangle([rx0, cur_y, rx0 + rule_w, cur_y + rule_h - 1], fill=(*ACCENT_GOLD_RGB, 218))
    cur_y += rule_h + gap_en

    _draw_tracked(draw, en_x, cur_y - en_t, spec.en, f_en, tr_en, (*INK_WHITE, 255))

    premul, alpha = _build_shadowed_layer(np.asarray(canvas))
    w1, h1 = premul.shape[1], premul.shape[0]
    x0 = (spec.x - pad) if spec.align == "left" else (spec.x + pad - w1)
    y0 = (spec.y - pad) if spec.anchor == "top" else (spec.y + pad - h1)
    res = (premul, alpha, int(x0), int(y0))
    _SPRITE_CACHE[key] = res
    return res


def _get_lyric_sprite(lyric_id: int) -> Tuple[np.ndarray, np.ndarray, int, int]:
    key = f"lyric_{lyric_id}"
    cached = _SPRITE_CACHE.get(key)
    if cached is not None:
        return cached
    spec = LYRICS[lyric_id]
    pad = 40
    s = 2

    f_jp = _load_font(FONT_JP_MINCHO_SB, 32 * s)
    f_en = _load_font(FONT_SERIF_IT, 18 * s)
    tr_jp = 2.8 * s
    tr_en = 0.7 * s

    tmp_draw = ImageDraw.Draw(Image.new("RGBA", (8, 8), (0, 0, 0, 0)))
    w_jp, jp_t, jp_b = _measure_tracked(tmp_draw, spec.jp, f_jp, tr_jp)
    w_en, en_t, en_b = _measure_tracked(tmp_draw, spec.en, f_en, tr_en)

    content_w = int(np.ceil(max(w_jp, w_en)))
    h_jp = jp_b - jp_t
    h_en = en_b - en_t
    gap_rule = 8 * s
    gap_en = 8 * s
    rule_h = max(2, int(round(1.2 * s)))
    content_h = h_jp + gap_rule + rule_h + gap_en + h_en

    cw2 = content_w + 2 * pad * s
    ch2 = content_h + 2 * pad * s
    cw2 += cw2 % 2
    ch2 += ch2 % 2

    canvas = Image.new("RGBA", (cw2, ch2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    base_x_left = pad * s
    base_x_right = base_x_left + content_w
    jp_x = base_x_left if spec.align == "left" else (base_x_right - w_jp)
    en_x = base_x_left if spec.align == "left" else (base_x_right - w_en)

    cur_y = pad * s
    _draw_tracked(draw, jp_x, cur_y - jp_t, spec.jp, f_jp, tr_jp, (*INK_WHITE, 255))
    cur_y += h_jp + gap_rule

    rule_w = int(round(48 * s))
    rx0 = base_x_left if spec.align == "left" else (base_x_right - rule_w)
    draw.rectangle([rx0, cur_y, rx0 + rule_w, cur_y + rule_h - 1], fill=(*ACCENT_GOLD_RGB, 212))
    cur_y += rule_h + gap_en

    _draw_tracked(draw, en_x, cur_y - en_t, spec.en, f_en, tr_en, (*INK_WARM_SUB, 242))

    premul, alpha = _build_shadowed_layer(np.asarray(canvas))
    w1 = premul.shape[1]
    x0 = (spec.x - pad) if spec.align == "left" else (spec.x + pad - w1)
    y0 = spec.y - pad
    res = (premul, alpha, int(x0), int(y0))
    _SPRITE_CACHE[key] = res
    return res


def _get_mini_title_sprite() -> Tuple[np.ndarray, np.ndarray, int, int]:
    key = "mini_title"
    cached = _SPRITE_CACHE.get(key)
    if cached is not None:
        return cached
    pad = 40
    s = 2
    f_jp = _load_font(FONT_JP_MINCHO_SB, 28 * s)
    tr = 3.2 * s
    tmp_draw = ImageDraw.Draw(Image.new("RGBA", (8, 8), (0, 0, 0, 0)))
    tw, tt, tb = _measure_tracked(tmp_draw, MINI_TITLE_TEXT, f_jp, tr)
    th = tb - tt
    cw2 = int(np.ceil(tw)) + 2 * pad * s
    ch2 = th + 2 * pad * s
    cw2 += cw2 % 2
    ch2 += ch2 % 2
    canvas = Image.new("RGBA", (cw2, ch2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    _draw_tracked(draw, pad * s, pad * s - tt, MINI_TITLE_TEXT, f_jp, tr, (*INK_WHITE, 245))
    premul, alpha = _build_shadowed_layer(
        np.asarray(canvas), tight_str=0.80, soft_str=0.55, feather_str=0.22, feather_sigma=9.5
    )
    h1, w1 = premul.shape[:2]
    x0 = int(round(MINI_TITLE_POS[0] - w1 * 0.5))
    y0 = int(round(MINI_TITLE_POS[1] - h1 * 0.5))
    res = (premul, alpha, x0, y0)
    _SPRITE_CACHE[key] = res
    return res


# ---------------------------------------------------------------------------
# Bespoke "Turning World" Stylized Anime Logo Engine (Act I + Act V Bookend)
# ---------------------------------------------------------------------------

def _draw_tapered_divider(
    cx: int,
    cy: int,
    half_w: int,
    gold_rgb: Tuple[int, int, int],
    diamond_rgb: Tuple[int, int, int],
    w2: int,
    h2: int,
    s: int,
    alpha_scale: float = 1.0,
) -> Image.Image:
    rgba = np.zeros((h2, w2, 4), dtype=np.uint8)
    x_idx = np.arange(w2, dtype=np.float32)
    dist = np.abs(x_idx - float(cx))
    fade = np.clip(1.0 - dist / max(1.0, float(half_w)), 0.0, 1.0) ** 0.72
    gap_center = np.clip((dist - 10.0 * s) / (6.0 * s), 0.0, 1.0)
    line_a = (fade * gap_center * 228.0 * float(np.clip(alpha_scale, 0.0, 1.0))).astype(np.uint8)
    half_th = max(1, int(round(1.05 * s)))
    for dy in range(-half_th, half_th + 1):
        yy = cy + dy
        if 0 <= yy < h2:
            rgba[yy, :, 0] = gold_rgb[0]
            rgba[yy, :, 1] = gold_rgb[1]
            rgba[yy, :, 2] = gold_rgb[2]
            rgba[yy, :, 3] = line_a
    img = Image.fromarray(rgba, mode="RGBA")
    draw = ImageDraw.Draw(img)
    dr = 4.2 * s
    da = int(round(248 * float(np.clip(alpha_scale, 0.0, 1.0))))
    draw.polygon(
        [(cx, cy - dr), (cx + dr, cy), (cx, cy + dr), (cx - dr, cy)],
        fill=(*diamond_rgb, da),
    )
    return img


def _draw_emblem_2x(
    w2: int,
    h2: int,
    cx: float,
    cy: float,
    ring_r: float,
    gold_rgb: Tuple[int, int, int],
    spark_rgb: Tuple[int, int, int],
    s: int,
    arc_u: float,
    star_u: float,
    spark_pulse: float = 1.0,
) -> Image.Image:
    """Draw clean parametric upper-crescent orbital arc (162 -> 314 deg) + contrail + 4-pt star.

    Splitting parametrically cleanly ABOVE the subtitle band eliminates any bottom mask stub,
    and cosine alpha tapers soften both endpoints naturally.
    """
    layer = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    arc_u = _clamp01(arc_u)
    star_u = _clamp01(star_u)

    if arc_u > 0.01:
        start_deg = 162.0   # lower-left cleanly above subtitle hairline
        end_deg = 314.0     # upper-right opening pierced by gold contrail & star
        full_sweep = end_deg - start_deg
        sweep_deg = full_sweep * arc_u
        n_seg = max(24, int(round(140 * arc_u)))
        inner_r = ring_r * 0.918
        outer_w = max(2, int(round(1.9 * s)))
        inner_w = max(1, int(round(0.95 * s)))

        pts_outer = []
        pts_inner = []
        for i in range(n_seg + 1):
            ang = math.radians(start_deg + sweep_deg * (i / n_seg))
            pts_outer.append((cx + math.cos(ang) * ring_r, cy + math.sin(ang) * ring_r))
            pts_inner.append((cx + math.cos(ang) * inner_r, cy + math.sin(ang) * inner_r))

        base_outer_a = 218.0 * min(1.0, arc_u * 1.45)
        base_inner_a = 96.0 * min(1.0, arc_u * 1.25)
        for i in range(n_seg):
            frac = (i + 0.5) / n_seg
            # Smooth cosine alpha taper on start tip (0..10%) and settled end tip (92..100%)
            taper_in = 0.5 * (1.0 - math.cos(math.pi * _clamp01(frac / 0.10))) if frac < 0.10 else 1.0
            taper_out = (0.5 * (1.0 + math.cos(math.pi * _clamp01((frac - 0.91) / 0.09)))) if (arc_u > 0.85 and frac > 0.91) else 1.0
            tp = taper_in * taper_out
            draw.line([pts_outer[i], pts_outer[i + 1]], fill=(*gold_rgb, int(round(base_outer_a * tp))), width=outer_w)
            draw.line([pts_inner[i], pts_inner[i + 1]], fill=(*gold_rgb, int(round(base_inner_a * tp))), width=inner_w)

        # Two delicate compass/clock hair ticks (left 180 deg, top 270 deg — none near subtitles)
        for tick_deg in (180.0, 270.0):
            if start_deg + 8.0 <= tick_deg <= start_deg + sweep_deg - 4.0:
                ang = math.radians(tick_deg)
                r0, r1 = ring_r - 5.5 * s, ring_r + 5.5 * s
                draw.line(
                    [(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0),
                     (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)],
                    fill=(*gold_rgb, 118),
                    width=max(1, int(round(1.15 * s))),
                )

        # Leading bead gliding along the tip during draw-on
        if 0.04 < arc_u < 0.97:
            ex, ey = pts_outer[-1]
            br = 3.0 * s
            draw.ellipse([ex - br, ey - br, ex + br, ey + br], fill=(*spark_rgb, int(round(225 * (1.0 - arc_u * 0.35)))))

    # Contrail streak piercing upper-right opening + breathing 4-point star spark
    if star_u > 0.01:
        ang_star = math.radians(-38.0)
        sx = cx + math.cos(ang_star) * (ring_r * 1.04)
        sy = cy + math.sin(ang_star) * (ring_r * 1.04)
        trail_len = ring_r * 0.92 * star_u
        ux, uy = math.cos(math.radians(-26.0)), math.sin(math.radians(-26.0))
        n_t = 36
        for i in range(n_t):
            f0 = i / n_t
            f1 = (i + 1) / n_t
            c0 = math.sin(f0 * math.pi) * (ring_r * 0.045)
            c1 = math.sin(f1 * math.pi) * (ring_r * 0.045)
            p0 = (sx - ux * trail_len * (1.0 - f0), sy - uy * trail_len * (1.0 - f0) - c0)
            p1 = (sx - ux * trail_len * (1.0 - f1), sy - uy * trail_len * (1.0 - f1) - c1)
            a_seg = int(round(235 * (f1 ** 1.65) * star_u))
            w_seg = max(1, int(round((0.65 + 1.65 * f1) * s)))
            draw.line([p0, p1], fill=(*gold_rgb, a_seg), width=w_seg)

        p = float(spark_pulse) * (0.45 + 0.55 * _ease_out_cubic(star_u))
        arm_long = ring_r * 0.148 * p
        arm_short = ring_r * 0.022 * p
        sa = int(round(250 * min(1.0, star_u * 1.35)))
        star_pts = [
            (sx, sy - arm_long),
            (sx + arm_short, sy - arm_short),
            (sx + arm_long, sy),
            (sx + arm_short, sy + arm_short),
            (sx, sy + arm_long),
            (sx - arm_short, sy + arm_short),
            (sx - arm_long, sy),
            (sx - arm_short, sy - arm_short),
        ]
        draw.polygon(star_pts, fill=(*spark_rgb, sa))
        cr = ring_r * 0.032 * p
        draw.ellipse([sx - cr, sy - cr, sx + cr, sy + cr], fill=(*gold_rgb, int(round(sa * 0.55))))
        pr = ring_r * 0.015 * p
        draw.ellipse([sx - pr, sy - pr, sx + pr, sy + pr], fill=(*spark_rgb, sa))

    return layer


def _render_editorial_jp_2x(
    cx: float,
    cy: float,
    base_size_1x: float,
    extra_tracking_1x: float,
    ink_rgb: Tuple[int, int, int],
    w2: int,
    h2: int,
    s: int,
) -> Image.Image:
    """Render variable-size Shippori Mincho editorial lockup: 世界 はまだ 回る."""
    canvas = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    # Measure each glyph and compute vertical midline alignment so smaller kana float gracefully.
    measured = []
    total_w = 0.0
    max_kanji_h = 0.0
    for idx, (ch, role, sz_ratio, gap_ratio) in enumerate(_TITLE_SEGMENTS):
        fp = FONT_JP_MINCHO_SB if role == "sb" else FONT_JP_MINCHO_REG
        f = _load_font(fp, int(round(base_size_1x * sz_ratio * s)))
        bb = draw.textbbox((0, 0), ch, font=f)
        adv = draw.textlength(ch, font=f)
        gh = bb[3] - bb[1]
        if role == "sb":
            max_kanji_h = max(max_kanji_h, gh)
        gap = (base_size_1x * gap_ratio + extra_tracking_1x) * s if idx < len(_TITLE_SEGMENTS) - 1 else 0.0
        measured.append((ch, f, bb[1], gh, adv, gap, role))
        total_w += adv + gap

    cur_x = cx - total_w * 0.5
    for ch, f, top_b, gh, adv, gap, role in measured:
        # Center smaller kana slightly lower than pure midline for natural Mincho baseline harmony.
        y_bias = (max_kanji_h * 0.04) if role == "reg" else 0.0
        gy = cy - gh * 0.5 - top_b + y_bias
        draw.text((cur_x, gy), ch, font=f, fill=(*ink_rgb, 255))
        cur_x += adv + gap
    return canvas


def _get_static_sub_layer(mode: str, base_jp: float, div_y_rel: int, rom_y_rel: int, eng_y_rel: int,
                          w2: int, h2: int, s: int) -> Image.Image:
    """Render static tapered divider + tracked romaji + italic English subtitle at 2x."""
    if mode == "light_card":
        gold = LIGHT_GOLD
        dia = LIGHT_INK_MAIN
        rom_col = LIGHT_INK_ROM
        eng_col = LIGHT_INK_ENG
        f_rom = _load_font(FONT_ROM, int(round(19 * s)))
        tr_rom = 7.4 * s
        f_eng = _load_font(FONT_SERIF_IT, int(round(21 * s)))
        tr_eng = 1.6 * s
        div_half = int(round(260 * s))
    else:
        gold = ACCENT_GOLD_RGB
        dia = INK_WHITE
        rom_col = INK_WHITE
        eng_col = INK_WARM_SUB
        f_rom = _load_font(FONT_ROM, int(round(17 * s)))
        tr_rom = 6.2 * s
        f_eng = _load_font(FONT_SERIF_IT, int(round(16 * s)))
        tr_eng = 1.2 * s
        div_half = int(round(195 * s))

    canvas = _draw_tapered_divider(w2 // 2, div_y_rel * s, div_half, gold, dia, w2, h2, s, alpha_scale=1.0)
    draw = ImageDraw.Draw(canvas)
    w_rom, r_t, r_b = _measure_tracked(draw, TITLE_ROM_TEXT, f_rom, tr_rom)
    w_eng, e_t, e_b = _measure_tracked(draw, TITLE_ENG_TEXT, f_eng, tr_eng)
    _draw_tracked(draw, (w2 - w_rom) * 0.5, rom_y_rel * s - (r_b - r_t) * 0.5 - r_t,
                  TITLE_ROM_TEXT, f_rom, tr_rom, (*rom_col, 246))
    _draw_tracked(draw, (w2 - w_eng) * 0.5, eng_y_rel * s - (e_b - e_t) * 0.5 - e_t,
                  TITLE_ENG_TEXT, f_eng, tr_eng, (*eng_col, 232))
    return canvas


def _get_light_title_static() -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Cached 1x premul/alpha sprites for the light porcelain card (jp_final, sub_final)."""
    if "light_jp_pre" in _LOGO_CANVAS_CACHE:
        return (
            _LOGO_CANVAS_CACHE["light_jp_pre"],
            _LOGO_CANVAS_CACHE["light_jp_a"],
            _LOGO_CANVAS_CACHE["light_sub_pre"],
            _LOGO_CANVAS_CACHE["light_sub_a"],
        )
    s = 2
    rw, rh = 1180, 440
    w2, h2 = rw * s, rh * s
    jp_img = _render_editorial_jp_2x(w2 * 0.5, 198 * s, 94.0, 0.0, LIGHT_INK_MAIN, w2, h2, s)
    sub_img = _get_static_sub_layer("light_card", 94.0, 272, 310, 348, w2, h2, s)
    jp_pre, jp_a = _downsample_premul(np.asarray(jp_img))
    sub_pre, sub_a = _downsample_premul(np.asarray(sub_img))
    _LOGO_CANVAS_CACHE["light_jp_pre"] = jp_pre
    _LOGO_CANVAS_CACHE["light_jp_a"] = jp_a
    _LOGO_CANVAS_CACHE["light_sub_pre"] = sub_pre
    _LOGO_CANVAS_CACHE["light_sub_a"] = sub_a
    return jp_pre, jp_a, sub_pre, sub_a


def _get_dark_title_static() -> Tuple[Tuple[np.ndarray, np.ndarray], Tuple[np.ndarray, np.ndarray]]:
    """Cached 1x shadowed premul/alpha sprites for the compact Act V dark-sky title."""
    if "dark_jp" in _SPRITE_CACHE:
        return _SPRITE_CACHE["dark_jp"][:2], _SPRITE_CACHE["dark_sub"][:2]
    s = 2
    rw, rh = 760, 280
    w2, h2 = rw * s, rh * s
    jp_img = _render_editorial_jp_2x(w2 * 0.5, 96 * s, 50.0, 0.0, INK_WHITE, w2, h2, s)
    sub_img = _get_static_sub_layer("dark_sky", 50.0, 148, 174, 200, w2, h2, s)
    jp_pre, jp_a = _build_shadowed_layer(np.asarray(jp_img), tight_str=0.88, soft_str=0.62, feather_str=0.28, feather_sigma=10.5)
    sub_pre, sub_a = _build_shadowed_layer(np.asarray(sub_img), tight_str=0.88, soft_str=0.62, feather_str=0.28, feather_sigma=10.5)
    _SPRITE_CACHE["dark_jp"] = (jp_pre, jp_a, 0, 0)
    _SPRITE_CACHE["dark_sub"] = (sub_pre, sub_a, 0, 0)
    return (jp_pre, jp_a), (sub_pre, sub_a)


def _apply_optical_blur_premul(premul_bgr: np.ndarray, alpha_01: np.ndarray, sigma: float) -> Tuple[np.ndarray, np.ndarray]:
    if sigma <= 0.15:
        return premul_bgr, alpha_01
    p_b = cv2.GaussianBlur(premul_bgr, (0, 0), sigmaX=sigma, sigmaY=sigma, borderType=cv2.BORDER_CONSTANT)
    a_b = cv2.GaussianBlur(alpha_01, (0, 0), sigmaX=sigma, sigmaY=sigma, borderType=cv2.BORDER_CONSTANT)
    return p_b, a_b


def _scale_layer_center(premul_bgr: np.ndarray, alpha_01: np.ndarray, scale: float) -> Tuple[np.ndarray, np.ndarray]:
    if abs(scale - 1.0) <= 1e-4:
        return premul_bgr, alpha_01
    h, w = premul_bgr.shape[:2]
    cx, cy = w * 0.5, h * 0.5
    m = np.array([[scale, 0.0, cx * (1.0 - scale)], [0.0, scale, cy * (1.0 - scale)]], dtype=np.float32)
    p_s = cv2.warpAffine(premul_bgr, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0)
    a_s = cv2.warpAffine(alpha_01, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0)
    return p_s, a_s


def render_porcelain_title_card(t: float, t_start: float = 6.650, t_end: float = 11.150) -> np.ndarray:
    """Act I unhurried 4.50s warm porcelain (#F5F6FA) acetate card with animated bespoke anime logo."""
    bg = _get_porcelain_bg().copy()
    dur = max(0.1, t_end - t_start)
    dt = float(t - t_start)
    if dt <= 0.400 or dt >= dur:
        return bg

    # Unhurried theatrical sub-beats (timed to ignite directly on the 7.117s strings swell):
    #   0.00 - 0.40s : pure porcelain breath (eyes reset)
    #   0.40 - 1.35s : parametric orbital arc draws clockwise + contrail & 4-pt star spark ignite
    #   0.85 - 1.90s : Shippori Mincho title resolves softly out of 4.5px haze + tracking settle (+10 -> 0)
    #   1.55 - 2.25s : hairline rules draw outward from center diamond; romaji + italic English emerge
    #   2.25 - 3.80s : poised 1.55s human-readable hold (breathing star spark + 1.000 -> 1.014 drift)
    #   3.80 - 4.50s : silky luminous dissolve back into pure porcelain (#F5F6FA)
    arc_u = _ease_out_cubic(_clamp01((dt - 0.400) / 0.950))
    star_u = _ease_out_cubic(_clamp01((dt - 1.050) / 0.700))
    jp_u = _clamp01((dt - 0.850) / 1.050)
    sub_u = _clamp01((dt - 1.550) / 0.700)
    fade_out_u = _clamp01((dt - (dur - 0.700)) / 0.700)
    global_op = 1.0 - _ease_in_out_cubic(fade_out_u)

    if global_op <= 1e-4:
        return bg

    scale_drift = 1.000 + 0.014 * _clamp01(dt / dur)
    blur_out = 3.8 * (fade_out_u ** 1.4)

    s = 2
    rw, rh = 1180, 440
    w2, h2 = rw * s, rh * s
    x0 = (FRAME_W - rw) // 2
    y0 = (FRAME_H - rh) // 2 - 20

    # 1. Clean parametric upper-crescent orbital ring (162 -> 314 deg, zero stub!) + star spark.
    spark_pulse = 0.86 + 0.14 * math.sin(t * 2.2)
    emb_img = _draw_emblem_2x(
        w2, h2, w2 * 0.5, 198 * s, 174 * s,
        LIGHT_GOLD, (206, 168, 98),
        s, arc_u, star_u, spark_pulse,
    )
    emb_pre, emb_a = _downsample_premul(np.asarray(emb_img))
    emb_pre, emb_a = _scale_layer_center(emb_pre, emb_a, scale_drift)
    emb_pre, emb_a = _apply_optical_blur_premul(emb_pre, emb_a, blur_out * 0.85)
    _composite_premul(bg, emb_pre, emb_a, x0, y0, global_op * _smoothstep(0.40, 0.65, dt))

    # 2. Variable-size Shippori Mincho title resolving out of 4.5px haze with gentle tracking settle.
    jp_op = global_op * _smoothstep(0.0, 0.78, jp_u)
    if jp_op > 1e-3:
        if jp_u < 0.995:
            extra_tr = 10.0 * (1.0 - _ease_out_cubic(jp_u))
            jp_img = _render_editorial_jp_2x(w2 * 0.5, 198 * s, 94.0, extra_tr, LIGHT_INK_MAIN, w2, h2, s)
            jp_pre, jp_a = _downsample_premul(np.asarray(jp_img))
        else:
            jp_pre, jp_a, _, _ = _get_light_title_static()
        jp_blur = max(4.5 * ((1.0 - _ease_out_cubic(jp_u)) ** 1.4), blur_out)
        jp_pre, jp_a = _scale_layer_center(jp_pre, jp_a, scale_drift)
        jp_pre, jp_a = _apply_optical_blur_premul(jp_pre, jp_a, jp_blur)
        jp_dy = int(round((1.0 - _ease_out_cubic(jp_u)) * 5.0))
        _composite_premul(bg, jp_pre, jp_a, x0, y0 + jp_dy, jp_op)

    # 3. Hairline divider draws outward from center diamond; romaji + italic English fade cleanly.
    sub_op = global_op * _smoothstep(0.0, 0.92, sub_u)
    if sub_op > 1e-3:
        _, _, sub_pre, sub_a = _get_light_title_static()
        sub_pre, sub_a = _scale_layer_center(sub_pre, sub_a, scale_drift)
        # Outward horizontal mask reveal strictly over the hairline divider band (y=258..288)
        if sub_u < 0.995:
            sub_pre = sub_pre.copy()
            sub_a = sub_a.copy()
            draw_frac = _ease_out_cubic(_clamp01(sub_u / 0.85))
            half_keep = max(12.0, 320.0 * draw_frac)
            xx = np.abs(np.arange(rw, dtype=np.float32) - rw * 0.5)
            hmask = np.clip((half_keep - xx) / 28.0 + 0.5, 0.0, 1.0)
            div_band = slice(256, 288)
            sub_pre[div_band, :] *= hmask[None, :, None]
            sub_a[div_band, :] *= hmask[None, :]
        sub_blur = max(2.6 * ((1.0 - _ease_out_cubic(sub_u)) ** 1.3), blur_out * 0.85)
        sub_pre, sub_a = _apply_optical_blur_premul(sub_pre, sub_a, sub_blur)
        sub_dy = int(round((1.0 - _ease_out_cubic(sub_u)) * 5.0))
        _composite_premul(bg, sub_pre, sub_a, x0, y0 + sub_dy, sub_op)

    return np.clip(bg, 0.0, 255.0).astype(np.float32)


def render_credit(frame_f32: np.ndarray, credit_id: int, opacity: float = 1.0,
                  offset_y: float = 0.0) -> np.ndarray:
    out = frame_f32.copy()
    pre, a, x0, y0 = _get_credit_sprite(credit_id)
    return _composite_premul(out, pre, a, x0, int(round(y0 + offset_y)), opacity)


def render_lyric(frame_f32: np.ndarray, lyric_id: int, opacity: float = 1.0,
                 offset_y: float = 0.0) -> np.ndarray:
    out = frame_f32.copy()
    pre, a, x0, y0 = _get_lyric_sprite(lyric_id)
    return _composite_premul(out, pre, a, x0, int(round(y0 + offset_y)), opacity)


def render_mini_title(frame_f32: np.ndarray, opacity: float = 1.0,
                      offset_y: float = 0.0) -> np.ndarray:
    out = frame_f32.copy()
    pre, a, x0, y0 = _get_mini_title_sprite()
    return _composite_premul(out, pre, a, x0, int(round(y0 + offset_y)), opacity)


def render_title_card(frame_f32: np.ndarray, opacity: float = 1.0,
                      reveal_u: float = 1.0, t: float = 0.0) -> np.ndarray:
    """Compact inverted dark-sky stylized logo bookend lifted strictly above the contrail."""
    out = frame_f32.copy()
    op = float(np.clip(opacity, 0.0, 1.0))
    if op <= 1e-4:
        return out
    u = _clamp01(reveal_u)
    (jp_pre, jp_a), (sub_pre, sub_a) = _get_dark_title_static()

    rw, rh = 760, 280
    x0 = TITLE_CX - rw // 2
    y0 = 0  # jp midline at y=96, divider y=148, romaji y=174, english y=200 (all safely above contrail!)

    # Compact broken orbital ring + contrail star behind upper-sky title.
    s = 2
    w2, h2 = rw * s, rh * s
    arc_u = _ease_out_cubic(_clamp01(u / 0.68))
    star_u = _ease_out_cubic(_clamp01((u - 0.30) / 0.50))
    spark_pulse = 0.88 + 0.12 * math.sin(t * 2.4)
    emb_img = _draw_emblem_2x(
        w2, h2, w2 * 0.5, 96 * s, 70 * s,
        ACCENT_GOLD_RGB, INK_WHITE, s, arc_u, star_u, spark_pulse,
    )
    emb_pre, emb_a = _build_shadowed_layer(
        np.asarray(emb_img), tight_str=0.55, soft_str=0.35, feather_str=0.14, feather_sigma=7.0
    )
    _composite_premul(out, emb_pre, emb_a, x0, y0, op * _smoothstep(0.0, 0.25, u) * 0.88)

    op_jp = op * _smoothstep(0.05, 0.58, u)
    dy_jp = int(round((1.0 - _ease_out_cubic(_clamp01(u / 0.58))) * 6.0))
    _composite_premul(out, jp_pre, jp_a, x0, y0 + dy_jp, op_jp)

    op_sub = op * _smoothstep(0.28, 0.90, u)
    dy_sub = int(round((1.0 - _ease_out_cubic(_clamp01((u - 0.28) / 0.62))) * 5.0))
    _composite_premul(out, sub_pre, sub_a, x0, y0 + dy_sub, op_sub)
    return out


# ---------------------------------------------------------------------------
# Highlight-First Optical White-Out Transition Physics (Zero Milky Sludge)
# ---------------------------------------------------------------------------

def highlight_white_transition(
    frame_f32: np.ndarray,
    progress: float,
    target_bgr: Tuple[float, float, float] = PORCELAIN_BGR,
) -> np.ndarray:
    """Nonlinear highlight-first exposure & bloom ramp into warm porcelain white.

    Catchlights, bokeh, and streetlamps blow out first while dark hair/shadows trail last.
    In reverse (progress 1.0 -> 0.0), highlights materialize first before shadows settle.
    Never mutates caller array.
    """
    p = _clamp01(progress)
    if p <= 1e-4:
        return frame_f32.copy()
    tgt = np.array(target_bgr, dtype=np.float32)
    if p >= 0.9999:
        return np.broadcast_to(tgt[None, None, :], frame_f32.shape).copy()

    img = np.clip(frame_f32 * np.float32(1.0 / 255.0), 0.0, 1.0)
    # Luminance (BGR weights)
    lum = (
        img[:, :, 0] * np.float32(0.114)
        + img[:, :, 1] * np.float32(0.587)
        + img[:, :, 2] * np.float32(0.299)
    )
    # Highlight priority mask so bright sources catch bloom first
    hi = np.power(np.clip((lum - np.float32(0.14)) / np.float32(0.86), 0.0, 1.0), np.float32(0.75))

    # Half-res wide optical bloom driven strictly by bright areas
    half_h, half_w = max(1, img.shape[0] // 2), max(1, img.shape[1] // 2)
    hi_src = img * hi[..., None]
    small = cv2.resize(hi_src, (half_w, half_h), interpolation=cv2.INTER_AREA)
    bloom_s = cv2.GaussianBlur(small, (0, 0), sigmaX=28.0, sigmaY=28.0, borderType=cv2.BORDER_REFLECT101)
    bloom = cv2.resize(bloom_s, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)

    # Asymmetric exposure ramp: first ~55% blooms ONLY catchlights/bokeh/halation while dark hair stays anchored;
    # final ~40% accelerates cleanly into warm porcelain #F5F6FA (never lingers in chalky grey midtones).
    hi_p = np.float32(_clamp01(p / 0.85) ** 1.08)
    gain = np.float32(1.0 + 3.8 * (p ** 1.55))
    bloom_gain = np.float32(1.60 * (hi_p ** 1.05))
    exposed = img * (np.float32(1.0) + (gain - np.float32(1.0)) * (np.float32(0.18) + np.float32(0.82) * hi[..., None]))
    exposed = exposed + bloom * bloom_gain
    lifted = np.float32(1.0) - np.exp(-exposed * np.float32(1.24))

    # Decisive late shadow catch-up in the final ~38% so shadows stay rich until the luminous crest.
    tgt01 = tgt * np.float32(1.0 / 255.0)
    tail_shadow = np.float32(_smoothstep(0.60, 1.0, p) ** 1.45)
    hi_blend = np.clip(hi * np.float32(p ** 1.15) * np.float32(0.95), 0.0, 1.0)
    mix_t = np.maximum(tail_shadow, hi_blend)[..., None]

    out01 = lifted * (np.float32(1.0) - mix_t) + tgt01[None, None, :] * mix_t
    return np.clip(out01 * np.float32(255.0), 0.0, 255.0).astype(np.float32)


def optical_white_bloom(frame_f32: np.ndarray, u: float) -> np.ndarray:
    """Highlight-first optical chorus flash (eliminates flat milky grey black-floor wash)."""
    u_c = _clamp01(u)
    if u_c <= 1e-4:
        return frame_f32.copy()
    return highlight_white_transition(frame_f32, progress=0.64 * (u_c ** 1.15))


def apply_letterbox(frame_f32: np.ndarray, bar_px: float) -> np.ndarray:
    """Apply pure #000000 top and bottom theatrical letterbox bars (no mutation)."""
    out = frame_f32.copy()
    bp = max(0.0, float(bar_px))
    if bp <= 0.0:
        return out
    h = out.shape[0]
    solid = min(h // 2, int(np.floor(bp)))
    frac = bp - solid
    if solid > 0:
        out[:solid, :, :] = 0.0
        out[h - solid :, :, :] = 0.0
    if frac > 1e-3 and solid < h // 2:
        keep = np.float32(1.0 - frac)
        out[solid, :, :] *= keep
        out[h - solid - 1, :, :] *= keep
    return out
