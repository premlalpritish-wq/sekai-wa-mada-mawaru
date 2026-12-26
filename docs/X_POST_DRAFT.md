# X (Twitter) Post Drafts — *Sekai wa Mada Mawaru*

Attach **`Sekai_wa_Mada_Mawaru_OP_X.mp4`** (1080p24, `+faststart` H.264/AAC, `-14.1 LUFS`) from [Release v1.0.0](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/tag/v1.0.0).

---

## Option 1 — Single High-Impact Post

> I tried making a 90-second theatrical anime opening using **only** a Google AI Pro subscription and zero other paid AI tools.
>
> No Kling. No Runway. No Sora. No Midjourney. No Premiere/AE.
>
> Stack:
> - Gemini + Veo (base clips, character sheets, synopsis, original song)
> - Google Antigravity multi-agent studio (directing, QA, finishing)
> - Colab GPU credits running open-weights Wan 2.1 I2V 14B (~12h)
> - Custom Python / OpenCV / Numba / FFmpeg *Satsuei* finishing
>
> It took 6 brutal iterations to kill the "AI slideshow slop." Even my own QA agent scored it **7.4/10 vs. broadcast TV** (9.0/10 as an indie AI proof-of-concept).
>
> Full code, Colab notebook, raw clips & 1080p24 masters:
> https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru

---

## Option 2 — 4-Post Thread

### Post 1/4 (Attach `Sekai_wa_Mada_Mawaru_OP_X.mp4`)
> Experiment: Can you generate a 90-second theatrical anime opening using **only** a Google AI Pro subscription — and $0 on any other paid AI tool?
>
> Meet **Sekai wa Mada Mawaru (世界はまだ回る)** — *The World Still Turns*.
>
> Here's the final v6 master, how the multi-agent studio pulled it off, and what honestly still falls short. 🧵👇

### Post 2/4
> The $0-extra stack:
>
> • **Gemini / Veo:** 9 base 10s clips, character lock sheets, plot synopsis & original 90s theme
> • **Google Colab GPU credits:** ~12 hours rendering open-weights `Wan-AI/Wan2.1-I2V-14B` across 8 character-locked keyframes
> • **Google Antigravity:** Orchestrated specialist subagents (Color Director, VFX/Typography Engineer, Audio Master, QA Critics)
> • **Local OSS finishing:** Python + OpenCV + Numba + Librosa + FFmpeg (1080p `lanczos`, optical-flow 24fps, custom *Satsuei* grading, `-14.1 LUFS` audio master)

### Post 3/4
> Biggest lesson from v1 → v6:
>
> v1–v3 were total slideshow slop.
> v4 had real animation — and still felt awful because of gimmick whip-pans, light-leaks, split-screens, and a frozen-frame dissolve bug.
>
> Killing every gimmick in v5 (22 lyric-locked shots, clean hard cuts, 4 live-motion dissolves, 1 `#000000` letterbox snap-open at the chorus) instantly made it feel like cinema.
>
> v6 added restrained *Satsuei* polish: `soft_light` directional gradients (killed milky `screen` haze), deep indigo toes, skin-safe vibrance, highlight-only bloom, sparse air motes, starlight twinkle, and a lifted Grand Title clearing the contrail.

### Post 4/4
> Unfiltered team verdict on v6 (no sugarcoating):
>
> • **7.4/10** vs. broadcast TV anime OP (**9.0/10** vs. indie AI pitch)
> • **7.5/10** color & atmosphere
> • **8.6/10** optical VFX & typography
>
> Post-processing hit its ceiling. The real gaps are base AI clip limits (one slightly live-action ticket-gate clip, brief face softness at `38–39s`, one sci-fi-leaning city beat, and a single slightly grey peak flash at `53.16s`).
>
> Open-sourced everything — pipeline code, Colab notebook, raw Wan 2.1 clips, and both 1080p24 OP/NCOP masters:
> https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru
