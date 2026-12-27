# Post 4: 3 Human Fixes That Saved It (4-Post Thread)

All copy below is verified against `antislop-copywriting` rules (zero em dashes, en dashes, double hyphens, buzzwords, or theatrical takeaways) and X's 280-character limit.

---

## Post 1/4 (Hook, text only or optional preview collage)

Early AI cuts of Sekai wa Mada Mawaru looked like a slideshow. Agents pushed v1.0.0 to 7.4/10 broadcast (9.0/10 indie pitch) on Google AI Pro + free OSS ($0 extra). Three human calls moved v1.1.0 to 8.3/10 (9.6/10 pitch).

- **Length:** 219 chars (raw) / 219 chars (X-weighted)

---

## Post 2/4 (Attach `fix1_whiteout_logo.mp4` | fallback: `fix1_whiteout_logo.png`)

Fix 1: Cold-open white-out + logo.

Left: raw Wan 2.1 hard-cuts straight from eyes to umbrella.
Right: highlight-first porcelain white-out holds 4.5s for the Shippori Mincho orbital logo, hitting the 7.117s strings swell. Agents wrote the vector math.

- **Length:** 251 chars (raw) / 251 chars (X-weighted)
- **Alt text (`fix1_whiteout_logo.png`):** Side-by-side comparison. Left shows raw Wan 2.1 hard-cut to the couple under a clear umbrella. Right shows the porcelain white-out title card with the Shippori Mincho Japanese logo Sekai wa Mada Mawaru and a thin gold orbital arc.

---

## Post 3/4 (Attach `fix2_slowmo_pacing.mp4` | fallback: `fix2_slowmo_pacing.png`)

Fix 2: Slowing the opening shot.

Raw wan_01 (16fps, 5.06s) blinks and ends before the rain or tear-gloss registers.
I flagged the pacing twice. The pipeline ran FFmpeg minterpolate to 48fps and played it at 0.55x (6.65s). Watch the left freeze early.

- **Length:** 251 chars (raw) / 251 chars (X-weighted)
- **Alt text (`fix2_slowmo_pacing.png`):** Side-by-side pacing comparison of the opening eyes close-up. Left raw 16fps clip has already stopped and dimmed with an ENDED @ 5.06s marker. Right 48fps optical-flow slow-motion shot is still playing cleanly at 5.67s inside a soft highlight bloom.

---

## Post 4/4 (Attach `fix3_cut_clip03.mp4` | fallback: `fix3_cut_clip03.png`)

Fix 3: Cut clip_03 (ticket gate + IC chime). Its semi-live-action look clashed with the painted style. Dropping it left a cel pull-back from wan_02 to clip_04.

v1.0.0 vs v1.1.0: https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru

What cut saved your last edit?

- **Length:** 268 chars (raw) / 234 chars (X-weighted, URL counted as 23 chars)
- **Alt text (`fix3_cut_clip03.png`):** Side-by-side comparison. Left shows the cut Veo clip_03 ticket-gate shot with a muted olive semi-live-action texture, glowing orange IC tap, and Gemini watermark. Right shows the restored 100% cel sunset airport concourse from the final opening.

---

## Assets in This Folder

| File | Role |
| :--- | :--- |
| `fix1_whiteout_logo.mp4` | Fix 1 side-by-side clip (8.50s, 1920x1080, 24fps, AAC 48kHz) |
| `fix1_whiteout_logo.png` | Fix 1 peak-frame fallback still |
| `fix2_slowmo_pacing.mp4` | Fix 2 side-by-side clip (6.67s, 1920x1080, 24fps, AAC 48kHz) |
| `fix2_slowmo_pacing.png` | Fix 2 keyframe fallback still |
| `fix3_cut_clip03.mp4` | Fix 3 side-by-side clip (7.21s, 1920x1080, 24fps, AAC 48kHz) |
| `fix3_cut_clip03.png` | Fix 3 keyframe fallback still |
