# Sekai wa Mada Mawaru (世界はまだ回る) — AI Anime Opening Experiment

**Can you produce a 90-second theatrical anime opening using *only* a Google AI Pro subscription and zero other external paid AI tools?**

No Kling. No Runway. No Sora. No Midjourney. No Premiere Pro. No After Effects. Just a Google AI Pro subscription, open-weights **Wan 2.1 I2V 14B** on included Colab GPU credits, a multi-agent studio inside **Google Antigravity**, and free open-source local finishing (`Python`, `OpenCV`, `Numba`, `Librosa`, `FFmpeg`).

[![Sekai wa Mada Mawaru Finale Title Card](docs/media/hero_finale_title.jpg)](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/tag/v1.0.0)

---

## Watch / Download Final Masters (`v1.0.0` Release)

Full 1080p24 masters exceed GitHub's 100 MB git file limit and are hosted in [**GitHub Release `v1.0.0`**](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/tag/v1.0.0):

| Asset | Size | Format | Purpose |
| :--- | ---: | :--- | :--- |
| [**`Sekai_wa_Mada_Mawaru_OP.mp4`**](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/download/v1.0.0/Sekai_wa_Mada_Mawaru_OP.mp4) | `186.74 MB` | `1920x1080 @ 24 fps`, H.264 High@4.1 (`bt709`), AAC `48 kHz` | Full theatrical TV-size OP (credits, lyrics, Grand Title) |
| [**`Sekai_wa_Mada_Mawaru_NCOP.mp4`**](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/download/v1.0.0/Sekai_wa_Mada_Mawaru_NCOP.mp4) | `186.89 MB` | `1920x1080 @ 24 fps`, H.264 High@4.1 (`bt709`), AAC `48 kHz` | Creditless opening (NCOP) + Grand Title |
| [**`Sekai_wa_Mada_Mawaru_OP_X.mp4`**](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/download/v1.0.0/Sekai_wa_Mada_Mawaru_OP_X.mp4) | `101.49 MB` | `1920x1080 @ 24 fps`, CRF 18 (`maxrate 10M`, `+faststart`) | X (Twitter) & web-streaming optimized encode |

## Showcase Frames

![Sekai wa Mada Mawaru v6 Showcase Grid](docs/media/showcase_grid.jpg)

---

## Premise

***Sekai wa Mada Mawaru* (世界はまだ回る — "The World Still Turns")** is a grounded, melancholic original romance/drama concept inspired by the cinematography of *Your Name*, *Suzume*, and *Violet Evergarden*. Two people lose their shared future not to a villain or a sci-fi twist, but to divergence — one leaves for another continent and another life, while the other stays behind in the exact stations, rooms, and sunsets they used to share. See the full premise and episode arc in [`Sekai wa Mada Mawaru — Plot Synopsis & Development Notes.docx`](Sekai%20wa%20Mada%20Mawaru%20%E2%80%94%20Plot%20Synopsis%20%26%20Development%20Notes.docx).

---

## The Constraint & Stack (`$0` External Paid Tools)

| Layer | Tool Used | Cost Beyond Google AI Pro |
| :--- | :--- | ---: |
| Base clips, character sheets, synopsis & theme | **Gemini / Veo** (9 raw 10s clips, 2 character sheets, plot doc, original song `music.mp3`) | `$0` (included) |
| Keyframe art & multi-agent studio orchestration | **Google Antigravity** (directing, color spec, VFX/typography code, audio mastering, independent QA critics) | `$0` (included) |
| Additional character-locked animation | **Google Colab GPU credits** running open-weights **`Wan-AI/Wan2.1-I2V-14B`** (~12h across 8 keyframes) | `$0` (included) |
| Restoration, interpolation, grading & master encode | **Open-source local Python stack** (`OpenCV`, `Numba`, `Pillow`, `SciPy`, `Librosa`, `FFmpeg`) | `$0` (OSS) |
| External paid AI video / image / NLE tools | Kling, Runway, Sora, Midjourney, Premiere Pro, After Effects | **None used (`$0`)** |

---

## The Honest Iteration Log (v1 → v6)

This was *not* a one-prompt result. Most early versions failed bluntly:

- **v1–v3 (Rejected — "Slideshow Slop"):** Relying too heavily on static frames, Ken Burns pans, and raw clip cuts produced something closer to a pitch deck than an anime opening.
- **v4 (Rejected — "Gimmick Transitions"):** First cut combining all 8 Colab Wan 2.1 renders with the Veo clips. Individual shots looked good, but frantic whip-pans, zoom-blurs, orange light-leaks, split-screens, and a frozen-frame dissolve bug made the *edit* feel cheap.
- **v5 (Structural Breakthrough):** Threw out every gimmick transition. Rebuilt the full 90 seconds from scratch as **22 lyric-locked shots** using clean hard cuts, **4 unclamped live-motion cross-dissolves**, **1 dip-to-black breath**, and **1 optical white chorus bloom + `#000000` letterbox snap-open** at `53.116s`. Dropped `wan_06_sakuga_sprint` (face melt / cropped head) and restored watermark-free `clip_03` synced to the IC card chime at `18.117s`.
- **v6 (Shipped — Theatrical *Satsuei* Finishing):** Added a restrained anime-photography finishing pass:
  - Upgraded all 16 per-shot profiles from `screen`-mode gradients (caught lifting dark shadows milky during LookDev) to velvety **`soft_light` directional atmospheric gradients**.
  - Deep indigo shadow toes (`0.002–0.003`), punchier gamma (`0.96–1.01`), and skin-safe YCrCb vibrance (`0.24–0.36`, `skin_protect 0.75–0.82`).
  - Highlight-only dual-scale optical bloom, subtle horizontal anamorphic shimmer on practical lights, sparse motivated air motes (`wan_02`, `clip_04`, `wan_05`, `wan_08`), upper-sky starlight twinkle (`clip_09`, `wan_08`), and 4-frame chorus phrase bloom breaths (`53.116s`, `59.722s`, `66.310s`, `72.458s`).
  - `22%` bilateral cel-harmonization on `clip_03`, `1.045–1.055x` overscan zoom on `clip_08` to eliminate rounded matte corners, Lyric 2 trimmed to `33.65–36.50s` before the platform cut, reinforced dual-pass typography drop shadows, and a lifted Grand Title Reveal (`世界はまだ回る`) clearing the shooting-star contrail.
  - Unified `1.6` sigma 24fps film grain applied before the letterbox bars.

---

## Multi-Agent Studio & Unfiltered Team Verdict

Instead of grading its own homework, the orchestrator delegated finishing and audits to specialist subagents inside Google Antigravity:

- ***Satsuei* & Color Director v6** — Measured pixel stats across scenes and authored the 16 per-shot color/gradient profiles in [`pipeline/satsuei_spec.json`](pipeline/satsuei_spec.json).
- ***Satsuei* VFX & Typography Engineer v6** — Built the Numba-accelerated finishing engine ([`pipeline/satsuei_v6.py`](pipeline/satsuei_v6.py)) and 2×-supersampled broadcast typography renderer ([`pipeline/vfx_v6.py`](pipeline/vfx_v6.py)).
- **Anti-Slop Finishing QA Critic v6** — Independently watched all six contiguous 15-second live MP4 segments (`0:00–1:30`), contact sheets, and full-res stills.

### Candid Post-Mortem Scores (3–0 Consensus: Lock & Ship v6)

| Role | Score | Brutally Honest Take |
| :--- | :---: | :--- |
| **QA Critic (vs. Broadcast TV OP)** | **7.4 / 10** | Emotionally coherent, great color separation and rhythm; ceiling is base AI footage consistency. |
| **QA Critic (vs. AI Indie / Investor Pitch)** | **9.0 / 10** | Feels genuinely directed and crafted, not like a raw AI demo reel. |
| **Color Director** | **7.5 / 10** | `soft_light` + ink toes rescued flat scenes without frying skin; 2D post-grade still can't fake true multi-plane depth fog or hand-painted rim wrap. |
| **VFX & Typography Engineer** | **8.6 / 10** | Crisp shadows, clean title clearance, filmic bloom/motes; `optical_white_bloom` at `53.16s` still acts as a global veil instead of pure highlight glow. |

**Known Residual Weak Spots (Documented Transparently):**
1. **`53.16s` peak chorus flash:** Punches nicely in live motion, but on the single peak frame the bloom lifts blacks slightly grey.
2. **`38.0–39.0s` platform shot:** Base AI clip softens the male lead's facial features briefly before cutting to `wan_05`.
3. **`14.0–20.3s` (`clip_03` ticket gate):** Slightly more live-action textured than adjacent cel plates even after 22% bilateral cel-harmonization.
4. **`05.00s` Credit 1:** Crisp and readable thanks to tight dual-pass shadow, though it crosses a bright wet crosswalk stripe.
5. **`68–70s` (`clip_09` twilight pullback):** Slightly more futuristic/sci-fi than the grounded drama around it.

Further post-processing gives diminishing returns — a real v7 jump would require regenerating those base clips (`clip_03`, `38–39s` platform, and a more grounded `68–70s` pullback).

---

## Technical Master Specs & 22-Shot Structure

- **Resolution / Frame Rate:** `1920x1080` progressive @ `24.000 fps` (`2160` frames, exact `90.000s`)
- **Video:** H.264 High@4.1 (`yuv420p`, `bt709`) — `17,098 kb/s` (OP), `17,112 kb/s` (NCOP), `9,152 kb/s` (X-optimized)
- **Audio:** AAC LC `48 kHz` stereo (`301 kb/s`), mastered to **`-14.1 LUFS` / `-1.5 dBTP`** with stereo rain (`0–6.5s`), IC gate chime (`18.117s`), chorus sub-riser (`51.55–53.098s`), `18 ms` breath cut, L→R Doppler express-train roar (`53.116–55.25s`), and seamless `79.05s` hall-reverb outro splice.
- **Safety Clamps:** Strict programmatic assertions prevent `wan_04`'s 3rd hand artifact (`[0.00, 2.26s]`) and `wan_05`'s hallucinated sky-train (`[2.75, 4.02s]`).

| Act | Time Window | Shots | Key Beats |
| :--- | :--- | :--- | :--- |
| **I — Intro** | `00:00.00 – 00:13.70` | 1–4 (`wan_01`, `wan_03`, `wan_04`, `wan_02`) | Letterboxed hook, live dissolve (`6.58–7.03s`), mini-title, dip-to-black breath |
| **II — Verse 1** | `00:13.70 – 00:40.00` | 5–10 (`clip_03`, `clip_04`, `clip_01`, `clip_05 ×2`, `clip_06`) | IC card chime synced at `18.117s`, Lyric 1 & 2 (`33.65–36.50s`), departure concourse |
| **III — Pre-Chorus** | `00:40.00 – 00:53.12` | 11–15 (`wan_05`, `clip_04`, `clip_07`, `clip_08_alley`, `wan_07`) | Live dissolve (`39.77–40.22s`), golden overpass clouds, closing train doors, sub-riser |
| **IV — Chorus** | `00:53.12 – 01:19.05` | 16–20 (`clip_06`, `wan_07`, `clip_07`, `clip_09`, `clip_08_window`) | Chorus bloom + `#000000` letterbox snap-open to full 16:9, express train, match-cut at `74.112s` |
| **V — Outro** | `01:19.05 – 01:30.00` | 21–22 (`wan_03`, `wan_08`) | Live dissolves (`78.60–79.50s`, `82.22–83.22s`), lifted Grand Title Reveal, starry fade-out |

---

## Repository Structure

```text
.
├── Colab_I2V_Package/
│   ├── Sekai_wa_Mada_Mawaru_I2V_Colab.ipynb   # Resumable Wan 2.1 I2V 14B notebook (auto-tunes A100/L4/T4)
│   ├── keyframes/                             # 8 character-locked keyframes (PNG)
│   └── outputs/                               # All 8 raw Wan 2.1 MP4 renders (incl. dropped wan_06)
├── pipeline/
│   ├── requirements.txt                       # Python dependencies
│   ├── restore_clips.py                       # Watermark removal (inverse-alpha + Telea), cel-harmonization, cue detection
│   ├── prep_wan.py                            # 1080p lanczos upscale + FFmpeg minterpolate optical-flow to 24/32fps
│   ├── audio_master.py                        # 90.000s -14 LUFS master + SFX cues (rain, IC chime, train Doppler)
│   ├── satsuei_spec.json                      # 16 per-shot v6.1 soft_light finishing profiles
│   ├── satsuei_v6.py                          # Numba-accelerated finishing engine (gradients, bloom, shimmer, motes, twinkle)
│   ├── vfx_v6.py                              # 2x-supersampled Japanese/English typography & optical white bloom
│   ├── assemble_v6.py                         # Single-pass dual-pipe OP + NCOP master assembly
│   └── verify_v6.py                           # Technical verification, OP/NCOP diff, QA stills & 15s excerpts
├── docs/
│   ├── media/                                 # hero_finale_title.jpg & showcase_grid.jpg
│   └── X_POST_DRAFT.md                        # Ready-to-post single tweet & 4-post thread
├── gemini_generated_video_*.mp4               # 9 raw Veo source clips
├── 1798145856031.png / 1798145866118.png      # Character lock sheets
├── music.mp3                                  # Original source song (2:59, 192 kbps)
└── Sekai wa Mada Mawaru — Plot Synopsis & Development Notes.docx
```

---

## Reproducing the v6 Master Locally

1. **(Optional) Re-render raw I2V clips:** Upload `Colab_I2V_Package/` to Google Drive (`MyDrive/Sekai_wa_Mada_Mawaru_Colab/`) and run [`Colab_I2V_Package/Sekai_wa_Mada_Mawaru_I2V_Colab.ipynb`](Colab_I2V_Package/Sekai_wa_Mada_Mawaru_I2V_Colab.ipynb) on Colab A100/L4/T4. All 8 already-rendered outputs are included in this repo, so you can skip straight to step 2.
2. **Install dependencies** (Python 3.12+ recommended; `pipeline/vfx_v6.py` expects Windows system fonts `YuGothM.ttc`, `segoeui.ttf`, `georgiai.ttf` — swap paths on Linux/macOS):
   ```powershell
   uv venv pipeline\.venv
   uv pip install --python pipeline\.venv\Scripts\python.exe -r pipeline\requirements.txt
   ```
3. **Run the pipeline in order** (outputs `Sekai_wa_Mada_Mawaru_OP.mp4` and `Sekai_wa_Mada_Mawaru_NCOP.mp4` to repo root):
   ```powershell
   pipeline\.venv\Scripts\python.exe pipeline\restore_clips.py
   pipeline\.venv\Scripts\python.exe pipeline\prep_wan.py
   pipeline\.venv\Scripts\python.exe pipeline\audio_master.py --ic-time 18.117
   pipeline\.venv\Scripts\python.exe pipeline\assemble_v6.py
   pipeline\.venv\Scripts\python.exe pipeline\verify_v6.py
   ```

---

## License

Code, configuration specs, and notebooks are licensed under the [MIT License](LICENSE). Generated video clips, keyframes, character sheets, plot notes, and audio are shared for showcase and non-commercial experimentation.
