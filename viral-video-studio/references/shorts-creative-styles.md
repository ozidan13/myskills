# Vertical 9:16 Shorts — Distinct Creative Directions & Safe Zones

Never reuse the same template across multiple Shorts from one video. Every Short must feel like a different creative director edited it.

---

## 1. Platform UI Safe Zones (`1080x1920`)

Reels, TikTok, and YouTube Shorts cover the top ~130px (search/tabs), right ~120px (like/comment/share stack), and bottom ~320px (caption/handle/audio bar).

| Element | Safe Placement (`1080x1920`) |
|---|---|
| Brand Logo Badge (`116x116` rounded white pill) | Top-right below UI: `overlay=W-w-36:145:shortest=1` |
| Hook Title Badge (first `0.15s–4.2s`) | Top-center (`Alignment=8`, `MarginV=250`, `MarginL/R=55`) |
| Main Kinetic Captions | Lower-third safe band (`Alignment=2`, `MarginV=360–375`, `MarginL/R=65–70`) |
| 16:9 3D Scenes & Memes (`contain_blur`) | Centered slightly high (`overlay=(W-w)/2:(H-h)/2-90`) over color-matched blurred vertical canvas so captions sit cleanly below |
| Live-Action B-Roll | Full-bleed vertical cover (`scale=1160:2062:force_original_aspect_ratio=increase,crop=1080:1920`) |

---

## 2. Four Distinct Visual Style Blueprints (Rotate Per Short)

### Style A — Warm Editorial (Best for Analogies, Stories & Culinary/Real-World Metaphors)
- **Color Grade**: Warm contrast (`eq=contrast=1.08:saturation=1.18`).
- **ASS Styles**:
  - `Hook`: Gold/amber text (`&H0000D4FF`) on deep espresso box (`BorderStyle=3`, `Outline=16`).
  - `Cap`: Bold white (`&H00FFFFFF`) with thick dark warm outline (`Outline=5, Shadow=3`, `BorderStyle=1`) + inline keyword highlight (`{\c&H00D4FF&}`).
- **Pacing**: Cut every 3.5–5.5s; punchy `buzzer.wav` on rhetorical "No!" moments, `ding.wav` on the "Aha!" payoff.

### Style B — High-Energy Cyber-Comic (Best for Warnings, Hacks, Myths & Tech Comedy)
- **Color Grade**: Punchy high-contrast (`eq=contrast=1.10:saturation=1.20`).
- **ASS Styles**:
  - `Hook`: White text on solid crimson banner (`&HE01818B8`, `BorderStyle=3`, `Outline=18`).
  - `Cap`: Oversized bold white (`Fontsize=66`) with deep purple-black heavy outline (`Outline=6, Shadow=4`) + crimson (`{\c&H0044FF&}`) & electric cyan (`{\c&H00FFFF&}`) word pops.
- **Pacing**: Open directly on an animated meme + `boom.wav` in frame 0–2s (never start on black!).

### Style C — Bright Architectural Blueprint (Best for Comparisons, Money, Systems & Frameworks)
- **Color Grade**: Clean natural/bright look (no dark-neon cliché); showcases bright white 3D blueprint scenes.
- **ASS Styles**:
  - `Hook`: Crisp white on royal-blue pill (`&HE8D84E1D`, `BorderStyle=3`, `Outline=18`).
  - `Cap`: Crisp white inside deep slate-navy box (`&HD02A170F`, `BorderStyle=3`, `Outline=16`) + emerald (`{\c&H00E5A0&}`) & sky-blue (`{\c&H00D4FF&}`) accents.
- **Pacing**: Fast hook on money/scale visual + `ding.wav`, clean rhythmic 5s transitions via `whoosh.wav` & `pop.wav`.

### Style D — Moody Noir-to-Vibrant Contrast (Best for Mindset, Habits, Focus & Discipline)
- **Color Grade**: Two-act visual arc! Act 1 (the trap/problem): desaturated cool slate (`eq=saturation=0.50:contrast=1.14`). At the turning point (`scratch.wav` + Noir freeze-frame meme), switch to Act 2 (the solution): lush vibrant warmth (`eq=saturation=1.22:contrast=1.08`).
- **ASS Styles**:
  - `Hook`: Cinema yellow (`&H0047E0FD`) on matte obsidian bar (`BorderStyle=3`, `Outline=18`).
  - `Cap`: Clean editorial off-white (`&H00F4F4F5`) with tight outline (`Outline=5, Shadow=3`) + yellow highlight (`{\c&H47E0FD&}`).

---

## 3. Caption Accuracy & RTL Checklist

1. **Never feed raw Whisper output directly into burned Short captions.** Read the exact 45–60s transcript window and manually correct every Arabic word, Egyptian colloquialism, and English technical term (`Node.js`, `Framework`, `Library`, `Inspect Element`, `Hardcoded`, `Auth Keys`, `Vibe Coding`, `Reels`).
2. **Keep every caption concise**: 1–2 short lines (`<= 38` characters per line), synced cleanly to natural speech chunks (`2.5s–5.5s` each).
3. **Wrap every line in RTL embedding** (`\u202B${text}\u202C`) inside the ASS generator so Arabic punctuation (`!`, `؟`, `..`, `:`) and English words flow right-to-left naturally.
4. **Frame 0 is the Thumbnail**: Open every Short on a vivid, composed visual (sizzling flame, slammed meme, money counter, close-up action) — never a black fade-in.
