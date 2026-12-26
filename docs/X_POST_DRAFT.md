# X (Twitter) Post Drafts — *Sekai wa Mada Mawaru* (`v1.1.0`)

Attach **`Sekai_wa_Mada_Mawaru_OP_X.mp4`** (1080p24, `+faststart` H.264/AAC, `-14.0 LUFS`) from [Release `v1.1.0`](https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru/releases/tag/v1.1.0).

---

## Option 1 — Single High-Impact Post

> I tried making a 90-second theatrical anime opening using **only** a Google AI Pro subscription and $0 on any other paid AI tool.
>
> No Kling. No Runway. No Sora. No Midjourney. No Premiere/AE.
>
> Stack:
> • Gemini + Veo (base clips, character sheets, synopsis, original song)
> • Google Colab GPU credits running open-weights Wan 2.1 I2V 14B (~12h)
> • Google Antigravity multi-agent studio + custom Python/OpenCV/Numba/FFmpeg *Satsuei* finishing
>
> **Honest disclaimer for anyone replicating:** The AI studio got it to `7.4/10` (`v1.0.0`, also kept in the repo). Pushing it to `8.3/10` broadcast / `9.6/10` indie pitch (`v1.1.0`) took **3 human creative calls** — adding the white-out stylized logo reveal, slowing the opening `48fps → 0.55×`, and cutting the mismatched ticket-gate clip. All code, execution & QA were done by the agents.
>
> Repo, raw clips, Colab notebook & both releases (`v1.0.0` vs `v1.1.0`):
> https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru

---

## Option 2 — 4-Post Thread

### Post 1/4 (Attach `Sekai_wa_Mada_Mawaru_OP_X.mp4`)
> Experiment: Can you make a 90-second theatrical anime opening using **only** a Google AI Pro subscription — and $0 on any other paid AI tool?
>
> Meet **Sekai wa Mada Mawaru (世界はまだ回る)** — *The World Still Turns*.
>
> What the AI did on its own, where my human direction stepped in, and the open-source repo to replicate it. 🧵👇

### Post 2/4
> The $0-extra stack:
>
> • **Gemini / Veo:** 9 base 10s clips, character lock sheets, plot synopsis & original theme
> • **Colab GPU credits:** ~12 hours rendering open-weights `Wan-AI/Wan2.1-I2V-14B` across 8 keyframes
> • **Google Antigravity:** Orchestrated specialist agents (Director, Color Director, VFX/Typography Engineer, Anti-Slop QA Critic)
> • **Local OSS finishing:** Python + OpenCV + Numba + Librosa + FFmpeg (`lanczos` 1080p, `minterpolate` 24/32/48fps optical flow, `soft_light` *Satsuei* grade, `-14.0 LUFS` audio master)

### Post 3/4
> **Full transparency disclaimer (AI vs. Human):**
>
> I'm shipping **both** cuts on GitHub so you can compare honestly:
>
> • **`v1.0.0` (Autonomous AI baseline — `7.4/10` broadcast / `9.0/10` indie pitch):** Reached purely with high-level anti-slop feedback.
> • **`v1.1.0` (This cut — `8.3/10` broadcast / `9.6/10` indie pitch):** I introduced 3 specific creative-direction calls:
>   1. Fade to white when he closes his eyes → slow stylized logo reveal → emerge into the umbrella scene (and carry that style across the OP)
>   2. Slow the opening shot down (`48fps` optical flow → `0.55×`, `6.65s`) so every beat registers
>   3. Cut the semi-live-action ticket-gate tap clip + chime SFX for tonal unity
>
> 100% of the implementation — bespoke vector logo, `Shippori Mincho` typography, highlight-first bloom math, audio hush, optical flow, and QA — was executed by the AI studio.

### Post 4/4
> Biggest takeaway from v1 → v9:
>
> AI can now handle *craft and execution* inside a multi-agent studio surprisingly well — once you strip out gimmick transitions and force brutal QA.
>
> **Taste, pacing, and knowing what to cut** still multiply the result instantly.
>
> Full pipeline, Colab notebook, raw Wan 2.1 renders, and both 1080p24 releases (`v1.0.0` & `v1.1.0`):
> https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru
