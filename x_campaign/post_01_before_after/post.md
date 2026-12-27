# Post 1: Before vs After (22s Edit Comparison)

- **Attach:** `before_after_x.mp4` (1920x1080, 24 fps, H.264 High, bt709, AAC 48 kHz stereo, -14.0 LUFS, 22.00s)
- **Format:** Single post + optional self-reply with GitHub link and pipeline notes

---

## Main Post (264 chars)

```text
Left: raw Wan 2.1 (480p, 16fps) and watermarked Veo clips. Right: the finished 90s anime OP.

I built this using only Google AI Pro and free open-source tools ($0 extra paid AI or NLE software).

Curious what you notice first, or what you would change in the edit.
```

## Optional Self-Reply (255 X-weighted chars / 289 raw)

```text
Breakdown and both cuts (v1.0.0 baseline and v1.1.0 final) are on GitHub:
https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru

Key changes here: 48fps optical-flow slow-mo (0.55x) on shot 1, inverse-alpha watermark cleanup, soft_light dusk grading, and Shippori Mincho logo bookends.
```

---

## Video Segment Breakdown

- `00:00.0 to 00:08.8` | Cold open: `wan_01_stayer_eyes.mp4` (raw 832x480, 16 fps, 5.06s native) vs. OP `00:00.00 to 00:08.80` (48 fps optical-flow played at 0.55x, highlight-first white-out, Shippori Mincho logo ignited on the 7.117s strings swell).
- `00:08.8 to 00:15.0` | Airport concourse: `gemini_generated_video_32cd7c59.mp4` (raw `clip_04`, 1280x720, visible Gemini sparkle watermark, flat color) vs. OP `00:20.27 to 00:26.47` (exact frame-locked pair; inverse-alpha watermark removal, `soft_light` dusk-violet grade, air motes, opening theme credit).
- `00:15.0 to 00:22.0` | Starry finale: `wan_08_finale_starry.mp4` (raw 832x480, 16 fps, 5.06s native) vs. OP `01:22.72 to 01:29.72` (Lanczos 1080p upscale, deep indigo toe, starlight twinkle, inverted pearl-white and gold orbital logo bookend).
