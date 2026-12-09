# Local Voice Cloning Cookbook & Portability Guide

Verified engineering notes for `Applio` (RVC v2 + RMVPE + ContentVec + FAISS) on NVIDIA 8 GB GPUs (RTX 2080 SUPER / 3060 / 4060).

---

## 1. Portable Voice Files — What to Copy to Any New PC

You **never** need to copy the heavy 8–10 GB Python/PyTorch `shared/ai-engine/` folder between PCs. To take your trained voice (`osama` or any other voice) to another PC, copy ONLY these tiny files:

| What to Copy | Exact Path in Workspace | Typical Size | Required on New PC? |
| :--- | :--- | :---: | :---: |
| **Trained Voice Weights + FAISS Index** | `shared/voices/<voice>_rvc_v2/` (`<voice>.pth` + `<voice>.index`) | **~184 MB** | **YES — Core Voice Twin** |
| **Vocal Pitch Profile (Auto-F0)** | `shared/voices/<voice>_f0_profile.json` | `< 1 KB` | **YES — Auto Pitch Calibration** |
| **Clean 25s Reference Clip** | `shared/voices/<voice>_ref.wav` (or `osama_ref_vid02.wav`) | ~2.2 MB | Optional (for listening A/B) |
| **Curated Training Dataset** | `shared/voices/<voice>_dataset/` (`91` clean WAV slices) | ~62 MB | Optional (only if retraining/fine-tuning later) |

On the new PC:
1. Run `powershell -ExecutionPolicy Bypass -File "<skill>\scripts\setup_ai_studio.ps1" -RootDir "."` once to install the GPU engine locally.
2. Drop `shared/voices/osama_rvc_v2/` + `shared/voices/osama_f0_profile.json` into `shared/voices/`.
3. Run `shared\engine\clone_voice.cmd --voice osama --source raw\any_audio.mp3` immediately!

---

## 2. Arabic + English Parameter Tuning Cheat Sheet

| Source Audio Type | Recommended `--pitch-shift` | `--index-rate` | `--protect` | `--rms-mix-rate` | Why |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Same-register Male -> `osama` (~123 Hz)** | `0` or `auto` (`-2` to `+2`) | `0.60` | `0.45` | `0.35` | Maximum natural timbre with zero formant stress |
| **High-register / Tenor ElevenLabs (~190–210 Hz) -> `osama`** | `-6` (or `-4` for extra crispness) | `0.55` | `0.45` | `0.35` | Avoids over-dropping rapid Arabic consonants (`غ`, `ض`, `ق`, `ح`) |
| **Female Voice (~220–260 Hz) -> `osama`** | `-10` to `-12` (`auto`) | `0.50` | `0.45` | `0.30` | Full cross-gender shift while preserving speech intelligibility |
| **Singing / Very Dynamic Voice** | `auto` | `0.65` | `0.35` | `0.25` | Stronger pitch/timbre tracking |

---

## 3. Verified Production Metrics (RTX 2080 SUPER 8 GB + `osama_rvc_v2`)

- **Dataset**: `13.55 min` (`91` clean `40 kHz` WAV slices: `5.75 min` `raw/vid02.mp4` + `7.80 min` `raw/vid01.mp4`, pre-normalized `loudnorm I=-18`, zero `afftdn`).
- **Speaker Register**: `123.41 Hz` median F0 (`IQR: 103.78–136.15 Hz`).
- **Feature Extraction (`cuda:0`)**: `20.63s` RMVPE + `23.36s` ContentVec (`44s` total).
- **Training (`150` epochs / `13,650` steps, `batch-size 4`, `40 kHz` HiFi-GAN)**: `1h 25m` (`~33.4s / epoch`, `4.6 GB` VRAM, `56°C`, lowest gen loss `16.298` at epoch 101).
- **Conversion (`85.89s` `raw/vid03.mp3`)**: `16.15s` total (`13.60s` GPU inference = `6.3x` real-time), peak `5,434 MiB` VRAM, `0` clipped samples (`mean -19.9 dB`, `max -4.0 dB`).
- **Round-Trip GPU Whisper QA**: `5.13s` (`16.7x` real-time, `1,963 MiB` VRAM) confirming clean Arabic + English tech vocabulary (`Qwen 4`, `35B`, `A3B`, `Uncensored`, `Abliteration`, `GGUF`, `Cloud GPU`, `Cybersecurity`).

---

## 4. Applio `core.py` Verified Click CLI Gotchas
- **Always pass `--gpu 0` to `extract`** — Applio defaults `extract --gpu` to `"-"` (CPU!).
- **Flag names**: `infer` uses `--pitch` (not `--f0-up-key`) and `--volume-envelope` (not `--rms-mix-rate`). `clone_voice.py` handles this mapping automatically.
- **No `C:` config writes**: Always set `APPLIO_CONFIG_DIR` and `APPLIO_LOGS_DIR` inside `shared/ai-engine/` so Applio doesn't write into `%APPDATA%\Applio`.
- **Windows downloads**: Use `scripts/dl.mjs` (Node `fetch` with HTTP `Range` resume) instead of `curl.exe` when Windows Schannel throws `SEC_E_UNTRUSTED_ROOT`.
