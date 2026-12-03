---
name: lesson-game
description: >-
  Turn any lesson or lecture into a pixel-perfect Protocol Explorer Dark Midnight Blueprint 3D Studio in Egyptian Arabic + English technical terms («كابتن كود») — featuring the exact 4-zone dark blueprint shell (76px header with right-aligned lesson title, 352px accordion sidebar, full-bleed Three.js + GSAP isometric 3D stage, 304px context-morphing Step Details panel, 228px Flow Trace + Wireshark Forensic Inspector dock), auto-generated Sequence diagrams, unified Coding Lab, and 9 tactile game mechanics.
---

# Lesson Game Studio v4.0 — Exact Protocol Explorer Blueprint 3D Edition (Three.js + GSAP)

Turn long, scroll-heavy lessons into an **exact Protocol Explorer-grade Blueprint 3D Learning Studio** in authentic **Egyptian Arabic + English technical terms («كابتن كود»)** where **Three.js + GSAP isometric 3D animated architecture**, **auto-generated Sequence swimlanes**, **Wireshark-style Forensic Inspectors**, **unified Coding Labs**, and **9 tactile interactive games** harmonize seamlessly inside a zero-scroll 4-zone technical blueprint interface.

## Choose Mode First

1. **Mode A — Lesson → Blueprint 3D Studio Game (Default)**: Input is a lesson/lecture HTML file, Markdown doc, or topic outline. Author a clean JSON payload (`docs[]` with `scene` + `stages[]` including `trace`) and pack it deterministically into `assets/lesson-shell.html` via `scripts/lesson-tool.mjs`.
2. **Mode B — Compact UI/UX Refactor**: Input is an existing app page, portal, project stylesheet, or component. Read [`references/compact-laws.md`](references/compact-laws.md) and apply the Blueprint Compact Viewport Laws directly.

---

## Mode A Architecture & Visual Contract (Exact Protocol Explorer Fidelity)

- **Dark Midnight Blueprint Only (Default & Locked — White Theme Hidden)**:
  - Root `<html>` ships permanently with `data-theme="dark"` and **no light/white theme switcher**: `#0b1020` midnight navy canvas, `#0f1628` panels, `#3c649f` crisp `1px` borders (`border-radius: 2px`), `#afc4f2` / `#b7c6f3` ice-cobalt ink, `#a9b7d8` body copy, `#0041b7` / `#1f5fe0` cobalt primary CTAs, `#00ef98` neon mint success, `#f8b900` amber (`#0b2b86` on-amber text), `#7656e0` violet, `#14d1e5` teal, and `#251620` / `#e2626b` active accordion highlight.
  - **Typography**: `Noto Sans Mono` (`400–800`) for architectural headers, labels, badges, code, sequence swimlanes, and packet tables + `IBM Plex Sans Arabic` (`400–700`) for natural Egyptian Arabic prose and titles (`direction: rtl; unicode-bidi: plaintext` so Arabic ligatures and mixed English terms never break).
- **Exact 4-Zone Zero-Scroll Shell (`100dvh`)**:
  1. **Topbar (`76px`)**: Left utility cluster (4 `36×36px` square view tools: Sidebar `B`, Focus/3D-Only `F`, Fullscreen, Shortcuts `?` + `Search topics & steps Ctrl K` + `PROGRESS / XP`) + `MODULES` layer progress chips (sliding cobalt marker) + **Right-Aligned Lesson Brand (`.brand` landed on the right edge)**: `60×50px` corner-bracket isometric cube reticle at far right beside the right-aligned Arabic lesson title & subtitle.
  2. **Left Sidebar (`352px`)**: `LESSON MODULES` + filter tabs (`ALL`, `3D FLOW`, `LABS`) with sliding indicator + smooth accordion list with status dots (`new`/`progress`/`done`), crimson active row, staggered step entrance, spinning orbital active step ring, animated SVG checkmark stroke draw, dashed→emerald vertical progress connector, and Recall / Summary footer buttons.
  3. **Center Stage (`minmax(0, 1fr)`)**: Top-left segmented `.view-switch` (`3D NETWORK | SEQUENCE | CODE LAB | PLAY`) over:
     - **Three.js Orthographic Isometric 3D Canvas + GSAP Choreography**: True orthographic isometric 3D hardware models (`12` built-in types) with flat blueprint fills + razor-sharp `THREE.EdgesGeometry` cobalt outlines, 30° isometric diamond floor grid, subtle user drag-tilt, GSAP-animated camera framing & zoom per step, glowing 3D packet flight with floating Protocol Explorer packet card + arrival shockwave pulse + crisp HTML-projected labels, and automatic SVG+GSAP fallback when WebGL is disabled.
     - **Auto-Generated Sequence Swimlane (`SEQUENCE`)**: Sticky node headers, dashed lifelines, grouped step dividers, colored sloped arrows, click-to-jump.
     - **Unified Coding Lab (`CODE LAB`)**: BiDi-safe single-pass syntax highlighter, clickable `[[0|...]]` spots, live `codeLine` amber spotlight synced to 3D playback, live browser preview & Console Output.
     - **9 Tactile Game Mechanics (`PLAY`)**: `explore`, `choice`, `slot`, `buckets`/`wireframe`, `order`, `bughunt`, `match`, `patch`, and `trace` (3D path prediction) — all styled in crisp `1px` blueprint geometry.
     - **Wireshark-Style Forensic Inspector Overlay (`.inspector`)**: Opens over the center stage when clicking any row in `FLOW TRACE` — proportional `.ins-bar` byte/layer segments, `.ins-tree` decoded fields on left, `.ins-hex` raw payload/wire view on right, with `‹ ›` packet navigation.
  4. **Right Panel (`304px`)**: Context-morphing inspector switching smoothly via GSAP between `OVERVIEW` → `STEP DETAILS` (`< OVERVIEW`, `STEP X OF Y`, Egyptian-Arabic explanation, inline `.explain-packet-card`, `.facts` subgrid) → `LESSON SUMMARY` (`LESSON COMPLETE` + `REPLAY` / `PLAY`).
  5. **Bottom Flow Dock (`228px`, spanning Center + Right)**: `FLOW TRACE` header + concise semantic color legend + `0.5×–2×` speed menu + `<`, solid cobalt `PLAY / PAUSE / REPLAY` (morphing SVG play/pause/replay icon), `STEP`, `RESET`, and live scrollable table (`NO.` radial-gradient circular badge, `TIME`, `SOURCE`, `DESTINATION`, `TYPE`, `INFO`, `SIZE`).
  - **Smooth Grid-Track Collapsing (`0.46s cubic-bezier(.4,0,.2,1)`)**: Hiding sidebar (`B`) or entering Diagram-Only Focus Mode (`F`) smoothly animates CSS grid tracks to `0px` and reveals floating bottom-right `.stage-controls`.

---

## Mode A Workflow (6 Steps)

Never hand-edit the engine shell for individual lessons. Author clean JSON, pack, lint, and visually QA.

### Step 1 — Complete Content Inventory
Read the entire source lesson. Extract every section, sub-topic, architecture/request flow, analogy, warning, tip, table, code snippet, live preview, and quiz question.

### Step 2 — Author Harmonized Sections (`docs[]` + `scene` + `stages[]`)
Read [`references/mechanics.md`](references/mechanics.md), [`references/blueprint-stage.md`](references/blueprint-stage.md), and [`references/content-mapping.md`](references/content-mapping.md).
1. Build **`docs[]`** (1–3 sub-topic tabs): include Egyptian-Arabic explanations (`body[]`), `callout` analogy, `tip`/`warning`, `code` + `spots[]`, `preview`/`console`, and attach a declarative **3D Blueprint `scene`** (`nodes[]`, `links[]`, `steps[]` with `codeLine` sync and Forensic `inspect` on key steps) for every flow, architecture, lifecycle, Event Loop, query, or protocol concept.
2. Build **`stages[]`** (2–4 hands-on challenges directly testing the section): mix mechanics including `trace` (**≥ 2 distinct types per section**, **≥ 6 types per full lesson**, **zero consecutive identical mechanics** inside non-boss sections).
3. Add a final **Boss** section (`boss: true`, 3 hearts) + **`recall[]`** flashcards + **`summary[]`** bullets.

### Step 3 — Polish Pure Egyptian Arabic + English Mixing («كابتن كود»)
Read [`references/egyptian-voice.md`](references/egyptian-voice.md).
- Natural Egyptian Arabic for all prose, step narration, prompts, hints, and feedback; English technical nouns stay English with «الـ» and `<bdi>` (`الـ <bdi>JWT token</bdi>`, `الـ <bdi>Event Loop</bdi>`).
- Zero multi-language switcher bloat; zero formal MSA (`قم بـ`, `يُرجى`, `حاول مرة أخرى`).
- Every wrong choice/item/node diagnoses the exact misconception — never bare «غلط».

### Step 4 — Pack & Lint Deterministically
```bash
node scripts/lesson-tool.mjs pack <path/to/name.lesson.json> <path/to/name.game.html>
```
- Standalone check: `node scripts/lesson-tool.mjs lint <file>`.
- **Done when**: Exit code `0`, `0` errors.

### Step 5 — Real Viewport & Side-by-Side Visual QA
Open `<name>.game.html?qa=1` (and `?theme=light` / `?theme=dark`) across desktop (`1440×900`, `1366×660`), TaskViewer (`1366×374`, `1280×347`), tablet (`1024×768`), and phone (`390×736`).
Verify `0` document scroll (`docY == 0`), `0` horizontal overflow (`docX == 0`), smooth Three.js + GSAP playback, clean Light/Dark inversion, readable Arabic BiDi, and working `PLAY` mechanics + Forensic Inspector.

### Step 6 — Handoff
Deliver `<name>.game.html` + `<name>.lesson.json`.

---

## Hard Rules (Enforced by `lesson-tool.mjs` & Studio Engine)

1. **Single self-contained HTML**: Inline `<style>`, inline `<script>`, and `<script id="lesson-data" type="application/json">`. Allowlisted CDN hosts strictly limited to `fonts.googleapis.com`, `fonts.gstatic.com`, and `cdn.jsdelivr.net` (Three.js + GSAP, with automatic zero-error offline SVG fallback).
2. **Budgets**: Packed lesson ≤ 260 KB raw (engine ≤ 52 KB gzip, currently ~46 KB); stage prompt ≤ 240 chars; stage code ≤ 14 lines; doc code ≤ 22 lines.
3. **Sandbox-safe**: Inline overlays and toasts only — never `alert()`, `confirm()`, `prompt()`, `navigator.clipboard`, `window.top`, `parent.location`, Tailwind CDN, AOS, Font Awesome CDN, or `window` scroll listeners.
4. **BiDi Precision**: Root shell matches Protocol Explorer's exact LTR 4-zone geometry (`<html lang="ar" dir="ltr">`), while all Arabic prose/titles/prompts/choices apply `font-family: var(--ar); direction: rtl; unicode-bidi: plaintext` and inline English terms use `<bdi>`. All 3D canvases, sequence diagrams, packet tables, forensic inspectors, and code blocks stay strictly LTR.
5. **Universal Input & Zero Dead Ends**: Pointer Events drag-and-drop + tap-to-pick + keyboard shortcuts (`Ctrl+K`, `?`, `B`, `F`, `Space`, `→`/`←`, `R`, `1–4`, `H`, `Enter`, `Esc`). Miss 1 shows `why`; miss 2 auto-hints; miss 3 reveals + unlocks Next. Progress persists under `lg2:<lesson.id>:v1`.

---

## Bundled References & Assets

- [`references/blueprint-stage.md`](references/blueprint-stage.md) — Three.js + GSAP 3D Blueprint Stage (`docs[].scene`), 12 isometric hardware models, Forensic Inspector patterns, and `trace` mechanic guide.
- [`references/compact-laws.md`](references/compact-laws.md) — Compact Viewport Laws (L1–L12), exact Protocol Explorer Light & Dark Blueprint design tokens, and responsive breakpoints.
- [`references/mechanics.md`](references/mechanics.md) — Exact JSON schemas for `docs[]` + `scene` + all 9 game mechanics.
- [`references/content-mapping.md`](references/content-mapping.md) — Source-to-docs + 3D scene + mechanic mapping matrix across Web/MERN/JS/SQL/Networking/OOP.
- [`references/egyptian-voice.md`](references/egyptian-voice.md) — «كابتن كود» persona, phrase bank, and MSA→Egyptian rewrites.
- [`assets/lesson-shell.html`](assets/lesson-shell.html) — Exact Protocol Explorer 4-zone Blueprint 3D Studio engine (Three.js + GSAP + offline SVG fallback).
- [`scripts/lesson-tool.mjs`](scripts/lesson-tool.mjs) — Deterministic `pack` and `lint` CLI.
- [`examples/mern-flow-demo.lesson.json`](examples/mern-flow-demo.lesson.json) & [`examples/mern-flow-demo.game.html`](examples/mern-flow-demo.game.html) — Reference MERN 3D Blueprint pilot studio.
- [`examples/lect02.lesson.json`](examples/lect02.lesson.json) & [`examples/lect02.game.html`](examples/lect02.game.html) — Legacy v2 HTML pilot verifying 100% backward compatibility.
