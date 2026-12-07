# 3D Storytelling, Comic Memes & Zero-Women B-Roll Craft

How to eliminate the generic AI look and keep viewers hooked every single second.

---

## 1. Lit PBR Three.js 3D Scene Patterns (`scripts/render_engine.mjs`)

Never use flat black backgrounds with generic glowing rounded boxes. Build real 3D scenes in Three.js with `ACESFilmicToneMapping`, `HemisphereLight` + `DirectionalLight` + colored `PointLight`, `MeshStandardMaterial` (metallic/roughness contrast), camera motion, and crisp `CanvasTexture` labels.

**Vary the palette & lighting across scenes** so no two 3D sequences feel templated:
- **Architectural White Blueprint** (`background: 0xeef2f7`, crisp shadows, cobalt-blue `#2563eb` & emerald `#10b981` moving blocks — ideal for comparisons, factories, system architectures).
- **Obsidian Studio Monoliths** (`FogExp2`, reflective metallic floor + `GridHelper`, camera flying through floating timeline monoliths).
- **Metallic Engine Core** (rotating hexagonal `CylinderGeometry` + `TorusGeometry` rings + orbiting data packets transferring between labeled 3D slabs).
- **Exploded Modular UI** (3D webpage blocks flashing red on full-reload failure, then calming to slate while a single highlighted emerald component pops forward in Z-depth).
- **3D Data/Algorithm Race** (dual rows of 3D bars racing side-by-side with live HUD step counters).
- **Crimson Security Vault** (wireframe `OctahedronGeometry` + orbiting shards switching from red breach to green secured backend).
- **Tangled Chaos vs Clean Matrix** (spinning red `TorusKnotGeometry` vs organized floating 3x3 modular cube grid).
- **Branded Pyramid Crown** (stepped architectural tiers topped with a rotating 3D cube textured with the user's real `logo.png` via `TextureLoader().load('/root/logo.png')`).

**Headless Chrome WebGL Rule**: Launch Chrome with `args: ['--no-sandbox', '--disable-gpu-sandbox']` (do **not** pass `--use-angle=swiftshader`, which breaks `page.screenshot` on NVIDIA Windows drivers) and serve HTML/Three.js/fonts/logo from a local `127.0.0.1` HTTP server to avoid `file://` CORS issues.

---

## 2. Comic Memes & Personality Beats

Insert short (`3.5s–5.5s`) animated comic sequences at exact moments when the speaker jokes, calls out hype, or describes developer pain:
1. **Mock Social Post + Slammed Red Stamp**: Crisp light-mode Facebook/X card quoting the absurd claim -> at `1.55s`, a tilted red comic stamp slams down (`scale 3.2 -> 1.0`) with screen shake + `boom.wav`.
2. **Fake DevTools / Terminal Horror**: Realistic Chrome DevTools / VS Code window zooming into an absurd hardcoded bug/API key + flashing yellow-bordered red warning tape + `buzzer.wav`.
3. **Retro Halftone Comic Split (`VS`)**: Split-screen cream halftone dots vs deep blue gradient, bold black-outlined speech bubbles with hard drop shadows, pulsing central `VS` badge + `pop.wav`.
4. **Animated Thermal Receipt**: Paper receipt sliding up line-by-line printing ridiculous costs/hours wasted -> red total + green punchline + `pop.wav`.
5. **Noir Freeze-Frame Reality Check**: Abrupt `scratch.wav` -> minimalist stark white-bordered black frame asking the speaker's punchy rhetorical question.
6. **Expressive Male Reaction Cutaways**: Quick `2.5s–4.0s` cut to an expressive male shock/frustration reaction clip (`shock_hands_head`, `stressed_laptop`, `overwhelmed_papers`) right on a punchline + `buzzer.wav`.

---

## 3. Story-Matched, Strictly Audited B-Roll (Zero Women)

### Clean Mixkit Category Downloading Pattern
Mixkit's `/search/?q=...` HTML often repeats the same featured ID (`16312`). Instead, fetch Mixkit's direct category slug pages (`https://mixkit.co/free-stock-video/<slug>/`) and extract unique thumbnail IDs via `/assets\.mixkit\.co\/videos\/(\d+)\/\1-thumb/g`, downloading `https://assets.mixkit.co/videos/<id>/<id>-720.mp4`.

High-yield **zero-women** categories/themes:
- Cooking/craft metaphors: `chef`, `fire`, `kitchen` (audit for male-only chef)
- Business/money/scale: `money`, `factory`, `robot`, `architecture`
- Tech/engineering: `technology`, `programmer`, `server`, `circuit`, `code`, `space`
- Focus/strategy/phones: `chess`, `smartphone` (hands only), `city-at-night`, `studying` (male only)
- Comedy/pain reactions: male shock, stressed man at laptop, overwhelmed man at desk

### Mandatory Visual Audit Gate
Never trust filenames or titles alone. After downloading any new B-roll clips:
1. Run `node <skill>/scripts/audit_broll_grid.mjs <broll_dir> <audit_out_dir>`.
2. Open every generated `grid*.jpg` with `read_file`.
3. Permanently delete any clip that shows a woman or girl in *either* frame (including background office crowds, meetings, or ambiguous close-up arms/legs).
4. Record only visually passed clips in your timeline script.

---

## 4. Programmatic `<= 15s` Visual Rhythm Rule

In the Master builder script, enforce the rhythm mathematically:
- Active slides / live product walkthroughs: `maxGap = 13.0s`, `screenHold = 8.0–8.5s`, `brollDur = 4.5–5.0s`, plus alternating dynamic punch-in zooms (`1.0x`, `1.12x`, `1.18x`).
- Static call grid / talking-head stretches: `maxGap = 8.5s`, `screenHold = 4.5s`, `brollDur = 5.0–5.5s`.
- Track `globalMaxScreenGap` across the entire build and assert `globalMaxScreenGap <= 15.0s` in build logs before moving to QA.
