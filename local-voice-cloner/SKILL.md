---
name: local-voice-cloner
description: >
  100%-local, GPU-accelerated Speech-to-Speech voice cloning and personal voice-twin training
  studio powered by Applio (RVC v2 + RMVPE + ContentVec + FAISS). Use whenever the user asks to
  use their cloned voice (e.g., "use my voice osama", "apply osama voice", "convert this ElevenLabs
  MP3 to my voice", "swap the narrator voice on this video"), list available cloned voices, or
  create/train a brand-new local voice clone from any raw video or audio recording. Designed to
  work standalone or side-by-side with `viral-video-studio` (pre-edit voice replacement before
  video production, or post-edit lossless `-c:v copy` narrator swaps) with zero cloud uploads,
  zero `afftdn` artifacts, Auto-F0 pitch register matching, Arabic + English consonant clarity,
  and one-command new-PC auto-bootstrap.
---

# Local Voice Cloner — Personal Voice Twins & Speech-to-Speech Studio

Clone any speaker locally on an NVIDIA GPU (`Applio` RVC v2), reuse trained portable voice twins across PCs (default trained voice: **`osama`**), convert any external or ElevenLabs MP3/WAV into your voice in seconds, or hand off cleanly into **`viral-video-studio`** for full video production.

## Non-Negotiable Quality Standards

1. **100% Local & Project-SSD Isolated**: Never upload private voice recordings or generated narrations to cloud voice-cloning services. Keep all AI runtimes, caches, and weights inside `shared/ai-engine/` and `shared/voices/` on the workspace SSD (never pollute `C:`).
2. **Zero-`afftdn` Vocal Purity**: Never run FFmpeg `afftdn` spectral denoising on training datasets, reference clips, or converted outputs — `afftdn` bakes watery, metallic artifacts into voice models. Use clean `highpass=f=65`, gentle broadcast EQ/compression, `loudnorm=I=-15:TP=-1.2:LRA=11`, and `alimiter=limit=0.88:level=disabled`.
3. **Arabic + English Consonant Clarity Defaults**: Always default to empirically tuned bilingual RVC v2 parameters:
   - `--f0-method rmvpe` (zero pitch-cracking)
   - `--protect 0.45` (keeps crisp unvoiced Arabic/English consonants `س ش ت ك ط ق ص ح ه` & natural breaths)
   - `--index-rate 0.55` (rich personal timbre without slurring rapid speech)
   - `--rms-mix-rate 0.35` (preserves natural delivery energy & dynamics)
4. **Auto-F0 Pitch Register Calibration**: Measure the incoming audio's median F0 (Hz) vs. the target voice's `shared/voices/<voice>_f0_profile.json` and align semitones (`--pitch-shift auto`, clamped `[-12, +12]`) — tuning ±2 semitones if cross-register speech benefits from extra consonant crispness.
5. **Mandatory Verification Before Handoff**: Every conversion must pass FFmpeg `volumedetect` (`0` clipped samples at `0 dB`, `max <= -1.0 dB`) AND a fast 5-second GPU Whisper round-trip intelligibility check (`transcribe_gpu.cmd`) confirming zero garbled Arabic/English words.

---

## Pre-Flight: Check Available Local Voices & GPU Engine

Before running any task, check what is already installed in the workspace (`shared/ai-engine/` & `shared/voices/`):

```powershell
# 1. List all trained local voices (e.g., "osama" -> osama.pth + osama.index + 123.41 Hz F0)
powershell -ExecutionPolicy Bypass -File shared\engine\list_voices.ps1
```

### Auto-Bootstrap on a Brand-New PC
If `shared\ai-engine\venv\Scripts\python.exe` is missing on a new machine, run the bundled portable bootstrapper once (keeps 100% of downloads on the workspace SSD, uses resumable Node `dl.mjs` so Windows Schannel or Wi-Fi drops never break installs, and needs zero global CUDA Toolkit):

```powershell
powershell -ExecutionPolicy Bypass -File "<skill>\scripts\setup_ai_studio.ps1" -RootDir "."
```

Copy any portable trained voice folder (e.g. `shared/voices/osama_rvc_v2/` + `shared/voices/osama_f0_profile.json`, ~184 MB total) into `shared/voices/` on the new PC — it works immediately with **zero re-training**.

---

## Workflow A — Apply an Existing Cloned Voice (e.g., `"osama"`) to Any Audio

Use when the user says: *"apply my voice osama to `raw/vid04.mp3`"*, *"convert this ElevenLabs audio to my voice"*, or *"make this audio sound like osama"*.

1. **Confirm Voice Exists**: Run `list_voices.ps1` (default voice: **`osama`** at `shared/voices/osama_rvc_v2/osama.pth` + `osama.index`, median F0 `123.41 Hz`).
2. **Convert & Broadcast-Master (1 Command)**:
   ```cmd
   :: Auto-F0 pitch alignment + Arabic/English clarity defaults + zero-afftdn broadcast mastering
   shared\engine\clone_voice.cmd --voice osama --source raw\vid04.mp3 --out projects\vid04\vid04_osama_voice_master.wav

   :: Optional manual semitone override (e.g., -6 st for high-register source, 0 st for matching baritone male)
   shared\engine\clone_voice.cmd --voice osama --source raw\vid04.mp3 --pitch-shift -6 --out projects\vid04\vid04_osama_voice_master.wav
   ```
3. **Verify Quality (Mandatory)**:
   - Check `volumedetect` printed by `clone_voice.cmd` (`0` clipped samples, `max <= -1.0 dB`).
   - Run a 5-second GPU Whisper round-trip check to confirm Arabic + English intelligibility:
     ```cmd
     shared\engine\transcribe_gpu.cmd projects\vid04\vid04_osama_voice_master.wav --out-dir projects\vid04\voice_qa --out-prefix qa_check
     ```
   - If any fast Arabic consonants sound slightly softened on a large pitch drop (`<= -8 st`), re-run at `2` semitones lighter (e.g. `-6 st` or `-4 st`) with `--protect 0.45 --index-rate 0.55` (~16 seconds on RTX 2080 SUPER) and keep the crispest version.

---

## Workflow B — Create & Train a Brand-New Voice Clone

Use when the user says: *"clone a new voice called ahmed from `raw/ahmed.mp4`"*, *"create a voice model from this recording"*, or *"retrain my osama voice with newer videos"*.

1. **Gather Source Recordings**: Aim for **5–15 minutes** of clean, single-speaker speech (no background music, no overlapping voices). One primary file (`-Primary`) plus an optional second file (`-Secondary`) to reach ~13.5 minutes is the RVC v2 sweet spot.
2. **Run One-Command Dataset Curation + GPU Training + FAISS Indexing**:
   ```powershell
   powershell -ExecutionPolicy Bypass -File shared\engine\train_voice_twin.ps1 `
     -VoiceName ahmed `
     -Primary raw\ahmed_vid01.mp4 `
     -Secondary raw\ahmed_vid02.mp4 `
     -SampleRate 40000 `
     -Epochs 150 `
     -BatchSize 4
   ```
   What this automates safely on 8 GB VRAM GPUs:
   - Curates `shared/voices/<name>_dataset/` (`highpass=f=65`, `loudnorm I=-18`, silence-trimmed, zero `afftdn`, rejecting muffled/clipped chunks).
   - Measures and saves `shared/voices/<name>_f0_profile.json` + clean 25s reference `shared/voices/<name>_ref.wav`.
   - Runs Applio `preprocess` (40 kHz) -> `extract` (`rmvpe` + `contentvec`, `--gpu 0`) -> `train` (`150` epochs, batch `4`, ~4.6 GB VRAM) -> FAISS `.index`.
   - Exports portable `shared/voices/<name>_rvc_v2/<name>.pth` (~53 MB) + `<name>.index` (~132 MB) and automatically prunes bulky temporary `D_*.pth`/`G_*.pth` discriminator weights.
3. **Verify**: Run `list_voices.ps1` and convert a short test clip via Workflow A.

---

## Workflow C — Side-by-Side Integration with `viral-video-studio`

`local-voice-cloner` and `viral-video-studio` compose seamlessly in both directions:

### Pattern 1 — Pre-Edit Pipeline (External / ElevenLabs Audio -> Cloned Voice -> Full Video Edit)
1. Run **Workflow A** (`clone_voice.cmd --voice osama --source raw\<file>.mp3 --out projects\<id>\<id>_osama_voice_master.wav`).
2. Transcribe on GPU in ~5 seconds (`transcribe_gpu.cmd projects\<id>\<id>_osama_voice_master.wav`).
3. Hand `projects\<id>\<id>_osama_voice_master.wav` directly to **`viral-video-studio`** as the master narrator audio track to produce the 16:9 Master and/or 4 viral 9:16 vertical videos (3D scenes, zero-women B-roll, Egyptian memes, RTL captions, brand logo).

### Pattern 2 — Post-Edit Lossless Narrator Swap (`-c:v copy`, ~1.5 Seconds)
When videos are already rendered in `exports/<id>/`, replace ONLY the narrator track with zero video re-encoding:
- **Clean voice-only swap**:
  ```bash
  ffmpeg -y -i exports/<id>/Video.mp4 -i projects/<id>/voice_osama_master.wav \
    -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -ar 44100 -ac 2 \
    -shortest -movflags +faststart exports/<id>/Video_ClonedVoice.mp4
  ```
- **With original SFX & meme audio stingers preserved**: Remix `voice_osama_master.wav` + SFX timeline via `amix=normalize=0,alimiter=limit=0.88:level=disabled` and stream-copy `-c:v copy` (see `projects/vid03/apply_cloned_voice_to_export.mjs` pattern).

---

## References & Bundled Tools
- [`references/voice-cloning-cookbook.md`](references/voice-cloning-cookbook.md) — Tuning guide for Arabic/English clarity, pitch-register math, 8 GB VRAM rules, portability guide, and verified RTX 2080 SUPER benchmarks.
- `scripts/list_voices.ps1` — Lists all trained local voices, sizes, and median F0 Hz.
- `scripts/clone_voice.cmd` & `scripts/clone_voice.py` — One-command multi-voice conversion + Auto-F0 + broadcast mastering + QA.
- `scripts/train_voice_twin.ps1` & `scripts/prepare_voice_dataset.py` — One-command dataset curation, F0 profiling, and Applio RVC v2 training for any new voice.
- `scripts/transcribe_gpu.cmd` & `scripts/transcribe_gpu.py` — 34x faster GPU Whisper CLI (`whisper.cpp` CUDA 12.4) for round-trip intelligibility verification.
- `scripts/setup_ai_studio.ps1` & `scripts/dl.mjs` — Portable new-PC installer with HTTP Range-resumable downloads and zero `C:` bloat.
