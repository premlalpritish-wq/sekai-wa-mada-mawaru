# Sekai wa Mada Mawaru (世界はまだ回る) — AI Anime Opening Experiment

**Can you produce a 90-second theatrical anime opening using *only* a Google AI Pro subscription and zero other external paid AI tools?**

No Kling. No Runway. No Sora. No Midjourney. No Premiere Pro. No After Effects. Just a Google AI Pro subscription, open-weights **Wan 2.1 I2V 14B** on included Colab GPU credits, a multi-agent studio inside **Google Antigravity**, and free open-source local finishing (`Python`, `OpenCV`, `Numba`, `Librosa`, `FFmpeg`).

[![Sekai wa Mada Mawaru Finale Title Card](docs/media/hero_finale_title.jpg)](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/tag/v1.1.0)

> [!IMPORTANT]
> **Replication Disclaimer — Human Creative Direction vs. Autonomous AI Studio**
>
> For anyone trying to replicate this experiment honestly, **both cuts are preserved on GitHub** so you can clearly separate what the AI studio achieved on its own from what explicit human creative direction improved:
>
> - **[Release `v1.0.0` (v6 — Autonomous AI Studio Baseline)](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/tag/v1.0.0)** — Scored **`7.4 / 10` vs. broadcast TV OP** (`9.0 / 10` indie AI pitch). Reached using high-level anti-slop quality feedback only, without specific shot-level creative interventions.
> - **[Release `v1.1.0` (v9 — Latest Director's Cut)](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/tag/v1.1.0)** — Scored **`8.3 / 10` vs. broadcast TV OP** (`9.6 / 10` indie AI pitch). Improved via **3 explicit creative-direction calls introduced by the human creator**:
>   1. **White-out cold-open + bespoke logo concept:** Asked that after the guy closes his eyes and leans back at the start, the screen fade to white, slowly reveal the show's name and stylized logo, then transition into the couple under the umbrella — and asked the team to carry that style cleanly into the rest of the opening.
>   2. **Pacing calibration:** Flagged twice that the opening moved faster than a viewer could register — expanding the cold-open sequence to ~10+ seconds and slowing the opening `wan_01` shot down by 50–100% (`48 fps` optical-flow interpolation played at `0.55×` over `6.65s`).
>   3. **Editorial cut of `clip_03`:** Removed the semi-live-action ticket-gate IC card tap (and its synthetic IC chime SFX) because it didn't fit tonally — unlocking 100% hand-painted cel continuity and the seamless `wan_02 → clip_04` sunset airport pull-back.
>
> **100% of the execution** — vector logo geometry, `Shippori Mincho` typography, asymmetric highlight-first optical white-out curves, audio rain hush mastering, `48 fps` optical-flow interpolation, LookDev renders, and independent QA audits — was implemented by the AI studio team inside Google Antigravity, still using **only** a Google AI Pro subscription and free open-source tools (`$0` external paid AI tools).

---

## Watch / Download Final Masters (`v1.1.0` Release — Latest)

Full 1080p24 masters exceed GitHub's 100 MB git file limit and are hosted in [**GitHub Release `v1.1.0`**](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/tag/v1.1.0):

| Asset | Size | Format | Purpose |
| :--- | ---: | :--- | :--- |
| [**`Sekai_wa_Mada_Mawaru_OP.mp4`**](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/download/v1.1.0/Sekai_wa_Mada_Mawaru_OP.mp4) | `187.81 MB` | `1920x1080 @ 24 fps`, H.264 High@4.1 (`bt709`), AAC `48 kHz` | Full theatrical TV-size OP (credits, lyrics, cold-open & finale logos) |
| [**`Sekai_wa_Mada_Mawaru_NCOP.mp4`**](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/download/v1.1.0/Sekai_wa_Mada_Mawaru_NCOP.mp4) | `188.01 MB` | `1920x1080 @ 24 fps`, H.264 High@4.1 (`bt709`), AAC `48 kHz` | Creditless opening (NCOP) + cold-open & finale logos |
| [**`Sekai_wa_Mada_Mawaru_OP_X.mp4`**](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/download/v1.1.0/Sekai_wa_Mada_Mawaru_OP_X.mp4) | `101.87 MB` | `1920x1080 @ 24 fps`, CRF 18 (`maxrate 10M`, `+faststart`) | X (Twitter) & web-streaming optimized encode |

*Want to compare before vs. after? Download the earlier autonomous baseline at [**Release `v1.0.0`**](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/tag/v1.0.0).*

## Cold-Open Stylized Logo & Showcase Frames

![Sekai wa Mada Mawaru Porcelain Cold-Open Logo Card](docs/media/cold_open_logo.jpg)

![Sekai wa Mada Mawaru v9 Showcase Grid](docs/media/showcase_grid.jpg)

---

## Premise

***Sekai wa Mada Mawaru* (世界はまだ回る — "The World Still Turns")** is a grounded, melancholic original romance/drama concept inspired by the cinematography of *Your Name*, *Suzume*, and *Violet Evergarden*. Two people lose their shared future not to a villain or a sci-fi twist, but to divergence — one leaves for another continent and another life, while the other stays behind in the exact stations, rooms, and sunsets they used to share. See [`Sekai wa Mada Mawaru — Plot Synopsis & Development Notes.docx`](Sekai%20wa%20Mada%20Mawaru%20%E2%80%94%20Plot%20Synopsis%20%26%20Development%20Notes.docx).

---

## The Constraint & Stack (`$0` External Paid Tools)

| Layer | Tool Used | Cost Beyond Google AI Pro |
| :--- | :--- | ---: |
| Base clips, character sheets, synopsis & theme | **Gemini / Veo** (9 raw 10s clips, 2 character sheets, plot doc, original song `music.mp3`) | `$0` (included) |
| Keyframe art & multi-agent studio orchestration | **Google Antigravity** (directing, color spec, VFX/typography code, audio mastering, independent QA critics) | `$0` (included) |
| Additional character-locked animation | **Google Colab GPU credits** running open-weights **`Wan-AI/Wan2.1-I2V-14B`** (~12h across 8 keyframes) | `$0` (included) |
| Restoration, interpolation, grading & master encode | **Open-source local Python stack** (`OpenCV`, `Numba`, `Pillow`, `SciPy`, `Librosa`, `FFmpeg`) + free OFL **`Shippori Mincho`** | `$0` (OSS) |
| External paid AI video / image / NLE tools | Kling, Runway, Sora, Midjourney, Premiere Pro, After Effects | **None used (`$0`)** |

---

## The Honest Iteration Log (`v1 → v9`)

### Autonomous Baseline (`v1 → v6`, shipped as `v1.0.0`)
- **v1–v3 (Rejected — "Slideshow Slop"):** Static frames, Ken Burns pans, and raw clip cuts looked closer to a pitch deck than an anime opening.
- **v4 (Rejected — "Gimmick Transitions"):** First cut combining all 8 Colab Wan 2.1 renders with Veo clips, but whip-pans, zoom-blurs, light-leaks, split-screens, and a frozen-frame dissolve bug ruined the edit.
- **v5 (Structural Breakthrough):** Stripped every gimmick transition; rebuilt as lyric-locked hard cuts, unclamped live-motion dissolves, and 1 chorus bloom + `#000000` letterbox snap-open at `53.116s`. Dropped `wan_06_sakuga_sprint` (face melt / cropped head).
- **v6 (`v1.0.0` — *Satsuei* Finishing):** Replaced milky `screen`-mode gradients with velvety `soft_light` directional atmospheric gradients, deep indigo toes (`0.002–0.003`), skin-safe YCrCb vibrance (`0.24–0.36`), dual-scale bloom, subtle anamorphic shimmer, air motes, starlight twinkle, `1.045–1.055x` corner crop on `clip_08`, and unified `1.6` sigma 24fps film grain.

### Human-Directed Refinements (`v7 → v9`, shipped as `v1.1.0`)
- **v7 (Cold-Open White-Out & Unified Logo Identity — *human concept*):** Added highlight-first porcelain `#F5F6FA` white-out after `wan_01` eye-close, bespoke `Shippori Mincho` + broken gold orbital arc + contrail star logo, matching **inverted pearl-white/gold logo bookend** at `83.20s`, upgraded `Shippori Mincho SemiBold` on all Japanese credits/lyrics, and replaced the `53.116s` grey-lifting screen veil with true highlight-first optical bloom.
- **v8 (10s Pacing & `clip_03` Removal — *human pacing & editorial call*):** Slowed Act I to ~10.4s with a clean **parametric upper-crescent orbital arc** (`162°→314°`, cosine endpoint tapers — zero bottom-right stub), dropped `clip_03` (ticket gate) and its synthetic IC chime SFX, replaced the `13.35s` dip-to-black with silky live-motion dissolves across the `13.70s` vocal entry, color-matched `wan_02 → clip_04` into one unbroken Shinkai sunset pull-back, and lengthened the `53.116s` chorus bloom decay to `0.36s`.
- **v9 (`v1.1.0` — `48 fps → 0.55×` Slow-Motion Opening — *human pacing call*):** Re-interpolated `wan_01_stayer_eyes` to **`48 fps` (`238` frames)** via FFmpeg `minterpolate` optical flow and extended Shot 1 by +50% (`4.43s → 6.65s`, `rate = 0.55×`) so every blink, tear-gloss, and sliding raindrop reads cleanly — igniting the `4.50s` porcelain logo dead-on the **`7.117s` orchestral strings swell**.

---

## Multi-Agent Studio & Honest QA Score Progression

Independent specialist subagents handled directing notes, color profiling, VFX/typography engineering, and live-video QA audits (watching contiguous 15s MP4 segments and full-res stills):

| Version | Release | Source of Changes | Broadcast TV OP Score | AI Indie / Pitch Score |
| :--- | :--- | :--- | :---: | :---: |
| **v6** | [`v1.0.0`](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/tag/v1.0.0) | Autonomous AI studio (anti-slop feedback only) | **`7.4 / 10`** | **`9.0 / 10`** |
| **v7** | *(local)* | + White-out logo, `Shippori Mincho`, highlight-first chorus bloom | **`8.0 / 10`** | **`9.4 / 10`** |
| **v8** | *(local)* | + 10.4s cold open, stub-free arc, `clip_03` removed | **`8.3 / 10`** | **`9.6 / 10`** |
| **v9** | [`v1.1.0`](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/tag/v1.1.0) | + `48 fps → 0.55×` slow-mo `wan_01`, `7.117s` strings-cued logo | **`PASS` (no regressions)** | **Locked Final Master** |

**Known Residual Base-Clip Limits (Unchanged):**
1. **`38.0–39.0s` platform shot:** Base AI clip briefly softens the male lead's facial features before cutting to `wan_05`.
2. **`68–70s` (`clip_09` twilight pullback):** Slightly more futuristic/sci-fi than the grounded drama around it.

---

## Technical Master Specs & 21-Shot Structure (`v1.1.0`)

- **Resolution / Frame Rate:** `1920x1080` progressive @ `24.000 fps` (`2160` frames, exact `90.000s`)
- **Video:** H.264 High@4.1 (`yuv420p`, `bt709`) — `17,196 kb/s` (OP), `17,214 kb/s` (NCOP), `9,186 kb/s` (X-optimized)
- **Audio:** AAC LC `48 kHz` stereo (`303 kb/s`), mastered to **`-14.0 LUFS` / `-1.5 dBTP`** — dynamic Act I rain envelope (dips to hushed `0.16` across the `6.65–11.00s` porcelain logo card, swells back on the umbrella), chorus sub-riser (`51.55–53.098s`), `18 ms` breath cut, L→R Doppler express-train roar (`53.116–55.25s`), and `79.05s` hall-reverb outro splice. (IC card chime disabled.)
- **Safety Clamps:** Strict programmatic assertions keep `wan_04` inside `[0.00, 2.26s]` (zero 3rd hand) and `wan_05` inside `[2.75, 4.02s]` (zero sky-train).

| Act | Time Window | Shots | Key Beats |
| :--- | :--- | :--- | :--- |
| **I — Slow-Mo Cold Open** | `00:00.00 – 00:11.15` | 1 (`wan_01`) + Porcelain Logo | `48fps → 0.55×` eye-close (`0.00–6.65s`), asymmetric white-out (`5.25–6.65s`), `4.50s` logo card igniting on `7.117s` strings swell |
| **I/II — Memory Bridge** | `00:11.15 – 00:20.27` | 2–4 (`wan_03`, `wan_04`, `wan_02`) | Reverse bloom into shared umbrella, silky dissolves across `13.70s` vocal (`14.05–14.55s`, `16.05–16.55s`), Lyric 1 (`13.85–17.10s`), Credit 1 (`17.30–20.00s`) |
| **II — Verse 1** | `00:20.27 – 00:40.00` | 5–9 (`clip_04`, `clip_01`, `clip_05 ×2`, `clip_06`) | Color-matched sunset airport pull-back, Lyric 2 trimmed to `33.65–36.50s` |
| **III — Pre-Chorus** | `00:40.00 – 00:53.12` | 10–14 (`wan_05`, `clip_04`, `clip_07`, `clip_08_alley`, `wan_07`) | Live dissolve (`39.77–40.22s`), golden overpass clouds, closing train doors, sub-riser |
| **IV — Chorus** | `00:53.12 – 01:19.05` | 15–19 (`clip_06`, `wan_07`, `clip_07`, `clip_09`, `clip_08_window`) | `0.36s` highlight-first bloom + `#000000` letterbox snap-open to full 16:9, express train, match-cut at `74.112s` |
| **V — Outro** | `01:19.05 – 01:30.00` | 20–21 (`wan_03`, `wan_08`) | Live dissolves (`78.60–79.50s`, `82.22–83.22s`), inverted orbital logo bookend, starry fade-out |

---

## Repository Structure

```text
.
├── Colab_I2V_Package/
│   ├── Sekai_wa_Mada_Mawaru_I2V_Colab.ipynb   # Resumable Wan 2.1 I2V 14B notebook (auto-tunes A100/L4/T4)
│   ├── keyframes/                             # 8 character-locked keyframes (PNG)
│   └── outputs/                               # All 8 raw Wan 2.1 MP4 renders (incl. dropped wan_06)
├── pipeline/
│   ├── fonts/                                 # Free OFL Shippori Mincho (Regular & SemiBold)
│   ├── requirements.txt                       # Python dependencies
│   ├── restore_clips.py                       # Watermark removal (inverse-alpha + Telea), cel grade, cue detection
│   ├── prep_wan.py                            # 1080p lanczos upscale + minterpolate optical-flow (24/32/48fps)
│   ├── audio_master.py                        # 90.000s -14 LUFS master + dynamic rain hush & train Doppler
│   ├── satsuei_spec.json                      # 16 per-shot v6.1 soft_light profiles (clip_04 matched to wan_02)
│   ├── satsuei_v6.py                          # Numba-accelerated finishing engine (gradients, bloom, shimmer, motes, twinkle)
│   ├── vfx_v6.py                              # Bespoke orbital logo, Shippori Mincho typography & asymmetric white-out curves
│   ├── assemble_v6.py                         # Single-pass dual-pipe OP + NCOP master assembly (21 shots, 5 live dissolves)
│   └── verify_v6.py                           # Technical probe, OP/NCOP parity, QA stills & 15s live excerpts
├── docs/
│   ├── media/                                 # hero_finale_title.jpg, cold_open_logo.jpg, showcase_grid.jpg
│   └── X_POST_DRAFT.md                        # Ready-to-post single tweet & 4-post thread
├── x_campaign/                                # 5 X follow-up post packs (videos, cleaned sheets, verbatim prompt dump)
│   ├── post_01_before_after/                  # 22s side-by-side raw vs final comparison clip
│   ├── post_02_character_sheets/              # Cleaned sheets, prompt card & verbatim prompts_full.md
│   ├── post_03_song_lyrics/                   # 38s isolated song lyrics visualizer + standalone MP3
│   ├── post_04_three_fixes/                   # 3 human-fix exhibits (MP4 + PNG) + breakdown thread
│   └── post_05_ed_teaser/                     # 60s anime ED teaser card + 8s loop + open call
├── gemini_generated_video_*.mp4               # 9 raw Veo source clips (clip_03 excluded in v1.1.0)
├── 1798145856031.png / 1798145866118.png      # Character lock sheets
├── music.mp3                                  # Original source song (2:59, 192 kbps)
└── Sekai wa Mada Mawaru — Plot Synopsis & Development Notes.docx
```

---

## Reproducing the `v1.1.0` Master Locally

1. **(Optional) Re-render raw I2V clips:** Upload `Colab_I2V_Package/` to Google Drive (`MyDrive/Sekai_wa_Mada_Mawaru_Colab/`) and run [`Colab_I2V_Package/Sekai_wa_Mada_Mawaru_I2V_Colab.ipynb`](Colab_I2V_Package/Sekai_wa_Mada_Mawaru_I2V_Colab.ipynb). All 8 raw outputs are already included in this repo, so you can skip to step 2.
2. **Install dependencies** (Python 3.12+ recommended; `Shippori Mincho` is bundled in `pipeline/fonts/`, while English fallback paths in `pipeline/vfx_v6.py` reference Windows system fonts `segoeui.ttf` / `segoeuil.ttf` / `georgiai.ttf` — swap on Linux/macOS):
   ```powershell
   uv venv pipeline\.venv
   uv pip install --python pipeline\.venv\Scripts\python.exe -r pipeline\requirements.txt
   ```
3. **Run the pipeline in order** (outputs `Sekai_wa_Mada_Mawaru_OP.mp4` and `Sekai_wa_Mada_Mawaru_NCOP.mp4` to repo root):
   ```powershell
   pipeline\.venv\Scripts\python.exe pipeline\restore_clips.py
   pipeline\.venv\Scripts\python.exe pipeline\prep_wan.py
   pipeline\.venv\Scripts\python.exe pipeline\audio_master.py
   pipeline\.venv\Scripts\python.exe pipeline\assemble_v6.py
   pipeline\.venv\Scripts\python.exe pipeline\verify_v6.py
   ```

---

## Verbatim Prompts & Breakdown Assets

- **Full Prompt Dump (`prompts_full.md`):** [`x_campaign/post_02_character_sheets/prompts_full.md`](x_campaign/post_02_character_sheets/prompts_full.md) — character visual locks, Wan 2.1 I2V motion prompts + negative prompt, and Gemini keyframe generation prompts.
- **Before vs After (`22s` clip):** [`x_campaign/post_01_before_after/before_after_x.mp4`](x_campaign/post_01_before_after/before_after_x.mp4)
- **Isolated Original Song (`38s` visualizer + MP3):** [`x_campaign/post_03_song_lyrics/`](x_campaign/post_03_song_lyrics/)
- **3 Human Fixes Visual Exhibits:** [`x_campaign/post_04_three_fixes/`](x_campaign/post_04_three_fixes/)
- **Next Experiment (60s ED Teaser):** [`x_campaign/post_05_ed_teaser/`](x_campaign/post_05_ed_teaser/)

---

## License

Code, configuration specs, and notebooks are licensed under the [MIT License](LICENSE). `Shippori Mincho` fonts are under the SIL Open Font License (OFL). Generated video clips, keyframes, character sheets, plot notes, and audio are shared for showcase and non-commercial experimentation.
