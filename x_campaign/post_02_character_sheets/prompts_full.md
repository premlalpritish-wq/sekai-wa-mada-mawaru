# Sekai wa Mada Mawaru (世界はまだ回る): Full Real Prompt Dump

Verbatim prompts extracted directly from the project's development notes, Gemini keyframe generation log, and Wan 2.1 I2V Colab notebook. Local file paths were swapped for public filenames (`sheet_01_stayer.jpg`, `sheet_02_leaver.jpg`). Zero edits to prompt wording.

Repository: https://github.com/premlalpritish-wq/sekai-wa-mada-mawaru

## Stack

- Character sheets & 8 keyframes: Gemini image generation (Google AI Pro)
- Motion / I2V: `Wan-AI/Wan2.1-I2V-14B-480P-Diffusers` (T4/L4, `832x480`) or `720P` (A100, `1280x720`)
- Wan 2.1 settings: `NUM_FRAMES = 81` (16fps raw, ~5.06s), `STEPS = 35`, `GUIDANCE = 5.0`
- Cost: $0 in external paid AI tools beyond Google AI Pro + free open-source tools

## 1. Character Visual Locks (from development notes `.docx`)

### The One Who Stays (POV Anchor)

```text
Slightly tired dark eyes, dark messy-neat hair falling just past the brow, pale/cool undertone. Charcoal wool trench coat over a knit crewneck, scuffed leather crossbody bag, wired minimalist earbuds, commuter IC card in hand. Always holds a beat slightly too long at doorways or yellow tactile tiles.
```

### The One Who Leaves

```text
Sharp yet softened jawline, shoulder-length wind-tossed dark brown hair, warm undertone with faint under-eye shadow. Olive-sand cropped utility flight jacket over a simple dark top, tailored pants, ankle boots, structured canvas backpack, passport sleeve and boarding pass in hand. Mid-stride energy, eyes scanning departure boards while glancing back once.
```

### Visual Bible: Medium & Color System

```text
Medium & Render: Hand-drawn modern theatrical anime, 24fps film grain, halation around neon and streetlights, soft chromatic aberration on reflections, zero CGI-glossy skin.
Shared Past / Rainy Transit: Slate blue-gray (#3B4A5E), wet asphalt reflections, warm amber lamps (#E6A25A).
The One Who Stays (Present): Desaturated steel and overcast dawn, muted sodium-orange shadows, static architectural lines.
The One Who Leaves (Present): High-contrast dusk-to-neon magenta/cyan spill, kinetic motion blur, crowded glass reflections.
```

## 2. Gemini Keyframe Prompts (8 Final Keyframes)

Note: Original prompts used em dashes and markdown emphasis for structure; wording below is kept verbatim from the generation log, with local filesystem paths removed.

### 01. Stayer Eyes (Opening Hook)

```text
Generate a breathtaking 16:9 widescreen modern theatrical anime still.

Reference character sheet (MUST match exact face, messy-neat black hair, dark eyes, skin tone, coat collar, and wired earbuds!):
- Male lead ("The Stayer"): `sheet_01_stayer.jpg` — late-20s, slightly tired dark eyes, dark messy-neat hair falling just past the brow, pale/cool undertone, charcoal wool trench coat collar, thin white wired earbuds.

Scene & Composition:
**Instant Hook Extreme Close-Up — The Stayer (*Violet Evergarden* style).**
Razor-sharp, deeply emotional cinematic extreme close-up framing his eyes, brow, bridge of nose, and wind-brushed dark bangs (eyes positioned cleanly on the upper-middle rule-of-thirds line). He gazes quietly past rain-streaked night train glass; jewel-like golden amber and cyan neon city lights shimmer inside his glistening dark irises and melt into velvety foreground raindrop bokeh across the glass. Quiet grief, exhaustion, and quiet resolve in his eyes.

Art Direction:
Peak prestige theatrical anime quality inspired by **Kyoto Animation (*Violet Evergarden*) and Makoto Shinkai (*Your Name*)**. Ultra-detailed iris reflections, delicate eyelashes, subtle cool-blue moonlight rim and warm sodium-amber bounce on his cheek, shallow depth of field, zero CGI gloss. 16:9 widescreen (`1920x1080` preferred). **STRICT: ZERO text, ZERO logos, ZERO watermarks, ZERO borders.**
```

### 02. Leaver Eyes (Opening Hook)

```text
Generate a breathtaking 16:9 widescreen modern theatrical anime still.

Reference character sheet (MUST match exact face, warm brown eyes, shoulder-length wind-tossed dark brown hair, skin tone, and jacket collar!):
- Female lead ("The Leaver"): `sheet_02_leaver.jpg` — late-20s, sharp yet softened jawline, shoulder-length wind-tossed dark brown hair, warm undertone with faint under-eye shadow, expressive warm brown eyes, olive-sand cropped utility flight jacket collar.

Scene & Composition:
**Instant Hook Extreme Close-Up — The Leaver (*Suzume* / *Violet Evergarden* style).**
Razor-sharp, deeply emotional cinematic extreme close-up framing her warm brown eyes, brows, cheekbone, and wind-swept dark brown hair strands across her cheek (eyes positioned cleanly on the upper-middle rule-of-thirds line). She looks just past the camera toward a blazing twilight airport window; vivid sunset amber, rose-magenta, and electric dusk-violet light catches in her glistening irises with quiet unshed emotion — someone leaving not out of coldness, but pulled away by gravity.

Art Direction:
Peak prestige theatrical anime quality inspired by **Makoto Shinkai (*Suzume*) and Kyoto Animation (*Violet Evergarden*)**. Jewel-like iris detail, delicate backlit hair strands catching golden rim light, soft floating golden dust bokeh, subtle film halation, zero CGI gloss. 16:9 widescreen (`1920x1080` preferred). **STRICT: ZERO text, ZERO logos, ZERO watermarks, ZERO borders.**
```

### 03. Rainy Crosswalk Under One Umbrella (Batch A Final)

```text
Generate a breathtaking 16:9 widescreen modern theatrical anime still named `hero_01_umbrella_past`.

Reference character sheets (MUST match BOTH characters' exact hair, face, skin undertone, and outfits!):
- Male lead ("The Stayer"): `sheet_01_stayer.jpg` — late-20s, slightly tired dark eyes, messy-neat dark black hair falling past brow, pale/cool undertone, charcoal wool trench coat over dark knit crewneck, scuffed brown leather crossbody bag, white wired minimalist earbuds.
- Female lead ("The Leaver"): `sheet_02_leaver.jpg` — late-20s, shoulder-length wind-tossed dark brown hair, warm undertone, warm brown eyes, olive-sand cropped utility flight jacket over simple dark top, tailored dark pants, canvas backpack.

Scene & Composition:
**Shared Past Flashback — Rainy Tokyo Crosswalk Under One Umbrella.**
Both characters stand close together under a single transparent clear vinyl umbrella at a rain-soaked Tokyo dusk intersection. Warm amber streetlamp glow and soft pastel cyan/magenta neon signs reflect vividly across wet asphalt and puddles. Delicate Makoto Shinkai-style raindrop light bokeh on the foreground lens and glistening raindrops beading on the clear umbrella dome. Subtle nostalgic half-smiles, quiet emotional warmth — the memory of who they used to be before distance separated them.

Art Direction:
Hand-drawn theatrical anime film quality inspired by **Makoto Shinkai (*Your Name*, *Suzume*) and Kyoto Animation (*Violet Evergarden*)**. Ultra-crisp cel linework, luminous atmospheric lighting, halation around streetlamps, soft depth-of-field, subtle film grain. 16:9 widescreen composition. **STRICT: ZERO text, ZERO subtitles, ZERO logos, ZERO watermarks, ZERO borders.**
```

### 04. Konbini Warm Coffee Can (Batch B Final)

```text
Generate a breathtaking 16:9 widescreen modern theatrical anime still named `hero_02_konbini_warmth`.

Reference character sheets (match jacket sleeves, cuffs, skin tones, and accessories exactly!):
- Male lead hand/sleeve: `sheet_01_stayer.jpg` — charcoal wool trench coat cuff over dark knit sweater, pale/cool undertone, slim masculine hand.
- Female lead hand/sleeve: `sheet_02_leaver.jpg` — olive-sand cropped utility flight jacket ribbed knit cuff, warm undertone, slim feminine hand.

Scene & Composition:
**Shared Past Flashback — Tactile Intimacy (*Violet Evergarden* style).**
Extreme cinematic close-up of the male lead's hand gently passing a plain unbranded warm brushed-silver/amber canned coffee to the female lead's hand under the warm glowing eaves of a rainy Japanese 24-hour convenience store at night. Their fingertips almost brush. Delicate wisp of warm steam rises into cool slate-blue rain air. In the softly defocused background: glowing amber konbini window lights dissolving into large velvety golden and cyan circular bokeh, diagonal silver rain streaks catching warm light. Anatomically flawless 5-finger hands, quiet emotional tenderness.

Art Direction:
Hand-drawn theatrical anime film quality inspired by **Kyoto Animation (*Violet Evergarden*) and Makoto Shinkai (*Your Name*)**. Painterly tactile textures on wool fabric, ribbed cuff, skin warmth, and water droplets on the warm metal can. Soft halation, ultra-shallow depth of field, rich cool-vs-warm color contrast. 16:9 widescreen. **STRICT: ZERO text or brand letters on the can, ZERO signs/text, ZERO logos, ZERO watermarks, ZERO borders.**
```

### 05. Overpass Sunset (Batch B Final)

```text
Generate a breathtaking 16:9 widescreen modern theatrical anime still named `hero_03_overpass_sunset`.

Reference character sheets (MUST match BOTH characters' exact hair, proportions, and outfits!):
- Male lead ("The Stayer"): `sheet_01_stayer.jpg` — messy-neat dark black hair, charcoal wool trench coat, brown leather crossbody bag, white wired earbuds.
- Female lead ("The Leaver"): `sheet_02_leaver.jpg` — shoulder-length wind-tossed dark brown hair, olive-sand cropped utility flight jacket, tailored dark pants, ankle boots, structured canvas backpack.

Scene & Composition:
**Shared Past Flashback — Last Summer Dusk (*Your Name* style).**
Monumental wide theatrical shot from behind and slightly to the side (three-quarter rear view) of both characters leaning side-by-side against the steel safety railing of an elevated Tokyo pedestrian railway overpass. Below them, sprawling power lines and a sleek commuter train streak through warm twilight dusk. Above and ahead stretches an awe-inspiring Makoto Shinkai sunset sky: towering cumulus clouds ablaze in tangerine, amber-gold, crimson, coral-pink, and deep twilight violet-indigo with shimmering early evening stars at the zenith. Wind catches her shoulder-length brown hair and the hem of his trench coat. Quiet, ache-inducing nostalgia of a summer neither wanted to end.

Art Direction:
Peak theatrical anime feature film quality inspired by **Makoto Shinkai (*Your Name*, *Suzume*)**. Crisp dark cel silhouettes rim-lit in brilliant golden sunset light, breathtaking painterly cloud detail, soft atmospheric haze and golden lens flare, delicate floating dust motes. 16:9 widescreen. **STRICT: ZERO text, ZERO logos, ZERO watermarks, ZERO borders.**
```

### 06. Sakuga Sprint Down Station Stairs

```text
Generate a breathtaking 16:9 widescreen modern theatrical anime still named `hero_07_sakuga_sprint`.

Reference character sheet (MUST match exact face, messy-neat dark black hair, pale/cool undertone, charcoal wool trench coat, dark knit sweater, brown leather crossbody bag, white wired earbuds!):
- Male lead ("The Stayer"): `sheet_01_stayer.jpg`

Scene & Composition:
**High-Energy Anime Opening Sakuga Keyframe — Sprinting Through Rain (*Suzume* / *Your Name* style).**
Dynamic low-angle three-quarter tracking composition of the young man mid-sprint running breathlessly down rain-slicked concrete Tokyo train station stairs toward a glowing misty wet platform in the background. His charcoal wool trench coat flares and billows dramatically behind him, brown leather crossbody bag swinging back with motion, white earbud cord streaming in the wind, one foot driving hard off a wet stair splashing amber-lit puddle droplets. Urgent emotional determination in his dark eyes looking forward toward the glowing platform. Slanted evening rain streaks catch vivid warm sodium-amber station lamps and cool sapphire-cyan neon reflections on the wet stairs and metal handrail.

Art Direction:
Hand-drawn prestige theatrical Japanese anime feature quality inspired by **Makoto Shinkai (*Suzume*, *Your Name*) and Kyoto Animation**. Razor-sharp dynamic cel linework, subtle kinetic speed-blur on background rails and falling rain, dramatic low-angle perspective, rich halation and cool-vs-warm contrast, zero CGI gloss. 16:9 widescreen. **STRICT: ZERO text, ZERO signs/logos, ZERO watermarks, ZERO borders.**
```

### 07. Train Doors Sliding Shut

```text
Generate a breathtaking 16:9 widescreen modern theatrical anime still named `hero_08_doors_closing`.

Reference character sheet (MUST match exact face, messy-neat dark black hair, pale/cool undertone, charcoal wool trench coat, dark knit sweater, brown leather crossbody bag, white wired earbuds!):
- Male lead ("The Stayer"): `sheet_01_stayer.jpg`

Scene & Composition:
**Emotional Anime Opening Keyframe — Train Doors Sliding Shut (*Your Name* / *Violet Evergarden* style).**
Dramatic medium close-up on a rain-misted evening commuter platform: the young man stands just outside a sleek silver Japanese commuter train, reaching one hand slightly forward with quiet heartbreak in his dark eyes as the gleaming glass train doors begin sliding shut between him and the warm amber-lit interior. Rain droplets cling to the train glass reflecting golden station lamps and cool sapphire night sky. Crisp theatrical cel linework, subtle depth of field, zero CGI gloss. 16:9 widescreen. **STRICT: ZERO text, ZERO signs/logos, ZERO watermarks, ZERO borders.**
```

### 08. Starry Sky Finale Key Visual (Batch A Final)

```text
Generate a breathtaking 16:9 widescreen modern theatrical anime still named `hero_06_finale_key_visual`.

Reference character sheets (MUST match BOTH characters' exact hair, proportions, and outfits!):
- Male lead ("The Stayer", lower-left): `sheet_01_stayer.jpg` — charcoal wool trench coat, dark hair, brown leather crossbody bag.
- Female lead ("The Leaver", lower-right): `sheet_02_leaver.jpg` — olive-sand cropped utility flight jacket, dark brown shoulder-length hair, canvas backpack.

Scene & Composition:
**Theatrical Movie-Poster Key Visual Finale (*Your Name* / *Suzume* iconic poster style).**
Poetic panoramic widescreen composition — **vast clean open dark starry night sky occupying the entire upper 55% of the frame (crucial negative space reserved for title overlay!)**.
- **Lower-left corner / third**: The Stayer stands in quiet three-quarter rear silhouette on a misty rain-slicked Tokyo train platform under one warm amber lamp, gazing up at the night sky.
- **Lower-right corner / third**: The Leaver stands in quiet three-quarter rear silhouette beside a towering glass airport departure window reflecting distant amber runway lights, gazing up at the exact same night sky.
- **Visual bridge across the mid-sky**: A delicate, luminous single airplane contrail / faint pale-gold comet arc curves gracefully across the twilight indigo horizon linking the two halves beneath the stars. Distant glowing city skylines stay strictly in the **bottom 32%** of the frame so the **upper-center sky (`y = 0%..48%`) is completely uncluttered, deep indigo-navy starry sky with soft delicate milky stars and zero moons/spires in the center**.

Art Direction:
Monumental theatrical anime key visual quality inspired by **Makoto Shinkai (*Your Name*, *Suzume*)**. Deep sapphire-indigo twilight fading smoothly to glowing rose-amber horizon bands strictly down low, luminous subtle starfield, wet reflections, halation, awe-inspiring sense of scale and longing. 16:9 widescreen. **STRICT: ZERO text, ZERO title, ZERO logos, ZERO watermarks, ZERO borders.**
```

## 3. Wan 2.1 I2V Motion Prompts & NEG_PROMPT (from Colab notebook)

### `NEG_PROMPT` (shared across all 8 shots)

```text
static image, slideshow, freeze frame, watermark, logo, text, subtitles, distorted hands, extra fingers, morphing face, deformed eyes, 3D CGI, blurry, low quality, flickering, overexposed, ugly, bad anatomy
```

### `wan_01_stayer_eyes.mp4` (input: `01_stayer_eyes.png`, seed: `101`)

```text
Hand-drawn modern theatrical Japanese anime in the style of Makoto Shinkai and Kyoto Animation. Extreme close-up on the young man with tear-glistening dark eyes; his eyelashes slowly blink once as raindrops slide smoothly down the wet train window glass and golden-amber and cyan neon city reflections glide across his irises. Subtle breathing, soft wind stirring dark bangs, fluid 24fps cel animation, cinematic shallow depth of field.
```

### `wan_02_leaver_eyes.mp4` (input: `02_leaver_eyes.png`, seed: `102`)

```text
Hand-drawn modern theatrical Japanese anime in the style of Makoto Shinkai (Suzume) and Kyoto Animation (Violet Evergarden). Close-up on the young woman with warm brown eyes glistening with emotion at a glowing sunset airport window; her eyelashes slowly blink as evening breeze sweeps strands of her dark brown hair across her cheek and an airplane taxis softly past golden twilight clouds behind the glass. Fluid cel animation, luminous warm rim light.
```

### `wan_03_umbrella_past.mp4` (input: `03_umbrella_past.png`, seed: `103`)

```text
Hand-drawn theatrical Japanese anime in the style of Makoto Shinkai (Your Name). Steady evening rain pours and splashes off the shared clear vinyl umbrella as warm amber streetlamp reflections ripple across the wet Tokyo crosswalk behind them. The young man subtly tilts the umbrella toward the young woman; she turns her gaze slightly toward him with a warm nostalgic smile as wind stirs her shoulder-length brown hair and distant commuters walk softly out of focus.
```

### `wan_04_konbini_hands.mp4` (input: `04_konbini_hands.png`, seed: `104`)

```text
Hand-drawn theatrical Japanese anime in the style of Kyoto Animation (Violet Evergarden). Extreme tactile close-up under rainy convenience store eaves at night. Delicate translucent steam curls smoothly upward from the warm plain silver-amber coffee can into cool night air as silver raindrops fall past glowing golden and cyan bokeh lights. The young man's hand gently guides the warm can into the young woman's waiting palm, fingertips brushing softly as her fingers close around it.
```

### `wan_05_overpass_sunset.mp4` (input: `05_overpass_sunset.png`, seed: `105`)

```text
Sweeping theatrical Japanese anime shot in the style of Makoto Shinkai (Your Name, Suzume). Slow cinematic camera arc gliding smoothly around the young man and young woman leaning side-by-side on the Tokyo pedestrian overpass railing. Sunset wind whips her shoulder-length dark brown hair and billows his charcoal wool trench coat as the commuter train streaks swiftly along the tracks below glowing windows. Towering orange, coral-pink, and violet sunset clouds drift slowly across the sky with golden lens flare.
```

### `wan_06_sakuga_sprint.mp4` (input: `06_sakuga_sprint.png`, seed: `106`)

```text
High-energy theatrical Japanese anime opening sakuga in the style of Makoto Shinkai (Suzume). Dynamic low-angle tracking camera retreating backward rapidly in front of the young man as he sprints straight toward the camera up rain-slicked concrete Tokyo train station stairs away from the glowing misty platform behind him. His charcoal wool trench coat billows wildly, brown leather bag swings back, water splashes off wet stairs beneath his shoes, slanted silver rain lashes past the lens with vibrant amber and sapphire-cyan reflections and intense motion energy.
```

### `wan_07_doors_closing.mp4` (input: `07_doors_closing.png`, seed: `107`)

```text
Emotional theatrical Japanese anime shot in the style of Makoto Shinkai (Your Name) and Kyoto Animation. Medium close-up on a misty rain-lit station platform as the sleek silver commuter train glass doors slide steadily shut right in front of the young man's reaching hand. Warm amber lights flare across the wet glass pane as rain streaks down and his hand hesitates mid-air with quiet heartbreak, evening breeze stirring his dark hair.
```

### `wan_08_finale_starry.mp4` (input: `08_finale_starry.png`, seed: `108`)

```text
Breathtaking theatrical Japanese anime finale shot in the style of Makoto Shinkai (Your Name, Suzume). Both characters stand gazing peacefully upward beneath the vast starry indigo twilight sky—the young man on the lower-left misty platform and the young woman on the lower-right by the airport glass. The glowing pale-gold airplane contrail arc slowly streaks and shimmers across the stars, distant runway and city lights gently twinkle, soft wind ripples his coat hem and her brown hair, and the camera tilts gently upward toward the stars.
```
