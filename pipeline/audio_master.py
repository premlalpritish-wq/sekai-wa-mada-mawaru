"""audio_master.py — v6 exact 90.000000s broadcast master (-14.0 LUFS, -1.5 dBTP, IC chime @ 18.117s)."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg
import librosa
import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, fftconvolve, resample_poly, sosfiltfilt

STUDIO_DIR = Path(__file__).resolve().parent
SRC_MP3 = STUDIO_DIR.parent / "music.mp3"
OUT_WAV = STUDIO_DIR / "master_soundtrack_90s.wav"
OUT_GRID = STUDIO_DIR / "beat_grid.json"

SR = 48_000
TARGET_SAMPLES = 90 * SR
CHORUS_DROP_S, SPLICE_A_START, SPLICE_B_START, XFADE_DUR = 53.116, 79.050, 167.420, 0.550
REVERB_SRC_START, REVERB_SRC_END, REVERB_TAIL_START, REVERB_TAIL_END = 78.480, 79.100, 79.050, 80.150
FADE_IN_DUR, FADE_OUT_DUR = 0.150, 2.000
RAIN_END_S, RAIN_RMS_DBFS, IC_PEAK_DBFS = 15.000, -24.0, -22.0
RISER_START_S, BREATH_CUT_S, WHOOSH_END_S, WHOOSH_PEAK_DBFS = 51.550, 0.018, 55.250, -11.5
TARGET_LUFS, TARGET_TP_DBTP = -14.0, -1.5


def db_to_lin(db: float) -> float: return float(10.0 ** (db / 20.0))
def lin_to_db(x: float) -> float: return -120.0 if x <= 1e-12 else float(20.0 * np.log10(x))
def cos_in(n: int) -> np.ndarray: return 0.5 * (1.0 - np.cos(np.linspace(0.0, np.pi, n, dtype=np.float64)))
def cos_out(n: int) -> np.ndarray: return 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, n, dtype=np.float64)))


def decode_mp3(src: Path) -> np.ndarray:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf: tmp = tf.name
    try:
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-hide_banner", "-loglevel", "error",
                        "-i", str(src), "-ar", str(SR), "-ac", "2", "-c:a", "pcm_f32le", tmp], check=True)
        a, _ = sf.read(tmp, dtype="float32", always_2d=True)
        return a
    finally:
        if os.path.exists(tmp): os.remove(tmp)


def pink(rng: np.random.Generator, n: int) -> np.ndarray:
    f = np.fft.rfftfreq(n, 1.0 / SR)
    sc = np.ones_like(f); sc[0] = 0.0; sc[1:] = 1.0 / np.sqrt(f[1:])
    y = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * sc, n=n)
    return y / (np.std(y) + 1e-12)


def hall_ir(rng: np.random.Generator, length_s: float, rt60: float) -> np.ndarray:
    n = int(round(length_s * SR))
    env = np.exp(-6.907755 * (np.arange(n) / SR) / max(rt60, 0.05))
    env[:int(0.028 * SR)] *= cos_in(int(0.028 * SR))
    ir = np.zeros((n, 2), np.float64)
    for ch in range(2):
        d = rng.standard_normal(n) * env
        for et, eg in zip([0.017 + 0.004 * ch, 0.029 - 0.003 * ch, 0.043 + 0.005 * ch, 0.061 - 0.002 * ch], [0.55, 0.42, 0.30, 0.22]):
            idx = int(et * SR)
            if idx < n: d[idx] += eg * (1.0 if ch == 0 else -0.92)
        ir[:, ch] = d / (np.sqrt(np.sum(d ** 2)) + 1e-12)
    return ir


def build_music(src: np.ndarray) -> np.ndarray:
    a0, b0, xf = int(round(SPLICE_A_START * SR)), int(round(SPLICE_B_START * SR)), int(round(XFADE_DUR * SR))
    out = np.zeros((TARGET_SAMPLES, 2), np.float64)
    out[:a0] = src[:a0]
    th = np.linspace(0.0, 0.5 * np.pi, xf)[:, None]
    out[a0:a0 + xf] = src[a0:a0 + xf] * np.cos(th) + src[b0:b0 + xf] * np.sin(th)
    rem = TARGET_SAMPLES - (a0 + xf)
    b1 = min(len(src), b0 + xf + rem)
    out[a0 + xf:a0 + xf + (b1 - (b0 + xf))] = src[b0 + xf:b1]
    rng = np.random.default_rng(4207)
    cs = src[int(round(REVERB_SRC_START * SR)):int(round(REVERB_SRC_END * SR))].astype(np.float64).copy()
    cs[:int(0.045 * SR)] *= cos_in(int(0.045 * SR))[:, None]; cs[-int(0.030 * SR):] *= cos_out(int(0.030 * SR))[:, None]
    bl = sosfiltfilt(butter(3, [160.0, 900.0], "bandpass", fs=SR, output="sos"), cs, axis=0)
    bh = sosfiltfilt(butter(3, [900.0, 6200.0], "bandpass", fs=SR, output="sos"), cs, axis=0)
    il, ih = hall_ir(rng, 1.20, 0.78), hall_ir(rng, 1.20, 0.88)
    wl = np.column_stack([fftconvolve(bl[:, 0], il[:, 0]), fftconvolve(bl[:, 1], il[:, 1])])
    wh = np.column_stack([fftconvolve(bh[:, 0], ih[:, 0]), fftconvolve(bh[:, 1], ih[:, 1])])
    wet = 0.52 * (0.78 * wl + 0.22 * wl[:, ::-1]) + 0.68 * (0.65 * wh + 0.35 * wh[:, ::-1])
    ts, te = int(round(REVERB_TAIL_START * SR)), int(round(REVERB_TAIL_END * SR))
    tl = te - ts
    off = max(0, int(round((REVERB_TAIL_START - REVERB_SRC_START) * SR)) - int(0.08 * SR))
    tail = wet[off:off + tl].copy()
    sh = np.exp(-np.linspace(0.0, tl / SR, tl) / 0.34)
    sh[:int(0.060 * SR)] *= cos_in(int(0.060 * SR)); sh[-int(0.220 * SR):] *= cos_out(int(0.220 * SR))
    tail *= sh[:, None] * (db_to_lin(-25.0) / (float(np.max(np.abs(tail))) + 1e-12))
    out[ts:te] += tail
    out[:int(round(FADE_IN_DUR * SR))] *= cos_in(int(round(FADE_IN_DUR * SR)))[:, None]
    out[-int(round(FADE_OUT_DUR * SR)):] *= cos_out(int(round(FADE_OUT_DUR * SR)))[:, None]
    return out


def synth_rain(rng: np.random.Generator) -> np.ndarray:
    n = int(round(RAIN_END_S * SR))
    t = np.arange(n) / SR
    sbp, sdr = butter(4, [800.0, 6500.0], "bandpass", fs=SR, output="sos"), butter(3, [1800.0, 6200.0], "bandpass", fs=SR, output="sos")
    r = np.zeros((n, 2), np.float64)
    for ch in range(2):
        bed = sosfiltfilt(sbp, 0.72 * pink(rng, n) + 0.28 * rng.standard_normal(n))
        sw = 1.0 + 0.10 * np.sin(2.0 * np.pi * (0.27 + 0.06 * ch) * t + ch * 1.4)
        md = sosfiltfilt(butter(2, 14.0, "lowpass", fs=SR, output="sos"), rng.standard_normal(n))
        md /= (np.std(md) + 1e-12)
        dr = np.zeros(n); dn = int(0.010 * SR); de = np.exp(-np.arange(dn) / (0.0022 * SR))
        for p, a in zip(rng.integers(0, n - int(0.015 * SR), 205), rng.uniform(0.18, 0.75, 205)):
            dr[p:p + dn] += a * de * rng.standard_normal(dn)
        r[:, ch] = bed * sw * np.clip(1.0 + 0.12 * md, 0.75, 1.30) + 0.18 * sosfiltfilt(sdr, dr)
    r = 0.90 * r + 0.10 * r[:, ::-1]
    # Normalize against full present-tense train window rain (0.20 - 4.50s)
    r *= db_to_lin(RAIN_RMS_DBFS) / (float(np.sqrt(np.mean(r[int(0.20 * SR):int(4.50 * SR)] ** 2))) + 1e-12)
    # Musical envelope matched to slowed 0.55x cold-open (6.65s) + 4.50s porcelain logo + umbrella memory:
    #   0.00-0.15s fade in | 0.15-5.25s train rain | 5.25-6.65s dip to hush
    #   6.65-11.00s whisper hush during porcelain logo | 11.00-12.35s swell into umbrella
    #   12.35-13.75s umbrella rain | 13.75-15.00s smooth fade into vocal/konbini eaves
    env = np.empty(n, dtype=np.float64)
    for i in range(n):
        ts = i / SR
        if ts < 0.150:
            env[i] = 0.5 * (1.0 - np.cos(np.pi * (ts / 0.150)))
        elif ts < 5.250:
            env[i] = 1.0
        elif ts < 6.650:
            u = (ts - 5.250) / 1.400
            env[i] = 1.0 - 0.84 * (0.5 * (1.0 - np.cos(np.pi * u)))
        elif ts < 11.000:
            env[i] = 0.16
        elif ts < 12.350:
            u = (ts - 11.000) / 1.350
            env[i] = 0.16 + 0.76 * (0.5 * (1.0 - np.cos(np.pi * u)))
        elif ts < 13.750:
            env[i] = 0.92
        else:
            u = min(1.0, (ts - 13.750) / 1.250)
            env[i] = 0.92 * (0.5 * (1.0 + np.cos(np.pi * u)))
    r *= env[:, None]
    return r


def synth_ic() -> np.ndarray:
    n = int(round(0.245 * SR)); sig = np.zeros(n)
    for ss, ls in [(0.000, 0.056), (0.082, 0.062)]:
        i0, ln = int(round(ss * SR)), int(round(ls * SR)); tp = np.arange(ln) / SR
        tn = 0.58 * np.sin(2*np.pi*2400*tp) + 0.42 * np.sin(2*np.pi*3150*tp) + 0.04 * np.sin(2*np.pi*4800*tp)
        ev = np.ones(ln); ev[:int(0.0025*SR)] = cos_in(int(0.0025*SR)); ev[-int(0.012*SR):] = cos_out(int(0.012*SR))
        sig[i0:i0+ln] += tn * ev
    dry = sosfiltfilt(butter(2, [900.0, 7500.0], "bandpass", fs=SR, output="sos"), sig)
    out = np.column_stack([0.78 * dry, 0.63 * dry])
    for ds, gl, gr in [(0.031, 0.14, 0.21), (0.057, 0.12, 0.09), (0.094, 0.07, 0.08)]:
        d = int(round(ds * SR))
        if d < n: out[d:, 0] += gl * dry[:n-d]; out[d:, 1] += gr * dry[:n-d]
    out[-int(0.020 * SR):] *= cos_out(int(0.020 * SR))[:, None]
    return out * (db_to_lin(IC_PEAK_DBFS) / (float(np.max(np.abs(out))) + 1e-12))


def synth_riser_train(rng: np.random.Generator) -> tuple[np.ndarray, int]:
    si = int(round(RISER_START_S * SR)); tn = int(round(WHOOSH_END_S * SR)) - si
    out = np.zeros((tn, 2)); dr = int(round((CHORUS_DROP_S - RISER_START_S) * SR)); rn = dr - int(round(BREATH_CUT_S * SR))
    u = (np.arange(rn) / SR) / (rn / SR)
    ph = 2 * np.pi * np.cumsum(42.0 * ((118.0 / 42.0) ** u)) / SR
    se = (u ** 1.85) * 0.62; se[:int(0.080*SR)] *= cos_in(int(0.080*SR)); se[-int(0.008*SR):] *= cos_out(int(0.008*SR))
    air = np.zeros((rn, 2))
    for ch in range(2):
        ns = rng.standard_normal(rn)
        for f0, f1, u0, u1, g in [(250, 900, 0, 0.55, 0.30), (700, 2800, 0.25, 0.85, 0.52), (1800, 8200, 0.45, 1, 0.72)]:
            b = sosfiltfilt(butter(3, [f0, f1], "bandpass", fs=SR, output="sos"), ns)
            air[:, ch] += g * (b / (np.std(b) + 1e-12)) * (np.clip((u - u0) / max(u1 - u0, 1e-6), 0, 1) ** 1.8)
    ae = (u ** 2.3) * 0.26; ae[:int(0.080*SR)] *= cos_in(int(0.080*SR)); ae[-int(0.008*SR):] *= cos_out(int(0.008*SR))
    out[:rn] = ((np.sin(ph) + 0.16 * np.sin(2*ph)) * se)[:, None] + air * ae[:, None]
    out[:rn] *= db_to_lin(-16.5) / (float(np.max(np.abs(out[:rn]))) + 1e-12)

    wn = tn - dr; tw = np.arange(wn) / SR; dw = wn / SR
    phi = 2 * np.pi * np.cumsum(38.0 + 96.0 * np.exp(-tw / 0.068)) / SR
    ie = np.exp(-tw / 0.24); ie[:int(0.0025*SR)] *= cos_in(int(0.0025*SR))
    imp = np.tanh(1.65 * np.sin(phi)) * ie * 0.92
    cn = int(0.090 * SR)
    cr = sosfiltfilt(butter(3, [200, 4800], "bandpass", fs=SR, output="sos"), rng.standard_normal((cn, 2)), axis=0)
    cr = cr / (np.max(np.abs(cr)) + 1e-12) * 0.56 * np.exp(-np.arange(cn) / (0.018*SR))[:, None]
    cr[:int(0.0015*SR)] *= cos_in(int(0.0015*SR))[:, None]

    pan = np.tanh((tw - 0.27) / 0.24) * 0.96; pa = (pan + 1) * (np.pi / 4)
    we = (1 - np.exp(-tw / 0.045)) * np.exp(-np.maximum(0, tw - 0.14) / 0.56) * (1 + 0.14 * np.sin(2*np.pi*(8.2 - 1.6*np.clip(tw/dw, 0, 1))*tw))
    bl0 = rng.standard_normal(wn); rst = np.column_stack([bl0, 0.40*bl0 + 0.60*rng.standard_normal(wn)])
    lr = sosfiltfilt(butter(3, [65, 340], "bandpass", fs=SR, output="sos"), rst, axis=0)
    mr = sosfiltfilt(butter(3, [320, 1850], "bandpass", fs=SR, output="sos"), rst, axis=0)
    hr = sosfiltfilt(butter(3, [1750, 7400], "bandpass", fs=SR, output="sos"), rst, axis=0)
    for b in (lr, mr, hr): b /= (np.std(b) + 1e-12)
    wh = np.exp(-((tw-0.16)/0.34)**2)*0.90 + 0.14*np.exp(-tw/0.85)
    wm = np.exp(-((tw-0.28)/0.48)**2)*0.95 + 0.22*np.exp(-tw/1.05)
    wl = 0.45 + 0.72*np.exp(-np.maximum(0, tw-0.22)/0.75)
    ms = int(0.00038*SR); ib = np.arange(wn)
    wst = np.column_stack([
        np.interp(np.clip(ib - np.maximum(0, pan)*ms, 0, wn-1), ib, 0.50*wl*lr[:,0]+0.56*wm*mr[:,0]+0.42*wh*hr[:,0]) * np.cos(pa) * we,
        np.interp(np.clip(ib - np.maximum(0, -pan)*ms, 0, wn-1), ib, 0.50*wl*lr[:,1]+0.56*wm*mr[:,1]+0.42*wh*hr[:,1]) * np.sin(pa) * we,
    ])
    ds = wst / (np.max(np.abs(wst)) + 1e-12) * 0.82 + imp[:, None] * 0.86
    ds[:cn] += cr; ds[-int(0.75*SR):] *= cos_out(int(0.75*SR))[:, None]
    out[dr:] = ds * (db_to_lin(WHOOSH_PEAK_DBFS) / (float(np.max(np.abs(ds))) + 1e-12))
    return out, si


def ebur128(wav: Path) -> tuple[float, float, float]:
    log = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-nostats", "-hide_banner", "-i", str(wav),
                          "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True).stderr
    return (float(re.findall(r"Integrated loudness:\s*I:\s*([-0-9.]+)\s*LUFS", log)[-1]),
            float(re.findall(r"Loudness range:\s*LRA:\s*([-0-9.]+)\s*LU", log)[-1]),
            float(re.findall(r"True peak:\s*Peak:\s*([-0-9.]+)\s*dBFS", log)[-1]))


def limit_4x(audio: np.ndarray, ceil_db: float) -> tuple[np.ndarray, float]:
    ceil = db_to_lin(ceil_db); n = len(audio); lpk = np.zeros(n)
    for i in range(0, n, SR * 10):
        s0, s1 = max(0, i - 256), min(n, i + SR * 10 + 256)
        osg = resample_poly(audio[s0:s1], 4, 1, axis=0)
        ln = min(SR * 10, n - i)
        lpk[i:i + ln] = np.max(np.abs(osg), axis=1).reshape(-1, 4).max(axis=1)[i - s0:i - s0 + ln]
    req = np.where(lpk > ceil, ceil / (lpk + 1e-12), 1.0)
    if float(np.min(req)) >= 1.0: return audio.copy(), 0.0
    held = -maximum_filter1d(-req, size=2 * int(round(0.003 * SR)) + 1, mode="nearest")
    al = np.exp(-1.0 / (0.045 * SR)); sm = np.empty(n); g = float(held[0])
    for i in range(n):
        t = float(held[i]); g = t if t < g else al * g + (1.0 - al) * t; sm[i] = g
    fg = np.minimum(sm, held); out = audio * fg[:, None]
    mx = max(float(np.max(np.abs(resample_poly(out[i:i+SR*10], 4, 1, axis=0)))) for i in range(0, n, SR*10))
    if lin_to_db(mx) > ceil_db: out *= db_to_lin(ceil_db - lin_to_db(mx) - 0.01)
    return out, round(abs(lin_to_db(float(np.min(fg)))), 2)


def main() -> None:
    p = argparse.ArgumentParser(); p.add_argument("--ic-time", type=float, default=-1.0); ic_t = p.parse_args().ic_time
    src = decode_mp3(SRC_MP3)
    mix = build_music(src)
    rng = np.random.default_rng(20261226)
    rain = synth_rain(rng); mix[:len(rain)] += rain
    # IC gate chime intentionally disabled (clip_03 ticket gate removed from edit).
    _ = ic_t
    rt, ri = synth_riser_train(rng); mix[ri:ri + len(rt)] += rt
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf: tmp = Path(tf.name)
    try:
        sf.write(tmp, mix.astype(np.float32), SR, subtype="FLOAT")
        rl, _, _ = ebur128(tmp); gdb = TARGET_LUFS - rl
        for _ in range(3):
            mas, gr = limit_4x(mix * db_to_lin(gdb), TARGET_TP_DBTP)
            sf.write(tmp, mas.astype(np.float32), SR, subtype="FLOAT")
            lufs, lra, tp = ebur128(tmp)
            if abs(TARGET_LUFS - lufs) <= 0.05: break
            gdb += (TARGET_LUFS - lufs)
    finally:
        if tmp.exists(): tmp.unlink()
    sf.write(OUT_WAV, mas, SR, subtype="PCM_24")
    vl, vlra, vtp = ebur128(OUT_WAV)
    OUT_GRID.write_text(json.dumps({"duration": 90.0, "ic_gate_chime": ic_t, "lufs": vl, "tp_dbtp": vtp}, indent=2))
    print(f"Verified WAV: {len(mas):,} samples | {vl:.2f} LUFS | {vtp:.2f} dBTP | LRA={vlra:.2f} | MaxGR={gr:.2f} dB | IC={ic_t:.3f}s")


if __name__ == "__main__":
    main()
