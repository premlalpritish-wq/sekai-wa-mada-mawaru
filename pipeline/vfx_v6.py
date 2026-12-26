"""vfx_v6.py — Broadcast Typography, Optical White Bloom & Matte Engine v6.

Pure restrained theatrical finishing for Sekai wa Mada Mawaru:
  - 2x-supersampled (cv2.INTER_AREA) typography with YuGothM.ttc, segoeui.ttf, georgiai.ttf.
  - Reinforced tight natural dual-pass drop shadow (tight_str=0.88, soft_str=0.62)
    plus subtle localized glyph-shaped feather halo (feather_str=0.28, feather_sigma=10.5)
    so Credits 1, 3, 5 and Lyric 1 remain crisp even over bright wet reflections.
  - Zero dark oval boxes, zero whip-pan, zero zoom-blur, zero fake light-leaks,
    zero split-screens, zero camera shake, zero chromatic aberration.
  - optical_white_bloom(frame_f32, u): pure screen blend peaking at 0.78 (no solarization).
  - apply_letterbox(frame_f32, bar_px): pure #000000 top/bottom theatrical bars.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FRAME_W = 1920
FRAME_H = 1080

FONT_JP = r"C:\Windows\Fonts\YuGothM.ttc"
FONT_SANS = r"C:\Windows\Fonts\segoeui.ttf"
FONT_SERIF_IT = r"C:\Windows\Fonts\georgiai.ttf"

# Pure soft ivory-white ink & subtle warm peach-gold hairline accent.
INK_WHITE = (252, 250, 246)
INK_WARM_SUB = (238, 234, 228)
ACCENT_GOLD_RGB = (242, 198, 152)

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

# Grand Title Reveal lifted 14px cleanly above the shooting-star contrail.
TITLE_CX = 960
TITLE_JP_CY = 96
TITLE_DIV_Y = 156
TITLE_ROM_CY = 182
TITLE_ENG_CY = 212
TITLE_JP_TEXT = "世界はまだ回る"
TITLE_ROM_TEXT = "SEKAI WA MADA MAWARU"
TITLE_ENG_TEXT = "— The World Still Turns —"

_FONT_CACHE: Dict[Tuple[str, int], ImageFont.FreeTypeFont] = {}
_SPRITE_CACHE: Dict[str, Tuple[np.ndarray, np.ndarray, int, int]] = {}


def _load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    key = (path, size)
    f = _FONT_CACHE.get(key)
    if f is None:
        f = ImageFont.truetype(path, size)
        _FONT_CACHE[key] = f
    return f


def _measure_tracked(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont,
                     tracking: float) -> Tuple[float, int, int]:
    """Return (total_width, top_bearing, bottom_extent) for tracked text."""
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
    """Downsample 2x RGBA ink via INTER_AREA and apply dual-pass shadow + feather halo.

    Returns (premul_bgr_255 float32, alpha_01 float32) at 1x resolution.
    """
    h2, w2 = ink_rgba_2x.shape[:2]
    w1, h1 = max(1, w2 // 2), max(1, h2 // 2)
    ink_1x = cv2.resize(
        ink_rgba_2x.astype(np.float32), (w1, h1), interpolation=cv2.INTER_AREA
    )
    ink_a = np.clip(ink_1x[:, :, 3] * (1.0 / 255.0), 0.0, 1.0)
    # Convert RGB -> BGR (0..255) for native OpenCV frame compositing.
    ink_bgr = ink_1x[:, :, 2::-1]

    # Shift helper for sub-pixel drop shadow offsets.
    def _shift(arr: np.ndarray, dx: float, dy: float) -> np.ndarray:
        m = np.array([[1.0, 0.0, dx], [0.0, 1.0, dy]], dtype=np.float32)
        return cv2.warpAffine(
            arr, m, (w1, h1), flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT, borderValue=0.0,
        )

    # 1. Subtle localized glyph-shaped feather halo (no rectangular or oval boxes).
    s_feather = cv2.GaussianBlur(
        ink_a, (0, 0), sigmaX=feather_sigma, sigmaY=feather_sigma,
        borderType=cv2.BORDER_CONSTANT,
    ) * float(feather_str)

    # 2. Soft natural drop shadow.
    s_soft = cv2.GaussianBlur(
        _shift(ink_a, *SHADOW_SOFT_OFFSET), (0, 0),
        sigmaX=SHADOW_SOFT_SIGMA, sigmaY=SHADOW_SOFT_SIGMA,
        borderType=cv2.BORDER_CONSTANT,
    ) * float(soft_str)

    # 3. Reinforced tight contact drop shadow.
    s_tight = cv2.GaussianBlur(
        _shift(ink_a, *SHADOW_TIGHT_OFFSET), (0, 0),
        sigmaX=SHADOW_TIGHT_SIGMA, sigmaY=SHADOW_TIGHT_SIGMA,
        borderType=cv2.BORDER_CONSTANT,
    ) * float(tight_str)

    # Combine dark shadow passes with standard source-over accumulation.
    sh_a = 1.0 - (1.0 - np.clip(s_feather, 0.0, 1.0)) * (
        1.0 - np.clip(s_soft, 0.0, 1.0)
    ) * (1.0 - np.clip(s_tight, 0.0, 1.0))
    # Subtle cool-indigo charcoal shadow (reads like film matte, never dirty gray).
    sh_bgr = np.array([10.0, 6.0, 5.0], dtype=np.float32)

    out_a = ink_a + sh_a * (1.0 - ink_a)
    premul_bgr = ink_bgr * ink_a[..., None] + sh_bgr[None, None, :] * (
        sh_a * (1.0 - ink_a)
    )[..., None]
    return premul_bgr.astype(np.float32), out_a.astype(np.float32)


def _composite_premul(
    frame_f32: np.ndarray,
    premul_bgr: np.ndarray,
    alpha_01: np.ndarray,
    x0: int,
    y0: int,
    opacity: float = 1.0,
) -> np.ndarray:
    """Alpha-composite a premultiplied BGR sprite onto frame_f32 (in-place ROI)."""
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


def _get_credit_sprite(credit_id: int) -> Tuple[np.ndarray, np.ndarray, int, int]:
    key = f"credit_{credit_id}"
    cached = _SPRITE_CACHE.get(key)
    if cached is not None:
        return cached
    spec = CREDITS[credit_id]
    pad = 40  # Room for sigma=10.5 glyph feather halo without clipping.
    s = 2  # 2x supersampling.

    f_jp = _load_font(FONT_JP, 19 * s)
    f_en = _load_font(FONT_JP if spec.en_is_jp else FONT_SANS, (27 if spec.en_is_jp else 25) * s)
    tr_jp = 2.6 * s
    tr_en = (3.4 if spec.en_is_jp else 2.9) * s

    tmp_img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    tmp_draw = ImageDraw.Draw(tmp_img)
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
    # Force even dimensions for clean 2x -> 1x downsample.
    cw2 += cw2 % 2
    ch2 += ch2 % 2

    canvas = Image.new("RGBA", (cw2, ch2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    base_x_left = pad * s
    base_x_right = base_x_left + content_w
    jp_x = base_x_left if spec.align == "left" else (base_x_right - w_jp)
    en_x = base_x_left if spec.align == "left" else (base_x_right - w_en)

    cur_y = pad * s
    _draw_tracked(draw, jp_x, cur_y - jp_t, spec.jp, f_jp, tr_jp, (*INK_WARM_SUB, 244))
    cur_y += h_jp + gap_rule

    # Subtle delicate peach-gold hairline accent rule.
    rule_w = int(round(min(content_w, 56 * s)))
    rx0 = base_x_left if spec.align == "left" else (base_x_right - rule_w)
    draw.rectangle([rx0, cur_y, rx0 + rule_w, cur_y + rule_h - 1], fill=(*ACCENT_GOLD_RGB, 210))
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

    f_jp = _load_font(FONT_JP, 30 * s)
    f_en = _load_font(FONT_SERIF_IT, 18 * s)
    tr_jp = 2.4 * s
    tr_en = 0.6 * s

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

    rule_w = int(round(46 * s))
    rx0 = base_x_left if spec.align == "left" else (base_x_right - rule_w)
    draw.rectangle([rx0, cur_y, rx0 + rule_w, cur_y + rule_h - 1], fill=(*ACCENT_GOLD_RGB, 200))
    cur_y += rule_h + gap_en

    _draw_tracked(draw, en_x, cur_y - en_t, spec.en, f_en, tr_en, (*INK_WARM_SUB, 240))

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
    f_jp = _load_font(FONT_JP, 28 * s)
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


def _get_title_parts() -> Dict[str, Tuple[np.ndarray, np.ndarray, int, int]]:
    """Build cached 2x-supersampled parts for the lifted Grand Title Reveal."""
    if "title_jp" in _SPRITE_CACHE:
        return {
            "jp": _SPRITE_CACHE["title_jp"],
            "div": _SPRITE_CACHE["title_div"],
            "sub": _SPRITE_CACHE["title_sub"],
        }
    pad = 44
    s = 2
    tmp_draw = ImageDraw.Draw(Image.new("RGBA", (8, 8), (0, 0, 0, 0)))

    # 1. Main JP title (cx=960, jp_cy=108).
    f_jp = _load_font(FONT_JP, 54 * s)
    tr_jp = 11.0 * s
    w_jp, jp_t, jp_b = _measure_tracked(tmp_draw, TITLE_JP_TEXT, f_jp, tr_jp)
    h_jp = jp_b - jp_t
    cw2 = int(np.ceil(w_jp)) + 2 * pad * s
    ch2 = h_jp + 2 * pad * s
    cw2 += cw2 % 2
    ch2 += ch2 % 2
    c_jp = Image.new("RGBA", (cw2, ch2), (0, 0, 0, 0))
    _draw_tracked(
        ImageDraw.Draw(c_jp), pad * s, pad * s - jp_t, TITLE_JP_TEXT, f_jp, tr_jp, (*INK_WHITE, 255)
    )
    jp_pre, jp_a = _build_shadowed_layer(
        np.asarray(c_jp), tight_str=0.88, soft_str=0.62, feather_str=0.28, feather_sigma=10.5
    )
    jp_res = (
        jp_pre,
        jp_a,
        int(round(TITLE_CX - jp_pre.shape[1] * 0.5)),
        int(round(TITLE_JP_CY - jp_pre.shape[0] * 0.5)),
    )

    # 2. Hairline warm peach-gold divider + tiny center diamond (div_y=168).
    div_half_w = 240 * s
    dw2 = 2 * div_half_w + 2 * pad * s
    dh2 = 22 * s + 2 * pad * s
    dw2 += dw2 % 2
    dh2 += dh2 % 2
    c_div = Image.new("RGBA", (dw2, dh2), (0, 0, 0, 0))
    d_draw = ImageDraw.Draw(c_div)
    dcx, dcy = dw2 // 2, dh2 // 2
    # Tapered line alpha from edges toward center diamond.
    line_rgba = np.zeros((dh2, dw2, 4), dtype=np.uint8)
    x_idx = np.arange(dw2, dtype=np.float32)
    dist = np.abs(x_idx - dcx)
    fade = np.clip(1.0 - dist / float(div_half_w), 0.0, 1.0)
    fade = np.power(fade, 0.72)
    gap_center = np.clip((dist - 10.0 * s) / (6.0 * s), 0.0, 1.0)
    line_a = (fade * gap_center * 230.0).astype(np.uint8)
    half_th = max(1, int(round(0.9 * s)))
    for dy in range(-half_th, half_th + 1):
        line_rgba[dcy + dy, :, 0] = ACCENT_GOLD_RGB[0]
        line_rgba[dcy + dy, :, 1] = ACCENT_GOLD_RGB[1]
        line_rgba[dcy + dy, :, 2] = ACCENT_GOLD_RGB[2]
        line_rgba[dcy + dy, :, 3] = line_a
    c_div = Image.alpha_composite(c_div, Image.fromarray(line_rgba, mode="RGBA"))
    d_draw = ImageDraw.Draw(c_div)
    dr = 4.6 * s
    d_draw.polygon(
        [(dcx, dcy - dr), (dcx + dr, dcy), (dcx, dcy + dr), (dcx - dr, dcy)],
        fill=(*INK_WHITE, 248),
    )
    div_pre, div_a = _build_shadowed_layer(
        np.asarray(c_div), tight_str=0.65, soft_str=0.45, feather_str=0.18, feather_sigma=8.0
    )
    div_res = (
        div_pre,
        div_a,
        int(round(TITLE_CX - div_pre.shape[1] * 0.5)),
        int(round(TITLE_DIV_Y - div_pre.shape[0] * 0.5)),
    )

    # 3. Romaji (rom_cy=194) + italic English subtitle (eng_cy=224).
    f_rom = _load_font(FONT_SANS, 19 * s)
    tr_rom = 6.2 * s
    f_eng = _load_font(FONT_SERIF_IT, 18 * s)
    tr_eng = 1.2 * s
    w_rom, r_t, r_b = _measure_tracked(tmp_draw, TITLE_ROM_TEXT, f_rom, tr_rom)
    w_eng, e_t, e_b = _measure_tracked(tmp_draw, TITLE_ENG_TEXT, f_eng, tr_eng)
    h_rom = r_b - r_t
    h_eng = e_b - e_t
    sub_top_y = TITLE_ROM_CY - 30
    sub_bot_y = TITLE_ENG_CY + 30
    sw2 = int(np.ceil(max(w_rom, w_eng))) + 2 * pad * s
    sh2 = (sub_bot_y - sub_top_y) * s
    sw2 += sw2 % 2
    sh2 += sh2 % 2
    c_sub = Image.new("RGBA", (sw2, sh2), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(c_sub)
    rom_y = (TITLE_ROM_CY - sub_top_y) * s - h_rom * 0.5 - r_t
    eng_y = (TITLE_ENG_CY - sub_top_y) * s - h_eng * 0.5 - e_t
    _draw_tracked(s_draw, (sw2 - w_rom) * 0.5, rom_y, TITLE_ROM_TEXT, f_rom, tr_rom, (*INK_WHITE, 248))
    _draw_tracked(s_draw, (sw2 - w_eng) * 0.5, eng_y, TITLE_ENG_TEXT, f_eng, tr_eng, (*INK_WARM_SUB, 236))
    sub_pre, sub_a = _build_shadowed_layer(
        np.asarray(c_sub), tight_str=0.88, soft_str=0.62, feather_str=0.28, feather_sigma=10.5
    )
    sub_res = (
        sub_pre,
        sub_a,
        int(round(TITLE_CX - sub_pre.shape[1] * 0.5)),
        int(round(sub_top_y)),
    )

    _SPRITE_CACHE["title_jp"] = jp_res
    _SPRITE_CACHE["title_div"] = div_res
    _SPRITE_CACHE["title_sub"] = sub_res
    return {"jp": jp_res, "div": div_res, "sub": sub_res}


def render_credit(frame_f32: np.ndarray, credit_id: int, opacity: float = 1.0,
                  offset_y: float = 0.0) -> np.ndarray:
    """Composite Credit 1..6 onto a copy of frame_f32 (never mutates caller)."""
    out = frame_f32.copy()
    pre, a, x0, y0 = _get_credit_sprite(credit_id)
    return _composite_premul(out, pre, a, x0, int(round(y0 + offset_y)), opacity)


def render_lyric(frame_f32: np.ndarray, lyric_id: int, opacity: float = 1.0,
                 offset_y: float = 0.0) -> np.ndarray:
    """Composite Lyric 1..4 onto a copy of frame_f32 (never mutates caller)."""
    out = frame_f32.copy()
    pre, a, x0, y0 = _get_lyric_sprite(lyric_id)
    return _composite_premul(out, pre, a, x0, int(round(y0 + offset_y)), opacity)


def render_mini_title(frame_f32: np.ndarray, opacity: float = 1.0,
                      offset_y: float = 0.0) -> np.ndarray:
    """Composite mini-title '— 世界はまだ回る —' at (30% W, 22% H)."""
    out = frame_f32.copy()
    pre, a, x0, y0 = _get_mini_title_sprite()
    return _composite_premul(out, pre, a, x0, int(round(y0 + offset_y)), opacity)


def render_title_card(frame_f32: np.ndarray, opacity: float = 1.0,
                      reveal_u: float = 1.0) -> np.ndarray:
    """Composite the lifted Grand Title Reveal cleanly above the shooting-star contrail.

    reveal_u in [0, 1] optionally staggers JP -> divider -> romaji/English cleanly.
    """
    out = frame_f32.copy()
    op = float(np.clip(opacity, 0.0, 1.0))
    if op <= 1e-4:
        return out
    u = float(np.clip(reveal_u, 0.0, 1.0))
    parts = _get_title_parts()

    def _ease(x: float) -> float:
        x = float(np.clip(x, 0.0, 1.0))
        return x * x * (3.0 - 2.0 * x)

    op_jp = op * _ease(u / 0.55)
    op_div = op * _ease((u - 0.18) / 0.45)
    op_sub = op * _ease((u - 0.34) / 0.56)

    for key, part_op, dy in (
        ("jp", op_jp, (1.0 - _ease(u / 0.55)) * 6.0),
        ("div", op_div, 0.0),
        ("sub", op_sub, (1.0 - _ease((u - 0.34) / 0.56)) * 5.0),
    ):
        pre, a, x0, y0 = parts[key]
        _composite_premul(out, pre, a, x0, int(round(y0 + dy)), part_op)
    return out


def optical_white_bloom(frame_f32: np.ndarray, u: float) -> np.ndarray:
    """Pure screen-blend optical white bloom peaking at 0.78 (zero gray solarization)."""
    u_c = float(np.clip(u, 0.0, 1.0))
    if u_c <= 1e-4:
        return frame_f32.copy()
    # Smooth theatrical bloom envelope peaking at 0.78.
    peak = np.float32(0.78 * u_c)
    img01 = np.clip(frame_f32 * np.float32(1.0 / 255.0), 0.0, 1.0)
    # Slight warm ivory tint for filmic white rather than sterile digital clip.
    veil = np.array([peak * 0.96, peak * 0.985, peak * 1.0], dtype=np.float32)
    out = 1.0 - (1.0 - img01) * (1.0 - veil[None, None, :])
    return np.clip(out * np.float32(255.0), 0.0, 255.0).astype(np.float32)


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
