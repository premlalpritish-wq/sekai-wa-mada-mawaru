"""satsuei_v6.py — Theatrical Satsuei Finishing Engine v6 for Sekai wa Mada Mawaru.

High-speed Numba-fused + OpenCV SIMD 1920x1080 BGR float32 (0..255) pipeline
implementing the Makoto Shinkai x Kyoto Animation Blu-ray master look specified
in satsuei_spec.json:
  1. Luminous mid-lift (12-bit L1-cached LUT gamma) + clean toe + deep indigo toe tint.
  2. Skin-safe selective vibrance (feathered YCrCb skin mask at 1/4 res, bilinearly sampled).
  3. Directional atmospheric gradient (screen or soft_light, side-biased, inline).
  4. Dual-scale Satsuei optical bloom (1/2-res tight + 1/4-res wide, combined).
  5. Real-pixel practical-light anamorphic shimmer (crisp vertical, fast 1/4-width horizontal blur).
  6. Motivated drifting warm air motes (analytic sub-pixel Gaussian splats).
  7. Subtle real-pixel upper-sky starlight twinkle (upper 42% of frame).
  8. Subtle cinema optical edge vignette (1024-entry exact r^2.4 LUT).

Public API:
  finish_frame(frame_f32, profile_name, t, f_idx, extra_bloom=0.0) -> np.ndarray
Never mutates the caller's array.
"""

from __future__ import annotations

import hashlib
import json
import threading
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np
from numba import njit, prange

STUDIO_DIR = Path(__file__).resolve().parent
SPEC_PATH = STUDIO_DIR / "satsuei_spec.json"

LUT_SIZE = 4096
VIG_LUT_SIZE = 1024
INV_255 = np.float32(1.0 / 255.0)

# Load spec once at import time.
with SPEC_PATH.open("r", encoding="utf-8") as _fp:
    SPEC: Dict = json.load(_fp)
PROFILES: Dict[str, Dict] = SPEC["profiles"]

# Precomputed exact r^2.4 vignette power curve LUT for r2 in [0, 1].
_VIG_POW_LUT: np.ndarray = np.power(
    np.linspace(0.0, 1.0, VIG_LUT_SIZE, dtype=np.float32), 1.2
).astype(np.float32)

# Per-profile caches & thread-local scratch buffers (never aliased to caller).
_TONE_LUT_CACHE: Dict[str, np.ndarray] = {}
_GRAD_1D_CACHE: Dict[Tuple[str, int, int], Tuple[int, np.ndarray, np.ndarray, np.ndarray]] = {}
_VIG_1D_CACHE: Dict[Tuple[int, int], Tuple[np.ndarray, np.ndarray]] = {}
_MOTE_CACHE: Dict[str, List[Dict[str, float]]] = {}
_TLS = threading.local()


def _get_tls_buffers(h: int, w: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    hh, hw = max(2, h // 2), max(2, w // 2)
    qh, qw = max(2, h // 4), max(2, w // 4)
    key = (h, w)
    bufs = getattr(_TLS, "bufs", None)
    if bufs is not None and bufs[0] == key:
        return bufs[1]
    stage1 = np.empty((h, w, 3), dtype=np.float32)
    skin_u8 = np.empty((qh, qw, 3), dtype=np.uint8)
    hi_bloom = np.empty((hh, hw, 3), dtype=np.float32)
    hi_ana = np.empty((hh, hw, 3), dtype=np.float32)
    inv_glow = np.empty((hh, hw, 3), dtype=np.float32)
    luma_top = np.empty((min(h, int(round(h * 0.42))), w), dtype=np.float32)
    pack = (stage1, skin_u8, hi_bloom, hi_ana, inv_glow, luma_top, np.empty((hh, hw, 3), dtype=np.float32))
    _TLS.bufs = (key, pack)
    return pack


@njit(parallel=True, fastmath=True, cache=True)
def _sample_skin_u8_q(src_255: np.ndarray, out_u8_q: np.ndarray) -> None:
    """Fast 4x strided box-subsample to uint8 (qh, qw, 3) for feathered YCrCb skin mask."""
    h, w, _ = src_255.shape
    qh, qw, _ = out_u8_q.shape
    for yq in prange(qh):
        y = yq * 4
        if y >= h:
            y = h - 1
        for xq in range(qw):
            x = xq * 4
            if x >= w:
                x = w - 1
            for c in range(3):
                v = src_255[y, x, c]
                if v < 0.0:
                    v = np.float32(0.0)
                elif v > 255.0:
                    v = np.float32(255.0)
                out_u8_q[yq, xq, c] = np.uint8(v)


@njit(parallel=True, fastmath=True, cache=True)
def _compute_skin_mask_ycrcb(ycrcb_q: np.ndarray, out_mask_q: np.ndarray) -> None:
    """Feathered skin-tone mask around Cr in [133, 173], Cb in [77, 127]."""
    qh, qw, _ = ycrcb_q.shape
    for y in prange(qh):
        for x in range(qw):
            yv = np.float32(ycrcb_q[y, x, 0])
            cr = np.float32(ycrcb_q[y, x, 1])
            cb = np.float32(ycrcb_q[y, x, 2])
            cr_lo = (cr - np.float32(127.0)) * np.float32(0.125)
            cr_hi = (np.float32(179.0) - cr) * np.float32(0.125)
            cb_lo = (cb - np.float32(71.0)) * np.float32(0.125)
            cb_hi = (np.float32(133.0) - cb) * np.float32(0.125)
            y_ok = (yv - np.float32(38.0)) * np.float32(1.0 / 30.0)
            dcr = cr - np.float32(128.0)
            dcb = cb - np.float32(128.0)
            c_ok = (np.sqrt(dcr * dcr + dcb * dcb) - np.float32(8.0)) * np.float32(0.1)
            if cr_lo < 0.0: cr_lo = np.float32(0.0)
            elif cr_lo > 1.0: cr_lo = np.float32(1.0)
            if cr_hi < 0.0: cr_hi = np.float32(0.0)
            elif cr_hi > 1.0: cr_hi = np.float32(1.0)
            if cb_lo < 0.0: cb_lo = np.float32(0.0)
            elif cb_lo > 1.0: cb_lo = np.float32(1.0)
            if cb_hi < 0.0: cb_hi = np.float32(0.0)
            elif cb_hi > 1.0: cb_hi = np.float32(1.0)
            if y_ok < 0.0: y_ok = np.float32(0.0)
            elif y_ok > 1.0: y_ok = np.float32(1.0)
            if c_ok < 0.0: c_ok = np.float32(0.0)
            elif c_ok > 1.0: c_ok = np.float32(1.0)
            out_mask_q[y, x] = cr_lo * cr_hi * cb_lo * cb_hi * y_ok * c_ok


@njit(parallel=True, fastmath=True, cache=True)
def _pass_a_fused_extract(
    src_255: np.ndarray,
    lut: np.ndarray,
    toe_b: np.float32,
    toe_g: np.float32,
    toe_r: np.float32,
    vibrance: np.float32,
    skin_protect: np.float32,
    skin_q: np.ndarray,
    grad_mode: int,
    top_b: np.float32,
    top_g: np.float32,
    top_r: np.float32,
    bot_b: np.float32,
    bot_g: np.float32,
    bot_r: np.float32,
    w_top: np.ndarray,
    w_bot: np.ndarray,
    h_bias: np.ndarray,
    bloom_thresh: np.float32,
    bt_b: np.float32,
    bt_g: np.float32,
    bt_r: np.float32,
    ana_thresh: np.float32,
    at_b: np.float32,
    at_g: np.float32,
    at_r: np.float32,
    stage1_01: np.ndarray,
    hi_bloom_half: np.ndarray,
    hi_ana_half: np.ndarray,
) -> int:
    """Single-sweep fused kernel doing Stages 1+2+3 at full res AND extracting
    1/2-res dual-scale bloom + anamorphic highlight plates simultaneously.
    Returns 1 if any anamorphic practical-light pixel exceeded ana_thresh."""
    h, w, _ = src_255.shape
    qh, qw = skin_q.shape
    hh, hw, _ = hi_bloom_half.shape
    lut_scale = np.float32(4095.0 / 255.0)
    sy_scale = np.float32((qh - 1) / max(h - 1, 1))
    sx_scale = np.float32((qw - 1) / max(w - 1, 1))
    b_denom_inv = np.float32(1.0 / max(1.0 - float(bloom_thresh), 0.05))
    a_denom_inv = np.float32(1.0 / max(1.0 - float(ana_thresh), 0.04))
    has_ana = 0

    for hy in prange(hh):
        y0 = hy * 2
        y1 = y0 + 1
        if y1 >= h:
            y1 = h - 1
        for hx in range(hw):
            x0 = hx * 2
            x1 = x0 + 1
            if x1 >= w:
                x1 = w - 1

            sb = np.float32(0.0)
            sg = np.float32(0.0)
            sr = np.float32(0.0)

            for py in (y0, y1):
                wt_y = w_top[py]
                wb_y = w_bot[py]
                fy = py * sy_scale
                iy0 = int(fy)
                if iy0 >= qh - 1:
                    iy0 = qh - 2
                iy1 = iy0 + 1
                dy = fy - iy0
                idy = np.float32(1.0) - dy

                for px in (x0, x1):
                    # 1. Luminous mid-lift + clean toe + deep indigo toe tint.
                    ib = int(src_255[py, px, 0] * lut_scale)
                    ig = int(src_255[py, px, 1] * lut_scale)
                    ir = int(src_255[py, px, 2] * lut_scale)
                    if ib < 0: ib = 0
                    elif ib > 4095: ib = 4095
                    if ig < 0: ig = 0
                    elif ig > 4095: ig = 4095
                    if ir < 0: ir = 0
                    elif ir > 4095: ir = 4095

                    b = lut[ib]
                    g = lut[ig]
                    r = lut[ir]
                    lum = np.float32(0.114) * b + np.float32(0.587) * g + np.float32(0.299) * r
                    oml = np.float32(1.0) - lum
                    sh_w = oml * oml
                    b += sh_w * toe_b
                    g += sh_w * toe_g
                    r += sh_w * toe_r
                    if b < 0.0: b = np.float32(0.0)
                    elif b > 1.0: b = np.float32(1.0)
                    if g < 0.0: g = np.float32(0.0)
                    elif g > 1.0: g = np.float32(1.0)
                    if r < 0.0: r = np.float32(0.0)
                    elif r > 1.0: r = np.float32(1.0)

                    # 2. Skin-safe selective vibrance.
                    fx = px * sx_scale
                    ix0 = int(fx)
                    if ix0 >= qw - 1:
                        ix0 = qw - 2
                    ix1 = ix0 + 1
                    dx = fx - ix0
                    idx = np.float32(1.0) - dx
                    sm = (
                        idy * (idx * skin_q[iy0, ix0] + dx * skin_q[iy0, ix1])
                        + dy * (idx * skin_q[iy1, ix0] + dx * skin_q[iy1, ix1])
                    )
                    vib_eff = vibrance * (np.float32(1.0) - skin_protect * sm)
                    mx = b
                    if g > mx: mx = g
                    if r > mx: mx = r
                    mn = b
                    if g < mn: mn = g
                    if r < mn: mn = r
                    scale = np.float32(1.0) + vib_eff * (np.float32(1.0) - (mx - mn) * np.float32(0.65))
                    lum2 = np.float32(0.114) * b + np.float32(0.587) * g + np.float32(0.299) * r
                    b = lum2 + (b - lum2) * scale
                    g = lum2 + (g - lum2) * scale
                    r = lum2 + (r - lum2) * scale
                    if b < 0.0: b = np.float32(0.0)
                    elif b > 1.0: b = np.float32(1.0)
                    if g < 0.0: g = np.float32(0.0)
                    elif g > 1.0: g = np.float32(1.0)
                    if r < 0.0: r = np.float32(0.0)
                    elif r > 1.0: r = np.float32(1.0)

                    # 3. Directional atmospheric gradient.
                    hb = h_bias[px]
                    wt = wt_y * hb
                    wb = wb_y * hb
                    gb = wt * top_b + wb * bot_b
                    gg = wt * top_g + wb * bot_g
                    gr = wt * top_r + wb * bot_r
                    if grad_mode == 0:
                        if gb > 0.92: gb = np.float32(0.92)
                        if gg > 0.92: gg = np.float32(0.92)
                        if gr > 0.92: gr = np.float32(0.92)
                        b = np.float32(1.0) - (np.float32(1.0) - b) * (np.float32(1.0) - gb)
                        g = np.float32(1.0) - (np.float32(1.0) - g) * (np.float32(1.0) - gg)
                        r = np.float32(1.0) - (np.float32(1.0) - r) * (np.float32(1.0) - gr)
                    else:
                        alpha = wt + wb
                        inv_a = np.float32(1.0) / (alpha if alpha > 1e-6 else np.float32(1e-6))
                        cb = gb * inv_a
                        cg = gg * inv_a
                        cr = gr * inv_a
                        if alpha > 0.65:
                            alpha = np.float32(0.65)
                        oma = np.float32(1.0) - alpha
                        b = b * oma + ((np.float32(1.0) - np.float32(2.0) * cb) * b * b + np.float32(2.0) * cb * b) * alpha
                        g = g * oma + ((np.float32(1.0) - np.float32(2.0) * cg) * g * g + np.float32(2.0) * cg * g) * alpha
                        r = r * oma + ((np.float32(1.0) - np.float32(2.0) * cr) * r * r + np.float32(2.0) * cr * r) * alpha

                    if b < 0.0: b = np.float32(0.0)
                    elif b > 1.0: b = np.float32(1.0)
                    if g < 0.0: g = np.float32(0.0)
                    elif g > 1.0: g = np.float32(1.0)
                    if r < 0.0: r = np.float32(0.0)
                    elif r > 1.0: r = np.float32(1.0)

                    stage1_01[py, px, 0] = b
                    stage1_01[py, px, 1] = g
                    stage1_01[py, px, 2] = r
                    sb += b
                    sg += g
                    sr += r

            # Average 2x2 tile for half-res bloom & anamorphic extraction.
            hb_v = sb * np.float32(0.25)
            hg_v = sg * np.float32(0.25)
            hr_v = sr * np.float32(0.25)
            l_h = np.float32(0.114) * hb_v + np.float32(0.587) * hg_v + np.float32(0.299) * hr_v
            p_h = hb_v
            if hg_v > p_h: p_h = hg_v
            if hr_v > p_h: p_h = hr_v
            hl = np.float32(0.65) * l_h + np.float32(0.35) * p_h
            if hl > bloom_thresh:
                bm = (hl - bloom_thresh) * b_denom_inv
                if bm > 1.0:
                    bm = np.float32(1.0)
                bm = bm * np.sqrt(bm)  # smooth ~1.5 knee (matches 1.55 closely, 10x faster)
                hi_bloom_half[hy, hx, 0] = hb_v * bm * bt_b
                hi_bloom_half[hy, hx, 1] = hg_v * bm * bt_g
                hi_bloom_half[hy, hx, 2] = hr_v * bm * bt_r
            else:
                hi_bloom_half[hy, hx, 0] = np.float32(0.0)
                hi_bloom_half[hy, hx, 1] = np.float32(0.0)
                hi_bloom_half[hy, hx, 2] = np.float32(0.0)

            if l_h > ana_thresh:
                am = (l_h - ana_thresh) * a_denom_inv
                if am > 1.0:
                    am = np.float32(1.0)
                hi_ana_half[hy, hx, 0] = hb_v * am * at_b
                hi_ana_half[hy, hx, 1] = hg_v * am * at_g
                hi_ana_half[hy, hx, 2] = hr_v * am * at_r
                has_ana += 1
            else:
                hi_ana_half[hy, hx, 0] = np.float32(0.0)
                hi_ana_half[hy, hx, 1] = np.float32(0.0)
                hi_ana_half[hy, hx, 2] = np.float32(0.0)

    return has_ana


@njit(parallel=True, fastmath=True, cache=True)
def _combine_inv_glow(
    tight_half: np.ndarray,
    wide_half: np.ndarray,
    ana_half: np.ndarray,
    tight_str: np.float32,
    wide_str: np.float32,
    ana_str: np.float32,
    has_wide: bool,
    has_ana: bool,
    out_inv_glow: np.ndarray,
) -> None:
    hh, hw, _ = tight_half.shape
    for y in prange(hh):
        for x in range(hw):
            for c in range(3):
                bl = tight_half[y, x, c] * tight_str
                if has_wide:
                    bl += wide_half[y, x, c] * wide_str
                if bl > 0.88:
                    bl = np.float32(0.88)
                elif bl < 0.0:
                    bl = np.float32(0.0)
                inv = np.float32(1.0) - bl
                if has_ana:
                    an = ana_half[y, x, c] * ana_str
                    if an > 0.72:
                        an = np.float32(0.72)
                    elif an < 0.0:
                        an = np.float32(0.0)
                    inv *= np.float32(1.0) - an
                out_inv_glow[y, x, c] = inv


@njit(parallel=True, fastmath=True, cache=True)
def _pass_b_glow_vig_out(
    stage1_01: np.ndarray,
    inv_glow_half: np.ndarray,
    vig_strength: np.float32,
    vig_lut: np.ndarray,
    ny2: np.ndarray,
    nx2: np.ndarray,
    out_255: np.ndarray,
) -> None:
    """2x2-unrolled screen blend of half-res combined bloom+anamorphic glow
    + exact r^2.4 LUT vignette -> output 0..255 float32."""
    h, w, _ = stage1_01.shape
    hh, hw, _ = inv_glow_half.shape
    for hy in prange(hh):
        y0 = hy * 2
        y1 = y0 + 1
        hy1 = hy + 1 if hy + 1 < hh else hh - 1
        for hx in range(hw):
            x0 = hx * 2
            x1 = x0 + 1
            hx1 = hx + 1 if hx + 1 < hw else hw - 1

            g00_b = inv_glow_half[hy, hx, 0]
            g00_g = inv_glow_half[hy, hx, 1]
            g00_r = inv_glow_half[hy, hx, 2]
            g01_b = inv_glow_half[hy, hx1, 0]
            g01_g = inv_glow_half[hy, hx1, 1]
            g01_r = inv_glow_half[hy, hx1, 2]
            g10_b = inv_glow_half[hy1, hx, 0]
            g10_g = inv_glow_half[hy1, hx, 1]
            g10_r = inv_glow_half[hy1, hx, 2]
            g11_b = inv_glow_half[hy1, hx1, 0]
            g11_g = inv_glow_half[hy1, hx1, 1]
            g11_r = inv_glow_half[hy1, hx1, 2]

            # Exact 2x bilinear weights for the 4 pixels inside each 2x2 block.
            for dy in range(2):
                py = y0 + dy
                if py >= h:
                    continue
                yy = ny2[py]
                for dx in range(2):
                    px = x0 + dx
                    if px >= w:
                        continue
                    if dy == 0 and dx == 0:
                        ib, ig, ir = g00_b, g00_g, g00_r
                    elif dy == 0 and dx == 1:
                        ib = np.float32(0.5) * (g00_b + g01_b)
                        ig = np.float32(0.5) * (g00_g + g01_g)
                        ir = np.float32(0.5) * (g00_r + g01_r)
                    elif dy == 1 and dx == 0:
                        ib = np.float32(0.5) * (g00_b + g10_b)
                        ig = np.float32(0.5) * (g00_g + g10_g)
                        ir = np.float32(0.5) * (g00_r + g10_r)
                    else:
                        ib = np.float32(0.25) * (g00_b + g01_b + g10_b + g11_b)
                        ig = np.float32(0.25) * (g00_g + g01_g + g10_g + g11_g)
                        ir = np.float32(0.25) * (g00_r + g01_r + g10_r + g11_r)

                    b = np.float32(1.0) - (np.float32(1.0) - stage1_01[py, px, 0]) * ib
                    g = np.float32(1.0) - (np.float32(1.0) - stage1_01[py, px, 1]) * ig
                    r = np.float32(1.0) - (np.float32(1.0) - stage1_01[py, px, 2]) * ir

                    if vig_strength > 1e-4:
                        r2 = (yy + nx2[px]) * np.float32(0.5)
                        vi = int(r2 * np.float32(1023.0))
                        if vi > 1023:
                            vi = 1023
                        elif vi < 0:
                            vi = 0
                        vf = np.float32(1.0) - vig_strength * vig_lut[vi]
                        b *= vf
                        g *= vf
                        r *= vf

                    b *= np.float32(255.0)
                    g *= np.float32(255.0)
                    r *= np.float32(255.0)
                    if b < 0.0: b = np.float32(0.0)
                    elif b > 255.0: b = np.float32(255.0)
                    if g < 0.0: g = np.float32(0.0)
                    elif g > 255.0: g = np.float32(255.0)
                    if r < 0.0: r = np.float32(0.0)
                    elif r > 255.0: r = np.float32(255.0)
                    out_255[py, px, 0] = b
                    out_255[py, px, 1] = g
                    out_255[py, px, 2] = r


@njit(parallel=True, fastmath=True, cache=True)
def _compute_luma_255(src_255: np.ndarray, out_luma: np.ndarray) -> None:
    h, w, _ = src_255.shape
    for y in prange(h):
        for x in range(w):
            out_luma[y, x] = (
                np.float32(0.114) * src_255[y, x, 0]
                + np.float32(0.587) * src_255[y, x, 1]
                + np.float32(0.299) * src_255[y, x, 2]
            )


@njit(parallel=True, fastmath=True, cache=True)
def _apply_star_twinkle_kernel(
    top_255: np.ndarray,
    luma_255: np.ndarray,
    blur_255: np.ndarray,
    phase_t: np.float32,
) -> None:
    """In-place subtle +/-18% real-pixel upper-sky starlight twinkle (0..255 scale)."""
    h, w, _ = top_255.shape
    for y in prange(h):
        yf = np.float32(y)
        cy = np.cos(np.float32(0.0231) * yf) * np.float32(3.7)
        for x in range(w):
            lv = luma_255[y, x]
            if lv <= 155.0:
                continue
            diff = lv - blur_255[y, x]
            if diff <= 22.0:
                continue
            sw = (diff - np.float32(22.0)) * np.float32(1.0 / 36.0)
            if sw > 1.0:
                sw = np.float32(1.0)
            xf = np.float32(x)
            ph = (
                np.sin(np.float32(0.0173) * xf) * np.float32(4.1)
                + cy
                + np.sin(np.float32(0.0097) * (xf + np.float32(1.3) * yf)) * np.float32(2.9)
                + np.cos(np.float32(0.0139) * (xf - np.float32(0.8) * yf)) * np.float32(2.3)
            )
            delta = np.sin(phase_t + ph) * np.float32(0.18) * sw
            if delta >= 0.0:
                add = delta * np.float32(1.15)
                if add > 0.35:
                    add = np.float32(0.35)
                keep = np.float32(1.0) - add
                for c in range(3):
                    v = top_255[y, x, c] * np.float32(1.0 / 255.0)
                    top_255[y, x, c] = (np.float32(1.0) - (np.float32(1.0) - v) * keep) * np.float32(255.0)
            else:
                mul = np.float32(1.0) + delta * np.float32(0.85)
                if mul < 0.72:
                    mul = np.float32(0.72)
                for c in range(3):
                    top_255[y, x, c] *= mul


def _get_profile(profile_name: str) -> Dict:
    if profile_name not in PROFILES:
        raise KeyError(
            f"Unknown satsuei profile '{profile_name}'. Available: {sorted(PROFILES)}"
        )
    return PROFILES[profile_name]


def _get_tone_lut(profile_name: str, cfg: Dict) -> np.ndarray:
    lut = _TONE_LUT_CACHE.get(profile_name)
    if lut is not None:
        return lut
    x = np.linspace(0.0, 1.0, LUT_SIZE, dtype=np.float32)
    gamma = float(cfg["gamma"])
    toe = float(cfg["toe"])
    lut = (toe + (1.0 - toe) * np.power(x, gamma)).astype(np.float32)
    _TONE_LUT_CACHE[profile_name] = lut
    return lut


def _get_grad_1d(
    profile_name: str, cfg: Dict, h: int, w: int
) -> Tuple[int, np.ndarray, np.ndarray, np.ndarray]:
    key = (profile_name, h, w)
    cached = _GRAD_1D_CACHE.get(key)
    if cached is not None:
        return cached
    g = cfg["gradient"]
    mode_int = 0 if str(g["mode"]) == "screen" else 1
    top_op = np.float32(g["top_opacity"])
    bot_op = np.float32(g["bot_opacity"])
    side_bias = np.float32(g.get("side_bias", 0.0))
    y = np.linspace(0.0, 1.0, h, dtype=np.float32)
    x = np.linspace(0.0, 1.0, w, dtype=np.float32)
    w_top = (top_op * np.power(1.0 - y, 1.25)).astype(np.float32)
    w_bot = (bot_op * np.power(y, 1.25)).astype(np.float32)
    h_bias = np.clip(1.0 + side_bias * 0.65 * (2.0 * x - 1.0), 0.35, 1.65).astype(np.float32)
    res = (mode_int, w_top, w_bot, h_bias)
    _GRAD_1D_CACHE[key] = res
    return res


def _get_vig_1d(h: int, w: int) -> Tuple[np.ndarray, np.ndarray]:
    key = (h, w)
    cached = _VIG_1D_CACHE.get(key)
    if cached is not None:
        return cached
    ny = np.linspace(-1.0, 1.0, h, dtype=np.float32)
    nx = np.linspace(-1.0, 1.0, w, dtype=np.float32)
    res = ((ny * ny).astype(np.float32), (nx * nx).astype(np.float32))
    _VIG_1D_CACHE[key] = res
    return res


def _get_motes(profile_name: str, cfg: Dict) -> List[Dict[str, float]]:
    motes = _MOTE_CACHE.get(profile_name)
    if motes is not None:
        return motes
    count = int(cfg.get("motes_count", 0))
    if count <= 0:
        _MOTE_CACHE[profile_name] = []
        return []
    seed_bytes = hashlib.blake2b(profile_name.encode("utf-8"), digest_size=8).digest()
    seed = int.from_bytes(seed_bytes, "little") & 0xFFFFFFFF
    rng = np.random.default_rng(seed)
    motes = []
    for _ in range(count):
        motes.append(
            {
                "x0": float(rng.uniform(0.03, 0.97)),
                "y0": float(rng.uniform(0.08, 0.94)),
                "vx": float(rng.uniform(0.004, 0.016)) * (1.0 if rng.random() > 0.35 else -0.6),
                "vy": float(rng.uniform(-0.022, -0.007)),
                "radius": float(rng.uniform(1.5, 3.5)),
                "amp_x": float(rng.uniform(0.006, 0.018)),
                "freq_x": float(rng.uniform(0.25, 0.65)),
                "phase": float(rng.uniform(0.0, 2.0 * np.pi)),
                "twinkle_freq": float(rng.uniform(0.45, 1.15)),
                "twinkle_phase": float(rng.uniform(0.0, 2.0 * np.pi)),
                "weight": float(rng.uniform(0.45, 1.0)),
            }
        )
    _MOTE_CACHE[profile_name] = motes
    return motes


def _apply_motes_255(
    out_255: np.ndarray,
    motes: List[Dict[str, float]],
    color_bgr_01: np.ndarray,
    opacity: float,
    t: float,
) -> None:
    """In-place analytic Gaussian splatting of warm drifting air motes (screen blend)."""
    if not motes or opacity <= 1e-4:
        return
    h, w = out_255.shape[:2]
    for m in motes:
        xf = (m["x0"] + m["vx"] * t + m["amp_x"] * np.sin(m["freq_x"] * t + m["phase"])) % 1.0
        yf = (m["y0"] + m["vy"] * t) % 1.0
        cx = xf * (w - 1)
        cy = yf * (h - 1)
        rad = m["radius"]
        sigma = rad * 0.72
        inv_2s2 = np.float32(1.0 / (2.0 * sigma * sigma))
        extent = int(np.ceil(rad * 2.8))
        x0 = max(0, int(np.floor(cx)) - extent)
        x1 = min(w, int(np.ceil(cx)) + extent + 1)
        y0 = max(0, int(np.floor(cy)) - extent)
        y1 = min(h, int(np.ceil(cy)) + extent + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        breathe = 0.62 + 0.38 * np.sin(m["twinkle_freq"] * t + m["twinkle_phase"])
        strength = np.float32(opacity * m["weight"] * breathe)
        if strength <= 1e-4:
            continue
        yy = np.arange(y0, y1, dtype=np.float32)[:, None] - np.float32(cy)
        xx = np.arange(x0, x1, dtype=np.float32)[None, :] - np.float32(cx)
        g = np.exp(-(xx * xx + yy * yy) * inv_2s2) * strength
        patch01 = out_255[y0:y1, x0:x1] * INV_255
        mote_rgb = np.clip(g[..., None] * color_bgr_01[None, None, :], 0.0, 0.85)
        out_255[y0:y1, x0:x1] = (1.0 - (1.0 - patch01) * (1.0 - mote_rgb)) * np.float32(255.0)


def finish_frame(
    frame_f32: np.ndarray,
    profile_name: str,
    t: float,
    f_idx: int,
    extra_bloom: float = 0.0,
) -> np.ndarray:
    """Apply theatrical Satsuei finishing pass to a BGR float32 (0..255) frame.

    Never mutates frame_f32. Returns a new float32 array in [0.0, 255.0].
    """
    _ = f_idx
    cfg = _get_profile(profile_name)
    h, w = frame_f32.shape[:2]
    hw, hh = max(2, w // 2), max(2, h // 2)
    qw, qh = max(2, w // 4), max(2, h // 4)

    src = (
        frame_f32
        if (frame_f32.dtype == np.float32 and frame_f32.flags["C_CONTIGUOUS"])
        else np.ascontiguousarray(frame_f32, dtype=np.float32)
    )
    stage1, skin_u8_q, hi_bloom_half, hi_ana_half, inv_glow_half, luma_top, ana_scratch = _get_tls_buffers(h, w)

    # 1/4-res feathered YCrCb skin mask (~1.2 ms vs 10.7 ms float resize).
    _sample_skin_u8_q(src, skin_u8_q)
    ycrcb_q = cv2.cvtColor(skin_u8_q, cv2.COLOR_BGR2YCrCb)
    skin_q = np.empty((qh, qw), dtype=np.float32)
    _compute_skin_mask_ycrcb(ycrcb_q, skin_q)
    skin_q = cv2.GaussianBlur(
        skin_q, (13, 13), sigmaX=3.0, sigmaY=3.0, borderType=cv2.BORDER_REFLECT101
    )

    lut = _get_tone_lut(profile_name, cfg)
    toe_tint = cfg["toe_tint_bgr"]
    g_cfg = cfg["gradient"]
    top_bgr = g_cfg["top_bgr"]
    bot_bgr = g_cfg["bot_bgr"]
    mode_int, w_top, w_bot, h_bias = _get_grad_1d(profile_name, cfg, h, w)

    bloom_tint = cfg["bloom_tint_bgr"]
    ana_tint = cfg.get("anamorphic_tint_bgr", [1.0, 1.0, 1.0])
    ana_str = float(cfg.get("anamorphic_strength", 0.0))
    ana_thresh_01 = np.float32(float(cfg.get("anamorphic_thresh", 230)) * (1.0 / 255.0)) if ana_str > 1e-4 else np.float32(2.0)

    # Single-sweep fused Stages 1+2+3 + half-res highlight extraction.
    has_ana_px = _pass_a_fused_extract(
        src,
        lut,
        np.float32(toe_tint[0]),
        np.float32(toe_tint[1]),
        np.float32(toe_tint[2]),
        np.float32(cfg.get("vibrance", 0.0)),
        np.float32(cfg.get("skin_protect", 0.72)),
        skin_q,
        mode_int,
        np.float32(top_bgr[0] * (1.0 / 255.0)),
        np.float32(top_bgr[1] * (1.0 / 255.0)),
        np.float32(top_bgr[2] * (1.0 / 255.0)),
        np.float32(bot_bgr[0] * (1.0 / 255.0)),
        np.float32(bot_bgr[1] * (1.0 / 255.0)),
        np.float32(bot_bgr[2] * (1.0 / 255.0)),
        w_top,
        w_bot,
        h_bias,
        np.float32(cfg["bloom_thresh"]),
        np.float32(bloom_tint[0]),
        np.float32(bloom_tint[1]),
        np.float32(bloom_tint[2]),
        ana_thresh_01,
        np.float32(ana_tint[0]),
        np.float32(ana_tint[1]),
        np.float32(ana_tint[2]),
        stage1,
        hi_bloom_half,
        hi_ana_half,
    )

    # Stages 4 & 5 blurs (half-res tight bloom + quarter-res wide bloom + crisp horizontal streak).
    bloom_tight_str = float(cfg["bloom_tight_strength"]) + max(0.0, float(extra_bloom)) * 0.65
    bloom_wide_str = float(cfg["bloom_wide_strength"]) + max(0.0, float(extra_bloom)) * 0.35

    tight_sigma_h = max(0.5, float(cfg["bloom_tight_sigma"]) * 0.5)
    kt = max(3, int(round(tight_sigma_h * 4.0)) | 1)
    tight_half = cv2.GaussianBlur(
        hi_bloom_half, (kt, kt), sigmaX=tight_sigma_h, sigmaY=tight_sigma_h,
        borderType=cv2.BORDER_REFLECT101,
    )

    has_wide = bloom_wide_str > 1e-4
    if has_wide:
        hi_q = cv2.resize(hi_bloom_half, (qw, qh), interpolation=cv2.INTER_AREA)
        wide_sigma_q = max(0.8, float(cfg["bloom_wide_sigma"]) * 0.25)
        kw = max(5, int(round(wide_sigma_q * 4.0)) | 1)
        wide_q = cv2.GaussianBlur(
            hi_q, (kw, kw), sigmaX=wide_sigma_q, sigmaY=wide_sigma_q,
            borderType=cv2.BORDER_REFLECT101,
        )
        wide_half = cv2.resize(wide_q, (hw, hh), interpolation=cv2.INTER_LINEAR)
    else:
        wide_half = tight_half

    has_ana = bool(has_ana_px and ana_str > 1e-4)
    if has_ana:
        vy = cv2.GaussianBlur(
            hi_ana_half, (3, 7), sigmaX=0.5, sigmaY=1.4, borderType=cv2.BORDER_CONSTANT
        )
        sx = cv2.resize(vy, (max(2, hw // 4), hh), interpolation=cv2.INTER_AREA)
        bx = cv2.GaussianBlur(
            sx, (45, 1), sigmaX=11.0, sigmaY=0.1, borderType=cv2.BORDER_CONSTANT
        )
        cv2.resize(bx, (hw, hh), dst=ana_scratch, interpolation=cv2.INTER_LINEAR)
    else:
        ana_scratch = tight_half

    _combine_inv_glow(
        tight_half,
        wide_half,
        ana_scratch,
        np.float32(bloom_tight_str),
        np.float32(bloom_wide_str),
        np.float32(ana_str),
        has_wide,
        has_ana,
        inv_glow_half,
    )

    # Stages 4+5 screen blend + Stage 8 exact r^2.4 LUT vignette -> fresh output array.
    ny2, nx2 = _get_vig_1d(h, w)
    out_255 = np.empty((h, w, 3), dtype=np.float32)
    _pass_b_glow_vig_out(
        stage1,
        inv_glow_half,
        np.float32(cfg.get("vignette_strength", 0.0)),
        _VIG_POW_LUT,
        ny2,
        nx2,
        out_255,
    )

    # Stage 6: Motivated drifting warm air motes (analytic soft Gaussian splats).
    motes = _get_motes(profile_name, cfg)
    if motes:
        mote_col = np.asarray(cfg.get("motes_color_bgr", [155, 215, 255]), dtype=np.float32) * INV_255
        _apply_motes_255(out_255, motes, mote_col, float(cfg.get("motes_opacity", 0.0)), float(t))

    # Stage 7: Subtle real-pixel upper-sky starlight twinkle (upper 42% of frame).
    if bool(cfg.get("star_twinkle", False)):
        star_h = luma_top.shape[0]
        top = out_255[:star_h]
        _compute_luma_255(top, luma_top)
        blur_top = cv2.GaussianBlur(
            luma_top, (15, 15), sigmaX=3.5, sigmaY=3.5, borderType=cv2.BORDER_REFLECT101
        )
        _apply_star_twinkle_kernel(
            top, luma_top, blur_top, np.float32(2.0 * np.pi * 0.85 * t)
        )

    return out_255
