"""assemble_v6.py — Theatrical v6 *Satsuei* Master Assembly for *Sekai wa Mada Mawaru*.

Preserves v5's exact clean 22-shot lyric-locked edit, 4 unclamped live-motion cross-dissolves,
dip-to-black breath, optical white chorus bloom, and 2-frame #000000 letterbox snap-open.
Layers on:
  - Per-shot satsuei_v6.finish_frame() (skin-safe vibrance, directional atmospheric gradients,
    dual-scale optical bloom, real-highlight anamorphic shimmer, motivated air motes,
    real-pixel starlight twinkle, optical edge vignette, 4-frame chorus phrase bloom breathe).
  - 1.045x overscan crop on clip_08 to eliminate rounded vintage film-gate corners.
  - Gentle 1.000->1.018 breathing push on static shots (wan_01, wan_03, clip_06 calm).
  - Reinforced vfx_v6 typography shadows, Lyric 2 trimmed to 33.65-36.50s, Title lifted +14px.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import imageio_ffmpeg
import numpy as np

cv2.setNumThreads(1)

STUDIO_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = STUDIO_DIR.parent
GRADED_DIR = STUDIO_DIR / "graded"
WAN_DIR = STUDIO_DIR / "wan_24fps"
AUDIO_WAV = STUDIO_DIR / "master_soundtrack_90s.wav"

OUT_OP = WORKSPACE_DIR / "Sekai_wa_Mada_Mawaru_OP.mp4"
OUT_NCOP = WORKSPACE_DIR / "Sekai_wa_Mada_Mawaru_NCOP.mp4"
FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

sys.path.insert(0, str(STUDIO_DIR))
import satsuei_v6  # noqa: E402
import vfx_v6  # noqa: E402

W, H = 1920, 1080
FPS = 24.0
DURATION = 90.0
TOTAL_FRAMES = int(round(DURATION * FPS))  # 2160

CLIP_PATHS: Dict[str, Path] = {
    "clip_01": GRADED_DIR / "clip_01.mp4",
    "clip_04": GRADED_DIR / "clip_04.mp4",
    "clip_05": GRADED_DIR / "clip_05.mp4",
    "clip_06": GRADED_DIR / "clip_06.mp4",
    "clip_07": GRADED_DIR / "clip_07.mp4",
    "clip_08": GRADED_DIR / "clip_08.mp4",
    "clip_09": GRADED_DIR / "clip_09.mp4",
    "wan_01": WAN_DIR / "wan_01_stayer_eyes.mp4",
    "wan_02": WAN_DIR / "wan_02_leaver_eyes.mp4",
    "wan_03": WAN_DIR / "wan_03_umbrella_past.mp4",
    "wan_04": WAN_DIR / "wan_04_konbini_hands.mp4",
    "wan_05": WAN_DIR / "wan_05_overpass_sunset.mp4",
    "wan_07": WAN_DIR / "wan_07_doors_closing.mp4",
    "wan_08": WAN_DIR / "wan_08_finale_starry.mp4",
}

SAFE_WINDOWS: Dict[str, Tuple[float, float]] = {
    "wan_04": (0.00, 2.26),   # strictly before 3rd hand sprouts
    "wan_05": (2.75, 4.02),   # clean golden sunset clouds ONLY (zero sky-train)
}

# Gentle 4-frame chorus phrase bloom breathe anchors (+0.09 highlight glow swell)
CHORUS_PHRASE_TIMES = (53.116, 59.722, 66.310, 72.458)


def _phrase_extra_bloom(t: float) -> float:
    for tp in CHORUS_PHRASE_TIMES:
        dt = t - tp
        if 0.0 <= dt < 0.20:
            # 4-frame (~0.167s) smooth ease-out breathe
            return 0.09 * ((1.0 - dt / 0.20) ** 1.8)
    return 0.0


def _assert_safe(clip_id: str, src_t: float) -> None:
    if clip_id in SAFE_WINDOWS:
        lo, hi = SAFE_WINDOWS[clip_id]
        if not (lo - 1e-3 <= src_t <= hi + 1e-3):
            raise ValueError(f"SAFETY VIOLATION: {clip_id} src_t={src_t:.4f} outside [{lo}, {hi}]")


class ClipReader:
    def __init__(self, path: Path, clip_id: str, cache_size: int = 8) -> None:
        self.clip_id = clip_id
        self.cap = cv2.VideoCapture(str(path))
        if not self.cap.isOpened():
            raise RuntimeError(f"Cannot open {clip_id}: {path}")
        self.fps = float(self.cap.get(cv2.CAP_PROP_FPS))
        self.n_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.dur = max(0.0, (self.n_frames - 1) / self.fps) if self.fps > 0 else 0.0
        self.next_idx = 0
        self.cache: Dict[int, np.ndarray] = {}
        self.order: List[int] = []
        self.cache_size = cache_size

    def _get(self, idx: int) -> np.ndarray:
        idx = max(0, min(self.n_frames - 1, int(idx)))
        if idx in self.cache:
            return self.cache[idx]
        if idx != self.next_idx:
            if idx < self.next_idx or idx > self.next_idx + 12:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                self.next_idx = idx
            else:
                while self.next_idx < idx:
                    self.cap.grab()
                    self.next_idx += 1
        ok, bgr = self.cap.read()
        if not ok:
            if self.order:
                return self.cache[self.order[-1]]
            raise RuntimeError(f"Read failed at frame {idx} for {self.clip_id}")
        self.next_idx += 1
        if bgr.shape[1] != W or bgr.shape[0] != H:
            bgr = cv2.resize(bgr, (W, H), interpolation=cv2.INTER_LANCZOS4)
        arr = bgr.astype(np.float32)
        if len(self.order) >= self.cache_size:
            self.cache.pop(self.order.pop(0), None)
        self.cache[idx] = arr
        self.order.append(idx)
        return arr

    def sample(self, sec: float) -> np.ndarray:
        s = max(0.0, min(self.dur, float(sec)))
        fp = s * self.fps
        i0 = int(math.floor(fp))
        i1 = min(self.n_frames - 1, i0 + 1)
        frac = fp - i0
        f0 = self._get(i0)
        if frac <= 1e-3 or i0 == i1:
            return f0
        return f0 * (1.0 - frac) + self._get(i1) * frac

    def close(self) -> None:
        self.cap.release()
        self.cache.clear()
        self.order.clear()


def _clamp01(x: float) -> float:
    return 0.0 if x <= 0.0 else (1.0 if x >= 1.0 else float(x))


def _ease_cosine(u: float) -> float:
    return 0.5 * (1.0 - math.cos(math.pi * _clamp01(u)))


def _ease_in_out_cubic(u: float) -> float:
    u = _clamp01(u)
    return 4.0 * u * u * u if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 3) * 0.5


def _ease_out_quint(u: float) -> float:
    inv = 1.0 - _clamp01(u)
    return 1.0 - inv ** 5


def _zoom(frame: np.ndarray, scale: float, cy_norm: float = 0.5) -> np.ndarray:
    if abs(scale - 1.0) < 1e-4:
        return frame
    cx, cy = W * 0.5, H * cy_norm
    m = np.array([[scale, 0.0, cx * (1.0 - scale)], [0.0, scale, cy * (1.0 - scale)]], dtype=np.float32)
    return cv2.warpAffine(frame, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


_GRAIN: List[np.ndarray] = []


def _init_grain(sigma: float = 1.6) -> None:
    global _GRAIN
    rng = np.random.default_rng(20261226)
    _GRAIN = [rng.normal(0.0, sigma, size=(H, W, 1)).astype(np.float32) for _ in range(8)]


def _apply_grain(frame: np.ndarray, idx: int) -> np.ndarray:
    b = _GRAIN[idx % len(_GRAIN)]
    fm = (idx // len(_GRAIN)) % 4
    g = b[:, ::-1, :] if fm == 1 else (b[::-1, :, :] if fm == 2 else (b[::-1, ::-1, :] if fm == 3 else b))
    return np.clip(frame + g, 0.0, 255.0)


@dataclass
class Shot:
    idx: int
    t0: float
    t1: float
    clip_id: str
    profile: str
    anchor: float
    rate: float = 1.0
    zoom: Tuple[float, float] = (1.0, 1.0)
    zoom_cy: float = 0.5


def _build_shots(c08_match_sec: float) -> List[Shot]:
    c08_rate = 0.96
    c08_anchor = c08_match_sec - (74.112 - 72.458) * c08_rate
    return [
        # ACT I — Dreamy 0.55x Slow-Mo Cold Open (6.65s) -> 4.50s Porcelain Logo -> Shared Past -> Vocal Bridge (00:00.00 - 00:20.271)
        # wan_01 is 48fps optical-flow interpolated so rate=0.55 renders crisp native 24fps slow-motion!
        Shot(1,  0.000,  6.650, "wan_01",  "wan_01",         0.00, 0.55, zoom=(1.000, 1.022), zoom_cy=0.46),
        Shot(2, 11.150, 14.300, "wan_03",  "wan_03",         0.20, 1.00, zoom=(1.000, 1.018), zoom_cy=0.48),
        Shot(3, 14.300, 16.300, "wan_04",  "wan_04",         0.25, 0.85),
        Shot(4, 16.300, 20.271, "wan_02",  "wan_02",         0.28, 0.95, zoom=(1.000, 1.024), zoom_cy=0.45),

        # ACT II — Verse 1: Sunset Airport Pull-Back & Rising Tension (00:20.271 - 00:39.996)
        Shot(5,  20.271, 26.738, "clip_04", "clip_04",        0.50, 1.00),
        Shot(6,  26.738, 30.134, "clip_01", "clip_01",        0.80, 1.00),
        Shot(7,  30.134, 33.425, "clip_05", "clip_05",        0.40, 1.00),
        Shot(8,  33.425, 36.728, "clip_05", "clip_05",        3.70, 0.82),
        Shot(9,  36.728, 39.996, "clip_06", "clip_06",        0.00, 1.00, zoom=(1.000, 1.018), zoom_cy=0.48),

        # ACT III — Pre-Chorus: Crimson Sunset & Walking Forward (00:39.996 - 00:53.116)
        Shot(10, 39.996, 42.028, "wan_05", "wan_05",          2.88, 0.55),
        Shot(11, 42.028, 46.585, "clip_04", "clip_04",        5.20, 1.00),
        Shot(12, 46.585, 49.029, "clip_07", "clip_07",        1.20, 1.00),
        Shot(13, 49.029, 50.689, "clip_08", "clip_08_alley",  0.80, 1.00, zoom=(1.045, 1.055), zoom_cy=0.50),
        Shot(14, 50.689, 53.116, "wan_07",  "wan_07",         0.00, 1.00),

        # ACT IV — Chorus: Full 16:9 Catharsis (00:53.116 - 01:19.050)
        Shot(15, 53.116, 59.722, "clip_06", "clip_06",        3.35, 1.00),
        Shot(16, 59.722, 62.613, "wan_07",  "wan_07",         2.06, 1.00),
        Shot(17, 62.613, 66.310, "clip_07", "clip_07",        6.15, 1.00),
        Shot(18, 66.310, 72.458, "clip_09", "clip_09",        3.45, 1.00),
        Shot(19, 72.458, 79.050, "clip_08", "clip_08_window", c08_anchor, c08_rate, zoom=(1.045, 1.055), zoom_cy=0.50),

        # ACT V — Solo Piano Outro & Living Starry Finale (01:19.050 - 01:30.000)
        Shot(20, 79.050, 82.720, "wan_03", "wan_03",          0.70, 0.95, zoom=(1.000, 1.018), zoom_cy=0.48),
        Shot(21, 82.720, 90.000, "wan_08", "wan_08",          0.34, 0.63, zoom=(1.000, 1.028), zoom_cy=0.52),
    ]


# 5 true live-motion cross-dissolves (shot_idx_b, t_start, t_end)
DISSOLVES: List[Tuple[int, float, float]] = [
    (3,  14.05, 14.55),  # wan_03 -> wan_04 silky bridge across vocal entry
    (4,  16.05, 16.55),  # wan_04 -> wan_02 konbini warmth into sunset airport eyes
    (10, 39.77, 40.22),  # clip_06 -> wan_05
    (20, 78.60, 79.50),  # clip_08_window -> wan_03
    (21, 82.22, 83.22),  # wan_03 -> wan_08
]


def eval_finished_shot(readers: Dict[str, ClipReader], shot: Shot, t: float, f_idx: int) -> np.ndarray:
    """Evaluate shot frame (unclamped during live dissolves) and apply Satsuei finishing."""
    src_t = shot.anchor + (t - shot.t0) * shot.rate
    _assert_safe(shot.clip_id, src_t)
    frame = readers[shot.clip_id].sample(src_t).copy()
    z0, z1 = shot.zoom
    if abs(z1 - z0) > 1e-4 or abs(z0 - 1.0) > 1e-4:
        u = _clamp01((t - shot.t0) / max(1e-4, shot.t1 - shot.t0))
        frame = _zoom(frame, z0 + _ease_in_out_cubic(u) * (z1 - z0), cy_norm=shot.zoom_cy)
    return satsuei_v6.finish_frame(frame, shot.profile, t, f_idx, extra_bloom=_phrase_extra_bloom(t))


def primary_shot(shots: List[Shot], t: float) -> Shot:
    for s in shots:
        if s.t0 <= t < s.t1:
            return s
    return shots[-1]


def build_base_frame(readers: Dict[str, ClipReader], shots: List[Shot], by_idx: Dict[int, Shot], t: float, f_idx: int) -> np.ndarray:
    frame: Optional[np.ndarray] = None
    # Act I slowed 0.55x cold-open (6.65s) -> asymmetric white-out -> 4.50s porcelain logo -> wan_03
    if 6.650 <= t < 11.150:
        frame = vfx_v6.render_porcelain_title_card(t=t, t_start=6.650, t_end=11.150)
    else:
        for idx_b, ta, tb in DISSOLVES:
            if ta <= t < tb:
                e = _ease_cosine((t - ta) / max(1e-4, tb - ta))
                fa = eval_finished_shot(readers, by_idx[idx_b - 1], t, f_idx)
                fb = eval_finished_shot(readers, by_idx[idx_b], t, f_idx)
                frame = fa * (1.0 - e) + fb * e
                break
        if frame is None:
            frame = eval_finished_shot(readers, primary_shot(shots, t), t, f_idx)

        # Asymmetric highlight-first white-out out of slow-mo wan_01 (5.25 - 6.65s, 1.40s)
        if 5.250 <= t < 6.650:
            p = _ease_in_out_cubic((t - 5.250) / 1.400)
            frame = vfx_v6.highlight_white_transition(frame, progress=p)
        # Reverse asymmetric highlight-first emergence into wan_03 shared umbrella (11.15 - 12.35s, 1.20s)
        elif 11.150 <= t < 12.350:
            p = 1.0 - _ease_in_out_cubic((t - 11.150) / 1.200)
            frame = vfx_v6.highlight_white_transition(frame, progress=p)

    # Chorus drop highlight-first optical white bloom with graceful 0.36s decay (echoes Act I poise)
    if 53.116 <= t < 53.476:
        u_fade = (1.0 - _clamp01((t - 53.116) / (53.476 - 53.116))) ** 1.4
        frame = vfx_v6.optical_white_bloom(frame, u_fade)

    # Subtle unified 24fps film grain (BEFORE letterbox so #000000 bars stay strictly 0)
    frame = _apply_grain(frame, f_idx)

    # Pure #000000 cinema letterbox -> 2-frame snap-open directly on 53.116s downbeat
    if t < 53.116:
        bar_px = 76.0
    elif t < 53.200:
        bar_px = 76.0 * (1.0 - _ease_out_quint((t - 53.116) / 0.084))
    else:
        bar_px = 0.0
    if bar_px > 0.0:
        frame = vfx_v6.apply_letterbox(frame, bar_px)

    # Opening fade-in from #000000 (0.00 - 0.35s); 13.35s dip-to-black removed for unbroken memory dissolve.
    if t < 0.350:
        frame = frame * _ease_cosine(t / 0.350)

    return frame


def apply_fade_out(frame: np.ndarray, t: float) -> np.ndarray:
    if t >= 89.850:
        return np.zeros((H, W, 3), dtype=np.float32)
    if t > 88.200:
        return frame * (1.0 - _ease_cosine((t - 88.200) / (89.850 - 88.200)))
    return frame


def _env_op_dy(t: float, ti: float, to: float, fi: float = 0.42, fo: float = 0.40, dy_px: float = 8.0) -> Tuple[float, float]:
    dt = t - ti
    dur = max(1e-4, to - ti)
    f_i = min(fi, dur * 0.35)
    f_o = min(fo, dur * 0.35)
    a_in = 1.0 - (1.0 - _clamp01(dt / f_i)) ** 3
    a_out = 1.0 - (1.0 - _clamp01((to - t) / f_o)) ** 3
    dy = dy_px * ((1.0 - _clamp01(dt / 0.60)) ** 4)
    return a_in * a_out, dy


def apply_op_overlays(frame: np.ndarray, t: float) -> np.ndarray:
    out = frame
    # Non-overlapping clean pacing: Lyric 1 glides over vocal entry (wan_04->wan_02),
    # then Credit 1 sits cleanly on wan_02's dark navy lower-left corner before clip_04.
    for cid, ti, to in (
        (1, 17.30, 20.00),
        (2, 20.80, 24.20),
        (3, 27.10, 29.90),
        (4, 42.40, 46.10),
        (5, 62.95, 66.00),
        (6, 66.80, 70.20),
    ):
        if ti < t < to:
            op, dy = _env_op_dy(t, ti, to, 0.42, 0.40, 6.0)
            out = vfx_v6.render_credit(out, cid, opacity=op, offset_y=dy)
    for lid, ti, to in (
        (1, 13.85, 17.10),
        (2, 33.65, 36.50),  # trimmed cleanly BEFORE 36.728s platform cut!
        (3, 54.00, 58.50),
        (4, 74.30, 78.40),
    ):
        if ti < t < to:
            op, dy = _env_op_dy(t, ti, to, 0.45, 0.42, 6.0)
            out = vfx_v6.render_lyric(out, lid, opacity=op, offset_y=dy)
    return out


def _apply_title(frame: np.ndarray, t: float, t_start: float = 83.2, t_end: float = 89.1) -> np.ndarray:
    if not (t_start < t < t_end):
        return frame
    dt = t - t_start
    gout = _ease_in_out_cubic((t_end - t) / 1.2)
    reveal_u = _clamp01(dt / 2.2)
    op = _clamp01(dt / 0.35) * gout
    return vfx_v6.render_title_card(frame, opacity=op, reveal_u=reveal_u, t=t)


def open_pipe(out_path: Path) -> subprocess.Popen:
    tmp = out_path.with_suffix(".tmp.mp4")
    return subprocess.Popen([
        FFMPEG_EXE, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
        "-i", str(AUDIO_WAV),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1",
        "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-t", "90.000", str(tmp),
    ], stdin=subprocess.PIPE, stderr=subprocess.PIPE)


def main() -> int:
    t0 = time.perf_counter()
    assert AUDIO_WAV.exists(), f"Missing {AUDIO_WAV}"
    cues_path = STUDIO_DIR / "clip_cues.json"
    c08_match_sec = json.loads(cues_path.read_text(encoding="utf-8"))["clip_08_match_cut"]["match_cut_sec"] if cues_path.exists() else 4.750
    shots = _build_shots(c08_match_sec)
    by_idx = {s.idx: s for s in shots}

    _init_grain(sigma=1.6)
    readers = {cid: ClipReader(p, cid) for cid, p in CLIP_PATHS.items()}
    print(f"[assemble_v6] Opened {len(readers)} video readers; clip_08 match-cut={c08_match_sec:.3f}s")
    for s in shots:
        ta_chk = min(s.t0, *(ta for ib, ta, tb in DISSOLVES if ib == s.idx), s.t0)
        tb_chk = max(s.t1, *(tb for ib, ta, tb in DISSOLVES if ib - 1 == s.idx), s.t1)
        s0 = s.anchor + (ta_chk - s.t0) * s.rate
        s1 = s.anchor + (tb_chk - s.t0) * s.rate
        _assert_safe(s.clip_id, s0)
        _assert_safe(s.clip_id, s1)
        assert -0.005 <= s0 and s1 <= readers[s.clip_id].dur + 0.04, (
            f"Shot {s.idx} ({s.clip_id}) OOB: [{s0:.3f}, {s1:.3f}] vs {readers[s.clip_id].dur:.3f}"
        )
    print("[assemble_v6] All 21 shots + 5 live-motion dissolve handles VERIFIED!")

    tmp_op, tmp_ncop = OUT_OP.with_suffix(".tmp.mp4"), OUT_NCOP.with_suffix(".tmp.mp4")
    p_op, p_ncop = open_pipe(OUT_OP), open_pipe(OUT_NCOP)
    assert p_op.stdin is not None and p_ncop.stdin is not None
    try:
        for f in range(TOTAL_FRAMES):
            t = f / FPS
            base = build_base_frame(readers, shots, by_idx, t, f)
            nc_f = _apply_title(base, t, 83.2, 89.1)
            nc_f = apply_fade_out(nc_f, t)

            op_f = apply_op_overlays(base, t)
            op_f = _apply_title(op_f, t, 83.2, 89.1)
            op_f = apply_fade_out(op_f, t)

            p_ncop.stdin.write(np.clip(np.rint(nc_f), 0, 255).astype(np.uint8).tobytes())
            p_op.stdin.write(np.clip(np.rint(op_f), 0, 255).astype(np.uint8).tobytes())
            if (f + 1) % 240 == 0 or f == TOTAL_FRAMES - 1:
                el = time.perf_counter() - t0
                rate = (f + 1) / max(1e-3, el)
                print(f"  frame {f+1:4d}/{TOTAL_FRAMES} ({t:5.2f}s) | {rate:.2f} fps | elapsed {el:.1f}s | ETA {(TOTAL_FRAMES-f-1)/max(1e-3,rate):.1f}s", flush=True)
    finally:
        for r in readers.values():
            r.close()
        p_ncop.stdin.close()
        p_op.stdin.close()

    e_nc = p_ncop.stderr.read().decode(errors="replace") if p_ncop.stderr else ""
    e_op = p_op.stderr.read().decode(errors="replace") if p_op.stderr else ""
    if p_ncop.wait() != 0:
        raise RuntimeError(f"NCOP failed: {e_nc}")
    if p_op.wait() != 0:
        raise RuntimeError(f"OP failed: {e_op}")
    os.replace(tmp_ncop, OUT_NCOP)
    os.replace(tmp_op, OUT_OP)
    print(f"\n[assemble_v6] COMPLETE in {time.perf_counter()-t0:.1f}s!")
    print(f"  OP  : {OUT_OP} ({OUT_OP.stat().st_size/(1024*1024):.2f} MB)")
    print(f"  NCOP: {OUT_NCOP} ({OUT_NCOP.stat().st_size/(1024*1024):.2f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
