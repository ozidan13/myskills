---
name: viral-video-studio
description: >
  End-to-end 100%-local studio video editor and creative director for turning raw recordings,
  lectures, mentorship sessions, tutorials, or screen captures into high-retention YouTube
  long-form 16:9 masterpieces plus multiple independently styled vertical 9:16 Shorts (Reels,
  TikTok, YouTube Shorts). Use immediately whenever the user mentions editing a video file
  (e.g. "edit @vid02.mp4", "make this video viral", "produce YouTube + Shorts", "enhance video
  audio and add 3D animations, memes, and B-roll"), wants studio-grade local FFmpeg + Three.js
  production, or wants fast turnaround without cloud uploads. Enforces natural original-voice
  audio restoration, <=15s visual rhythm, lit Three.js 3D scenes, comic memes, strict no-women
  B-roll auditing, RTL-safe bilingual Arabic/English captions, brand logo integration, and
  mandatory visual + audio QA before delivery.
---

# Viral Video Studio — Local End-to-End Video Production Engine

Turn any raw local video into a broadcast-quality 16:9 YouTube Master and 3–4 independently directed 9:16 Shorts (Reels, TikTok, YouTube Shorts) — fast, 100% locally, with GPU NVENC acceleration and zero generic AI-template feel.

## Non-Negotiable Production Standards

1. **100% Local & Bandwidth-Lean**: Never upload source video to cloud services (e.g., InVideo). Keep processing on the local GPU (`h264_nvenc` when available, `libx264` fallback). Never create or switch git branches unless explicitly requested.
2. **Original-Voice Audio Purity (Highest Priority)**: Always extract audio directly from the raw source file. **Never apply `afftdn` spectral noise reduction** or heavy stacked EQ — `afftdn` introduces watery, robotic voice artifacts. Use the verified gentle broadcast chain in [`references/audio-and-ffmpeg-recipes.md`](references/audio-and-ffmpeg-recipes.md) (`mean` around `-17` to `-18 dB`, `max <= -1.0 dB`, zero clipping). Mix SFX subtly (`-15 dB` to `-18 dB`) so speech stays 100% dominant.
3. **Strict Content Filter — Zero Women in B-Roll or Visual Resources**: Before using *any* downloaded or reused stock footage, run `scripts/audit_broll_grid.mjs` and visually inspect the contact sheet via `read_file`. Immediately delete any clip containing women or girls (including crowds, background office shots, or ambiguous hands/legs). Prefer male subjects, close-up hands, kitchens/fire, factories, robotic arms, servers, code monitors, money, chess, architecture, cities, and 3D visuals.
4. **Continuous 3D Storytelling & `<= 15s` Visual Rhythm**: No uninterrupted raw screen/camera stretch in the Master may exceed **15 seconds** (target `<= 13s` on active slides/UI, `<= 8.5s` on static calls/talking-head segments). Alternate across lit PBR Three.js 3D scenes, animated comic memes, context-matched B-roll, and subtle dynamic punch-in zooms.
5. **Comedy & Personality**: Inject quick, well-timed comic beats where the speaker jokes, critiques bad practices, or describes relatable frustrations — mock social posts with slammed stamps, DevTools/UI gags, halftone VS splits, printed receipts, noir reality checks, expressive male reaction cutaways, and crisp SFX (`whoosh`, `pop`, `boom`, `buzzer`, `ding`, `scratch`).
6. **Zero Generic AI Templates Across Shorts**: Every 9:16 Short must have its **own distinct visual identity** (color palette, grading, typography, caption box style, pacing, 3D scene, comic gag, and SFX). Never copy-paste the same dark-navy boxed template across Shorts.
7. **Proofread Bilingual Captions & Flawless RTL**: Whisper auto-transcripts misspell Arabic/English technical terms. Hand-proofread every caption line burned into Shorts, and wrap every mixed Arabic+English ASS line in Unicode RTL Embedding (`\u202B...\u202C`) so punctuation and English terms never flip.
8. **Brand Logo & Screen Hygiene**: Automatically detect and apply `shared/brand/logo.png` (or workspace `logo.png`) as a crisp rounded white-pill badge (`-loop 1` in FFmpeg so it never vanishes mid-video) plus branded intro/outro cards — even if the user doesn't mention the logo in the prompt. Crop browser tabs and OS taskbars from screen captures and cleanly cover OS watermarks (e.g., "Activate Windows").
9. **Audio-Only & Egyptian Trend Meme Auto-Mode**: If the input is audio-only (e.g. `.mp3` / `.wav`), skip 16:9 screen assembly and produce **4 completely distinct, full-length viral 9:16 vertical editions** (visual cut every `2.5–4.5s`: bespoke Three.js 3D scenes, kinetic motion graphics, zero-women B-roll, and visually-audited Egyptian trend meme cutaways + clean Egyptian comedy SFX). If the user asks to apply their cloned voice (e.g. `"osama"`), run **`local-voice-cloner`** first before rendering.

---

## Fast Execution Pipeline (Execute in Order)

Skip planning pauses and execute directly unless the user explicitly asks for a plan first.

**Workspace Auto-Reuse Convention**: If the workspace already has a `shared/` folder (`shared/broll`, `shared/brand`, `shared/fonts`, `shared/sfx`, `shared/models`, `shared/engine`, `shared/ai-engine`, `shared/voices`), reuse all assets directly with zero re-downloads, store per-video working files in `projects/<videoId>/`, and write final deliverables to `exports/<videoId>/` (cleaning up bulky temp chunks afterward).

### Phase 1 — Inspect Source & Transcribe Locally
1. Probe the input video with `ffprobe` (duration, resolution, fps, audio loudness via `volumedetect`) and extract 6–8 evenly spaced frames to see what is visually on screen (slides, static call grid, UI demo, camera, watermarks, browser chrome).
2. Check if a transcript already exists in `projects/<videoId>/transcript.json` (or `_work/transcript.json`). If not, **prefer GPU CUDA transcription via `shared/engine/transcribe_gpu.cmd`** (`whisper.cpp` CUDA 12.4 reusing `shared/models/ggml-large-v3-turbo-q5_0.bin`, 15–25x real-time; never use FFmpeg `af_whisper use_gpu=true` on Windows `gyan.dev` builds as it crashes with `0xC0000005`). If `shared/ai-engine/` is missing on a new PC, auto-bootstrap it once via `scripts/setup_ai_studio.ps1` (see [`references/gpu-transcription-and-voice-cloning.md`](references/gpu-transcription-and-voice-cloning.md)), or pass `--cpu` for automatic CPU fallback.
3. Map the **narrative spine** from the transcript:
   - Identify every dead-air silence, internet disconnect, roll call, mic check, screen-share hiccup, and OBS stop-recording tail to **cut out cleanly on breath boundaries**.
   - Pinpoint **6–8 visualizable core concepts** (for bespoke Three.js 3D scenes), **4–5 humorous/relatable punchlines** (for comic memes & male reaction cuts), and **3–4 standalone viral moments** (45–60s each, for vertical 9:16 Shorts).

*Completion criterion*: Source properties, visual chrome crop coordinates, cut list, chapter map, 3D/meme concepts, and 3–4 Short hooks are finalized.

### Phase 2 — Gather, Audit & Generate Visual + Audio Assets
Read [`references/3d-memes-and-broll-craft.md`](references/3d-memes-and-broll-craft.md) for Three.js PBR scene patterns, comic meme archetypes, and clean stock download patterns.
1. **SFX (0 seconds, offline)**: Reuse the 6 clean WAVs bundled in `assets/sfx/` (`whoosh.wav`, `pop.wav`, `boom.wav`, `buzzer.wav`, `ding.wav`, `scratch.wav`), or regenerate with `scripts/generate_sfx.mjs`.
2. **Diverse Story-Matched B-Roll (18–25 unique clips)**: Reuse already-audited local clips first (saves bandwidth), and download topic-specific 720p clips (e.g., via Mixkit category pages) for new themes.
3. **Mandatory No-Women Visual Audit**: Run `node <skill>/scripts/audit_broll_grid.mjs <broll_dir> <out_grid_dir>` and inspect every grid image via `read_file`. Delete any clip showing women/girls before writing any timeline script.
4. **Render 3D Scenes, Comic Memes & Branded Intro/Outro**: Use `scripts/render_engine.mjs` (local `127.0.0.1` HTTP server + headless Chrome + Three.js + NVENC) to render:
   - **6–8 lit PBR Three.js 3D scenes** (varied palettes: dark studio, emerald metallic, bright architectural white blueprint, crimson security vault, etc. — never one repetitive dark-navy look).
   - **4–5 bespoke animated comic memes** matched to the speaker's actual jokes.
   - **Branded `intro.mp4` (3.5s) & `outro.mp4` (4.0s)** featuring the workspace logo (`logo.png`).
5. Inspect a single contact sheet of all rendered 3D scenes & memes via `read_file` to verify crisp typography, RTL alignment, and zero blank/WebGL failures.

*Completion criterion*: All B-roll clips visually audited (zero women), all 3D scenes + memes + intro/outro rendered and visually verified.

### Phase 3 — Build 3–4 Independently Directed Vertical 9:16 Shorts
Read [`references/shorts-creative-styles.md`](references/shorts-creative-styles.md) for the distinct visual direction blueprints and platform UI safe zones.
1. Extract raw voice segments directly from the source video with the verified zero-`afftdn` audio chain + subtle SFX mix (`-15 dB`).
2. Assign each Short its **own unique visual identity** (different color grade, caption font/border/box style, hook badge, 3D scene, comic gag, and pacing — visual cut every 3.5–5.5s).
3. For 16:9 3D scenes and comic memes inside 9:16 Shorts, use `contain_blur` (sharp 16:9 centerpiece over color-matched blurred vertical canvas) so zero text is ever cropped. For live-action B-roll, use full-bleed `1080x1920` cover framing.
4. Write **100% hand-proofread captions** from the transcript with `\u202B...\u202C` RTL wrapping for Arabic+English lines, positioned safely above platform UI overlays (`MarginV=360–375` bottom, `MarginV=250` top hook, logo badge top-right at `y=145`).
5. Render each Short to `output/Short_0N_<Slug>_9x16.mp4` (`1080x1920`, 30fps, `h264_nvenc -cq 18`, AAC `256k`, `-movflags +faststart`).

*Completion criterion*: All Shorts rendered, each visually distinct, with proofread RTL captions and verified unclipped natural audio.

### Phase 4 — Build the Long-Form 16:9 Master Video
Read [`references/audio-and-ffmpeg-recipes.md`](references/audio-and-ffmpeg-recipes.md) before writing the master assembly script.
1. Pre-normalize all B-roll, 3D scenes, and memes once into a unified `1920x1080 @ 30fps` NVENC cache (`_work/norm1080/`).
2. Structure the Master as: **Cold Open Hook (10–14s)** -> **Branded Intro (3.5s)** -> **Tight Narrative Chapters** (all dead air/glitches cut) -> **Branded Outro (4.0s)**.
3. Build a programmatic **Timeline Director** per chapter:
   - Pin hero 3D scenes, comic memes, and reaction cuts to exact speech timestamps.
   - Automatically fill every remaining gap longer than `maxGap` (`<= 13.0s` on active slides/UI, `<= 8.5s` on static calls) with non-repeating, topic-matched B-roll (`4.5–5.5s`) and subtle punch-in zooms (`1.12x–1.18x`) on live UI/slides.
   - Print and verify the audit summary: `maxScreenGap <= 15.0s`.
4. Render each chapter cleanly (cropped screen + watermark cover + editorial RTL lower-thirds/callouts + `-loop 1` logo badge + zero-`afftdn` original audio + subtle SFX), deleting intermediate chunk files per chapter to save disk space.
5. Losslessly concatenate all finished chapters (`-c copy -movflags +faststart`) into `output/<Title>_Master_16x9.mp4`.

*Completion criterion*: Master MP4 assembled with `maxScreenGap <= 15s`, zero dead air, consistent natural voice, and persistent logo badge.

### Phase 5 — Mandatory Visual & Audio QA + Cleanup
1. Run `node <skill>/scripts/qa_verify.mjs <output_dir> <qa_dir>` to verify every video's `ffprobe` streams (`1920x1080` / `1080x1920`, `30fps`, H.264 + AAC), 3-span `volumedetect` loudness (`mean -16.5` to `-19.0 dB`, `max <= -0.7 dB`, minimal/zero `0 dB` clips), and generate visual QA contact sheets for both the Master and all Shorts.
2. Inspect EVERY QA contact sheet via `read_file` to catch any RTL flip, cropped text, missing logo, watermark leak, or unwanted B-roll frame. Fix and re-verify anything flawed before reporting done.
3. Generate `output/youtube_chapters_and_hooks.md` with exact rendered chapter timestamps, YouTube title/description options, and Shorts posting copy.
4. Remove bulky temporary segment caches (`master_segs`, `shorts_tmp`, `norm1080`, `qa_*`) while keeping reusable scripts and audited B-roll.

*Completion criterion*: Every final video passed `ffprobe`, audio loudness checks, and visual frame inspection; `youtube_chapters_and_hooks.md` written; temp caches cleaned; clickable `file:///` links delivered to user.

---

## Local Voice Cloning & Side-by-Side `local-voice-cloner` Workflow

When a project starts from an external/ElevenLabs voiceover MP3, or the user asks to apply a trained local voice (such as **`osama`**) or train a brand-new cloned voice before/after editing, work **side-by-side with the dedicated `local-voice-cloner` skill** (and [`references/gpu-transcription-and-voice-cloning.md`](references/gpu-transcription-and-voice-cloning.md)):
1. **Check Available Voices / Auto-Bootstrap**: Run `shared/engine/list_voices.ps1` (default trained twin: `osama` in `shared/voices/osama_rvc_v2/`). If `shared/ai-engine/` is missing on a new PC, run `scripts/setup_ai_studio.ps1` once (zero `C:` bloat).
2. **Pre-Edit Voice Swap (External Audio -> Cloned Voice -> Full Edit)**: Run `shared/engine/clone_voice.cmd --voice osama --source raw\<file>.mp3 --out projects\<id>\<id>_osama_voice_master.wav` (Arabic/English tuned defaults: `--protect 0.45`, `--index-rate 0.55`, `--rms-mix-rate 0.35`, Auto-F0 pitch alignment, zero-`afftdn` mastering), transcribe in ~5s via `transcribe_gpu.cmd`, and edit using that cloned voice as the master narrator track.
3. **Post-Edit Lossless Video Swap (`-c:v copy`)**: Because RVC v2 preserves sample-exact timing, drop the cloned voice directly onto any rendered Master or Short via FFmpeg `-c:v copy` + subtle SFX remix (`-15` to `-18 dB`), then verify loudness & sync with `scripts/qa_verify.mjs`.
4. **Train a New Voice Twin**: Delegate to **`local-voice-cloner`** (`shared/engine/train_voice_twin.ps1 -VoiceName <name> -Primary raw\<file>.mp4`).

---

## Companion Skills (Consult Only When Needed)
- **Voice cloning, applying `"osama"` voice, listing voices, or training a new voice clone**: Always invoke **`local-voice-cloner`** side-by-side with this skill!
- Need advanced shaders, custom WebGL geometry, or complex camera rigs? Consult installed `threejs-*` skills.
- Need cinematic shot planning or camera-move choreography? Consult `shot-director`.
- Need advanced color LUTs, beat-sync, or specialized cut craft? Consult `ultimate-video-editor`.
- User supplied a reference video to reverse-engineer and clone? Consult `rea-video` first, then produce with this skill.

## References & Bundled Tools
- [`references/audio-and-ffmpeg-recipes.md`](references/audio-and-ffmpeg-recipes.md) — Exact audio filter chain, Windows PowerShell/FFmpeg/ASS/NVENC gotchas, logo badge command.
- [`references/gpu-transcription-and-voice-cloning.md`](references/gpu-transcription-and-voice-cloning.md) — Portable new-PC auto-bootstrap, `whisper.cpp` CUDA 12.4 transcription, Applio RVC v2 voice-twin training & Auto-F0 cloning, and `-c:v copy` narrator voice swapping.
- [`references/3d-memes-and-broll-craft.md`](references/3d-memes-and-broll-craft.md) — Lit Three.js 3D scene blueprints, comic meme designs, Mixkit clean downloading & no-women audit workflow.
- [`references/shorts-creative-styles.md`](references/shorts-creative-styles.md) — 4+ distinct 9:16 visual identities, ASS caption styles, RTL embedding, and platform safe zones.
- `scripts/setup_ai_studio.ps1` — One-command portable Windows installer for `shared/ai-engine/` (`uv`, Python 3.12, PyTorch `cu128`, `whisper.cpp` CUDA 12.4, `IAHispano/Applio`) with zero `C:` bloat.
- `scripts/render_engine.mjs` — Reusable Playwright + Chrome + Three.js + NVENC frame-pipe renderer.
- `scripts/generate_sfx.mjs` — Offline procedural SFX WAV synthesizer.
- `scripts/audit_broll_grid.mjs` — Builds labeled 2-frame-per-clip audit contact sheets for every B-roll clip.
- `scripts/qa_verify.mjs` — Automated `ffprobe`, 3-span `volumedetect`, and visual QA contact-sheet generator.
- `assets/sfx/` — Pre-generated clean WAVs (`whoosh`, `pop`, `boom`, `buzzer`, `ding`, `scratch`).
