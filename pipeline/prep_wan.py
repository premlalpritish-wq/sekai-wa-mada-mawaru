"""prep_wan.py — v6 Upscale, optical-flow interpolate (24/32fps), and clean base grade for 7 used Wan 2.1 clips.
Leaves luminous headroom for satsuei_v6.py finishing pass!
"""

from __future__ import annotations

import concurrent.futures
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, Tuple

import cv2
import imageio_ffmpeg

cv2.setNumThreads(1)

STUDIO_DIR = Path(__file__).resolve().parent
RAW_DIR = STUDIO_DIR.parent / "Colab_I2V_Package" / "outputs"
OUT_DIR = STUDIO_DIR / "wan_24fps"
FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

sys.path.insert(0, str(STUDIO_DIR))
from restore_clips import apply_grade, build_grade_luts  # noqa: E402

TARGET_W, TARGET_H = 1920, 1080

WAN_CLIPS: Dict[str, Dict] = {
    "wan_01_stayer_eyes": {"target_fps": 48, "contrast": 0.08, "sat": 1.04, "bloom_strength": 0.07, "bloom_thresh": 0.62,
                           "bloom_tint_bgr": (0.58, 0.80, 1.06), "shadow_bgr": (0.010, 0.004, -0.006), "mid_bgr": (0.001, 0.000, 0.001), "hi_bgr": (-0.006, 0.002, 0.008)},
    "wan_02_leaver_eyes": {"target_fps": 24, "contrast": 0.07, "sat": 1.04, "bloom_strength": 0.08, "bloom_thresh": 0.60,
                           "bloom_tint_bgr": (0.60, 0.76, 1.10), "shadow_bgr": (0.008, -0.002, 0.002), "mid_bgr": (0.001, -0.001, 0.004), "hi_bgr": (-0.004, 0.000, 0.010)},
    "wan_03_umbrella_past": {"target_fps": 24, "contrast": 0.09, "sat": 1.05, "bloom_strength": 0.07, "bloom_thresh": 0.62,
                             "bloom_tint_bgr": (0.68, 0.84, 1.04), "shadow_bgr": (0.010, 0.004, -0.006), "mid_bgr": (0.002, 0.001, -0.001), "hi_bgr": (-0.003, 0.002, 0.007)},
    "wan_04_konbini_hands": {"target_fps": 24, "contrast": 0.08, "sat": 1.04, "bloom_strength": 0.08, "bloom_thresh": 0.58,
                             "bloom_tint_bgr": (0.52, 0.78, 1.10), "shadow_bgr": (0.010, 0.002, -0.006), "mid_bgr": (0.000, 0.001, 0.003), "hi_bgr": (-0.007, 0.002, 0.010)},
    "wan_05_overpass_sunset": {"target_fps": 32, "contrast": 0.08, "sat": 1.05, "bloom_strength": 0.08, "bloom_thresh": 0.58,
                               "bloom_tint_bgr": (0.64, 0.74, 1.12), "shadow_bgr": (0.009, -0.003, 0.004), "mid_bgr": (0.002, -0.001, 0.004), "hi_bgr": (-0.004, 0.000, 0.010)},
    "wan_07_doors_closing": {"target_fps": 24, "contrast": 0.09, "sat": 1.04, "bloom_strength": 0.08, "bloom_thresh": 0.59,
                             "bloom_tint_bgr": (0.56, 0.78, 1.10), "shadow_bgr": (0.011, 0.003, -0.006), "mid_bgr": (0.001, 0.001, 0.002), "hi_bgr": (-0.006, 0.003, 0.010)},
    "wan_08_finale_starry": {"target_fps": 32, "contrast": 0.07, "sat": 1.05, "bloom_strength": 0.08, "bloom_thresh": 0.60,
                             "bloom_tint_bgr": (0.64, 0.80, 1.08), "shadow_bgr": (0.010, 0.002, -0.002), "mid_bgr": (0.002, 0.000, 0.001), "hi_bgr": (-0.004, 0.002, 0.008)},
}


def process_one(args: Tuple[str, Dict]) -> None:
    name, cfg = args
    t0 = time.perf_counter()
    src, dst, tmp_out = RAW_DIR / f"{name}.mp4", OUT_DIR / f"{name}.mp4", OUT_DIR / f"{name}.tmp.mp4"
    fps = int(cfg["target_fps"])
    vf = f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff,scale={TARGET_W}:{TARGET_H}:flags=lanczos+accurate_rnd,unsharp=3:3:0.25:3:3:0.0"
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tf:
        itmp = Path(tf.name)
    try:
        subprocess.run([FFMPEG_EXE, "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-an", "-vf", vf,
                        "-c:v", "libx264", "-threads", "2", "-preset", "ultrafast", "-crf", "10", "-pix_fmt", "yuv420p", str(itmp)], check=True)
        luts, clut, hcur = build_grade_luts(cfg, toe=0.010, ceiling=0.996)
        cap = cv2.VideoCapture(str(itmp))
        proc = subprocess.Popen([FFMPEG_EXE, "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                                 "-s", f"{TARGET_W}x{TARGET_H}", "-r", str(fps), "-i", "-", "-an",
                                 "-c:v", "libx264", "-threads", "2", "-preset", "fast", "-crf", "13",
                                 "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                                 "-movflags", "+faststart", str(tmp_out)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        assert proc.stdin is not None
        n = 0
        try:
            while True:
                ok, f = cap.read()
                if not ok: break
                out = apply_grade(f, luts, clut, hcur, float(cfg["bloom_strength"]), cfg["bloom_tint_bgr"], (TARGET_W // 4, TARGET_H // 4))
                proc.stdin.write(out.tobytes())
                n += 1
        finally:
            cap.release(); proc.stdin.close()
        err = proc.stderr.read().decode(errors="replace") if proc.stderr else ""
        if proc.wait() != 0: raise RuntimeError(f"{name}: {err}")
        os.replace(tmp_out, dst)
        print(f"[{name}] {n}f @ {fps}fps -> {dst.stat().st_size/(1024*1024):.2f} MB in {time.perf_counter()-t0:.1f}s")
    finally:
        if itmp.exists(): itmp.unlink()
        if tmp_out.exists(): tmp_out.unlink()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for fut in concurrent.futures.as_completed([pool.submit(process_one, (n, WAN_CLIPS[n])) for n in sorted(WAN_CLIPS)]):
            fut.result()
    print(f"DONE all 7 Wan clips in {time.perf_counter()-t0:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
