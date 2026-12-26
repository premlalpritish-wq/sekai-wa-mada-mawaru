"""verify_v6.py — Technical probe, OP/NCOP parity, 24-frame sheet, key stills, and 6 contiguous 15s live MP4s."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

STUDIO_DIR = Path(__file__).resolve().parent
WORKSPACE = STUDIO_DIR.parent
OP_PATH = WORKSPACE / "Sekai_wa_Mada_Mawaru_OP.mp4"
NCOP_PATH = WORKSPACE / "Sekai_wa_Mada_Mawaru_NCOP.mp4"
QA_DIR = STUDIO_DIR / "qa"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def load_font(sz: int) -> ImageFont.ImageFont:
    for p in (r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def probe(path: Path) -> dict:
    p = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path), "-f", "null", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    m_d = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", p.stderr)
    dur = int(m_d.group(1))*3600 + int(m_d.group(2))*60 + float(m_d.group(3)) if m_d else -1.0
    pl = subprocess.run([FFMPEG, "-nostats", "-hide_banner", "-i", str(path), "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    mi = re.findall(r"Integrated loudness:\s*I:\s*([-0-9.]+)\s*LUFS", pl.stderr)
    mt = re.findall(r"True peak:\s*Peak:\s*([-0-9.]+)\s*dBFS", pl.stderr)
    cap = cv2.VideoCapture(str(path))
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps, n = float(cap.get(cv2.CAP_PROP_FPS)), int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()
    return {
        "file": path.name, "size_mb": round(path.stat().st_size / (1024*1024), 2),
        "container_dur_s": round(dur, 3), "width": w, "height": h, "fps": round(fps, 3), "frames": n,
        "lufs": float(mi[-1]) if mi else None, "tp_dbtp": float(mt[-1]) if mt else None,
        "video": (re.search(r"Video:[^\n]+", p.stderr) or [""])[0],
        "audio": (re.search(r"Audio:[^\n]+", p.stderr) or [""])[0],
    }


def main() -> int:
    QA_DIR.mkdir(parents=True, exist_ok=True)
    print("=== 1. TECHNICAL PROBE ===")
    print(json.dumps({"OP": probe(OP_PATH), "NCOP": probe(NCOP_PATH)}, indent=2))

    cap_o, cap_n = cv2.VideoCapture(str(OP_PATH)), cv2.VideoCapture(str(NCOP_PATH))

    def read_t(cap, ts):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(ts * 24.0)))
        ok, f = cap.read()
        if not ok:
            raise RuntimeError(f"Failed read @ {ts}s")
        return f

    print("\n=== 2. LETTERBOX & OP/NCOP PARITY ===")
    for ts in (1.5, 10.0, 25.0, 48.0, 52.5):
        fr = read_t(cap_o, ts)
        print(f"  Letterbox @ {ts:5.2f}s: top_max={int(fr[:72].max())}, bot_max={int(fr[-72:].max())}")
    for ts in (53.25, 55.5, 68.0, 86.0):
        fr = read_t(cap_o, ts)
        print(f"  Full-16:9 @ {ts:5.2f}s: top_mean={fr[:72].mean():.2f}, bot_mean={fr[-72:].mean():.2f}")
    for ts, label in [
        (1.5, "creditless hook"), (9.2, "Act I porcelain logo (identical)"), (13.0, "umbrella memory"),
        (15.5, "Lyric 1"), (18.5, "Credit 1"), (22.5, "Credit 2"), (28.5, "Credit 3"),
        (35.5, "Lyric 2"), (37.2, "post-Lyric2 clean"), (44.0, "Credit 4"),
        (56.0, "Lyric 3"), (64.5, "Credit 5"), (68.5, "Credit 6"),
        (76.0, "Lyric 4"), (86.0, "Grand Title (identical)"),
    ]:
        mad = float(np.mean(np.abs(read_t(cap_o, ts).astype(np.float32) - read_t(cap_n, ts).astype(np.float32))))
        print(f"  OP vs NCOP @ {ts:5.2f}s ({label}): MAD={mad:.4f}")

    print("\n=== 3. CONTACT SHEET & KEY STILLS ===")
    cs_times = [
        1.8, 5.75, 7.80, 9.50, 11.75, 13.20,
        14.8, 18.5, 20.6, 22.5, 28.5, 35.5,
        37.2, 40.5, 44.0, 47.8, 49.8, 51.8,
        53.20, 56.0, 64.5, 68.5, 76.0, 86.0,
    ]
    tw, th = 480, 270
    canvas = Image.new("RGB", (4 * tw, 6 * th), (0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    f_lbl = load_font(15)
    for k, ts in enumerate(cs_times):
        rgb = cv2.cvtColor(cv2.resize(read_t(cap_o, ts), (tw, th), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
        r, c = divmod(k, 4)
        canvas.paste(Image.fromarray(rgb), (c * tw, r * th))
        draw.rectangle([c * tw + 6, r * th + 6, c * tw + 92, r * th + 28], fill=(0, 0, 0))
        draw.text((c * tw + 11, r * th + 8), f"{ts:5.2f}s", fill=(255, 238, 120), font=f_lbl)
    canvas.save(QA_DIR / "qa_v6_24frames.png")

    stills_dir = QA_DIR / "stills"
    stills_dir.mkdir(exist_ok=True)
    for ts in (3.50, 5.75, 7.80, 9.50, 11.75, 13.20, 14.8, 18.5, 20.6, 22.5, 28.5, 35.5, 37.2, 40.5, 44.0, 53.20, 56.0, 64.5, 68.5, 74.12, 76.0, 86.0):
        cv2.imwrite(str(stills_dir / f"t_{ts:05.2f}s.png"), read_t(cap_o, ts))
    cap_o.release()
    cap_n.release()

    print("\n=== 4. ALL 6 CONTIGUOUS 15s LIVE MP4 SEGMENTS ===")
    for idx, (ss, dur, name) in enumerate([
        (0.0,  15.0, "qa_part1_00_15.mp4"),
        (15.0, 15.0, "qa_part2_15_30.mp4"),
        (30.0, 15.0, "qa_part3_30_45.mp4"),
        (45.0, 15.0, "qa_part4_45_60.mp4"),
        (60.0, 15.0, "qa_part5_60_75.mp4"),
        (75.0, 15.0, "qa_part6_75_90.mp4"),
    ], 1):
        dst = QA_DIR / name
        subprocess.run([
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", str(OP_PATH),
            "-vf", "scale=1280:720:flags=lanczos",
            "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(dst),
        ], check=True)
        print(f"  [{idx}/6] {name} ({dst.stat().st_size/(1024*1024):.2f} MB)")

    print("\nALL v6 QA ARTIFACTS READY.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
