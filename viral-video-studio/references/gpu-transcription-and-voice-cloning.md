# Local GPU Transcription & Studio Voice Cloning Pipeline

100%-local, project-SSD-resident AI audio stack (`whisper.cpp` CUDA 12.4 + `IAHispano/Applio` RVC v2) built for 8 GB NVIDIA GPUs (e.g., RTX 2080 SUPER / RTX 3060 / RTX 4060) with **zero `C:` drive bloat**, **zero global CUDA Toolkit installs**, and **zero cloud uploads**.

---

## 1. Portable New-PC Auto-Bootstrap (`setup_ai_studio.ps1`)

Before running GPU transcription or voice cloning on any workstation, check whether the isolated AI runtime already exists:

```powershell
(Test-Path "shared\ai-engine\whisper-cpp-cuda") -and (Test-Path "shared\ai-engine\venv\Scripts\python.exe")
```

If `shared/ai-engine/` is missing on a new PC, run the portable bootstrapper once from the workspace root:

```powershell
powershell -ExecutionPolicy Bypass -File "<skill>\scripts\setup_ai_studio.ps1" -WorkspaceRoot "."
```

### What `setup_ai_studio.ps1` Provisions Automatically
1. **Zero `C:` Bloat (100% Project-SSD Isolation)**: Creates `shared/ai-engine/` (`tools/`, `python/`, `venv/`, `uv_cache/`, `hf_cache/`, `torch_cache/`, `tmp/`, `whisper-cpp-cuda/`, `applio/`) and writes `shared/engine/ai_env.ps1` so every tool redirects:
   - `UV_CACHE_DIR`, `UV_PYTHON_INSTALL_DIR`, `UV_LINK_MODE=hardlink`
   - `HF_HOME`, `HUGGINGFACE_HUB_CACHE`, `TORCH_HOME`, `PIP_CACHE_DIR`
   - `TMP`, `TEMP`, `PYTHONUTF8=1`
2. **Resumable Node.js Downloader (`dl.mjs`)**: Large weights (`whisper.cpp` 701 MB, `torch` 2.6 GB) use Node's OpenSSL `fetch` with automatic HTTP `Range` resume (`scripts/dl.mjs`), avoiding Windows Schannel `SEC_E_UNTRUSTED_ROOT` / revocation errors and surviving Wi-Fi interruptions without losing downloaded bytes.
3. **No Global CUDA Toolkit Required**: Only an up-to-date NVIDIA Game Ready / Studio Driver is required. `uv` installs standalone **Python 3.12** and **PyTorch `cu128`** (plus bundled CUDA 12 runtime DLLs) directly inside `shared/ai-engine/venv/`.
4. **`whisper.cpp` CUDA 12.4 Binary**: Downloads `whisper-bin-win-cuda-12.4.0-x64.zip` into `shared/ai-engine/whisper-cpp-cuda/` and reuses `shared/models/ggml-large-v3-turbo-q5_0.bin` (`547 MB`) — downloading the `.bin` only if absent.
5. **`IAHispano/Applio` (RVC v2)**: Clones Applio into `shared/ai-engine/applio/`, installs dependencies into the isolated `venv` (pinning PyTorch CUDA so no CPU wheel overwrites it), and fetches RMVPE + ContentVec + RVC v2 40k pretrained weights.

> **Rollback / Portability**: Everything lives inside `shared/ai-engine/` and `shared/voices/`. Deleting those folders completely reverts the machine with zero registry, PATH, or `C:` footprint.

---

## 2. GPU Whisper Transcription (`shared/engine/transcribe_gpu.cmd`)

### Why Not FFmpeg's Built-In `af_whisper` on GPU?
On Windows, `gyan.dev`'s `ffmpeg-full` static build is compiled with MSYS2-GCC and does **not** link NVIDIA `ggml-cuda`. Passing `use_gpu=true` to FFmpeg's `whisper` audio filter crashes immediately with a Windows WDDM Access Violation:

```text
ExitCode = -1073741819 (0xC0000005)
```

Forcing `use_gpu=false` falls back to slow CPU execution (`~0.45x` real-time on a 4-core CPU).

### Fast Native CUDA 12.4 Transcription (15–25x Real-Time)
Use `shared/engine/transcribe_gpu.cmd` (wraps `shared/engine/transcribe_gpu.py` -> `whisper-cli.exe` CUDA 12.4 + existing `shared/models/ggml-large-v3-turbo-q5_0.bin`):

```cmd
:: Default Arabic/bilingual transcription -> projects\<stem>\transcript.{srt,txt,json}
shared\engine\transcribe_gpu.cmd raw\vid03.mp3

:: Custom output folder + bilingual technical term prompt
shared\engine\transcribe_gpu.cmd raw\vid04.mp4 --out-dir projects\vid04 --language ar --prompt "React, Node.js, API, Docker, TypeScript"

:: Explicit CPU fallback (passes -ng to whisper-cli.exe on machines without NVIDIA GPU)
shared\engine\transcribe_gpu.cmd raw\vid03.mp3 --cpu
```

**Built-in features**:
- Automatically extracts `16 kHz` mono PCM WAV into `shared/ai-engine/tmp/` via FFmpeg and cleans up the temp WAV.
- Writes `transcript.srt`, `transcript.txt`, and structured `transcript.json` (segments, `speed_x_realtime`, `rtf`, `peak_vram_mib`, `peak_gpu_util_pct`).
- **Automatic / CLI CPU fallback**: Pass `--cpu` (or auto-fallback when `nvidia-smi` / CUDA init is unavailable) to run `-ng` CPU mode cleanly with identical output format.

### Verified Benchmark (`raw/vid03.mp3` — `85.89s` Arabic + English Tech Speech)

| Engine | Device | Model | Wall Time | Speedup (vs RT) | Peak VRAM | Segments |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| FFmpeg `af_whisper` (`use_gpu=true`) | Windows `gyan.dev` | `large-v3-turbo-q5_0` | **CRASH (`0xC0000005`)** | — | — | — |
| FFmpeg `af_whisper` (`use_gpu=false`) | CPU Baseline (i3-10105F) | `large-v3-turbo-q5_0` | `~175.3s` (`60.9s` / 30s) | `0.49x` (1.0x baseline) | `0 MiB` | — |
| `whisper.cpp` b5907 Native CPU (`-ng`) | CPU (i3-10105F) | `large-v3-turbo-q5_0` | `~162.1s` (`57.1s` / 30s) | `0.53x` (1.1x) | `0 MiB` | — |
| `transcribe_gpu.cmd` (`whisper.cpp` CUDA 12.4, Warm) | NVIDIA RTX 2080 SUPER | `large-v3-turbo-q5_0` | **`5.12s`** (`67.17s` cold JIT) | **`16.78x` RT (`34.2x` faster than FFmpeg CPU!)** | **`1,868 MiB`** | `32` |

---

## 3. Local Studio Voice Cloning (`Applio` RVC v2)

Turn any external voiceover or ElevenLabs MP3 into the speaker's own realistic studio voice — 100% locally in seconds — preserving exact timing, cadence, emotion, and bilingual Arabic/English articulation.

### Step 1 — Curate a Pristine 12–15 Min Dataset & Measure F0 Profile
Quality beats raw hours. **Never run `afftdn`** on training audio — spectral denoising bakes watery artifacts permanently into the trained voice model.

```powershell
. shared\engine\ai_env.ps1
& $PY_EXE shared\engine\prepare_voice_dataset.py `
  --primary raw\vid02.mp4 `
  --secondary raw\vid01.mp4 `
  --sr 40000 `
  --target-minutes 13.5
```

What `prepare_voice_dataset.py` produces:
- **`shared/voices/osama_dataset/*.wav`**: `40 kHz` mono PCM16 slices (`~9s` each) using `highpass=f=65` + `silenceremove` only, automatically rejecting muffled/silent slices (`RMS < -34 dB`) and clipped slices (`> 0.5%` samples `>= 0.995`), peak-normalized to `-1.5 dB`.
- **`shared/voices/osama_ref_vid02.wav`**: Clean 25s dry reference clip (`44.1 kHz` mono) for QA listening comparison.
- **`shared/voices/osama_f0_profile.json`**: Speaker's true vocal register (`median_f0_hz`, `mean_f0_hz`, `p25_f0_hz`, `p75_f0_hz` via `librosa.pyin`), measured at `123.41` Hz median F0 (`IQR: 103.78–136.15 Hz`).

### Step 2 — Train the Personal Voice Twin on 8 GB VRAM (`Applio` `core.py`)
Run sequentially from `shared/ai-engine/applio/` (ensure no other GPU AI process is resident so VRAM stays under `7.5 GB`):

```powershell
. shared\engine\ai_env.ps1
Push-Location shared\ai-engine\applio

# 1. Preprocess dataset to 40 kHz
& $PY_EXE core.py preprocess --model-name osama_rvc_v2 --dataset-path "..\..\voices\osama_dataset" --sample-rate 40000 --cpu-cores 4

# 2. Extract RMVPE pitch + ContentVec acoustic embeddings
& $PY_EXE core.py extract --model-name osama_rvc_v2 --f0-method rmvpe --sample-rate 40000 --gpu 0 --embedder-model contentvec

# 3. Train RVC v2 (8 GB VRAM safe: --batch-size 4, omit --cache-data-in-gpu so GPU caching stays false)
& $PY_EXE core.py train --model-name osama_rvc_v2 --save-every-epoch 25 --total-epoch 200 --sample-rate 40000 --batch-size 4 --gpu 0 --pretrained --index-algorithm Auto

# 4. Build FAISS acoustic retrieval index
& $PY_EXE core.py index --model-name osama_rvc_v2 --index-algorithm Auto

Pop-Location
```

**Anti-Overtraining & Disk Discipline**:
- Checkpoints save every `25` epochs (`100`, `125`, `150`, `175`, `200`). Audition a 15s snippet across late checkpoints to lock the sweet-spot epoch (natural chest resonance without metallic overtraining).
- Copy the winning generator `.pth` + `added_*.index` into `shared/voices/osama_rvc_v2/` (`osama.pth` + `osama.index`) and delete bulky temporary `D_*.pth` discriminator checkpoints from `applio/logs/` to reclaim gigabytes on SSD.

**Verified Training Metrics (RTX 2080 SUPER 8 GB)**:
- Dataset duration: `13.55 min` (`91` clean `40 kHz` WAV slices: `5.75 min` `vid02.mp4` + `7.80 min` `vid01.mp4`) | Locked epoch: `150` (`13,650` steps, lowest gen loss `16.298`)
- Extraction time: `44.0s` (`20.6s` RMVPE + `23.4s` ContentVec on `cuda:0`) | Total training time: `1h 25m` (`~33.4s / epoch`, `56°C`, `~4.6 GB` VRAM)
- Final portable voice footprint (`osama.pth` + `osama.index`): `184.2 MB` (`52.6 MB` `.pth` + `131.6 MB` FAISS `.index`)

### Step 3 — One-Command Voice Conversion (`shared/engine/clone_voice.cmd`)
Convert any ElevenLabs or external narrator MP3/WAV into the cloned studio voice with automatic pitch-register alignment and zero-`afftdn` broadcast mastering:

```cmd
:: Auto-F0 pitch alignment + studio mastering -> projects\<stem>\<stem>_osama_master.mp3
shared\engine\clone_voice.cmd raw\vid03.mp3

:: Explicit output path or manual semitone override
shared\engine\clone_voice.cmd raw\vid03.mp3 --out projects\vid03\voice_osama.wav --pitch-shift 0
```

**Studio Speech-to-Speech Parameters (Arabic + English Tuned)**:
- **Auto-F0 Pitch Alignment**: Measures incoming source median F0 Hz and compares it against `shared/voices/osama_f0_profile.json`, computing:
  $$\Delta\text{semitones} = \text{clamp}\!\left(\text{round}\!\left(12 \cdot \log_2\!\left(\frac{f_{0,\text{user}}}{f_{0,\text{source}}}\right)\right),\,-12,\,+12\right)$$
  Prevents unnatural chipmunk or booming pitch mismatches when source voices sit in a different register.
- `--f0-method rmvpe`: Gold-standard pitch tracking with zero voice cracking.
- `--protect 0.45`: Empirically tuned to keep rapid unvoiced Egyptian Arabic/English consonants (`س ش ت ك ط ق ص ح ه`) and breath transients razor-sharp.
- `--index-rate 0.55`: Locks personal timbre and Egyptian phrasing cleanly without slurring consonants during pitch shifts.
- `--rms-mix-rate 0.35`: Preserves the dynamic energy and punch of the original delivery (mapped to Applio `--volume-envelope`).
- **Broadcast Zero-`afftdn` Mastering**: Passes raw RVC output through the verified studio chain from [`audio-and-ffmpeg-recipes.md`](audio-and-ffmpeg-recipes.md):
  ```text
  highpass=f=65,equalizer=f=240:t=q:w=1.2:g=-1.0,equalizer=f=3200:t=q:w=1.2:g=1.2,acompressor=threshold=-20dB:ratio=2.0:attack=15:release=120:makeup=1,loudnorm=I=-15:TP=-1.2:LRA=11,alimiter=limit=0.88:level=disabled:attack=5:release=50
  ```

**Verified Conversion & QA Metrics (`raw/vid03.mp3` — `85.89s`)**:
- Inference wall time: `16.15s` total (`13.60s` GPU RVC inference = `6.3x` real-time) | Peak inference VRAM: `5,434 MiB` (`91%` GPU util)
- Pitch shift applied: `-6` semitones (tuned for crispest Arabic clarity from `199.42 Hz` source to `123.41 Hz` target register)
- `volumedetect` mean / max: `-19.9 dB` / `-4.0 dB` (`0` clipped samples); remuxed video with SFX: `-19.6 dB` mean / `-1.1 dB` max (`0` clips)
- Round-trip GPU Whisper intelligibility QA: `5.13s` (`16.7x` RT), `31` clean bilingual Arabic + English segments (`Qwen 4`, `35B`, `A3B`, `Uncensored`, `Abliteration`, `GGUF`, `Cloud GPU`, `Cybersecurity`)

---

## 4. Swapping Cloned Narrator Voice onto Exported Videos (`-c:v copy` + SFX Remix)

Because RVC v2 preserves **sample-exact duration and word timing**, you never need to re-render Three.js scenes, B-roll, or captions when replacing an ElevenLabs narrator track on an already-exported video.

### Case A — Clean Voice Track Only (No SFX Bed)
```bash
ffmpeg -y -i exports/vid03/Video_Original.mp4 -i projects/vid03/voice_osama_master.wav \
  -map 0:v:0 -map 1:a:0 \
  -c:v copy -c:a aac -b:a 256k -ar 44100 -ac 2 \
  -shortest -movflags +faststart \
  exports/vid03/Video_OsamaVoice.mp4
```

### Case B — Voice Swap + Subtle SFX Remix (Zero Video Re-Encode)
Keep speech 100% dominant (`-15` to `-18 dB` SFX bed) while stream-copying H.264 video instantaneously:

```bash
ffmpeg -y \
  -i exports/vid03/Video_Original.mp4 \
  -i projects/vid03/voice_osama_master.wav \
  -i projects/vid03/sfx_stem.wav \
  -filter_complex "[1:a]aformat=sample_rates=44100:channel_layouts=stereo[v];[2:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=0.20[s];[v][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.88:level=disabled:attack=5:release=50[aout]" \
  -map 0:v:0 -map "[aout]" \
  -c:v copy -c:a aac -b:a 256k -ar 44100 -ac 2 \
  -shortest -movflags +faststart \
  exports/vid03/Video_OsamaVoice_Final.mp4
```

> **Always run `qa_verify.mjs`** after swapping audio to confirm `mean -16.5` to `-19.0 dB`, `max <= -0.7 dB`, zero clipping, and exact A/V sync (`duration` delta `< 0.1s`).
