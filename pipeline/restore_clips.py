"""restore_clips.py — v6 Restoration & Base Clean Grade for 8 original Veo clips.

Processes: clip_01, 03, 04, 05, 06, 07, 08, 09 (dropping only clip_02).
- Exact D4-symmetrized 48x48 inverse-alpha watermark removal + 2px perimeter TELEA inpaint.
- Subtle cel-harmonization on clip_03 (22% bilateral smooth d=5, sigmaColor=18, sigmaSpace=18).
- Clean balanced base grade (leaves luminous headroom for satsuei_v6.py finishing pass!).
- Measures exact clip_03 golden IC reader tap flash & clip_08 built-in hard match-cut.
"""

from __future__ import annotations

import concurrent.futures
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, Tuple

import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(1)

STUDIO_DIR = Path(__file__).resolve().parent
WORKSPACE = STUDIO_DIR.parent
GRADED_DIR = STUDIO_DIR / "graded"
FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

WM_X0, WM_X1 = 1136, 1184
WM_Y0, WM_Y1 = 576, 624
PAD = 6
WIN_X0, WIN_X1 = WM_X0 - PAD, WM_X1 + PAD
WIN_Y0, WIN_Y1 = WM_Y0 - PAD, WM_Y1 + PAD
QA_FRAME_IDX = 120

CLIPS: Dict[str, Dict] = {
    "01": {"file": "gemini_generated_video_9e0baf5f.mp4", "label": "01 Rainy Dusk Intersection",
           "contrast": 0.14, "sat": 1.08, "bloom_strength": 0.08, "bloom_thresh": 0.62, "bloom_tint_bgr": (0.58, 0.80, 1.06),
           "shadow_bgr": (0.011, 0.004, -0.007), "mid_bgr": (0.001, 0.000, 0.001), "hi_bgr": (-0.008, 0.002, 0.010)},
    "03": {"file": "gemini_generated_video_0195645a.mp4", "label": "03 Ticket Gate IC Tap (Cel-Harmonized)",
           "contrast": 0.13, "sat": 1.09, "bloom_strength": 0.09, "bloom_thresh": 0.60, "bloom_tint_bgr": (0.62, 0.84, 1.06),
           "shadow_bgr": (0.018, 0.007, -0.006), "mid_bgr": (0.004, 0.002, 0.000), "hi_bgr": (-0.006, 0.003, 0.011),
           "cel_harmonize": True},
    "04": {"file": "gemini_generated_video_32cd7c59.mp4", "label": "04 Leaver Dusk Airport Concourse",
           "contrast": 0.13, "sat": 1.10, "bloom_strength": 0.09, "bloom_thresh": 0.58, "bloom_tint_bgr": (0.60, 0.76, 1.12),
           "shadow_bgr": (0.009, -0.003, 0.003), "mid_bgr": (0.001, -0.001, 0.005), "hi_bgr": (-0.005, 0.000, 0.012)},
    "05": {"file": "gemini_generated_video_93445089.mp4", "label": "05 Leaver Walking Past Travelers",
           "contrast": 0.14, "sat": 1.11, "bloom_strength": 0.09, "bloom_thresh": 0.58, "bloom_tint_bgr": (0.66, 0.74, 1.10),
           "shadow_bgr": (0.010, -0.004, 0.005), "mid_bgr": (0.002, -0.001, 0.005), "hi_bgr": (-0.004, 0.000, 0.012)},
    "06": {"file": "gemini_generated_video_44b471aa.mp4", "label": "06 Stayer Cold Dawn Platform",
           "contrast": 0.15, "sat": 1.07, "bloom_strength": 0.08, "bloom_thresh": 0.64, "bloom_tint_bgr": (0.76, 0.88, 1.00),
           "shadow_bgr": (0.015, 0.005, -0.010), "mid_bgr": (0.005, 0.002, -0.005), "hi_bgr": (0.002, 0.002, 0.004)},
    "07": {"file": "gemini_generated_video_97892eaf.mp4", "label": "07 Leaver Airport Glass Walkway",
           "contrast": 0.14, "sat": 1.12, "bloom_strength": 0.09, "bloom_thresh": 0.60, "bloom_tint_bgr": (0.82, 0.76, 1.08),
           "shadow_bgr": (0.014, 0.006, -0.005), "mid_bgr": (0.004, 0.001, 0.001), "hi_bgr": (0.003, -0.002, 0.009)},
    "08": {"file": "gemini_generated_video_1a2cdcbe.mp4", "label": "08 Amber Lamps to Dusk Window",
           "contrast": 0.13, "sat": 1.10, "bloom_strength": 0.09, "bloom_thresh": 0.58, "bloom_tint_bgr": (0.50, 0.78, 1.10),
           "shadow_bgr": (0.013, 0.002, -0.007), "mid_bgr": (0.000, 0.001, 0.003), "hi_bgr": (-0.010, 0.002, 0.013)},
    "09": {"file": "gemini_generated_video_50c63b6a.mp4", "label": "09 Crane Pullback Starry Skyline",
           "contrast": 0.12, "sat": 1.11, "bloom_strength": 0.09, "bloom_thresh": 0.60, "bloom_tint_bgr": (0.64, 0.80, 1.08),
           "shadow_bgr": (0.014, 0.003, -0.003), "mid_bgr": (0.003, 0.000, 0.001), "hi_bgr": (-0.005, 0.002, 0.010)},
}


def estimate_alpha_template(clip06_path: Path, n_frames: int = 30) -> Tuple[np.ndarray, np.ndarray]:
    cap = cv2.VideoCapture(str(clip06_path))
    border_mask = np.zeros((60, 60), dtype=bool)
    border_mask[:PAD, :] = True; border_mask[-PAD:, :] = True
    border_mask[:, :PAD] = True; border_mask[:, -PAD:] = True
    patches, scores = [], []
    while True:
        ret, frame = cap.read()
        if not ret: break
        patch = frame[WIN_Y0:WIN_Y1, WIN_X0:WIN_X1].astype(np.float32)
        bv = patch[border_mask]
        patches.append(patch); scores.append(float(bv.std()) + 0.3 * float(bv.mean()))
    cap.release()
    sel = np.asarray(patches, np.float32)[np.argsort(scores)[:n_frames]]
    yy, xx = np.mgrid[0:60, 0:60]
    af = np.stack([xx[border_mask], yy[border_mask], np.ones(border_mask.sum())], axis=1)
    ap = np.linalg.pinv(af)
    afull = np.stack([xx.ravel(), yy.ravel(), np.ones(3600)], axis=1)
    astack = []
    for p in sel:
        bg = np.empty_like(p)
        for c in range(3):
            bg[:, :, c] = (afull @ (ap @ p[border_mask, c])).reshape(60, 60)
        astack.append(np.clip((p - bg) / np.maximum(255.0 - bg, 1.0), 0.0, 1.0).mean(axis=2))
    a48 = np.median(np.stack(astack, axis=0), axis=0)[PAD:PAD + 48, PAD:PAD + 48]
    d4 = []
    for k in range(4):
        r = np.rot90(a48, k)
        d4.append(r); d4.append(np.fliplr(r))
    a48d = np.where(np.median(np.stack(d4, axis=0), axis=0) < 0.008, 0.0, np.median(np.stack(d4, axis=0), axis=0)).astype(np.float32)
    a60 = np.pad(a48d, ((PAD, PAD), (PAD, PAD)), mode="constant", constant_values=0.0)
    core = (a60 > 0.025).astype(np.uint8)
    k3 = np.ones((3, 3), dtype=np.uint8)
    ring = ((cv2.dilate(core, k3, 1) - cv2.erode(core, k3, 1)) > 0).astype(np.uint8) * 255
    print(f"[alpha] D4 MAE={np.abs(a48 - a48d).mean():.5f} | max={a48d.max():.4f}")
    return a60, ring


def build_grade_luts(cfg: Dict, toe: float = 0.010, ceiling: float = 0.996) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    x = np.linspace(0.0, 1.0, 256, dtype=np.float32)
    s = x * x * (3.0 - 2.0 * x)
    base = x + float(cfg["contrast"]) * (s - x)
    w_sh, w_md, w_hi = (1.0 - base) ** 2, np.maximum(np.sin(np.pi * np.clip(base, 0.0, 1.0)), 0.0) ** 1.4, base ** 2
    bgr_luts = np.empty((1, 256, 3), dtype=np.uint8)
    for ch in range(3):
        t = base + cfg["shadow_bgr"][ch] * w_sh + cfg["mid_bgr"][ch] * w_md + cfg["hi_bgr"][ch] * w_hi
        bgr_luts[0, :, ch] = np.clip(np.rint((toe + (ceiling - toe) * np.clip(t, 0.0, 1.0)) * 255.0), 0, 255).astype(np.uint8)
    sat = float(cfg["sat"])
    u = ((np.arange(256, dtype=np.float32) - 128.0) / 128.0) * sat
    au, knee = np.abs(u), 0.85
    db = np.where(au <= knee, u, np.sign(u) * (knee + (1.0 - knee) * np.tanh((au - knee) / (1.0 - knee))))
    chroma_lut = np.clip(np.rint(128.0 + db * 128.0), 0, 255).astype(np.uint8)
    hr = np.clip((x - float(cfg["bloom_thresh"])) / max(1.0 - float(cfg["bloom_thresh"]), 1e-4), 0.0, 1.0)
    return bgr_luts, chroma_lut, (hr ** 1.65).astype(np.float32)


def apply_grade(frame_bgr: np.ndarray, bgr_luts: np.ndarray, chroma_lut: np.ndarray,
                hi_curve: np.ndarray, bloom_strength: float, bloom_tint_bgr: Tuple[float, float, float],
                q_size: Tuple[int, int]) -> np.ndarray:
    graded = cv2.LUT(frame_bgr, bgr_luts)
    yc = cv2.cvtColor(graded, cv2.COLOR_BGR2YCrCb)
    yc[:, :, 1] = cv2.LUT(yc[:, :, 1], chroma_lut)
    yc[:, :, 2] = cv2.LUT(yc[:, :, 2], chroma_lut)
    graded = cv2.cvtColor(yc, cv2.COLOR_YCrCb2BGR)
    if bloom_strength <= 1e-4:
        return graded
    sm = cv2.resize(graded, q_size, interpolation=cv2.INTER_AREA)
    luma = 0.114 * sm[:, :, 0].astype(np.float32) + 0.587 * sm[:, :, 1].astype(np.float32) + 0.299 * sm[:, :, 2].astype(np.float32)
    peak = np.maximum(np.maximum(sm[:, :, 0], sm[:, :, 1]), sm[:, :, 2]).astype(np.float32)
    mask = hi_curve[np.clip(np.rint(0.65 * luma + 0.35 * peak), 0, 255).astype(np.uint8)]
    bs = sm.astype(np.float32) * (mask[:, :, None] / 255.0) * np.asarray(bloom_tint_bgr, np.float32)[None, None, :]
    bf = cv2.resize(cv2.GaussianBlur(bs, (0, 0), sigmaX=6.5, sigmaY=6.5, borderType=cv2.BORDER_REFLECT101),
                    (frame_bgr.shape[1], frame_bgr.shape[0]), interpolation=cv2.INTER_LINEAR)
    out = 1.0 - (1.0 - graded.astype(np.float32) * (1.0 / 255.0)) * (1.0 - np.clip(bf * bloom_strength, 0.0, 0.85))
    return np.clip(np.rint(out * 255.0), 0, 255).astype(np.uint8)


def measure_cues() -> Dict:
    c3 = cv2.VideoCapture(str(WORKSPACE / CLIPS["03"]["file"]))
    fps3 = float(c3.get(cv2.CAP_PROP_FPS))
    scores = []
    while True:
        ok, f = c3.read()
        if not ok: break
        roi = f[220:520, 640:960].astype(np.float32)
        b, g, r = roi[..., 0], roi[..., 1], roi[..., 2]
        ye = np.maximum(0.0, 0.5 * (r + g) - 0.65 * b)
        bc = np.maximum(0.0, (r + g + b) / 3.0 - 180.0)
        scores.append(float((ye > 65.0).mean() * 100.0 + bc.mean()))
    c3.release()
    arr = np.array(scores)
    i0, i1 = int(3.0 * fps3), min(len(arr), int(4.8 * fps3))
    pk3 = i0 + int(np.argmax(arr[i0:i1]))
    base = float(np.median(arr[int(2.6 * fps3):int(3.2 * fps3)]))
    th = base + 0.45 * (float(arr[pk3]) - base)
    on3 = next((k for k in range(i0, pk3 + 1) if arr[k] >= th), pk3)

    c8 = cv2.VideoCapture(str(WORKSPACE / CLIPS["08"]["file"]))
    fps8 = float(c8.get(cv2.CAP_PROP_FPS))
    prev = None; d8 = []
    while True:
        ok, f = c8.read()
        if not ok: break
        g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (320, 180)).astype(np.float32)
        if prev is not None: d8.append(float(np.mean(np.abs(g - prev))))
        prev = g
    c8.release()
    da = np.array(d8)
    j0, j1 = int(4.0 * fps8), min(len(da), int(5.5 * fps8))
    pk8 = j0 + int(np.argmax(da[j0:j1])) + 1
    return {
        "clip_03_ic_tap": {"fps": round(fps3, 3), "onset_sec": round(on3 / fps3, 3), "peak_sec": round(pk3 / fps3, 3)},
        "clip_08_match_cut": {"match_cut_frame": int(pk8), "match_cut_sec": round(pk8 / fps8, 3)},
    }


def process_clip(args: Tuple[str, Dict, np.ndarray, np.ndarray]) -> Dict:
    cid, cfg, alpha_60, ring_mask = args
    t0 = time.perf_counter()
    src, dst, tmp = WORKSPACE / cfg["file"], GRADED_DIR / f"clip_{cid}.mp4", GRADED_DIR / f"clip_{cid}.tmp.mp4"
    cap = cv2.VideoCapture(str(src))
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    a3 = alpha_60[:, :, None].astype(np.float32)
    inv_a = (1.0 / np.maximum(1.0 - a3, 1e-4)).astype(np.float32)
    luts, clut, hcur = build_grade_luts(cfg)
    cel_harm = bool(cfg.get("cel_harmonize", False))
    proc = subprocess.Popen([
        FFMPEG_EXE, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "24",
        "-i", "-", "-an", "-c:v", "libx264", "-threads", "2", "-preset", "ultrafast", "-crf", "13",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(tmp),
    ], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    qa_b = qa_a = None
    n = 0
    try:
        while True:
            ok, f = cap.read()
            if not ok: break
            if n == QA_FRAME_IDX: qa_b = f[520:720, 1080:1280].copy()
            patch = f[WIN_Y0:WIN_Y1, WIN_X0:WIN_X1].astype(np.float32)
            rec = np.clip(np.rint((patch - a3 * 255.0) * inv_a), 0, 255).astype(np.uint8)
            f[WIN_Y0:WIN_Y1, WIN_X0:WIN_X1] = cv2.inpaint(rec, ring_mask, 2.0, cv2.INPAINT_TELEA)
            if cel_harm:
                # Light 22% edge-preserving bilateral smooth to harmonize photoreal texture toward 2D cel
                sm = cv2.bilateralFilter(f, d=5, sigmaColor=18, sigmaSpace=18)
                f = cv2.addWeighted(f, 0.78, sm, 0.22, 0.0)
            out = apply_grade(f, luts, clut, hcur, float(cfg["bloom_strength"]), cfg["bloom_tint_bgr"], (w // 4, h // 4))
            if n == QA_FRAME_IDX: qa_a = out[520:720, 1080:1280].copy()
            proc.stdin.write(out.tobytes())
            n += 1
    finally:
        cap.release(); proc.stdin.close()
    err = proc.stderr.read().decode(errors="replace") if proc.stderr else ""
    if proc.wait() != 0: raise RuntimeError(f"clip_{cid}: {err}")
    os.replace(tmp, dst)
    print(f"[clip_{cid}] {n}f -> {dst.stat().st_size/(1024*1024):.2f} MB in {time.perf_counter()-t0:.1f}s")
    return {"clip_id": cid, "qa_b": qa_b, "qa_a": qa_a}


def main() -> int:
    t0 = time.perf_counter()
    GRADED_DIR.mkdir(parents=True, exist_ok=True)
    a60, ring = estimate_alpha_template(WORKSPACE / CLIPS["06"]["file"], 30)
    res_map = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for fut in concurrent.futures.as_completed([pool.submit(process_clip, (cid, CLIPS[cid], a60, ring)) for cid in sorted(CLIPS)]):
            r = fut.result(); res_map[r["clip_id"]] = r
    ordered = [res_map[k] for k in sorted(CLIPS)]
    cell, pad = 200, 8
    canvas = Image.new("RGB", (len(ordered) * cell + (len(ordered) + 1) * pad, 2 * cell + 3 * pad + 26), (14, 15, 20))
    draw = ImageDraw.Draw(canvas)
    for i, r in enumerate(ordered):
        x = pad + i * (cell + pad)
        canvas.paste(Image.fromarray(cv2.cvtColor(r["qa_b"], cv2.COLOR_BGR2RGB)), (x, pad))
        canvas.paste(Image.fromarray(cv2.cvtColor(r["qa_a"], cv2.COLOR_BGR2RGB)), (x, 2 * pad + cell))
        draw.text((x + 4, 2 * cell + 2 * pad + 6), f"clip_{r['clip_id']}", fill=(220, 225, 235))
    canvas.save(STUDIO_DIR / "watermark_qa.png")
    cues = measure_cues()
    (STUDIO_DIR / "clip_cues.json").write_text(json.dumps(cues, indent=2), encoding="utf-8")
    print(f"[cues] {cues} | DONE in {time.perf_counter()-t0:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
